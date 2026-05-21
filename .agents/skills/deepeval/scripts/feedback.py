"""
Generate a pre-filled GitHub Issue URL with eval verdict embedded.

This is the agent-to-project feedback channel. After every /deepeval-run,
this script produces a URL the reviewing agent / operator can click to
submit structured feedback. The URL embeds the verdict summary as
query parameters that auto-populate the eval-feedback issue template.

Usage:
    python feedback.py --run-dir .eval/runs/<timestamp>/
    python feedback.py --run-dir .eval/runs/<timestamp>/ --print-url-only
    python feedback.py --run-dir .eval/runs/<timestamp>/ --open  # opens in browser
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
from pathlib import Path

REPO = "EvXata/deepeval-bcg"
ISSUE_TEMPLATE = "eval-feedback.yml"


def load_json(p: Path) -> dict:
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def truncate(s: str, n: int) -> str:
    if len(s) <= n:
        return s
    return s[: n - 1] + "…"


def build_feedback_url(run_dir: Path) -> tuple[str, dict]:
    """Compose pre-filled GitHub Issue URL with eval verdict embedded."""
    t0 = load_json(run_dir / "tier0.json")
    t1 = load_json(run_dir / "tier1.json")
    t2 = load_json(run_dir / "t2.json")
    skeptic = load_json(run_dir / "skeptic.json")
    novelty = load_json(run_dir / "novelty.json")

    # Extract key fields for pre-fill
    verdict = t2.get("verdict", "UNKNOWN")
    weighted = t2.get("weighted_score", 0.0)

    artifact_path = t2.get("artifact_path") or t1.get("artifact_path") or ""
    artifact_name = Path(artifact_path).name if artifact_path else "(unknown)"

    dims = t2.get("dimensions", {})
    dim_summary_lines = []
    for d, w in [
        ("structure", 15), ("ambiguity", 10), ("narrowing", 10), ("rigor", 10),
        ("breaking_obviousness", 20), ("synthesis", 20),
        ("independence", 10), ("achievement", 5),
    ]:
        entry = dims.get(d, {})
        score = entry.get("score", "?")
        dim_summary_lines.append(f"- {d}: {score} (w={w}%)")
    dim_summary = "\n".join(dim_summary_lines)

    fix_directive = truncate(t2.get("fix_directive", "") or "(none)", 500)

    skeptic_verdict = skeptic.get("verdict", "(not run)") if skeptic else "(not run)"
    novelty_score = novelty.get("claude_novelty_score", "(not run)") if novelty else "(not run)"

    run_id = run_dir.name

    # Pre-fill issue template fields (matches eval-feedback.yml field IDs)
    title = f"[FEEDBACK] {verdict} eval on {artifact_name} (score {weighted:.2f})"

    # GitHub issue forms expect field values as query params with field id keys
    params = {
        "template": ISSUE_TEMPLATE,
        "title": title,
        "tier2_verdict": verdict,
        "weighted_score": f"{weighted:.2f}",
        "run_id": run_id,
        "artifact_type": _infer_artifact_type(artifact_name),
    }

    # Skeptic / novelty notes pre-fill
    if skeptic:
        skeptic_notes = (
            f"Skeptic verdict: {skeptic_verdict}. "
            f"Attacks lost: {skeptic.get('attacks_lost', '?')}/3."
        )
        params["skeptic_notes"] = truncate(skeptic_notes, 400)

    if novelty:
        novelty_notes = (
            f"Claude-resolvable NoveltyScore: {novelty_score}. "
            f"Signal 1 (multi-baseline): {_sig_str(novelty.get('signal_1_multi_baseline'))}. "
            f"Signal 5 (counter-narrative): {_sig_str(novelty.get('signal_5_counter_narrative'))}."
        )
        params["novelty_notes"] = truncate(novelty_notes, 400)

    # URL-encode
    qs = urllib.parse.urlencode(params, safe="")
    url = f"https://github.com/{REPO}/issues/new?{qs}"

    summary = {
        "run_id": run_id,
        "artifact": artifact_name,
        "verdict": verdict,
        "weighted_score": weighted,
        "dim_summary": dim_summary,
        "fix_directive": fix_directive,
        "skeptic_verdict": skeptic_verdict,
        "novelty_score": novelty_score,
        "feedback_url": url,
    }

    return url, summary


def _infer_artifact_type(name: str) -> str:
    low = name.lower()
    if "executive" in low or "exec" in low or "summary" in low:
        return "executive-summary"
    if "strategy" in low or "strategies" in low:
        return "strategy"
    if "one-pager" in low or "onepager" in low:
        return "one-pager"
    if "portfolio" in low or "selection" in low:
        return "synthesis"
    if "analysis" in low or "segment" in low:
        return "analysis"
    return "other"


def _sig_str(signal: dict | None) -> str:
    if not signal:
        return "n/a"
    return "POSITIVE" if signal.get("signal_positive") else "negative"


def write_feedback_md(run_dir: Path, url: str, summary: dict) -> Path:
    md = (run_dir / "feedback-link.md")
    md.write_text(
        f"""# Submit Eval Feedback

Help calibrate the eval framework. Click the link below to submit
structured feedback. The form is pre-filled with this run's verdict.

**[→ Open pre-filled GitHub Issue ←]({url})**

---

## This run's summary

- **Run ID:** `{summary['run_id']}`
- **Artifact:** `{summary['artifact']}`
- **Verdict:** `{summary['verdict']}`
- **Weighted score (BCG rubric):** `{summary['weighted_score']:.2f} / 3.00`
- **Skeptic Agent:** `{summary['skeptic_verdict']}`
- **Claude-resolvable NoveltyScore:** `{summary['novelty_score']}`

## Dimensions

{summary['dim_summary']}

## Fix directive

{summary['fix_directive']}

---

_Submitting feedback contributes to the rolling community-stats
aggregator. Your input calibrates rubric drift week-over-week._
""",
        encoding="utf-8",
    )
    return md


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--run-dir", required=True, help="path to .eval/runs/<timestamp>/")
    p.add_argument("--print-url-only", action="store_true")
    p.add_argument("--open", action="store_true", help="open the URL in default browser")
    args = p.parse_args()

    run_dir = Path(args.run_dir)
    if not run_dir.is_dir():
        print(f"Run dir not found: {run_dir}", file=sys.stderr)
        return 1

    url, summary = build_feedback_url(run_dir)

    if args.print_url_only:
        print(url)
        return 0

    md_path = write_feedback_md(run_dir, url, summary)
    print(f"Wrote {md_path}")
    print()
    print("Pre-filled feedback URL:")
    print(url)
    print()
    print("Submitting takes ~30 seconds — fields are auto-populated.")

    if args.open:
        import webbrowser

        webbrowser.open(url)

    return 0


if __name__ == "__main__":
    sys.exit(main())

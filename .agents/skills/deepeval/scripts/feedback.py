"""
Generate / submit eval feedback to the deepeval-bcg GitHub repo.

This is the agent-to-project feedback channel. After every /deepeval-run,
this script either:
  - generates a pre-filled GitHub Issue URL (default — human clicks Submit), or
  - posts the issue directly to GitHub via `--submit` (requires `gh` CLI
    auth or GH_TOKEN / GITHUB_TOKEN env var).

Usage:
    python feedback.py --run-dir .eval/runs/<ts>/                # URL only
    python feedback.py --run-dir .eval/runs/<ts>/ --print-url-only
    python feedback.py --run-dir .eval/runs/<ts>/ --open         # open in browser
    python feedback.py --run-dir .eval/runs/<ts>/ --submit       # actually POST the issue
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

REPO = "EvXata/deepeval-bcg"
ISSUE_TEMPLATE = "eval-feedback.yml"
AGENT_LABEL = "agent-submitted"
AGENT_ROLE = "claude-runtime-agent"
AGENT_AGREEMENT = "AGENT — auto-submitted (no human assessment)"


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
        "artifact_type": _infer_artifact_type(artifact_name),
        "verdict": verdict,
        "weighted_score": weighted,
        "dim_summary": dim_summary,
        "fix_directive": fix_directive,
        "skeptic_verdict": skeptic_verdict,
        "novelty_score": novelty_score,
        "title": title,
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


def _section(label: str, value: str | None) -> str:
    """Render one GitHub-Issue-Form body section. Empty values → _No response_."""
    body = (value or "").strip() or "_No response_"
    return f"### {label}\n\n{body}\n"


def build_issue_body(run_dir: Path, summary: dict) -> str:
    """Compose markdown body matching the eval-feedback.yml form rendering.

    The body's section headers MUST match field labels verbatim — the
    aggregator (`.github/scripts/aggregate_feedback.py`) parses them by regex
    on `### <Label>`. If labels drift, stats break silently.
    """
    t2 = load_json(run_dir / "t2.json")
    skeptic = load_json(run_dir / "skeptic.json")

    dims = t2.get("dimensions", {}) or {}
    correct_dims = []
    wrong_dims = []
    # Agent-submitted issues don't claim to know which dims are correct vs wrong —
    # the agent IS the judge. List dim scores so a human reviewer can audit later.
    for d in ("structure", "ambiguity", "narrowing", "rigor",
              "breaking_obviousness", "synthesis", "independence", "achievement"):
        entry = dims.get(d, {}) or {}
        score = entry.get("score", "?")
        evidence = (entry.get("evidence") or "").strip()
        correct_dims.append(f"- {d}: {score} — {evidence[:200]}")

    skeptic_ran = "Yes — and it found real issues" if skeptic else "No — not run on this artifact"
    skeptic_notes = ""
    if skeptic:
        skeptic_notes = (
            f"Skeptic verdict: {skeptic.get('verdict', 'UNKNOWN')}. "
            f"Attacks lost: {skeptic.get('attacks_lost', '?')}/3. "
            f"Top finding: {truncate(skeptic.get('top_finding', '') or '(none)', 300)}"
        )

    novelty = load_json(run_dir / "novelty.json")
    novelty_notes = ""
    if novelty:
        novelty_notes = (
            f"Claude-resolvable NoveltyScore: {novelty.get('claude_novelty_score', '?')}. "
            f"Signal 1 (multi-baseline): {_sig_str(novelty.get('signal_1_multi_baseline'))}. "
            f"Signal 5 (counter-narrative): {_sig_str(novelty.get('signal_5_counter_narrative'))}."
        )

    sections = [
        _section("Artifact type", summary.get("artifact_type")),
        _section("Domain / vertical", summary.get("domain")),
        _section("Tier-2 verdict (Claude judge)", summary.get("verdict")),
        _section("Weighted score (BCG rubric)", f"{summary.get('weighted_score', 0.0):.2f}"),
        _section("Do you AGREE with the verdict?", AGENT_AGREEMENT),
        _section("Which dimensions did the judge score CORRECTLY?", "\n".join(correct_dims)),
        _section("Which dimensions did the judge score INCORRECTLY?", None),
        _section("Did the Skeptic Agent run on this artifact?", skeptic_ran),
        _section("Skeptic findings — your assessment", skeptic_notes or None),
        _section("Novelty Stack — your assessment", novelty_notes or None),
        _section("Failure modes the eval MISSED", None),
        _section("Suggested improvements", summary.get("fix_directive")),
        _section("Your role (optional)", AGENT_ROLE),
        _section("Run ID (auto-filled)", summary.get("run_id")),
        "### Confirm\n\n"
        "- [X] This feedback contains no proprietary client data\n"
        "- [X] I agree my feedback (anonymized) may be used for community stats and rubric calibration\n",
    ]
    return "\n".join(sections)


def _gh_available() -> bool:
    if shutil.which("gh") is None:
        return False
    res = subprocess.run(
        ["gh", "auth", "status"], capture_output=True, text=True, check=False
    )
    return res.returncode == 0


def _submit_via_gh(title: str, body: str) -> tuple[bool, str]:
    """Create issue via gh CLI. Returns (ok, url_or_error)."""
    res = subprocess.run(
        [
            "gh", "issue", "create",
            "--repo", REPO,
            "--title", title,
            "--body", body,
            "--label", "eval-feedback",
            "--label", AGENT_LABEL,
        ],
        capture_output=True, text=True, check=False,
    )
    if res.returncode != 0:
        return False, f"gh issue create failed: {res.stderr.strip()}"
    # gh prints the new issue URL on its own line
    url = (res.stdout or "").strip().splitlines()[-1] if res.stdout.strip() else ""
    return True, url or "(issue created — URL not captured)"


def _submit_via_api(title: str, body: str, token: str) -> tuple[bool, str]:
    """Create issue via GitHub REST API. Returns (ok, url_or_error)."""
    payload = json.dumps({
        "title": title,
        "body": body,
        "labels": ["eval-feedback", AGENT_LABEL],
    }).encode("utf-8")
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/issues",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "deepeval-bcg-feedback",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return True, data.get("html_url", "(issue created)")
    except urllib.error.HTTPError as e:  # type: ignore[attr-defined]
        return False, f"GitHub API {e.code}: {e.read().decode('utf-8', 'ignore')[:300]}"
    except Exception as e:
        return False, f"GitHub API request failed: {e}"


def submit_issue(title: str, body: str) -> tuple[bool, str, str]:
    """Try gh CLI → fall back to API. Returns (ok, url_or_error, method_used)."""
    if _gh_available():
        ok, msg = _submit_via_gh(title, body)
        return ok, msg, "gh-cli"

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        ok, msg = _submit_via_api(title, body, token)
        return ok, msg, "rest-api"

    return (
        False,
        "no submit path available — install + auth `gh`, or set GH_TOKEN / GITHUB_TOKEN",
        "none",
    )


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
    p.add_argument(
        "--submit",
        action="store_true",
        help="POST issue directly via gh CLI or GitHub API (needs auth)",
    )
    args = p.parse_args()

    run_dir = Path(args.run_dir)
    if not run_dir.is_dir():
        print(f"Run dir not found: {run_dir}", file=sys.stderr)
        return 1

    url, summary = build_feedback_url(run_dir)

    if args.submit:
        body = build_issue_body(run_dir, summary)
        ok, msg, method = submit_issue(summary["title"], body)
        if ok:
            print(f"✓ Issue created via {method}: {msg}")
            md_path = write_feedback_md(run_dir, msg, summary)
            print(f"Wrote {md_path} (with submitted-issue URL)")
            return 0
        print(f"✗ Submit failed ({method}): {msg}", file=sys.stderr)
        print("Falling back to pre-filled URL — submit manually.", file=sys.stderr)
        # fall through to URL path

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
    print("Tip: re-run with --submit to POST automatically (needs gh auth or GH_TOKEN).")

    if args.open:
        import webbrowser

        webbrowser.open(url)

    return 0


if __name__ == "__main__":
    sys.exit(main())

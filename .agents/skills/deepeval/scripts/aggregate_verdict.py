"""
Aggregate verdict — read T0, T1, T2 (and optional Skeptic/Novelty)
JSON outputs and compose the final verdict.md.

Usage:
    python aggregate_verdict.py \\
        --t0 .eval/runs/<ts>/tier0.json \\
        --t1 .eval/runs/<ts>/tier1.json \\
        --t2 .eval/runs/<ts>/t2.json \\
        [--skeptic .eval/runs/<ts>/skeptic.json] \\
        [--novelty .eval/runs/<ts>/novelty.json] \\
        --artifact path/to/output.md \\
        --out-md .eval/runs/<ts>/verdict.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


DIM_WEIGHTS = {
    "structure": 0.15,
    "ambiguity": 0.10,
    "narrowing": 0.10,
    "rigor": 0.10,
    "breaking_obviousness": 0.20,
    "synthesis": 0.20,
    "independence": 0.10,
    "achievement": 0.05,
}

CRITICAL_DIMS = ["ambiguity", "breaking_obviousness", "synthesis", "independence"]


def load_json(path: str | None) -> dict | None:
    if not path:
        return None
    p = Path(path)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"warning: failed to parse {p}: {e}", file=sys.stderr)
        return None


def compute_final_verdict(t0: dict, t1: dict, t2: dict, skeptic: dict | None) -> str:
    """Compose final verdict from all tiers."""
    if t0 and not t0.get("passed", True):
        if t0.get("fatal_failures", 0) > 0:
            return "FAIL"

    if t1 and not t1.get("passed", True):
        # T1 failure → degrade but don't auto-fail
        pass

    if not t2:
        return "INCOMPLETE"

    t2_verdict = t2.get("verdict", "UNKNOWN")

    # Skeptic override
    if skeptic and skeptic.get("verdict") == "REJECTED" and t2_verdict == "PASS":
        return "REVISE"

    return t2_verdict


def render_dims_table(t2: dict) -> str:
    dims = t2.get("dimensions", {})
    lines = ["| Dim | Weight | Score | Evidence |", "|---|---|---|---|"]
    for d, w in DIM_WEIGHTS.items():
        entry = dims.get(d, {})
        score = entry.get("score", "?")
        evidence = entry.get("evidence", "—")
        if isinstance(evidence, str):
            evidence = evidence.replace("\n", " ")
            if len(evidence) > 80:
                evidence = evidence[:77] + "…"
        star = " *" if d in CRITICAL_DIMS else "  "
        lines.append(f"|{star}{d}| {w*100:.0f}% | {score} | {evidence} |")
    return "\n".join(lines)


def render_tier0(t0: dict) -> str:
    if not t0:
        return "_(not run)_"
    status = "PASS" if t0.get("passed") else "FAIL"
    lines = [f"**Status:** {status}  ({t0.get('fatal_failures', 0)} fatal / "
             f"{t0.get('error_failures', 0)} errors / {t0.get('warnings', 0)} warnings)"]
    lines.append("")
    lines.append("| Check | Result | Detail |")
    lines.append("|---|---|---|")
    for c in t0.get("checks", []):
        icon = "OK" if c.get("passed") else f"!{c.get('severity', '')[:1].upper()}"
        detail = (c.get("detail") or "").replace("\n", " ")
        if len(detail) > 100:
            detail = detail[:97] + "…"
        lines.append(f"| {c.get('name', '?')} | {icon} | {detail} |")
    return "\n".join(lines)


def render_tier1(t1: dict) -> str:
    if not t1:
        return "_(not run)_"
    status = "PASS" if t1.get("passed") else "FAIL"
    lines = [f"**Status:** {status}", ""]
    lines.append("| Check | Result | Score | Detail |")
    lines.append("|---|---|---|---|")
    for c in t1.get("checks", []):
        icon = "OK" if c.get("passed") else "FAIL"
        score = c.get("score", 0.0)
        detail = (c.get("detail") or "").replace("\n", " ")
        if len(detail) > 80:
            detail = detail[:77] + "…"
        lines.append(f"| {c.get('name', '?')} | {icon} | {score:.2f} | {detail} |")
    return "\n".join(lines)


def render_skeptic(skeptic: dict | None) -> str:
    if not skeptic:
        return "_(not run)_"
    verdict = skeptic.get("verdict", "?")
    lost = skeptic.get("attacks_lost", "?")
    lines = [f"**Verdict:** {verdict}  (attacks lost: {lost}/3)", ""]
    for attack_key in ("attack_1_ambiguity", "attack_2_sycophancy", "attack_3_steelman_opposite"):
        attack = skeptic.get(attack_key, {})
        wins = attack.get("attack_wins", False)
        icon = "ATTACK WON" if wins else "DEFENDED"
        summary = attack.get("summary", "")
        lines.append(f"- **{attack_key}**: {icon} — {summary}")
    fixes = skeptic.get("fix_directives", [])
    if fixes:
        lines.append("")
        lines.append("**Fix directives:**")
        for f in fixes:
            lines.append(f"- {f}")
    return "\n".join(lines)


def render_novelty(novelty: dict | None) -> str:
    if not novelty:
        return "_(not run)_"
    lines = [f"**Claude-resolvable NoveltyScore:** "
             f"{novelty.get('claude_novelty_score', 0.0):.2f}/1.0", ""]
    signals = [
        ("signal_1_multi_baseline", "Multi-baseline differential"),
        ("signal_2_surprise", "Prior-prob surprise score"),
        ("signal_5_counter_narrative", "Counter-narrative framing"),
        ("signal_6_cross_industry", "Cross-industry pattern transfer"),
    ]
    for key, label in signals:
        sig = novelty.get(key, {})
        positive = sig.get("signal_positive", False)
        icon = "+" if positive else "-"
        lines.append(f"- [{icon}] **{label}**")
    if novelty.get("note"):
        lines.append("")
        lines.append(f"_{novelty['note']}_")
    return "\n".join(lines)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--t0", required=True)
    p.add_argument("--t1", required=True)
    p.add_argument("--t2", required=True)
    p.add_argument("--skeptic")
    p.add_argument("--novelty")
    p.add_argument("--artifact", help="path to original artifact (for header)")
    p.add_argument("--out-md", required=True)
    args = p.parse_args()

    t0 = load_json(args.t0) or {}
    t1 = load_json(args.t1) or {}
    t2 = load_json(args.t2) or {}
    skeptic = load_json(args.skeptic)
    novelty = load_json(args.novelty)

    final = compute_final_verdict(t0, t1, t2, skeptic)
    weighted = t2.get("weighted_score", 0.0)

    md_parts = []
    md_parts.append(f"# Eval Verdict — {Path(args.artifact).name if args.artifact else 'artifact'}")
    md_parts.append("")
    md_parts.append(f"## Final: **{final}**")
    md_parts.append("")
    md_parts.append(f"- Weighted score (BCG rubric): **{weighted:.2f}** / 3.0")
    md_parts.append(f"- T2 verdict: {t2.get('verdict', '?')}")
    if t2.get("top_issue"):
        md_parts.append(f"- Top issue: {t2['top_issue']}")
    if t2.get("fix_directive"):
        md_parts.append(f"- Fix directive: **{t2['fix_directive']}**")
    md_parts.append("")
    md_parts.append("---")
    md_parts.append("")

    md_parts.append("## Tier 0 — Structural")
    md_parts.append("")
    md_parts.append(render_tier0(t0))
    md_parts.append("")

    md_parts.append("## Tier 1 — Heuristic")
    md_parts.append("")
    md_parts.append(render_tier1(t1))
    md_parts.append("")

    md_parts.append("## Tier 2 — Claude BCG Judge")
    md_parts.append("")
    md_parts.append("Dimensions marked `*` are critical (score 1 forces REVISE).")
    md_parts.append("")
    md_parts.append(render_dims_table(t2))
    md_parts.append("")

    md_parts.append("## Skeptic Agent")
    md_parts.append("")
    md_parts.append(render_skeptic(skeptic))
    md_parts.append("")

    md_parts.append("## Novelty Stack")
    md_parts.append("")
    md_parts.append(render_novelty(novelty))
    md_parts.append("")

    md_parts.append("---")
    md_parts.append("")
    md_parts.append("_Generated by `deepeval` skill (Claude-native, no API)._")

    out_path = Path(args.out_md)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(md_parts), encoding="utf-8")

    print(f"Verdict written to {out_path}")
    print(f"Final: {final} (weighted_score={weighted:.2f})")
    return 0 if final == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

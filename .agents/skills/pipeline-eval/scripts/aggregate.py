#!/usr/bin/env python3
"""Combine per-mode JSON verdicts into a single pipeline-verdict.md report.

Used at the end of /pipeeval-full.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path


def load_verdicts(runs_dir: Path) -> list[dict]:
    verdicts = []
    for f in sorted(runs_dir.rglob("*.json")):
        try:
            with open(f) as fp:
                v = json.load(fp)
            v["_filename"] = str(f.relative_to(runs_dir))
            verdicts.append(v)
        except Exception as e:
            print(f"Skipping {f}: {e}")
    return verdicts


def combine_stage_verdicts(stage_verdicts: list[dict]) -> str:
    """Worst-of-all rule per output-format.md."""
    bad = ["FAIL", "REWORK", "HALLUCINATED", "DEGRADING"]
    mid = ["REVISE", "ATTENTION"]
    for v in stage_verdicts:
        if v.get("verdict") in bad:
            return "FAIL"
    for v in stage_verdicts:
        if v.get("verdict") in mid:
            return "REVISE"
    return "PASS"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-dir", required=True,
                    help="Directory containing per-mode JSON verdicts")
    ap.add_argument("--out", required=True, help="Output Markdown report")
    ap.add_argument("--pipeline-id", required=True)
    args = ap.parse_args()

    runs_dir = Path(args.runs_dir)
    verdicts = load_verdicts(runs_dir)

    # Group by stage_id and by mode.
    # Backward-compat: older verdicts use `artifact_id` instead of `stage_id`,
    # and `evaluation_mode` instead of `mode`.
    by_stage = defaultdict(list)
    pipeline_level = []
    for v in verdicts:
        sid = v.get("stage_id") or v.get("artifact_id")
        mode = v.get("mode") or v.get("evaluation_mode")
        # Normalize back into the canonical fields
        v["stage_id"] = sid
        v["mode"] = mode
        if mode in ("sequence_optimality", "parallelization_audit",
                    "self_improvement"):
            pipeline_level.append(v)
        elif sid:
            by_stage[sid].append(v)

    # Combined stage verdicts
    stage_combined = {
        sid: combine_stage_verdicts(vs) for sid, vs in by_stage.items()
    }

    # Top-line health
    fail_n = sum(1 for v in stage_combined.values() if v == "FAIL")
    revise_n = sum(1 for v in stage_combined.values() if v == "REVISE")
    pass_n = sum(1 for v in stage_combined.values() if v == "PASS")

    if fail_n / max(len(stage_combined), 1) > 0.2 or any(
        v.get("verdict") == "DEGRADING" for v in pipeline_level
    ):
        health = "DEGRADING"
    elif revise_n > pass_n:
        health = "ATTENTION"
    else:
        health = "HEALTHY"

    # Write report
    md = [f"# Pipeline Verdict — {args.pipeline_id}\n"]
    md.append(f"## 1. Executive Summary\n")
    md.append(f"- **Pipeline health:** {health}")
    md.append(f"- **Stages:** {len(stage_combined)} ({pass_n} PASS / {revise_n} REVISE / {fail_n} FAIL)")
    md.append(f"- **Modes run:** {sorted(set(v.get('mode') for v in verdicts))}")
    md.append("")

    # Top-3 priorities = FAIL stages by combined verdict
    md.append(f"### Top priorities\n")
    fails = [(sid, vs) for sid, vs in by_stage.items()
             if stage_combined[sid] == "FAIL"]
    for sid, vs in fails[:3]:
        issues = [v.get("top_issue") for v in vs if v.get("top_issue")]
        md.append(f"- **{sid}** — {issues[0] if issues else 'multiple issues'}")
    md.append("")

    # Stage scorecard
    md.append("## 2. Stage scorecard\n")
    modes_seen = sorted(set(v.get("mode") for vs in by_stage.values() for v in vs))
    headers = ["Stage"] + modes_seen + ["Combined"]
    md.append("| " + " | ".join(headers) + " |")
    md.append("|" + "|".join("---" for _ in headers) + "|")
    for sid in sorted(by_stage):
        row = [f"`{sid}`"]
        for mode in modes_seen:
            v = next((v for v in by_stage[sid] if v.get("mode") == mode), None)
            if v:
                row.append(f"{v.get('verdict', '?')} ({v.get('weighted_score', '–')})")
            else:
                row.append("–")
        row.append(f"**{stage_combined[sid]}**")
        md.append("| " + " | ".join(row) + " |")
    md.append("")

    # Pipeline-level findings
    if pipeline_level:
        md.append("## 3. Pipeline-level findings\n")
        for v in pipeline_level:
            md.append(f"### Mode: `{v.get('mode')}`")
            md.append(f"- Verdict: **{v.get('verdict')}**")
            md.append(f"- Top issue: {v.get('top_issue', '–')}")
            md.append(f"- Fix: {v.get('fix_directive', '–')}")
            md.append("")

    # All fix directives consolidated
    md.append("## 4. All fix directives (prioritized)\n")
    for v in verdicts:
        if v.get("verdict") in ("FAIL", "REWORK", "HALLUCINATED"):
            md.append(f"- 🔴 **{v.get('stage_id', v.get('mode'))}**: {v.get('fix_directive', '–')}")
    for v in verdicts:
        if v.get("verdict") in ("REVISE", "ATTENTION"):
            md.append(f"- 🟡 {v.get('stage_id', v.get('mode'))}: {v.get('fix_directive', '–')}")
    md.append("")

    Path(args.out).write_text("\n".join(md))
    print(f"Wrote {args.out}")
    print(f"Pipeline health: {health}")
    print(f"PASS {pass_n} / REVISE {revise_n} / FAIL {fail_n}")


if __name__ == "__main__":
    main()

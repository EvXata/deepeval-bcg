#!/usr/bin/env python3
"""Compare parallel-agent verdicts vs the original single-pass verdicts.

Computes:
- verdict-level agreement (% matching PASS/REVISE/FAIL)
- per-dim score agreement (mean absolute delta)
- divergences worth reviewing (where agent and original differ by >1 score)
- weighted-score deltas
"""
import json
import os
from pathlib import Path
from collections import defaultdict

BASE = Path("bcg-team/research/pipeline-prompts-audit-2026-05-21")
ORIGINAL = BASE / "all-verdicts.json"
PARALLEL_ROOT = BASE / "verdicts-parallel"

with open(ORIGINAL) as f:
    orig = json.load(f)

# Collect all parallel verdicts
parallel = {}
for agent_dir in sorted(PARALLEL_ROOT.glob("agent-*")):
    if not agent_dir.is_dir():
        continue
    for vf in sorted(agent_dir.glob("*.json")):
        with open(vf) as f:
            v = json.load(f)
        aid = v.get("artifact_id") or vf.stem
        parallel[aid] = {"verdict": v, "agent": agent_dir.name}

print(f"Original verdicts: {len(orig)}")
print(f"Parallel verdicts: {len(parallel)}")
missing = set(orig) - set(parallel)
extra = set(parallel) - set(orig)
if missing:
    print(f"  MISSING from parallel: {sorted(missing)}")
if extra:
    print(f"  EXTRA in parallel: {sorted(extra)}")

# Verdict-level agreement
dims = ["structure", "ambiguity", "narrowing", "rigor",
        "breaking_obviousness", "synthesis", "independence", "achievement"]
agree_v = 0
disagree_v = []
dim_deltas = {d: [] for d in dims}
score_deltas = []

for aid, o in sorted(orig.items()):
    p_entry = parallel.get(aid)
    if not p_entry:
        continue
    p = p_entry["verdict"]
    if o["verdict"] == p["verdict"]:
        agree_v += 1
    else:
        disagree_v.append((aid, o["verdict"], p["verdict"],
                           o["weighted_score"], p["weighted_score"],
                           p_entry["agent"]))
    score_deltas.append((aid, o["weighted_score"], p["weighted_score"],
                         p["weighted_score"] - o["weighted_score"]))
    for d in dims:
        do = o["dimensions"][d]["score"]
        dp = p["dimensions"][d]["score"]
        dim_deltas[d].append(dp - do)

n = len(orig)
print(f"\n=== Verdict agreement: {agree_v}/{n} = {100*agree_v/n:.1f}% ===")

print(f"\n=== Per-dimension calibration ===")
print(f"{'dim':<22} {'mean_delta':>10} {'mae':>6} {'orig→agent_higher':>18}")
for d in dims:
    deltas = dim_deltas[d]
    mean = sum(deltas) / len(deltas)
    mae = sum(abs(x) for x in deltas) / len(deltas)
    higher_count = sum(1 for x in deltas if x > 0)
    lower_count = sum(1 for x in deltas if x < 0)
    print(f"{d:<22} {mean:>+10.2f} {mae:>6.2f} {higher_count:>3} higher / {lower_count} lower")

print(f"\n=== Weighted-score deltas ===")
mean_delta = sum(d[3] for d in score_deltas) / len(score_deltas)
mae_delta = sum(abs(d[3]) for d in score_deltas) / len(score_deltas)
print(f"mean delta (agent - orig): {mean_delta:+.3f}")
print(f"MAE: {mae_delta:.3f}")
print(f"\nLargest 10 score deltas:")
for aid, ws_o, ws_p, delta in sorted(score_deltas, key=lambda x: -abs(x[3]))[:10]:
    direction = "↑" if delta > 0 else "↓"
    print(f"  {direction} {abs(delta):.3f}  {aid}  (orig={ws_o:.2f} → agent={ws_p:.2f})")

print(f"\n=== Verdict disagreements ({len(disagree_v)}) ===")
for aid, vo, vp, wo, wp, ag in disagree_v:
    print(f"  {aid:<55} orig={vo:<6} ({wo:.2f}) → {ag}={vp:<6} ({wp:.2f})")

# Write comparison.md
md = ["# Parallel re-eval vs Original — calibration report\n"]
md.append(f"**Date:** 2026-05-21")
md.append(f"**Method:** 6 agents independently scored 51 prompts in clean-room mode (no access to prior verdicts). Comparison below detects systematic bias between the original single-pass eval and the parallel re-eval.\n")
md.append("---\n")
md.append("## Top-line agreement\n")
md.append(f"- **Verdict-level agreement:** {agree_v} / {n} = **{100*agree_v/n:.1f}%**")
md.append(f"- **Weighted-score MAE:** {mae_delta:.3f}")
md.append(f"- **Mean delta (agent − orig):** {mean_delta:+.3f} {'(agents harsher than orig)' if mean_delta < 0 else '(agents more generous than orig)' if mean_delta > 0 else '(neutral)'}\n")

md.append("## Per-dimension calibration drift\n")
md.append("Positive delta = agents scored higher than original; negative = harsher.\n")
md.append("| Dimension | Mean Δ (agent − orig) | MAE | Notes |")
md.append("|---|---|---|---|")
for d in dims:
    deltas = dim_deltas[d]
    mean = sum(deltas) / len(deltas)
    mae = sum(abs(x) for x in deltas) / len(deltas)
    if abs(mean) < 0.2:
        note = "well-calibrated"
    elif mean > 0:
        note = "agents more generous"
    else:
        note = "agents harsher"
    md.append(f"| `{d}` | {mean:+.2f} | {mae:.2f} | {note} |")
md.append("")

md.append("## Verdict disagreements\n")
if not disagree_v:
    md.append("None — full verdict agreement.\n")
else:
    md.append("| Prompt | Original verdict | Agent verdict | Score delta |")
    md.append("|---|---|---|---|")
    for aid, vo, vp, wo, wp, ag in sorted(disagree_v):
        md.append(f"| `{aid}` | {vo} ({wo:.2f}) | {vp} ({wp:.2f}) [{ag}] | {wp-wo:+.2f} |")
    md.append("")
    md.append(f"**{len(disagree_v)} / {n} verdicts diverge** — worth reviewing manually.\n")

md.append("## Largest 10 weighted-score divergences\n")
md.append("| Δ | Prompt | Original | Agent |")
md.append("|---|---|---|---|")
for aid, ws_o, ws_p, delta in sorted(score_deltas, key=lambda x: -abs(x[3]))[:10]:
    arrow = "↑" if delta > 0 else "↓"
    md.append(f"| {arrow} {abs(delta):.2f} | `{aid}` | {ws_o:.2f} | {ws_p:.2f} |")
md.append("")

md.append("## Interpretation\n")
if 100*agree_v/n >= 80:
    md.append(f"**HIGH AGREEMENT** ({100*agree_v/n:.0f}%) — the original eval is robust.")
elif 100*agree_v/n >= 60:
    md.append(f"**MODERATE AGREEMENT** ({100*agree_v/n:.0f}%) — most verdicts hold; some prompts are genuinely borderline.")
else:
    md.append(f"**LOW AGREEMENT** ({100*agree_v/n:.0f}%) — significant calibration drift; the rubric may be ambiguous on these prompts or one of the two runs is biased.")
md.append("")
md.append("Use the per-dim calibration table to spot systematic drift (a consistent positive or negative mean Δ on one dimension suggests the rubric anchor needs sharpening).\n")

with open(BASE / "PARALLEL_COMPARISON.md", "w") as f:
    f.write("\n".join(md))

print(f"\nWrote {BASE / 'PARALLEL_COMPARISON.md'}")

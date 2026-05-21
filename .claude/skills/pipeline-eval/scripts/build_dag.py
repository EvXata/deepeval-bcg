#!/usr/bin/env python3
"""Build DAG of stage dependencies for Modes 5 (Sequence) and 6 (Parallelization).

Heuristic: a stage depends on another stage if:
- The dependent stage references the other stage's name/output in its prompt
- The dependent stage is in a "downstream" group (final_report, presentation_*, marketing depend on diagnosis/synthesis groups)

Deterministic — no Claude needed.
"""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path


# Heuristic group dependency rules — phase order
GROUP_ORDER = {
    "enrichment": 0,
    "market_map": 1,
    "description_lens": 1,
    "moat": 1,
    "growth": 1,
    "customer_needs": 1,
    "strategy_synthesis": 2,
    "bu_strategy": 2,
    "segment_distillation": 3,
    "selection": 4,
    "strategy_selection": 4,
    "portfolio_selection": 5,
    "final_report": 6,
    "presentation_segment": 6,
    "presentation_strategy": 6,
    "executive_summary_presentation": 7,
    "marketing": 8,
}


def build_dag(manifest: dict) -> dict:
    stages = manifest["stages"]
    by_id = {s["stage_id"]: s for s in stages}
    edges = []  # (from, to, kind)

    # Group-level edges: stages in higher GROUP_ORDER depend on lower
    for s in stages:
        s_phase = GROUP_ORDER.get(s["group"], 99)
        if s_phase == 0:
            continue
        # Depends on stages in immediately-prior phases
        for other in stages:
            o_phase = GROUP_ORDER.get(other["group"], 99)
            if o_phase < s_phase and o_phase >= max(0, s_phase - 1):
                edges.append({
                    "from": other["stage_id"],
                    "to": s["stage_id"],
                    "kind": "phase-inferred",
                })

    # Explicit-reference edges: search each prompt for other stage IDs / group names.
    # CRITICAL: only add edge if `other` is in an earlier phase than `s`,
    # otherwise we create cycles from heuristic matches (e.g., presentation
    # prompts reference "Description Lens" → cycle back into Diagnosis).
    stage_names = [(s["stage_id"], s["group"], s["name"]) for s in stages]
    for s in stages:
        body = s["content"].lower()
        s_phase = GROUP_ORDER.get(s["group"], 99)
        for o_id, o_group, o_name in stage_names:
            if o_id == s["stage_id"]:
                continue
            o_phase = GROUP_ORDER.get(o_group, 99)
            if o_phase >= s_phase:
                continue  # don't add same-phase or back-edges
            patterns = [o_group, o_name.lower()]
            for pat in patterns:
                if len(pat) > 4 and pat in body:
                    edges.append({
                        "from": o_id,
                        "to": s["stage_id"],
                        "kind": "explicit-ref",
                    })
                    break

    # Deduplicate
    seen = set()
    deduped = []
    for e in edges:
        k = (e["from"], e["to"])
        if k not in seen:
            seen.add(k)
            deduped.append(e)

    # Levels for parallel buckets — longest path from any source.
    # Use Kahn's topological sort, then iterate in topo order to compute
    # longest path. If cycle detected (e.g., from explicit-ref heuristic
    # over-matching), break it by dropping back-edges.
    in_deg = defaultdict(int)
    out_adj = defaultdict(list)
    for e in deduped:
        in_deg[e["to"]] += 1
        out_adj[e["from"]].append(e["to"])

    # Kahn's: build topo order
    topo = []
    work_in = dict(in_deg)
    queue = [s["stage_id"] for s in stages
             if work_in.get(s["stage_id"], 0) == 0]
    while queue:
        v = queue.pop(0)
        topo.append(v)
        for u in out_adj[v]:
            work_in[u] -= 1
            if work_in[u] == 0:
                queue.append(u)

    # Cycle detection — if any node not in topo, there's a back edge.
    # Forcibly append remaining nodes to topo at the end (best effort).
    remaining = [s["stage_id"] for s in stages if s["stage_id"] not in set(topo)]
    if remaining:
        print(f"  Warning: {len(remaining)} stages in cycles (heuristic edges) — "
              f"appended at end")
        topo.extend(remaining)

    # Longest-path level computation via topo order
    final_level = {s["stage_id"]: 0 for s in stages}
    for v in topo:
        for u in out_adj[v]:
            if final_level[u] < final_level[v] + 1:
                final_level[u] = final_level[v] + 1

    buckets = defaultdict(list)
    for v, lvl in final_level.items():
        buckets[lvl].append(v)

    return {
        "edges": deduped,
        "levels": final_level,
        "parallel_buckets": {str(k): sorted(v) for k, v in sorted(buckets.items())},
        "critical_path_length": max(buckets.keys()) + 1 if buckets else 0,
        "total_stages": len(stages),
        "parallel_efficiency_theoretical": (
            len(stages) / (max(buckets.keys()) + 1) if buckets else 0
        ),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(args.manifest) as f:
        manifest = json.load(f)

    dag = build_dag(manifest)
    with open(args.out, "w") as f:
        json.dump(dag, f, ensure_ascii=False, indent=2)

    print(f"DAG written → {args.out}")
    print(f"  Total stages: {dag['total_stages']}")
    print(f"  Critical-path length (#buckets): {dag['critical_path_length']}")
    print(f"  Theoretical parallel efficiency: {dag['parallel_efficiency_theoretical']:.2f}×")
    print(f"  Parallel buckets:")
    for lvl, members in dag["parallel_buckets"].items():
        print(f"    Level {lvl} ({len(members)}): {members[:3]}{'...' if len(members)>3 else ''}")


if __name__ == "__main__":
    main()

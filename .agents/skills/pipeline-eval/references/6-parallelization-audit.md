# Mode 6 — Parallelization Audit

**Command:** `/pipeeval-parallel <pipeline.json>`
**Question:** *Which stages can run in parallel? Where is the pipeline burning wall-clock time on needless serialization?*

This is a **deterministic** mode — pure DAG analysis. Requires Mode 5 (DAG extraction) as input.

---

## Core algorithm: parallel-buckets via topological levels

1. Build DAG `G` (from Mode 5).
2. Compute `level(v)` for each vertex `v` = length of the longest path from any source to `v`.
3. Group vertices by level: `bucket[i] = { v : level(v) = i }`.
4. Each `bucket[i]` is a **parallel execution bucket**: every stage in it can run concurrently.
5. Critical path = `max_level + 1` buckets, executed sequentially.

```
parallel_efficiency = total_stages / number_of_buckets
```

- `parallel_efficiency = 1.0` — fully serial (each stage is its own bucket; no parallelism possible)
- `parallel_efficiency = N` — fully parallel (single bucket of N stages)

Higher is better. The audit reports both the *current* efficiency (from declared execution order) and the *theoretical maximum* (from DAG).

---

## Verdict thresholds

| Δ (theoretical − current) | Verdict |
|---|---|
| `≤ 0.2` | **OPTIMAL** — execution already uses available parallelism |
| `0.2 – 1.0` | **REVISE** — some parallelism available |
| `> 1.0` | **REWORK** — major parallelism wins on the table |

---

## What to report

### 6.1. Critical path

The longest chain of dependent stages. This is the floor on wall-clock time. Pipeline can never run faster than the critical path, no matter how many workers.

### 6.2. Parallel buckets

For each topological level, list the stages and indicate which can be parallelized. Example from pipeline.json:

```
Level 0: [01_enrichment]
Level 1: [02_market_map__strategic, 09_moat__strategic, 14_growth__strategic, 16_customer_needs__strategic]   ← 4 in parallel
Level 2: [03_market_map__description, 10_moat__advantage, 20_future_step, 17_target_audience]   ← 4 in parallel
Level 3: [06_stress_test, 12_moat__questions]   ← 2 in parallel
Level 4: [07_hypotheses, 13_hypotheses, 15_hypotheses, 18_hypotheses, 22_hypotheses]   ← 5 in parallel
Level 5: [23_strategies_list, 30_selection]   ← 2 in parallel; or 30 depends on 23 → serial
...
```

### 6.3. Agent allocation recommendation

Given `N_workers` available concurrent agents, recommend a schedule. The proven pattern from the 51-prompt audit:
- For independent scoring tasks: `ceil(N/8)` agents, each scoring ~8 items
- For lens-diagnosis stages: 1 agent per lens (parallelizes within a level)
- For format/utility: serialize on a cheap model (Haiku)

### 6.4. Model-tier suggestion per bucket

Map each bucket to a model tier:
- **Diagnosis buckets** (BCG lenses, strategic analysis): Opus / Sonnet — needs reasoning
- **Synthesis buckets** (hypothesis kits, selection): Opus / Sonnet — needs judgment
- **Format buckets** (deck sections, agendas, extractions): Haiku / Sonnet-mini — pure formatting
- **Utility buckets** (JSON extraction, distillation): Haiku — deterministic transformation

Model-aware execution can cut cost by 5–10× without quality loss.

---

## Output format

```json
{
  "pipeline_id": "<pipeline.json>",
  "mode": "parallelization_audit",
  "dag_metrics": {
    "total_stages": <int>,
    "critical_path_length": <int>,
    "current_serialization_buckets": <int>,
    "theoretical_min_buckets": <int>,
    "current_parallel_efficiency": <float>,
    "theoretical_parallel_efficiency": <float>,
    "speedup_available": <float>
  },
  "parallel_buckets": [
    {
      "level": 0,
      "stages": ["..."],
      "recommended_workers": <int>,
      "recommended_model_tier": "opus|sonnet|haiku",
      "estimated_wall_time_seconds": <int>
    }
  ],
  "critical_path": ["stage_a", "stage_c", "stage_g", ...],
  "verdict": "OPTIMAL|REVISE|REWORK",
  "top_issue": "...",
  "fix_directive": "Recommended execution schedule: { level: [stages], workers, model }"
}
```

---

## Example for pipeline.json (illustrative)

Current pipeline: 51 stages declared mostly sequentially → `parallel_efficiency = 1.0`
DAG-derived theoretical: 7 buckets, max bucket size = 5 → `theoretical_efficiency = 51/7 = 7.3`

**Speedup available: 7.3×**. Most stages are independent within a level (e.g., 4 strategic-lens analyses at Level 1 have no data dependencies on each other — they all consume `01_enrichment` output and produce inputs to Level 2 lenses).

Recommendation:
```
Level 0: 1 Opus agent
Level 1: 4 Sonnet agents in parallel
Level 2: 4 Sonnet agents in parallel
Level 3: 2 Sonnet agents in parallel
Level 4: 5 Sonnet agents in parallel
Level 5: 1 Opus agent (gate)
Level 6: 13 Haiku agents in parallel (presentation layer)
Level 7: 3 Haiku agents in parallel (marketing)
```

Wall-clock: ~8 levels × 60s avg = 8 minutes vs current 51 × 60s = 51 minutes. **6× faster, same quality.**

---

## Parallel-first defaults (project rule)

`pipeline-eval` defaults to parallel execution **unless** a dependency or a resource constraint forces serial. If the user has not explicitly said "run serial", spawn agents in parallel by default.

This matches the user's instruction during the original audit ("параллельно … перестань спрашивать аппрувы").

# Mode 5 — Sequence Optimality

**Command:** `/pipeeval-sequence <pipeline.json>`
**Question:** *Is the execution order of stages optimal? Are there needless serializations, missing dependencies, or redundant stages?*

This is a **deterministic** mode (no Claude-as-judge required) — pure static analysis on the pipeline declaration.

---

## 5 checks performed

### 5.1. Dependency graph extraction

Build a DAG `G = (V, E)` where:
- `V` = stages declared in pipeline.json
- `E` = data dependencies (stage A's input references stage B's output)

Extract `E` by scanning each stage's prompt for `{stage_X.output}` references, `[from {stage}]` patterns, or explicit `depends_on` arrays.

### 5.2. Topological-sort vs declared order

Compare `topo_sort(G)` against the declared execution order:

| Result | Verdict |
|---|---|
| Declared order ≡ a valid topological order | ✓ Correct |
| Declared order violates topological order (e.g., stage X runs before its dependency Y) | ✗ **DAG violation** — downstream stage will receive empty/stale input |
| Stage referenced as dependency but never declared | ✗ **Missing stage** — pipeline will fail at runtime |

### 5.3. Redundant stage detection

Two stages are **redundant** if:
- Their prompt bodies are >95% similar (`difflib.SequenceMatcher`)
- Their declared outputs are consumed by the same downstream stage
- OR neither output is consumed at all

Example from pipeline.json audit:
- `03_market_map__description` ≈ `08_description_lens__description_step` ≈ `25_bu_strategy__description` (3 Description Lens copies)
- Recommendation: consolidate to 1 stage; downstream references update to the canonical ID.

### 5.4. Dead-code stage detection

A stage is **dead** if no downstream stage consumes its output. Often happens after refactors when an intermediate stage is bypassed.

### 5.5. Needless-serialization detection

Two stages A and B are **needlessly serialized** if:
- They have no edge between them in G (no data dependency)
- But the declared order runs B only after A completes

Recommendation: move B into a parallel bucket with A.

---

## Sequence quality score

```
sequence_score = (
    0.30 * dag_validity +         # 1.0 = no violations, 0.0 = ≥1 violation
    0.20 * dependency_clarity +   # fraction of edges that are explicit (not inferred from prompt body)
    0.20 * (1 - redundancy_rate) + # 1 − (redundant_stages / total)
    0.15 * (1 - dead_code_rate) +
    0.15 * (1 - needless_serialization_rate)
)
```

Verdicts:
- `≥ 0.85` — **OPTIMAL** sequence
- `0.65 – 0.85` — **REVISE** — fix flagged issues
- `< 0.65` — **REWORK** — sequence has structural problems

---

## What "optimal" means

The optimal sequence respects 3 invariants:

1. **Data-dependency invariant**: every stage's input is materialized before the stage runs (DAG topological order).
2. **Minimum-serialization invariant**: stages with no data dependency between them are placed in parallel buckets (see Mode 6).
3. **No-redundancy invariant**: no two stages produce the same output for the same downstream consumer.

Violations of any invariant flag the sequence as suboptimal.

---

## Output format

```json
{
  "pipeline_id": "<pipeline.json>",
  "mode": "sequence_optimality",
  "dag": {
    "nodes": ["...", "..."],
    "edges": [{"from": "...", "to": "...", "kind": "explicit|inferred"}]
  },
  "checks": {
    "dag_violations": [{"stage": "...", "missing_dep": "..."}],
    "missing_stages": ["..."],
    "redundant_groups": [["stage_a", "stage_b", "stage_c"]],
    "dead_code_stages": ["..."],
    "needlessly_serialized_pairs": [["stage_x", "stage_y"]]
  },
  "metrics": {
    "dag_validity": <0-1>,
    "dependency_clarity": <0-1>,
    "redundancy_rate": <0-1>,
    "dead_code_rate": <0-1>,
    "needless_serialization_rate": <0-1>
  },
  "sequence_score": <float>,
  "verdict": "OPTIMAL|REVISE|REWORK",
  "top_issue": "...",
  "fix_directive": "ordered list of recommended changes"
}
```

---

## Example output for pipeline.json (illustrative)

```json
{
  "redundant_groups": [
    ["03_market_map__description", "08_description_lens__description_step", "25_bu_strategy__description"],
    ["10_moat__advantage", "26_bu_strategy__advantage", "40_marketing__direct_sales"],
    ["21_strategy_synthesis__forecasts", "27_bu_strategy__future_step", "28_bu_strategy__forecasts"],
    ["13_moat__hypotheses", "15_growth__hypotheses"]
  ],
  "metrics": {"redundancy_rate": 0.24},
  "verdict": "REVISE",
  "fix_directive": "Consolidate 4 redundant groups (10 stages → 4 canonical stages with 6 deletions). Cuts ~50K chars of duplication and ensures rubric improvements port across the pipeline."
}
```

---

## Composability with Mode 6 (Parallelization Audit)

Mode 5 detects **needless serialization** but doesn't compute the optimal parallel grouping. Mode 6 does. Run Mode 5 first to validate the DAG; then Mode 6 to optimize the execution plan.

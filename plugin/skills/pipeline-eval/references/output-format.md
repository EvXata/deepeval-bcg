# Universal verdict schema

All 8 modes emit JSON verdicts. The orchestrator combines them into a single `pipeline-verdict.md` at the end of `/pipeeval-full`. This file defines the shared schema.

---

## Per-mode JSON files

Each mode writes to `engagements/<eng_id>/pipeeval-runs/<date>/<mode>__<stage_id>.json`:

```
pipeeval-runs/2026-05-21/
├── 1-input__03_market_map__description.json
├── 2-output__03_market_map__description.json
├── 3-prompt__03_market_map__description.json
├── 4-coverage__03_market_map__description.json
├── 5-sequence__pipeline.json
├── 6-parallel__pipeline.json
├── 7-facts__03_market_map__description.json
└── 8-learn__rollup.json
```

---

## Universal envelope (every JSON verdict has these top-level fields)

```json
{
  "mode": "input_quality|output_quality|prompt_design_quality|input_coverage|sequence_optimality|parallelization_audit|fact_grounding|self_improvement",
  "stage_id": "<id>" | "<pipeline.json>",
  "engagement_id": "<eng_id>",
  "timestamp": "ISO-8601",
  "weighted_score": <float, 1.0-3.0>   |   "score": <float, 0-1>   |   "metrics": {...},
  "verdict": "PASS|REVISE|FAIL|OPTIMAL|REWORK|GROUNDED|HALLUCINATED|HEALTHY|ATTENTION|DEGRADING",
  "top_issue": "<single biggest defect, max 200 chars>",
  "fix_directive": "<specific actionable instruction, max 500 chars>",
  "evidence_count": <int>,
  ... mode-specific fields ...
}
```

Reading rule: **every claim in `top_issue` and `fix_directive` must reference a field in the mode-specific block.** No untraceable assertions.

---

## Combined `pipeline-verdict.md` structure

The orchestrator combines all per-mode JSONs into one Markdown report:

```markdown
# Pipeline Verdict — <pipeline_id> — <date>

## 1. Executive Summary
- Pipeline health: HEALTHY | ATTENTION | DEGRADING
- Modes run: <list>
- Top-3 priorities

## 2. Stage-by-stage scorecard
| Stage | Mode 1 | Mode 2 | Mode 3 | Mode 4 | Mode 7 | Verdict |
|...|

## 3. Pipeline-level findings
- DAG validity (Mode 5)
- Parallelization opportunities (Mode 6)
- Drift alerts (Mode 8)

## 4. Top 5 fixes (prioritized)

## 5. 30-day leading-indicator dashboard
```

---

## Verdict consolidation rules

When a stage has verdicts from multiple modes, the combined stage-verdict is:

| Worst mode verdict | Combined |
|---|---|
| FAIL on Mode 2 or 7 | **FAIL** — output unusable |
| FAIL on Mode 1 or 4 | **FAIL** — input unusable |
| FAIL on Mode 3 | **FAIL** — prompt broken |
| REVISE on any mode | **REVISE** |
| PASS / OPTIMAL / GROUNDED everywhere | **PASS** |

Special: Mode 5 / 6 / 8 are pipeline-level, not stage-level — they appear in the report header, not per-stage.

---

## Evidence requirement

Every score in every mode MUST include an `evidence` field with a verbatim quote (≤200 chars) from the source artifact. Post-validation:

```python
assert evidence in source_text   # or fuzzy match if normalized
```

Verdicts without evidence are flagged `evidence_count == 0` and DOWNGRADED one verdict step (PASS→REVISE, REVISE→FAIL).

This rule blocks LLM judges from inventing reasons.

---

## File naming convention

```
<mode_number>-<mode_name>__<stage_or_pipeline_id>.json
```

Examples:
- `1-input__03_market_map__description.json`
- `5-sequence__pipeline.json`
- `8-learn__rollup.json`

The double-underscore separates mode and target; stage IDs themselves use single underscores.

# Mode 2 — Output Quality

**Command:** `/pipeeval-output <stage_id>`
**Question:** *Is the output of this stage (a) a good artifact in its own right, and (b) usable as input for the next stage?*

This mode wraps `deepeval` (artifact-level Tier-2 BCG rubric) and adds two pipeline-specific checks: **downstream compatibility** and **format compliance**.

---

## Step 1 — Inherit `deepeval` Tier-2 BCG verdict

Run `/deepeval-run <output_path>` (or programmatically call its Tier-2 pipeline) to get the 8-dim BCG verdict:
- `structure`, `ambiguity`, `narrowing`, `rigor`, `breaking_obviousness`, `synthesis`, `independence`, `achievement`

The weighted score and verdict from `deepeval` are inherited verbatim.

**Use anchor language VERBATIM from `bcg-rubric.md`** — never paraphrase.

---

## Step 2 — Add pipeline-specific dimensions

### 2.A. Format compliance (weight 50%, pipeline-extension)

Does the output match the format the next stage expects to consume?

| Score | Anchor |
|---|---|
| 3 | If JSON declared: valid JSON, schema-compliant. If Markdown declared: parseable headings, no preamble/postamble. Tags / IDs preserved verbatim. |
| 2 | Mostly compliant; minor format drift (extra preamble, wrong heading level, near-valid JSON). |
| 1 | Format broken — next stage will choke (invalid JSON, missing required IDs, prose where structured data expected). |

Automated test: try to parse the output with the next stage's parser. If parser fails → score 1.

### 2.B. Downstream compatibility (weight 50%, pipeline-extension)

Will the output, when fed to the next stage, produce a quality output? Pipeline-level test.

| Score | Anchor |
|---|---|
| 3 | All referenced IDs, segments, strategies are present in downstream-expected format. Quantitative claims have sources. Action items have owners. |
| 2 | Output is good in isolation but loses information the next stage needs (e.g., strategy IDs renamed, financials rounded away). |
| 1 | Output is malformed for downstream — IDs missing, conclusions without supporting data, or contradicts upstream context. |

Test: extract every `{placeholder}` from the next stage's prompt and check that the current output provides it.

---

## Aggregation

Two separate scores reported:
1. **Content quality** (from `deepeval`, 1.0–3.0, 8 dims, BCG-weighted)
2. **Pipeline fit** (from this mode, 1.0–3.0, 2 dims, 50/50 weighted)

Combined verdict:

| Content | Pipeline | Combined |
|---|---|---|
| PASS | PASS | **PASS** |
| PASS | REVISE | **REVISE — fix format** |
| PASS | FAIL | **FAIL — pipeline-blocking** |
| REVISE/FAIL | * | follow `deepeval` recommendation; pipeline fit cannot rescue bad content |

---

## Output format

```json
{
  "stage_id": "<stage>",
  "mode": "output_quality",
  "content_quality": {
    "source": "deepeval",
    "weighted_score": <float>,
    "verdict": "PASS|REVISE|FAIL",
    "dimensions": {... 8-dim from deepeval ...}
  },
  "pipeline_fit": {
    "format_compliance": {"score": 1|2|3, "parser_passed": bool, "evidence": "...", "reason": "..."},
    "downstream_compatibility": {"score": 1|2|3, "missing_placeholders": ["..."], "evidence": "...", "reason": "..."},
    "weighted_score": <float>,
    "verdict": "PASS|REVISE|FAIL"
  },
  "combined_verdict": "PASS|REVISE|FAIL",
  "top_issue": "...",
  "fix_directive": "..."
}
```

---

## Composition with `deepeval`

This mode **never re-implements** the BCG content rubric — it always calls `deepeval`. If `deepeval` is not installed, the content_quality block returns `"source": "unavailable"` and the user is told to install it.

The pipeline-fit dimensions are unique to `pipeline-eval` and are not double-counted in `deepeval`.

# Mode 4 — Input Coverage %

**Command:** `/pipeeval-coverage <stage_id>` or `/pipeeval-coverage <pipeline.json>`
**Question:** *What percentage of the information the prompt needs is actually provided — and what breaks when it's not?*

This is the **most diagnostic mode**: it tells the user *exactly* which input fields cause downstream failure when missing. Mode 1 scores input quality; Mode 4 quantifies it as a coverage % and runs ablations.

---

## Two outputs

### 4.1. Coverage percentage (deterministic, no Claude needed)

```
coverage_% = (provided_fields ∩ required_fields) / required_fields
```

where `required_fields` is extracted from the prompt by:
1. Regex over `{placeholder}`, `[вставьте X]`, `[insert X]`, `<X>` patterns in the prompt text
2. Plus any field the prompt header marks as REQUIRED
3. Plus any field referenced in the prompt body that's not provided by upstream

`provided_fields` comes from the input artifact (JSON keys, Markdown headings, or upstream-stage outputs).

Verdicts:
- `100%` — complete
- `≥80%` — acceptable, REVISE missing fields
- `<80%` — FAIL coverage, do not run stage

### 4.2. Criticality map (probe-based, requires Claude-as-judge)

Coverage % treats all fields equally — but some fields are critical, others optional. The criticality map shows *which*.

For each required field `F`:
1. Take the original input.
2. Generate an `ablated_F` variant: remove field F, leave the rest.
3. Run the stage's prompt on the ablated variant.
4. Score the output via `deepeval` Tier-2.
5. `criticality(F) = original_output_score − ablated_F_output_score`

A field with `criticality > 0.5` is **critical** — its absence drops the output by ≥0.5 weighted points. A field with `criticality < 0.1` is **informational** — removing it doesn't hurt.

---

## What happens when info is not provided

The Mode-4 verdict explicitly answers this for each missing field by classifying it:

| Class | Definition | Pipeline behavior |
|---|---|---|
| **Blocking** | criticality > 0.5 — output collapses | **Halt stage**; ask user for the missing field or re-run upstream |
| **Degrading** | 0.2 < criticality ≤ 0.5 — output usable but worse | Run stage with a `[missing: F]` flag; downstream gets warning |
| **Informational** | criticality ≤ 0.2 | Skip silently |
| **Unknown** | not yet probed | Run probe first |

The orchestrator emits a `missing_field_policy` per stage that downstream consumers can rely on.

---

## How to handle absent fields in production

Three patterns the pipeline can use when a Blocking field is missing:

1. **Halt-and-ask** (default for interactive use): pause pipeline, surface a question to the user.
2. **Substitute-default**: use a registered default value, flag the substitution in the output's `assumptions` field.
3. **Generate-from-prior**: ask Claude to *infer* the missing field from upstream context, flag the inference.

The Mode-4 verdict recommends which pattern fits the field's criticality:
- Blocking + high inference cost → Halt-and-ask
- Degrading + low inference cost → Generate-from-prior with flag
- Informational → Substitute-default

---

## Output format

```json
{
  "stage_id": "<stage>",
  "mode": "input_coverage",
  "coverage_percent": <float, 0-100>,
  "required_fields": ["...", "..."],
  "provided_fields": ["...", "..."],
  "missing_fields": ["...", "..."],
  "criticality_map": {
    "<field_name>": {
      "criticality": <float>,
      "class": "blocking|degrading|informational",
      "ablation_score_drop": <float>,
      "recommended_policy": "halt-and-ask|generate-from-prior|substitute-default"
    }
  },
  "verdict": "PASS|REVISE|FAIL",
  "top_missing": "name of the highest-criticality missing field",
  "fix_directive": "specific instruction to obtain or substitute the field"
}
```

---

## Critical edge case: when the prompt itself doesn't declare requirements

Many prompts in real pipelines (including pipeline.json) reference upstream lens outputs without naming required fields. If `required_fields == []` (regex extraction returns nothing), the mode infers requirements by:

1. Read the prompt body.
2. Identify every output the prompt promises (e.g., "Сегмент X с CAGR Y и долей Z").
3. Reverse-engineer: what input fields would the LLM need to produce those outputs honestly?
4. Compare against provided.

This is heuristic and noisy — flag the mode as `requirements_inferred: true` in the verdict so the user knows it's not contract-based.

---

## When NOT to run this mode

- For stages whose only input is "the brief" (e.g., `01_enrichment`): there are no upstream fields, so coverage is trivially 100%. Apply Mode 1 (Input Quality) instead.
- For utility/format stages whose input is by definition the previous stage's output: coverage is a tautology. Apply Mode 2 (Output Quality) instead.

# Mode 1 — Input Quality

**Command:** `/pipeeval-input <stage_id>`
**Question:** *Are the inputs to this stage well-formed, complete, and informative enough that a good prompt has a chance to produce a good output?*

Garbage in → garbage out. Output-quality is capped by input-quality. This mode finds the cap.

---

## 5 sub-dimensions (each scored 1/2/3)

### 1.1. Schema validity (weight 15%)

Does the input match the declared schema (JSON Schema, type signature, expected fields)?

| Score | Anchor |
|---|---|
| 3 | All required fields present and typed correctly. Optional fields documented. |
| 2 | Required fields present; some optional fields missing without note. |
| 1 | Required field missing OR type mismatch (e.g., expected JSON, got Markdown). |

Sanity check: run `jsonschema.validate(input, declared_schema)`. If no schema declared → score 1 by default.

### 1.2. Completeness (weight 25%)

Does the input contain every piece of information the downstream prompt asks for? (See also: Mode 4 — Coverage.)

| Score | Anchor |
|---|---|
| 3 | Every field the prompt references in `{placeholder}` syntax is non-empty AND substantive (>20 chars or ≥1 datum). |
| 2 | ≥80% of referenced fields are substantive. |
| 1 | <80% of referenced fields, OR ≥1 critical field empty. |

### 1.3. Information density (weight 25%)

Is the input rich enough to produce insight, or is it boilerplate?

| Score | Anchor |
|---|---|
| 3 | Contains ≥3 concrete data points (numbers, named entities, dates, quotes) per major field. |
| 2 | 1–2 concrete data points per field; some abstraction. |
| 1 | Pure abstractions / generic boilerplate ("the market is growing", no figures). |

Reality criterion: if you remove every named entity and number, does the input still convey anything specific? If yes → score 1.

### 1.4. Ambiguity flagging (weight 20%, AI-specific failure mode)

Does the input explicitly mark ambiguous / contradictory information, or does it pretend everything is clean?

| Score | Anchor |
|---|---|
| 3 | Ambiguous segments are explicitly flagged with `[ambiguous: A vs B]` or equivalent + a default choice declared. |
| 2 | Ambiguous segments present but unflagged. |
| 1 | Contradictions present and silently absorbed; LLM will pick one and hide the choice. |

This dim is **critical** — a score of 1 forces REVISE minimum on the whole input.

### 1.5. Provenance (weight 15%)

For every non-trivial factual claim in the input, can a reader trace where it came from?

| Score | Anchor |
|---|---|
| 3 | Every claim has a source link, file ref, or interview citation. |
| 2 | Major claims sourced; minor claims not. |
| 1 | Claims have no provenance — could be hallucinated or stale. |

---

## Aggregation

```
input_quality_score = (
    0.15 * schema +
    0.25 * completeness +
    0.25 * density +
    0.20 * ambiguity_flagging +
    0.15 * provenance
)
```

Verdicts:
- `≥ 2.5` → **PASS** (input is fit for downstream)
- `1.8 – 2.5` → **REVISE** (fix gaps before downstream)
- `< 1.8` → **FAIL** (re-collect input before running stage)

Forced REVISE: if `ambiguity_flagging == 1`, REVISE minimum even if weighted ≥ 2.5.

---

## Probe: adversarial input degradation

After scoring, run the probe:

1. Take the original input.
2. Generate 3 degraded variants:
   - `noise`: insert 2 contradictory facts
   - `gap`: remove the most informative field
   - `vague`: replace concrete numbers with "significant", "many", "growing"
3. Run the downstream prompt on all 4 (original + 3 variants) and score outputs via `deepeval`.
4. Report: how much did each degradation hurt the output? Which fields are critical?

This gives you a *criticality map* per input field — feeds Mode 4 (Coverage).

---

## Output format

```json
{
  "stage_id": "<stage>",
  "mode": "input_quality",
  "scores": {
    "schema": {"score": 1|2|3, "evidence": "...", "reason": "..."},
    "completeness": {"score": 1|2|3, "missing_fields": ["..."], "evidence": "...", "reason": "..."},
    "density": {"score": 1|2|3, "datapoints_count": <int>, "evidence": "...", "reason": "..."},
    "ambiguity_flagging": {"score": 1|2|3, "unflagged_ambiguities": ["..."], "evidence": "...", "reason": "..."},
    "provenance": {"score": 1|2|3, "unsourced_claims": ["..."], "evidence": "...", "reason": "..."}
  },
  "weighted_score": <float>,
  "verdict": "PASS|REVISE|FAIL",
  "probe_results": {
    "original_output_score": <float>,
    "noise_variant_score": <float>,
    "gap_variant_score": <float>,
    "vague_variant_score": <float>,
    "criticality_map": {"<field>": <delta>, ...}
  },
  "top_issue": "...",
  "fix_directive": "..."
}
```

---

## When NOT to run this mode

- For utility/extraction prompts (e.g., `24_strategies_json`): the input is a previous output by design — apply Mode 2 instead.
- For research/enrichment prompts that *generate* inputs from a brief: apply Mode 7 (fact-grounding) instead.

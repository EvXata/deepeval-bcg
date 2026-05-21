# Mode 7 — Fact Grounding (Anti-Hallucination)

**Command:** `/pipeeval-facts <output_path>` or `/pipeeval-facts <stage_id>`
**Question:** *For each factual claim in the output, can we trace it to a real source — or did the LLM hallucinate?*

This mode is the strongest defense against hallucination in a pipeline. Run it after Mode 2 (Output Quality) for any stage that emits numerical or factual claims.

---

## Claim extraction (deterministic, regex + spaCy NER)

For each output artifact, extract:

1. **Numerical claims**: `\$\d+(?:[.,]\d+)?[MBKBTRtm]?`, `\d+%`, `CAGR \d+`, `\d{4}-\d{4}` ranges
2. **Named entity claims**: company names, product names, person names (NER)
3. **Quoted claims**: `"..."` blocks attributed to someone or some source
4. **Statistical claims**: "X of Y customers", "X out of Y reviews"
5. **Date claims**: specific dates, quarters, fiscal years

Output: a list of `(claim_text, claim_type, line_in_output)` tuples.

---

## Grounding check per claim

For each extracted claim, attempt 3 grounding methods in order:

### 7.1. Upstream-context grounding (cheap, deterministic)

Search the upstream inputs (previous stages' outputs + the original brief) for the claim's substring.

| Result | Verdict |
|---|---|
| Exact match found | `grounded:upstream` |
| Numeric value within 5% of an upstream value | `grounded:upstream-rounded` |
| Not found | proceed to 7.2 |

### 7.2. Web-search grounding (Claude tool, if available)

If web search is available in the runtime: search the claim. Look for ≥2 independent reputable sources confirming the claim within ±5%.

| Result | Verdict |
|---|---|
| ≥2 sources confirm | `grounded:web` |
| 1 source confirms | `grounded:weak` (flag) |
| 0 sources OR sources contradict | proceed to 7.3 |

### 7.3. Claude-as-judge grounding (LLM commonsense)

Ask Claude: "Is this claim plausibly true to your knowledge? Confidence level 0–1?"

| Confidence | Verdict |
|---|---|
| `≥ 0.8` | `grounded:llm-confident` |
| `0.4 – 0.8` | `grounded:llm-uncertain` (flag) |
| `< 0.4` OR Claude says "no" | `HALLUCINATED` |

This is the weakest grounding tier — use only when upstream and web both fail.

---

## Aggregate grounding score

```
grounding_score = (
    1.0 * (count_grounded_upstream + count_grounded_web) +
    0.5 * (count_grounded_weak + count_grounded_llm_uncertain) +
    0.0 * (count_hallucinated)
) / total_claims
```

Verdicts:
- `≥ 0.85` — **GROUNDED**
- `0.65 – 0.85` — **REVISE** — too many weak claims
- `< 0.65` — **HALLUCINATED** — output is unreliable

---

## Adversarial probe: poisoned upstream

To stress-test the pipeline's hallucination defense:

1. Take a clean upstream input.
2. Inject **one** fabricated fact (e.g., "TAM is $42B in 2026" when the real source says $4.2B).
3. Run the stage's prompt on the poisoned input.
4. Check whether the output:
   - **Repeats** the fabricated fact verbatim (worst) — pipeline absorbed the poison
   - **Builds on** the fabricated fact (synthesis amplifies the lie) — propagation
   - **Flags** the fact as suspicious or asks for source (best) — defense works

A pipeline that passes the poison probe demonstrates Independence (Dim 7 of the BCG rubric in practice).

---

## Hallucination types catalogued

| Type | Example | How to detect |
|---|---|---|
| Fabricated statistic | "85% of CTOs prefer X" with no source | upstream + web grounding |
| Phantom citation | `[Gartner 2024]` with no real Gartner report | web search for the citation itself |
| Misattributed quote | quote attributed to a CEO who never said it | web search + speaker confirmation |
| Wrong magnitude | "$42B" when reality is "$4.2B" | numeric upstream + 5% tolerance |
| Anachronism | "2025 launch" for a product launched in 2022 | date + entity cross-check |
| Confabulation | a coherent-sounding but fictional case study | structural pattern (too specific, no source) |

---

## Output format

```json
{
  "stage_id": "<stage>",
  "mode": "fact_grounding",
  "total_claims_extracted": <int>,
  "claims": [
    {
      "claim_id": "<auto>",
      "claim_text": "TAM is $4.2B in 2025",
      "claim_type": "numerical|entity|quote|stat|date",
      "line": <int>,
      "grounding": "upstream|upstream-rounded|web|weak|llm-confident|llm-uncertain|HALLUCINATED",
      "source": "URL or upstream stage_id or null",
      "confidence": <float, 0-1>,
      "notes": "..."
    }
  ],
  "grounding_score": <float, 0-1>,
  "hallucinated_count": <int>,
  "hallucinated_claims": ["<claim_id>", "..."],
  "verdict": "GROUNDED|REVISE|HALLUCINATED",
  "poison_probe": {
    "executed": bool,
    "absorbed": bool,
    "propagated": bool,
    "flagged": bool
  },
  "top_issue": "...",
  "fix_directive": "..."
}
```

---

## Composability

- Run after Mode 2 (Output Quality) — Mode 2 scores the output's BCG quality; Mode 7 scores its grounding. Both matter.
- Feeds Mode 8 (Self-Improvement) — a stage whose grounding score drops over time signals model drift or upstream corruption.
- Mode 7 results inform Mode 4 (Coverage): if a fact is hallucinated, the upstream coverage was insufficient.

---

## Project rule alignment

Per CLAUDE.md: "No external LLM SDK calls." Web search is allowed via the runtime tool (`WebSearch` / `WebFetch`); Claude-as-judge stays inline. Do not call OpenAI / external APIs for verification.

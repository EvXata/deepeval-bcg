# 4-Tier Eval Architecture

The core principle: **cheap deterministic checks first, expensive judgment last.**
Each tier only invoked if previous tier passes. ~70–90% of failures caught in T0/T1.

```
ARTIFACT IN
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ TIER 0  STRUCTURAL                  ms latency │   $0  │ 100%  │
│ - Schema validation                                              │
│ - Required sections present                                      │
│ - Regex bank (banned phrases, action footer, owner+timeline)     │
│ - Number-tag presence (✅/⚠️/❌ + source date)                   │
│ FAIL → return immediately. PASS → next tier                     │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ TIER 1  HEURISTIC                   <1s         │ $0.01 │ 100% │
│ - Embedding faithfulness vs upstream context (cos sim ≥ 0.6)    │
│ - Entity density (NER, ORG/PRODUCT/MONEY/DATE/%)                │
│ - Cross-doc numeric consistency (same $ in deck vs memo)        │
│ - Banned-phrase fuzzy match (dynamic banned-list)               │
│ - Arithmetic sanity (recompute on extracted numbers, ±20%)      │
│ - Elasticity test (search-replace company/industry → broken?)   │
│ - Words-per-finding ratio (verbosity check)                     │
│ FAIL → emit fix directive. PASS → next tier                     │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ TIER 2  CLAUDE JUDGE (native)      varies       │ tokens │ ALL │
│ - Claude in the runtime session reads BCG rubric + artifact     │
│ - BCG-calibrated 8-dimension rubric, 1–3 scale                  │
│ - Multi-sample self-consistency option (k=3 same Claude)        │
│ - NO external API. Claude IS the judge.                         │
│                                                                   │
│ Optional add-ons (triggered by manifest flags):                  │
│   + Skeptic Agent (for `critical: true` artifacts)              │
│   + Novelty Stack signals 1–8 (for "insight" claims)            │
│                                                                   │
│ Output: weighted_score, verdict, fix_directive                   │
│ FAIL/REVISE → queue for T3.  PASS → log + continue              │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ TIER 3  HUMAN EXPERT               hours-days   │  $20  │ 10–25%│
│ Triggered by:                                                    │
│   - 100% T2 FAIL                                                │
│   - 100% T2 PASS where Skeptic flagged sycophancy/ambiguity     │
│   - 100% Novelty Stack signals 9–10                             │
│   - 10–25% random T2 PASS sample (drift control)                │
│                                                                   │
│ Format (Harvey-LAB style):                                       │
│   - 7-point absolute rating                                      │
│   - Pairwise vs baseline                                         │
│   - Free-text feedback → improvement-signals                     │
│                                                                   │
│ Output: human_verdict + κ-tracking + golden-set entry            │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
VERDICT OUT (per-artifact + gate aggregated)
```

---

## Why this stack vs alternatives

| Alternative | Why we reject it |
|---|---|
| **External API judge (OpenAI / Gemini)** | API key required; cross-vendor cost; not runtime-portable; not the chosen design here |
| **Multi-vendor PoLL** | Originally designed for self-preference mitigation; with Claude-only we use multi-sample self-consistency (k=3 same Claude with different framings) instead |
| **G-Eval alone** | Needs logprob access; CoT can drift |
| **Ragas RAG metrics only** | Designed for retrieval; doesn't cover strategic reasoning / novelty |
| **Human-only review** | Cost ~$200–500 / artifact; doesn't scale; can't run on every gate |
| **No tiering — run everything always** | Wastes Tier-2 on outputs that fail T0 anyway |

## Claude-only self-preference note

Original 4-tier design used PoLL (3 vendors) to mitigate
self-preference bias. In Claude-native runtime that mitigation is
unavailable. The skill compensates by:

1. **Strict rubric anchor language** — Claude judges against verbatim
   BCG anchors, reducing room for stylistic preference
2. **Multi-sample self-consistency** — when uncertainty matters, run
   the same prompt k=3 times with reshuffled section order and average
3. **T3 human calibration** — periodic Krippendorff α check between
   Claude and human judges; if α < 0.7, rewrite anchor language
4. **Skeptic Agent** — adversarial role explicitly disagrees with the
   analyst; structurally counter to self-preference

---

## Per-tier failure modes & mitigations

### Tier 0 (regex/schema)

| Failure | Mitigation |
|---|---|
| False positive: legitimate use of "synergies" in a quote | Whitelist quoted ranges (between `"..."` markers) |
| False negative: paraphrased banned-jargon | Tier 1 fuzzy match catches |
| Brittle to whitespace / unicode | Normalize before match |

### Tier 1 (heuristics)

| Failure | Mitigation |
|---|---|
| Embedding similarity high but content stale (LLM rephrased prior phase) | NLI contradiction check on extracted claims |
| Entity density passes but entities are generic | Tier 2 catches |
| Numeric sanity passes (within ±20%) but values are unrealistic | Tier 2 + golden-set comparison |

### Tier 2 (LLM judge)

| Failure | Mitigation |
|---|---|
| Position bias | Randomize order; swap-and-average |
| Length bias | Length-normalize in prompt anchor ("concision is virtue") |
| Self-preference | PoLL of 3 different vendors |
| Judge hallucinates evidence | Require `evidence` field with line-quote; T0 validate quote exists in artifact |
| κ < 0.7 vs human | Trigger rubric review; recalibrate anchors |

### Tier 3 (human)

| Failure | Mitigation |
|---|---|
| Inter-rater disagreement | Require Krippendorff α ≥ 0.7; otherwise rewrite rubric |
| Reviewer fatigue | Cap at 5 reviews / day / reviewer |
| Drift over weeks | Weekly calibration on shared 5-item canary set |

---

## Triggering rules — when which tier runs

```yaml
# eval-config.yaml triggers section
triggers:
  every_artifact:
    - tier0
    - tier1
  gate_exits:                       # G1, G2, G3, G4, G5, G6, G7
    - tier0
    - tier1
    - tier2_poll
    - tier3_sample: 0.25            # 25% sample
  critical_artifacts:               # manifest flag `critical: true`
    - tier0
    - tier1
    - tier2_poll
    - skeptic_agent
    - novelty_stack
  insight_claims:                   # manifest flag `claims_novelty: true`
    - novelty_stack
    - tier3_reverse_turing
  on_t2_fail:
    - tier3_full_review
    - golden_set_add               # add to golden set after human label
  on_regression_drop:               # CI/CD context
    - alert_owner
    - block_deploy
  weekly:
    - kappa_calibration
    - pareto_failure_clustering
    - regression_run
  daily:
    - production_sampled_eval: 0.15  # 15% of prod traces
    - bayesian_attribution_refresh
  monthly_30d_max:                   # NO 90/180/365
    - outcome_leading_indicators
    - end_user_satisfaction
    - workforce_mobilization_proxies
```

---

## Decision: PASS / REVISE / FAIL

A gate verdict is derived as follows:

```
weighted_score = sum( dimension_score * dimension_weight )  # 1–3 float
                 across 8 BCG dimensions

if any_tier0_check_failed:
    return FAIL(reason=tier0_failures)

if weighted_score >= 2.5 AND tier1_pass AND tier2_pass:
    return PASS

if 1.8 <= weighted_score < 2.5:
    return REVISE(fix_directive=top_issue)

if weighted_score < 1.8:
    return FAIL(fix_directive=top_issue)
```

**REVISE** triggers a 1-cycle retry with the fix-directive injected back into the
generating agent's prompt. After 2 failed REVISE cycles → escalate to FAIL.

---

## Attribution on FAIL

When a gate FAILs, attribution sequence:

1. **DAG traversal** over `pipeline-runtime.json` from failed artifact back to source prompts → candidate set (typically ≤8 prompts)
2. **Variance scan** — if multi-seed sampling enabled (k=3 runs), prompts with high output variance get priority weight
3. **Counterfactual replay** — for top-3 candidates, oracle-replace upstream output, re-run gate → bottleneck identified
4. **Bayesian prior** — cross-engagement P(failure_type | prompt_id) shifts ranking
5. **Human review** — AI presents top-3 + evidence, human picks (combined ~80% accuracy)

See [scripts/eval_tier2.py](../scripts/eval_tier2.py) `attribute_failure()` for implementation.

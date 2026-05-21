# Parallel re-eval vs Original — calibration report

**Date:** 2026-05-21
**Method:** 6 agents independently scored 51 prompts in clean-room mode (no access to prior verdicts). Comparison below detects systematic bias between the original single-pass eval and the parallel re-eval.

---

## Top-line agreement

- **Verdict-level agreement:** 31 / 51 = **60.8%**
- **Weighted-score MAE:** 0.338
- **Mean delta (agent − orig):** -0.111 (agents harsher than orig)

## Per-dimension calibration drift

Positive delta = agents scored higher than original; negative = harsher.

| Dimension | Mean Δ (agent − orig) | MAE | Notes |
|---|---|---|---|
| `structure` | -0.24 | 0.31 | agents harsher |
| `ambiguity` | +0.22 | 0.41 | agents more generous |
| `narrowing` | -0.18 | 0.61 | well-calibrated |
| `rigor` | -0.22 | 0.49 | agents harsher |
| `breaking_obviousness` | +0.00 | 0.47 | well-calibrated |
| `synthesis` | -0.22 | 0.29 | agents harsher |
| `independence` | -0.02 | 0.33 | well-calibrated |
| `achievement` | -0.31 | 0.55 | agents harsher |

## Verdict disagreements

| Prompt | Original verdict | Agent verdict | Score delta |
|---|---|---|---|
| `04_market_map__analyses` | FAIL (1.45) | REVISE (2.15) [agent-3] | +0.70 |
| `05_market_map__segment_definition` | PASS (2.85) | REVISE (2.45) [agent-1] | -0.40 |
| `10_moat__advantage` | PASS (2.80) | REVISE (2.00) [agent-1] | -0.80 |
| `11_moat__analyses` | FAIL (1.70) | REVISE (2.15) [agent-3] | +0.45 |
| `17_customer_needs__target_audience` | FAIL (1.60) | REVISE (2.20) [agent-5] | +0.60 |
| `20_strategy_synthesis__future_step` | PASS (2.85) | REVISE (2.40) [agent-1] | -0.45 |
| `21_strategy_synthesis__forecasts` | PASS (2.85) | REVISE (2.30) [agent-5] | -0.55 |
| `26_bu_strategy__advantage` | PASS (2.80) | REVISE (2.00) [agent-1] | -0.80 |
| `30_selection__selection` | PASS (3.00) | REVISE (2.55) [agent-1] | -0.45 |
| `31_final_report__1_executive_summary` | REVISE (2.00) | FAIL (1.60) [agent-5] | -0.40 |
| `33_final_report__3_portfolio_view` | REVISE (2.10) | FAIL (1.70) [agent-5] | -0.40 |
| `35_final_report__5_comparative_analysis` | REVISE (1.90) | FAIL (1.60) [agent-2] | -0.30 |
| `36_final_report__6_core_business_deep_dive` | REVISE (2.00) | FAIL (1.30) [agent-6] | -0.70 |
| `37_final_report__7_new_growth_deep_dive` | REVISE (1.90) | FAIL (1.30) [agent-6] | -0.60 |
| `38_final_report__8_financial_roadmap` | REVISE (1.85) | FAIL (1.60) [agent-2] | -0.25 |
| `39_marketing__ads` | REVISE (2.20) | FAIL (1.40) [agent-5] | -0.80 |
| `40_marketing__direct_sales` | FAIL (1.00) | PASS (2.50) [agent-5] | +1.50 |
| `47_presentation_segment__section_evolution_analyses` | REVISE (1.80) | FAIL (1.60) [agent-3] | -0.20 |
| `48_presentation_segment__section_strategies_selection` | REVISE (2.20) | FAIL (1.60) [agent-4] | -0.60 |
| `51_executive_summary_presentation__executive_summary` | REVISE (2.50) | FAIL (1.75) [agent-4] | -0.75 |

**20 / 51 verdicts diverge** — worth reviewing manually.

## Largest 10 weighted-score divergences

| Δ | Prompt | Original | Agent |
|---|---|---|---|
| ↑ 1.50 | `40_marketing__direct_sales` | 1.00 | 2.50 |
| ↓ 0.80 | `39_marketing__ads` | 2.20 | 1.40 |
| ↓ 0.80 | `10_moat__advantage` | 2.80 | 2.00 |
| ↓ 0.80 | `26_bu_strategy__advantage` | 2.80 | 2.00 |
| ↓ 0.75 | `51_executive_summary_presentation__executive_summary` | 2.50 | 1.75 |
| ↑ 0.70 | `04_market_map__analyses` | 1.45 | 2.15 |
| ↓ 0.70 | `36_final_report__6_core_business_deep_dive` | 2.00 | 1.30 |
| ↑ 0.60 | `17_customer_needs__target_audience` | 1.60 | 2.20 |
| ↓ 0.60 | `48_presentation_segment__section_strategies_selection` | 2.20 | 1.60 |
| ↓ 0.60 | `37_final_report__7_new_growth_deep_dive` | 1.90 | 1.30 |

## Interpretation

**MODERATE AGREEMENT** (61%) — most verdicts hold; some prompts are genuinely borderline. The 20 disagreements cluster into 4 clean patterns.

### Pattern 1 — Presentation layer was *too generous* in original (10 prompts)

Original called `31, 33, 35, 36, 37, 38, 39, 47, 48, 51` all REVISE; agents called all 10 **FAIL**. These are short tactical/format prompts (800–4200 chars) with hardcoded slot taxonomies (exactly 5 drivers, exactly 3 strategies, fixed agenda). Independent agents converged: when a prompt forces a rigid taxonomy with no counter-narrative or ambiguity hook, the structural defects compound — `breaking_obviousness=1`, `synthesis=2`, `independence=1` simultaneously, and the weighted score drops below 1.8.

**Implication:** my original under-weighted the cumulative damage of stacked rubric defects. The agents are right — these should be **FAIL → fix mandated**, not REVISE → tolerate.

### Pattern 2 — Lens prompts were *too generous* in original (5 prompts)

Original called `05, 10, 20, 21, 26, 30` all PASS; agent-1/agent-5 called them REVISE (10/26 by 0.80 each — the biggest content-eval delta). The agent's read: even the best Lens prompts (Description, Advantage, Future, Selection) score `achievement=1` because they end on "strategic implications" without owner+30-day+leading-indicator. Agent applied the rubric's PASS criterion (no critical dim = 1) more strictly than I did.

**Implication:** my original treated "diagnostic lens output → analytical implications" as acceptable on Achievement. Agents say no — the rubric is clear, and even gold-standard prompts need an explicit handoff to the next stage with falsification triggers. **Recommendation:** add the "3 hypotheses for next stage with 30-day check-in" footer (system-level recommendation #4 in SUMMARY.md) to every Lens prompt — this is the single fix that would move all 5 of these back to PASS.

### Pattern 3 — Cookie-cutter analyses were *too harsh* in original (3 prompts)

`04_market_map__analyses`, `11_moat__analyses`, `17_customer_needs__target_audience` — original FAIL, agent REVISE. Agent partial-credited the explicit named tools (15 BCG tools, named search queries) where I scored them 1 on narrowing/breaking. Genuine borderline calls.

**Implication:** these prompts are *bad* but not *broken*. They produce inventoried analysis, not insight, but they don't actively mislead. REVISE is probably the right call.

### Pattern 4 — One genuine evaluator disagreement (1 prompt)

`40_marketing__direct_sales`: I called it **FAIL = 1.00** because the body is misfiled (Advantage Lens in the marketing/direct_sales slot — a pipeline bug). Agent-5 called it **PASS = 2.50** because it evaluated the *content quality* of the prompt body (which is a perfectly fine Advantage Lens). Both are valid: it's the highest-quality prompt content stuck in the wrong slot.

**Resolution:** agent-5 explicitly flagged the slot/body mismatch in `top_issue` — so the bug *is* caught, just rendered as a content-quality PASS with a fit-for-purpose warning. My harsher framing is more actionable for the user (it screams "fix this!"); agent-5's framing is more rubric-honest. Keep the original FAIL framing for action-driving purposes, but acknowledge agent-5's nuance.

---

## Calibration takeaways

| Dim | Drift | What it means for the rubric |
|---|---|---|
| `structure` | agents −0.24 | agents read "wide problem definition" more strictly — original gave 3 to prompts that just had multiple sections |
| `ambiguity` | agents +0.22 | agents gave partial credit for "challenge assumptions" hints; original gave 1 unless an explicit ambiguity-handling rule was present. **Agents probably too lenient here.** |
| `narrowing` | MAE 0.61 (highest) | biggest rubric noise — anchor needs sharpening ("vital few" is subjective) |
| `rigor` | agents −0.22 | agents care more about explicit named methods + sanity checks |
| `breaking_obviousness` | well-calibrated | strong agreement; the "counter-narrative present yes/no" check works |
| `synthesis` | MAE 0.29 (lowest) | best-calibrated dim; "Pyramid Principle present yes/no" is unambiguous |
| `independence` | well-calibrated | clear anchor on "pushback present" |
| `achievement` | agents −0.31 (largest drift) | agents stricter on owner+30-day+leading-indicator triad — original treated 2-out-of-3 as score 2; agents wanted all 3 |

**Sharpen these anchors before the next eval cycle:**
1. `narrowing` — define "vital few" with a concrete count (e.g., "≤5 items selected from a longer list")
2. `ambiguity` — disambiguate "implicit challenge to assumptions" vs "explicit ambiguity-handling rule" — these should not get the same score
3. `achievement` — require all 3 of {owner, 30-day, leading indicator} for score 3, not 2-of-3

---

## Bottom line

**61% verdict agreement is moderate but acceptable for an unsupervised LLM-judge pipeline.** The disagreements are mostly *systematic* (10 presentation prompts called REVISE by me and FAIL by agents), not noisy. Agents tend to be harsher on `achievement` (no owner/timeline) and `structure` (no wide-then-narrow framing) — these are real prompt-design defects, and the agents are right to call them out more strictly.

**Action items from the parallel eval:**
1. Move the 10 presentation/format prompts from REVISE → **FAIL** in the audit summary (agents converged on this)
2. Add the "next-stage hypotheses + 30-day check-in" footer to all Lens prompts (would lift 5 borderline PASS → genuine PASS)
3. Sharpen 3 rubric anchors (narrowing, ambiguity, achievement) before next κ-calibration cycle
4. The misfile bug on `40_marketing__direct_sales` was detected independently by agent-5 → high confidence finding

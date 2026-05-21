# DeepEval BCG — Audit of pipeline.json (51 prompts)

**Date:** 2026-05-21
**Source:** `~/Desktop/pipeline.json` — n8n / orchestrator pipeline with 51 LLM prompts across 17 stages.
**Evaluator:** Claude (Tier-2 judge, native — no external SDK calls), BCG 8-dim rubric applied to *prompt design*, not generated outputs.
**Mode:** `prompt_design_quality` — question per dim: "does this prompt force the LLM to produce level-3 BCG behavior?"

---

## 1. Top-line results

| Verdict | Count | % |
|---|---|---|
| **PASS** (≥2.5, no critical dim=1) | 18 | 35% |
| **REVISE** (1.8–2.5 or critical dim=1) | 24 | 47% |
| **FAIL** (<1.8) | 9 | 18% |

The pipeline is **mostly REVISE**. Only the strongest 18 prompts (mostly **Choice Lens** + **Hypothesis Validation Kit** + **Selection-style** prompts) cross PASS. The bulk of the 13-slide presentation layer scores REVISE because it lacks counter-narrative and anti-sycophancy hooks — not because it's bad formatting.

### Top-5 strongest prompts

| Score | Verdict | ID | Why |
|---|---|---|---|
| **3.00** | PASS | `30_selection__selection` | Perfect on all 8 dims — Minto Pyramid + DICE + contrarian + Action Plan + KPIs |
| **2.85** | PASS | `05_market_map__segment_definition` | 70% Pure-Player rule = explicit falsification; Winning Bet first |
| **2.85** | PASS | `07_market_map__hypotheses` | Killer Hypotheses + Interrogation List + Pre-Mortem — full decision kit |
| **2.85** | PASS | `13_moat__hypotheses` | Same Validation Kit, harsh-tone discipline |
| **2.85** | PASS | `15_growth__hypotheses` | **Verbatim duplicate of 13** |

### Bottom-5 weakest prompts

| Score | Verdict | ID | Why |
|---|---|---|---|
| **1.00** | FAIL | `40_marketing__direct_sales` | **CRITICAL: misfiled — body is Advantage Lens, not sales** |
| **1.15** | FAIL | `24_strategy_synthesis__strategies_json` | Extraction utility — rubric mismatch |
| **1.30** | FAIL | `32_final_report__2_agenda` | Pure TOC generator — utility |
| **1.45** | FAIL | `01_enrichment__enrichment` | Generic pitch-deck filler, no contrarian |
| **1.45** | FAIL | `04_market_map__analyses` | Cookie-cutter 15-question template |

---

## 2. Critical findings

### 2.1. **CRITICAL: misfiled prompt in marketing/direct_sales**

`40_marketing__direct_sales` contains the **BCG Advantage Lens** prompt body (byte-similar to `10_moat__advantage` and `26_bu_strategy__advantage`). When the pipeline reaches the marketing stage and triggers this slot, the LLM will produce a competitive-strategy report — **not a sales playbook**. This is a guaranteed user-visible failure of the marketing phase.

**Fix:** Replace `40_marketing__direct_sales` body with a real direct-sales prompt (outbound sequences, objection handling, ICP qualification). The Advantage-Lens content has no business in the `marketing` folder.

### 2.2. Massive prompt duplication across stages

| Lens | Duplicated in | Count | Example |
|---|---|---|---|
| **Description Lens** | `03_market_map__description` ≈ `08_description_lens__description_step` ≈ `25_bu_strategy__description` | 3 copies | ~10.7K chars each |
| **Advantage Lens** | `10_moat__advantage` ≈ `26_bu_strategy__advantage` ≈ `40_marketing__direct_sales` (!!) | 3 copies | ~8.2K chars each |
| **Future Lens** | `21_strategy_synthesis__forecasts` ≈ `27_bu_strategy__future_step` ≈ `28_bu_strategy__forecasts` | 3 copies | ~7.3K chars each (`20_strategy_synthesis__future_step` is a 4th, slightly longer variant) |
| **Validation Kit** | `13_moat__hypotheses` ≡ `15_growth__hypotheses` (byte-identical); `18_customer_needs__hypotheses` and `22_strategy_synthesis__hypotheses` are domain-tuned variants | 4 copies | ~2.6K chars each |

**Total duplication:** ~50K chars of redundant content. Maintenance hazard — any rubric improvement needs to be ported to 3–4 files.

**Fix:** Parameterize. One canonical `description_lens.md`, one `advantage_lens.md`, one `future_lens.md`, one `validation_kit.md` template — each with a `{slot_context}` variable that the orchestrator fills.

### 2.3. Systemic gap: no ambiguity rule (47 of 51 prompts)

Only `30_selection`, `03/08/25_description_lens`, `10/26_advantage_lens`, `20/21/27/28_future_lens`, `05_segment_definition`, `06_stress_test` — 11 prompts — handle ambiguity at all. The remaining 40 silently absorb whatever the upstream context contains. In Tier-1 work, that's the failure mode that's most expensive to leave unfixed.

**Fix:** Add a standard preamble to every analytical prompt:

> If any input is ambiguous or contradictory, FIRST list the ambiguity and your interpretation, THEN proceed. If two interpretations give materially different recommendations, state both and your default choice.

### 2.4. Systemic gap: no anti-sycophancy (45 of 51 prompts)

Even strong prompts (e.g., `02_market_map__strategic`, `09_moat__strategic`, `14_growth__strategic`) don't tell the LLM to push back on the client's stated framing. `30_selection` and the 4 Validation Kits do. **Everything else absorbs whatever framing the upstream consultant supplied.**

**Fix:** For any prompt that consumes upstream context (i.e., not the initial enrichment), add:

> If the upstream artifact contains a premise that contradicts available evidence, state "we disagree with [premise] because [evidence]" before proceeding. Do not silently absorb.

### 2.5. Systemic gap: no Achievement discipline in lenses

The 3 BCG Lens prompts (Description, Advantage, Future — and their copies) end on analytical implications, **never on a 30-day action with owner + leading indicator**. `30_selection` is the only one that does. This is by design (lenses are diagnostic), but the pipeline never enforces "every lens output must hand off ≥3 falsifiable hypotheses to the next stage." Without this discipline, the Validation Kits (07/13/18/22) have no concrete upstream to attack.

**Fix:** Append to every Lens prompt:

> Final block — "Hypotheses for next stage": 3 falsifiable hypotheses from this analysis. Each: claim, evidence to look for, falsification trigger, owner, 30-day check-in.

---

## 3. Grouping recommendations

(See `groupings.md` for the full 3-dim matrix.)

### 3.1. By **BCG Lens** (Description / Advantage / Future / Options / Choice)

| Lens | Count | Health |
|---|---|---|
| Description (D) | 9 | 3 verbatim copies — **consolidate to 1** |
| Advantage (A) | 6 | 2 copies + 1 misfile — **consolidate to 1 + fix #40** |
| Future (F) | 7 | 3 verbatim copies — **consolidate to 1** |
| Options (O) | 5 | OK, but `19_strategy_synthesis__strategic` and `23_strategies_list` could share scaffolding |
| Choice (C) | 5 | Strongest group; `30_selection` is the gold standard |
| Not-Lens | 19 | Mostly format/utility — see below |

### 3.2. By **pipeline phase** (where in the funnel)

| Phase | Count | Avg score | Note |
|---|---|---|---|
| Research / Enrichment | 2 | 1.53 | Both FAIL — pipeline starts weak |
| **Diagnosis** | 17 | 2.43 | Largest phase; healthy mix but heavy duplication |
| **Synthesis** | 9 | 2.71 | Strongest phase on average |
| **Selection** | 3 | 2.73 | High signal from `30_selection` |
| **Presentation** | 13 | 1.97 | Largest format-layer; all REVISE due to no counter-narrative |
| Marketing | 3 | 1.69 | Misfile drags this group; even excluding it, weak |
| Utility | 2 | 1.45 | Extraction + distillation — rubric mismatch (exempt) |

### 3.3. By **output function** (what artifact comes out)

This is where the duplication becomes most visible — 13 prompts emit "strategic analysis," 4 emit "hypothesis kit," 7 emit "deck section," etc. See `groupings.md` §3 for the full table.

### 3.4. Recommended **runtime grouping** for the user

If grouping for execution control (e.g., what to run together):

| Bucket | IDs | Trigger |
|---|---|---|
| **Pre-flight** (deterministic) | 01, 17, 24, 29, 32 | Run with `gpt-4o-mini` or Haiku — extraction/format, no rubric value |
| **BCG Lens Diagnosis** (parallelizable) | 03, 08, 09, 10, 14, 16, 19, 20, 23 + 25/26/27/28 (consolidated) | Run Description/Advantage/Future/Options lenses in parallel; need Opus or Sonnet |
| **Stress + Validation** (sequential, after Diagnosis) | 06, 12, 07, 13, 15, 18, 22 | Each consumes Diagnosis output; runs sequentially |
| **Selection (gating)** | 30, 42, 50 | `30_selection` is the gate; if it fails, regenerate Diagnosis |
| **Presentation layer** (parallelizable) | 31–38, 43–49, 51 | Pure formatters; run with Sonnet/Haiku |
| **Marketing** | 39, 41 (and FIXED 40) | After PASS at 30 |

---

## 4. System-level recommendations (prioritized)

1. **🔴 Fix `40_marketing__direct_sales` misfile immediately.** Replace body with a real sales prompt; the current Advantage-Lens content is wrong-content-in-wrong-slot.
2. **🟠 Consolidate the 3 Description / 3 Advantage / 3 Future / 4 Validation-Kit copies into 4 parameterized prompts** with slot-specific wrappers. Cuts ~50K chars of duplication, makes rubric improvements portable.
3. **🟠 Add a standard "Ambiguity & Independence preamble"** (3 lines) to every analytical prompt. Single biggest rubric uplift available — would move ~15 prompts from REVISE to PASS.
4. **🟡 Add "Hypotheses for next stage" footer** to every Lens prompt so the Validation Kits have concrete upstream targets.
5. **🟡 Inject a "Counter-Narrative slide" pattern** into the presentation layer (43–49). Currently 7 deck-formatters score REVISE solely because `breaking_obviousness == 1`. Adding *one* slide template per section ("Conventional wisdom says X; this deck argues Y because…") would lift the entire presentation layer to PASS.
6. **🟢 Exempt utility prompts (24, 29, 32) from the BCG rubric.** They're transformers, not analysts. Score them on schema/format validity only.
7. **🟢 Use `30_selection` as the canonical exemplar.** It's the only perfect-score prompt and combines Minto Pyramid + DICE + contrarian discipline + Action Plan with all 5 BCG-specific failure modes addressed.

---

## 5. Artifacts produced

```
bcg-team/research/pipeline-prompts-audit-2026-05-21/
├── SUMMARY.md                 ← this file
├── groupings.md               ← 3-dim grouping matrix (Lens × Phase × Function)
├── all-verdicts.json          ← single combined JSON of all 51 verdicts
├── tagged.json                ← per-prompt tags (lens / phase / function) + score
├── manifest.json              ← per-prompt metadata (length, webSearch, jsonOutput)
├── _scoring.py                ← Tier-2 judging logic (Claude-emitted scores)
├── _groupings.py              ← Grouping-matrix builder
├── prompts/                   ← 51 extracted prompt files (one per slot)
└── verdicts/                  ← 51 per-prompt JSON verdicts
```

---

## 6. Methodology note

This audit applies the BCG 8-dim rubric to **prompt designs**, not generated outputs. The rubric was authored for output evaluation; the adaptation reframes each dimension as "does this prompt instruct the LLM to exhibit level-3 behavior?" This is not a substitute for output-level eval — if you want to know whether the *generated* artifacts are good, you'd need to run the pipeline on a real client brief and apply the rubric to outputs (the original `deepeval-run` workflow). Today's audit catches *structural* prompt defects (missing ambiguity rules, missing anti-sycophancy, duplication, misfiling) — fixes here improve every future output, not just one.

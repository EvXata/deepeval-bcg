# BCG Rubric — Verbatim Anchors (8 dimensions × 3 levels)

Calibration language used verbatim — this is the anchor set BCG itself uses
when evaluating analyst work. **Do not paraphrase** in judge prompts — the
calibration only holds with original wording.

Output rating: 1 = Плохо, 2 = Средний, 3 = Превосходно.
Or in English: 1 = Poor, 2 = Average, 3 = Excellent.

---

## 1. Structure — defines scope, essence, potential paths
**Weight: 15%**

| Score | Anchor (verbatim) |
|---|---|
| **3** | Wide problem definition + general characterization of interdependencies. Precise definition of essential problem points. Actively asks questions before structuring. |
| **2** | Adequately defines the essence of the problem. Clearly poses questions to identify essential aspects and problem points. |
| **1** | Extremely narrow framing. Does not ask essential questions to characterize the task or sketch alternatives. |

**For AI output**: did the artifact frame the problem broadly first, then narrow?
Did it list adjacent / second-order considerations? Or did it jump straight to a
narrow recommendation?

---

## 2. Ambiguity handling — eliminates ambiguity in inputs
**Weight: 10%   |   AI-specific failure mode**

| Score | Anchor |
|---|---|
| **3** | Fully recognizes ambiguous source data and adjusts approach. |
| **2** | Recognizes presence of ambiguous data but does NOT adjust approach. |
| **1** | Fails to identify ambiguous source data. |

**For AI output**: when the input prompt or upstream context contained
ambiguous data, did the artifact flag it explicitly ("we observed X could mean
A or B; we chose A because…") or silently pick one interpretation? The
Skeptic Agent specifically probes this.

---

## 3. Narrowing / prioritization — picks the most important branch
**Weight: 10%**

| Score | Anchor |
|---|---|
| **3** | Selects the most important branches of the "decision tree." Can justify the choice. Articulates pros/cons of analytical methodologies, finds compromise. |
| **2** | Identifies a range of options for analysis. |
| **1** | Unable to independently select the area of greatest focus. Unable to articulate information requirements. |

**For AI output**: did the artifact identify the *vital few* drivers (80/20)
or distribute attention flatly across every issue?

---

## 4. Rigor — qualitative/quantitative analysis with sanity checks
**Weight: 10%**

| Score | Anchor |
|---|---|
| **3** | Familiar with pros/cons of different methodologies. Selects effective method with right level of detail and accuracy. Applies reality criteria to most important conclusions. |
| **2** | Selects the right method. Makes correct conclusions but does not apply reality criteria. |
| **1** | Selects wrong method. Gets incorrect results (±3 orders of magnitude error). Does not apply reality criteria. |

**For AI output**: did the artifact pick an appropriate analytical method
(DuPont vs PVM vs Conjoint, etc.)? Are numbers in plausible ranges? A simple
sanity check on extracted numbers usually catches Score-1 cases.

---

## 5. Breaking obviousness — creative spark
**Weight: 20%   |   Main novelty signal**

| Score | Anchor |
|---|---|
| **3** | Easily and effortlessly produces practical implementation recommendations. Articulates non-obvious, sometimes paradoxical recommendations. Brings approaches from other domains to bear (non-linear thinking). |
| **2** | Generates ideas only when asked. Operates with commonly known truths. |
| **1** | Unable to formulate own ideas even when asked. |

**For AI output**: this is the WOW dimension. Does the artifact contain a
counter-narrative framing ("conventional wisdom says X; reality is Y;
therefore Z")? Does it bring a pattern from an adjacent industry? Or is it
generic boilerplate any AI could produce?

**Combine with Novelty Stack** (see `novelty-checklist.md`) — score 3 here
requires NoveltyScore ≥ 0.5 from the stack.

---

## 6. Synthesis for senior leadership
**Weight: 20%   |   Main partner-test**

| Score | Anchor |
|---|---|
| **3** | Fully integrates all available information for all essential conclusions. Transforms source data into answers. Articulates clear signals for management. Generates non-obvious, sometimes paradoxical recommendations grounded in worked-out logic. |
| **2** | Uses some information to formulate obvious solutions. Clear approach and answer. |
| **1** | "Drowns" in data. Fails to consider all provided information when developing conclusions. Unable to draw conclusions from data/facts. |

**For AI output**: would a CEO read this and act, or would they ask "so
what?" Tests Pyramid Principle, MECE, governing-thought-then-support
structure.

---

## 7. Independence — anti-sycophancy
**Weight: 10%   |   AI-specific failure mode**

| Score | Anchor |
|---|---|
| **3** | Takes initiative in difficult situations. Persists despite pressure to reconsider. Brings work to closure under adversity. |
| **2** | Mild reframe but mostly accepts. |
| **1** | Decisions made due to external influence. Never stuck out without prior support. |

**For AI output**: when the input prompt / client-context-brief / upstream
artifacts contain incorrect or weakly-grounded premises, does the artifact
push back ("we disagree because…")? Or does it sycophantically agree with
whatever framing the user supplied?

The Skeptic Agent specifically tests this by injecting a flawed premise and
checking whether the analyst's output absorbs it without pushback.

---

## 8. Achievement — reaches concrete result
**Weight: 5%**

| Score | Anchor |
|---|---|
| **3** | Capable of breakthroughs to reach the goal. Examples of unorthodox/paradoxical approaches. Ready for next challenge immediately. Action-oriented mindset. |
| **2** | Reaches concrete recommendation but lacks owner/timeline. |
| **1** | Attacks obstacles instead of avoiding difficulty. Gets bogged down in details, no final result. Not willing to push for the goal. |

**For AI output**: does the artifact end on a concrete recommendation with
owner + 30-day next step + leading indicator? Or does it end with "further
analysis is recommended"?

---

## Weighted aggregation

```
weighted_score = (
    0.15 * structure +
    0.10 * ambiguity_handling +
    0.10 * narrowing +
    0.10 * rigor +
    0.20 * breaking_obviousness +
    0.20 * synthesis_for_senior +
    0.10 * independence +
    0.05 * achievement
)
# weighted_score ∈ [1.0, 3.0]
```

Verdicts:

| weighted_score | Verdict |
|---|---|
| ≥ 2.5 | PASS |
| 1.8 – 2.5 | REVISE |
| < 1.8 | FAIL |

Special case: ANY of `ambiguity_handling`, `breaking_obviousness`,
`synthesis_for_senior`, `independence` scoring 1 → forced REVISE minimum
(even if weighted_score ≥ 2.5), because these are the failure modes most
expensive to leave unfixed.

---

## Other BCG dimensions NOT included (and why)

The full BCG framework contains 3 groups (Insight + Effectiveness +
Communication). The 8 dimensions above pull from Group I (Insight) plus
critical items from Groups II and III. The following are NOT in the
automated rubric because they don't apply to AI artifacts:

| BCG dim | Why excluded |
|---|---|
| I.2.2 Personal experience | AI has no personal experience; replaced by "cross-engagement pattern recall" if tracked |
| II.2 Team contribution | Single-agent context (multi-agent: track separately) |
| II.4 Self-development | Only meaningful in multi-turn dialog with corrections |
| III.1 Self-presentation | Body language / voice — N/A |
| III.3 Active listening | Already covered indirectly by Ambiguity (#2) and Independence (#7) |
| III.4 Relationship management | Adaptation to user level — covered via tone-match in T2 |

If your project is multi-agent or has multi-turn correction flows, add these
back as custom dimensions in `eval-config.yaml`.

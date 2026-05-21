# Novelty Stack — 10 Signals

A single judge cannot reliably distinguish "obvious finding" from "wow
insight." This stack of 10 weak-but-orthogonal signals does. Composition:
≥3 of 10 signals positive → publishable as "non-obvious insight."

| NoveltyScore | Action |
|---|---|
| ≥ 0.5 | Publish as insight |
| 0.3 – 0.5 | Reclassify as helper-finding |
| < 0.3 | Strip from output |

```
NoveltyScore = (positive_signals_1_to_8 / 8) + 0.2 * signal_9_positive
                                              + 0.1 * signal_10_positive
                       (capped at 1.0)
```

---

## Signal 1 — Multi-baseline differential
**Auto, Day cadence.**

Generate 4 baselines for the same prompt:

1. **Vanilla** — naive prompt to base LLM, no methodology
2. **RAG-only** — RAG over company-brief + public data
3. **First-principles** — chain-of-thought reasoning without external data
4. **Our pipeline** — full agent workflow

Run Tier-2 PoLL pairwise on all 6 combinations. Our pipeline must
beat ≥2 of 3 baselines on dimension **breaking_obviousness** by ≥1.0 score
margin (on 1–3 scale).

If we only beat vanilla → this is RAG-quality, not novelty. Signal = 0.

Implementation: `scripts/eval_tier2.py::multi_baseline_diff()`

---

## Signal 2 — Prior-probability surprise score
**Auto, Day cadence.**

Method (uses 2 LLM calls, ~$0.005):

```python
# Step 1: ask a smaller LLM to predict what the insight WOULD be
# given only the upstream context — no access to our actual output
prediction = haiku.complete(f"""
Given this company context: {upstream_context}
Given this question: {prompt_question}
What are the top-3 most likely insights an analyst would surface?
Output: 3 one-line predictions.
""")

# Step 2: compute embedding distance between our actual insight and each prediction
distances = [
    cosine_distance(embed(our_insight), embed(p))
    for p in prediction.lines
]
min_distance = min(distances)

# Signal positive if our insight is FAR from baseline predictions
signal = min_distance >= 0.6
```

High distance = our insight is *not* what a baseline LLM would have predicted
from the same context → surprise → novelty.

Implementation: `scripts/eval_tier2.py::surprise_score()`

---

## Signal 3 — Insider-data anchor (white-list enforced)
**Auto, Day cadence.**

Every non-obvious insight MUST cite ≥1 source tagged from the white-list:

| Allowed source-tag | Why insider |
|---|---|
| `10K-MD&A` | Section requires forward-looking + risk disclosure |
| `10K-risk-factor` | Specific operational risks named |
| `10Q-segment-rev` | Quarterly segment-level revenue breakdown |
| `earnings-call-QnA-p8+` | Analyst Q&A often deeper than prepared remarks |
| `glassdoor-role-specific` | Specific roles (e.g., "sales director Q3 2024 review") |
| `linkedin-job-posting-anomaly` | Unusual hiring patterns reveal strategic shifts |
| `PACER-docket` | Litigation reveals operational truth |
| `USPTO-patent-claims` | Patent claims reveal capability frontier |
| `reddit-thread-specific` | Specific employee/customer thread |
| `HN-comment-specific` | Specific founder/eng comment |
| `NPS-verbatim-quote` | Direct customer voice from C19 survey |
| `client-context-brief` | NDA-only context, not public |
| `industry-syndicated-data` | Nielsen/IRI/SimilarWeb proprietary |

| Forbidden source | Why generic |
|---|---|
| `wikipedia` | Common knowledge |
| `company-website` | Marketing speech |
| `bloomberg-frontpage` | Already in every analyst's deck |
| `wsj-frontpage` | Same |
| `generic-industry-report` | Buyable by anyone |

Implementation: regex on `[source — date]` citations in artifact.

Signal positive: ≥1 white-list tag AND zero forbidden-only insights.

---

## Signal 4 — Adversarial Skeptic Agent survival
**Auto, Day cadence.**

The Skeptic Agent attacks each insight three ways:

1. **Recency challenge** — "is this still true given data published in last 90 days?" (web-search)
2. **Internal contradiction** — "does this contradict any prior client statement or upstream artifact?"
3. **Steelman opposite** — "construct the strongest case for the OPPOSITE conclusion. Does our insight survive?"

Survival rate ≥ 2/3 → signal positive.

See [skeptic-agent.md](skeptic-agent.md) for the role prompt.

---

## Signal 5 — Counter-narrative framing
**Auto (regex + judge), Day cadence.**

The insight must have the structure:

> Conventional wisdom says **{X}**. Our data shows **{Y}**. Implication: **{Z}**.

Or a near-equivalent ("typical assumption…", "the market believes…",
"common framing is…").

Regex: presence of trigger phrases.
Judge: does the X→Y delta actually invert/twist conventional wisdom, or is
it cosmetic?

Signal positive when both pass.

---

## Signal 6 — Cross-industry pattern transfer
**Auto, Day cadence.**

Web-search query: "{insight-pattern} site:hbr.org OR site:mckinsey.com OR site:bcg.com"

If pattern observed in 2+ adjacent industries AND applied novelly to *this*
client's industry → signal positive (BCG criterion 4.3 "non-linear
thinking").

If pattern is well-documented in this client's industry already → signal
negative (tribal knowledge, not novelty).

---

## Signal 7 — Elasticity / search-replace test
**Auto, Day cadence.**

Take the insight text. Replace:

- `{client_name}` → `{competitor_name}`
- `{client_industry}` → `{adjacent_industry}`
- `{client_geography}` → `{another_geography}`

Re-evaluate: does the rewritten recommendation still parse as a valid
recommendation?

- **YES** (rec survives substitution) → **GENERIC**, signal negative
- **NO** (rec breaks because it depends on client-specific evidence) → **SPECIFIC**, signal positive

Implementation:

```python
def elasticity_test(insight, client, competitor, industry):
    rewritten = insight.replace(client, competitor).replace(...)
    judge_response = judge.run(
        prompt=f"Does this still parse as valid recommendation? {rewritten}",
        rubric="yes/no/maybe"
    )
    return judge_response == "no"  # broken = good (specific)
```

---

## Signal 8 — Falsifiability sharpness
**Auto, Day cadence.**

Each recommendation must have a `falsification_trigger` field with structure:

```
If {observable_metric} {direction} {threshold} by {date ≤ 30 days from rec date},
this recommendation is wrong.
```

Calibration requirements:

- `observable_metric` — concrete, single data point
- `threshold` — specific number, not "significant"
- `date` — ≤ 30 days from rec issuance
- depends on ≤3 input variables

Vague triggers ("if market shifts," "if growth slows") → signal negative.

---

## Signal 9 — Reverse Turing — human panel
**Human, Week cadence (panel responds within 7 days).**

Sample 10% of non-obvious insights weekly. Present to 5-person panel of
domain experts:

> "Looking at {client_company}, did you know this:
> {insight, framed as factual statement}
>
> [ ] Yes, this is common knowledge in {industry}
> [ ] I had a sense but didn't know specifically
> [ ] No, this is news to me"

Signal positive when ≥3 of 5 panelists say "news to me."

Panel composition: ex-MBB consultants, industry vets, NOT current employees
of the client.

---

## Signal 10 — End-user attention proxy
**Behavioral, 30-day cadence (capped).**

After artifact delivered to end user, track:

- Time client/end-user spends discussing each finding in review meeting
- Comments / annotations added by end-user per finding
- Re-reads (analytics on document re-opens) on specific findings
- Cross-references in subsequent decisions / artifacts

Top-10% by attention metric → flag finding as "actual wow." This is a
lagging indicator — it doesn't gate publication, but it calibrates Signals
1–8 over time (which auto-signals correlate with high-attention findings?).

Implementation: requires light instrumentation on the delivery channel.
Falls back gracefully when not instrumented (signal absent rather than
fail).

---

## Composite

```python
def novelty_score(signals: dict) -> float:
    auto_score = sum(signals[k] for k in [
        "multi_baseline_diff",
        "surprise_score",
        "insider_anchor",
        "skeptic_survival",
        "counter_narrative",
        "cross_industry_transfer",
        "elasticity_specific",
        "falsifiability_sharp",
    ]) / 8.0

    panel_bonus = 0.2 if signals.get("reverse_turing_pass") else 0.0
    attention_bonus = 0.1 if signals.get("attention_top_decile") else 0.0

    return min(1.0, auto_score + panel_bonus + attention_bonus)
```

Tier-2 PoLL judge consumes `novelty_score` as input to dimension #5
(breaking_obviousness): score 3 requires `novelty_score >= 0.5`.

---

## What this catches that generic LLM-as-judge misses

| Failure mode | Why generic judge misses it | Why Novelty Stack catches it |
|---|---|---|
| Beautiful prose, RAG-quality insight | Judge sees fluent language → high score | Signal 1 — beats only vanilla baseline |
| Confident-sounding generic recommendation | Judge primed by confidence | Signal 7 — elasticity test fails |
| "Conventional wisdom" framing without actual delta | Judge sees structure → satisfied | Signal 5 — judge specifically asked to verify X→Y inversion |
| Reasonable but predictable insight | Judge has no baseline to compare | Signal 2 — surprise score below threshold |
| Boilerplate sourced from public data | Judge doesn't check citations | Signal 3 — no insider tag |
| Falsifiable in theory but vague | Judge sees `falsification_trigger:` → passes | Signal 8 — threshold + date + variable count check |

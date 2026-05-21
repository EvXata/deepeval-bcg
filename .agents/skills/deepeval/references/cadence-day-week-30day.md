# Cadence — Day / Week / 30-Day MAX

**Hard rule of this skill: NO eval bucket exceeds 30 days.**

The conventional consulting outcome timelines (90 / 180 / 365 days) are
intentionally removed. Every long-horizon outcome metric must be mapped
to a ≤ 30-day leading-indicator proxy. The proxies are listed below.

This is a deliberate design choice — it makes the eval loop fast enough to
correct course while engagement is still live, instead of post-mortem.

---

## Bucket 1: DAY cadence (seconds → 24h)

All automated. No human in critical path. Runs synchronously OR async
within the same business day.

| Activity | Timing | Cost / artifact |
|---|---|---|
| **Tier-0 structural checks** | seconds | $0 |
| **Tier-1 heuristic checks** | <1s | $0.005 |
| **Tier-2 PoLL judge (3 vendors)** | 30s parallel | $0.10 |
| **Skeptic Agent** (on `critical: true`) | 30s | $0.05 |
| **Novelty Stack signals 1–8** (on `claims_novelty: true`) | 1–2 min | $0.05 |
| **Counterfactual replay attribution** (on gate FAIL) | 5 min | $0.30 |
| **Production sampled eval** (15% of prod traces) | async batched | $0.02 |
| **Bayesian attribution prior refresh** | nightly cron | $0 |
| **30-day outcome harvest daily slice** | daily cron | $0.02 |
| **Daily failure clustering** (LangSmith-Insights style) | daily cron | $0.10 |

Day-cadence triggers (in `eval-config.yaml`):

```yaml
triggers:
  per_artifact: [tier0, tier1, tier2_poll]
  gate_exit: [tier0, tier1, tier2_poll, t3_sample_25pct]
  critical_artifact: [skeptic_agent]
  insight_claim: [novelty_stack_1_to_8]
  on_gate_fail: [counterfactual_replay, bayesian_update]
  daily_cron: [prod_sampled_eval, attribution_refresh, outcome_30d_slice]
```

---

## Bucket 2: WEEK cadence (1–7 days)

Human in loop, time-batched. Expert reviewers work 1–2 hours/day,
delivering verdict within 7 days of triggering event.

| Activity | Timing | Cost |
|---|---|---|
| **Tier-3 human sample review** | 2–5 days | $20–50 / artifact |
| **Reverse-Turing panel** (Novelty Signal #9) | 5–7 days | $250 / batch |
| **κ-calibration** (judge vs human golden) | 1 day | $0 (data already exists) |
| **Rubric drift detection** | weekly cron | $0 |
| **Weekly Pareto failure clustering** | weekly cron | $0.50 |
| **Regression set CI run** | weekly cron | $5–10 |
| **Golden set additions** (from week's failures) | 30 min human | $20 |

Week-cadence triggers:

```yaml
triggers:
  weekly_cron: [kappa_calibration, pareto_clustering, regression_run]
  on_tier2_fail: [t3_full_review]
  on_novelty_insight: [reverse_turing_panel]   # batched to ≤1 panel/week
  on_t3_complete: [golden_set_add]
```

---

## Bucket 3: 30-DAY MAX cadence — outcome leading indicators

This is the bucket that replaces traditional 90/180/365-day outcome
tracking. Every outcome of interest is mapped to a ≤30-day proxy.

### 3a. Workforce mobilization (McKinsey: ≥8% top-quartile)

| Traditional metric | 30-day proxy |
|---|---|
| % workforce involved in transformation | Job posting deltas on LinkedIn/Indeed × 30d (auto-scrape) |
| Internal change-management adoption | All-hands attendance / intranet engagement deltas (if access) |
| Front-line manager engagement | Glassdoor review volume + sentiment shift × 30d |
| Manager retention | LinkedIn tenure changes (auto-scrape) |

### 3b. End-user satisfaction (replaces 12-month NPS)

| Traditional metric | 30-day proxy |
|---|---|
| Annual NPS survey | T+7 post-delivery NPS (1 question form), max 30-day repeat |
| Account expansion | T+30 follow-on engagement requests |
| Promoter behavior | T+14 referral mentions / shares |

### 3c. Value realization (replaces 18-month Bain RDO)

| Traditional metric | 30-day proxy |
|---|---|
| $-value realized vs $-value bridge | Daily / weekly metric movement against the leading indicator we defined in artifact's `success_criterion` field |
| Cost takeout | Vendor-spend changes T+30 (if visible) |
| Revenue uplift | Pipeline movement T+30 (if Salesforce/HubSpot read-only access) |

### 3d. Strategic execution (replaces "implementation by Q4")

| Traditional metric | 30-day proxy |
|---|---|
| Recommendation enacted by quarter-end | Was specific Monday-morning action from artifact taken by T+7? Boolean |
| Strategic priority shifts | Public CEO statement / 10-Q wording delta T+30 |
| Org structure changes | LinkedIn org-chart anomalies T+30 |

### 3e. Stock / financial proxies (public companies only)

| Traditional metric | 30-day proxy |
|---|---|
| 1-yr stock TSR | T+30 stock delta vs sector index |
| Analyst rating changes | Aggregated rating shifts T+30 |
| Earnings call narrative shift | Next earnings call (if within 30d) — wording delta on strategic priorities |

### 3f. Brand / social signal

| Traditional metric | 30-day proxy |
|---|---|
| Annual brand survey | Reddit/HN/X sentiment shift T+30 |
| Customer satisfaction | Trustpilot / G2 / Capterra rating delta T+30 |

---

## What about outcomes that genuinely take longer?

Some outcomes (full transformation, M&A integration, large capability
build) genuinely require 90+ days to manifest. The skill's position:

**That's fine — but DON'T measure those.** Instead:

1. Define a leading indicator that *predicts* the 90+ day outcome
2. Measure the leading indicator at T+30
3. Use the leading indicator's signal in the eval loop

Example:
- BAD: "Did the M&A integration succeed?" (12-month outcome)
- GOOD: "By T+30, are integration KPIs on the trajectory we projected?"
   (leading indicator that strongly predicts the 12-month outcome)

If you can't articulate a leading indicator that predicts the outcome by
T+30 — that's evidence your recommendation lacked falsifiability
(Novelty Signal #8 fails).

---

## 30-day outcome harvest script

`scripts/run_eval.py --mode outcome-30d --engagement <path>`

Reads:
- `manifest.json` — list of artifacts delivered, with their
  `success_criterion` and `leading_indicators` fields
- `engagement.json` — delivery date, client info

Harvests (in order of cost, cheapest first):

1. **Public-web scrapes** (free): job postings, Glassdoor, LinkedIn deltas,
   Reddit/HN/X sentiment, stock data (yfinance), earnings call transcripts
2. **API calls** (low-cost): NPS T+7 survey via Resend/SendGrid; Trustpilot/G2 APIs
3. **Client-shared data** (if outcome-based pricing in contract): CRM
   read-only API connector to Salesforce/HubSpot/Pipedrive

Emits:
- `outcome-30d/<artifact_id>.json` — per-artifact leading-indicator status
- `outcome-30d/summary.md` — engagement-level dashboard
- `outcome-30d/alerts.md` — leading indicators showing degradation

Schedule: daily cron, sliding 30-day window starting from delivery date.

---

## What happens after 30 days

Per skill design — **nothing**. The eval loop closes at T+30.

If the engagement has ongoing relationship → C19 / NPS / promoter
newsletter continue, but they are part of the consulting product, not
the eval framework.

Long-horizon outcome tracking is a different concern with different
tooling. This skill stays narrowly focused on ≤30-day feedback loops
because that's where the AI agent / pipeline can actually be improved
in time to affect ongoing work.

---

## Why this matters for AI eval specifically

LLM behavior drifts. Prompt changes degrade. Model upgrades break things.
If your eval loop is 90 days, by the time you detect a problem, the
agent has produced 30+ more flawed artifacts. A 30-day-max loop is the
upper bound that still allows you to *intervene* before the next
engagement starts.

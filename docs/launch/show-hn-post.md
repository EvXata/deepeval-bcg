# Show HN post — ready to paste

## Title (80 char limit on HN)

```
Show HN: Deepeval-BCG – BCG rubric to evaluate LLM agents, no API keys
```

Alternative titles, in case the first gets buried — vote on these:

- `Show HN: Detect AI sycophancy with verbatim BCG analyst rubric (Claude-native)`
- `Show HN: Score LLM strategic outputs against the rubric BCG uses to promote analysts`
- `Show HN: Anthropic skill for partner-grade LLM eval — Skeptic Agent + Novelty Stack`

## URL

```
https://github.com/EvXata/deepeval-bcg
```

## Body (Markdown — HN supports inline links)

```
Hi HN — I built an Anthropic skill that evaluates LLM agent outputs against the verbatim BCG analyst-promotion rubric. It runs entirely inside a Claude Code session — no OpenAI key, no vendor SDKs.

The two failure modes I wanted to catch:

1. Silent ambiguity choice — your agent gets ambiguous input, silently picks one interpretation, and produces a plausible-looking artifact built on an unconfirmed premise. No off-the-shelf judge (Ragas, confident-ai DeepEval, Prometheus, G-Eval, LangSmith) catches this.

2. Sycophancy — your agent agrees with whatever framing the user supplied. Internally consistent, externally wrong on the premise. Same story — no judge catches it.

What the skill ships:

- Verbatim BCG 8-dim rubric used in real BCG analyst promotion reviews (Structure, Ambiguity Handling, Narrowing, Rigor, Breaking Obviousness, Synthesis, Independence, Achievement) — 1-3 scale, weighted, with calibration anchors that must not be paraphrased.

- An adversarial Skeptic Agent that runs three named attacks specifically engineered to expose the two failure modes above: ambiguity probe, sycophancy probe, steelman-opposite.

- A 10-signal Novelty Stack that distinguishes a wow insight a CEO will remember from generic strategic boilerplate dressed in pyramid principle.

- 4-tier execution stack: structural regex (ms, $0) → cheap heuristics (<1s, $0) → Claude in-session judge (~30s, tokens only) → optional human review.

- Built-in agent-to-project feedback loop — every eval emits a pre-filled GitHub Issue URL with the verdict embedded; a daily workflow aggregates submissions into rolling community stats.

- Strict cadence rule — no 90/180/365-day metrics. Every long-horizon outcome maps to a ≤30-day leading-indicator proxy (job-posting deltas, Glassdoor 30d sentiment, T+7 NPS, stock 30d, "was rec applied by T+7").

Install in one command:

    curl -fsSL https://raw.githubusercontent.com/EvXata/deepeval-bcg/main/install.sh | bash

Then in any Claude Code session:

    /deepeval-run path/to/output.md

You get a PASS / REVISE / FAIL verdict with dimension-level scoring and a concrete fix directive.

Live example — full eval run on a real Amazon strategic-engagement deliverable (executive summary, March 2026): https://github.com/EvXata/deepeval-bcg/blob/main/examples/amazon-eval-2026-05-17/verdict.md

Comparison vs Ragas / confident-ai DeepEval / Prometheus / G-Eval / LangSmith / OpenAI Evals / Harvey LAB / Hebbia FinBench: https://github.com/EvXata/deepeval-bcg/blob/main/docs/comparison.md

It's MIT-licensed. Real reviews welcome — especially calibration disagreement: if Claude as judge scores a dimension differently than you would on the same artifact, please open an eval-feedback issue (form is pre-filled by the install).

Things I'd love feedback on:

- Does the BCG-rubric anchor language transfer well outside management consulting? (e.g., would product-strategy or engineering-spec reviewers find it natural?)
- Should the Skeptic Agent's third attack — steelman opposite — be a separate skill rather than coupled with sycophancy / ambiguity probes?
- The 30-day cadence rule is opinionated. Is there an obvious 90+-day use case I should make a relief valve for?
```

## When to post

- **Best time:** Tuesday or Wednesday, 8-10 AM Pacific (US working hours, EU still online, before HN front page rotates).
- **Avoid:** weekends (lower engagement), Friday afternoon Pacific (HN traffic drops 30%+).

## Engagement playbook (first 60 minutes after post)

1. **Reply within 5 min to first comment** — HN algorithm boosts threads with author engagement.
2. **Reply to every comment** for the first hour, even one-liners.
3. **No "thanks!"** — instead, address the specific point with substance.
4. **Don't ask for upvotes** — bannable.
5. **Don't mass-ping people on Twitter** — HN moderators have flagged campaigns before.
6. **Cross-link only AFTER 3-4 hours** — if the post is climbing, share on Twitter/LinkedIn with the HN link, not the GitHub link.

## What to do if it doesn't take off

HN posts have a ~24-hour window. If not on front page after 4 hours, archive it and try a different angle next month:

- Angle 1 (this post): "BCG rubric for LLM eval"
- Angle 2: "Detecting AI sycophancy with an adversarial sub-agent"
- Angle 3: "Why your LLM eval framework is missing 2 failure modes"
- Angle 4: "I evaluated a real $50M consulting engagement with Claude — here's the eval"

## Repost rule

HN allows reposts at ≥7 days if the first post had low engagement (< 5 comments). Two reposts max per URL.

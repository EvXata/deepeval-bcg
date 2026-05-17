# Awesome-* list PR drafts — ready to submit

Each section below is a ready-to-paste PR for an existing `awesome-*` curated list. To submit, fork the target repo, add the line to its README in the right alphabetical / topical place, commit, open PR with the body provided.

---

## 1. `langgenius/awesome-claude` — Awesome Claude

**Target file:** [`README.md`](https://github.com/langgenius/awesome-claude)

**Section:** "Skills" or "Evaluation"

**Line to add (alphabetical):**

```markdown
- [deepeval-bcg](https://github.com/EvXata/deepeval-bcg) — Anthropic skill that scores LLM agent outputs against a verbatim BCG analyst-promotion rubric. Adversarial Skeptic Agent for sycophancy + silent-ambiguity detection. 10-signal Novelty Stack. Claude-native, no API keys.
```

**PR title:**

```
Add deepeval-bcg — BCG-rubric LLM eval Anthropic skill
```

**PR body:**

```
Adds [deepeval-bcg](https://github.com/EvXata/deepeval-bcg), an Anthropic skill for evaluating LLM agent outputs using a verbatim BCG analyst-promotion rubric.

Notable features that make it list-worthy:

- First (open-source) Anthropic skill specifically for LLM evaluation
- Adversarial Skeptic Agent for sycophancy + ambiguity-handling detection — two failure modes generic LLM judges miss
- 10-signal Novelty Stack to distinguish wow insight from RAG boilerplate
- Claude-native — no API keys, no vendor SDKs (works in any Claude Code session)
- One-command install: `curl ... | bash`

MIT licensed. Built on Anthropic's "Demystifying Evals" tier-stack pattern + Verga et al.'s PoLL methodology + the public BCG rubric.

Repo: https://github.com/EvXata/deepeval-bcg
Demo eval: https://github.com/EvXata/deepeval-bcg/blob/main/examples/amazon-eval-2026-05-17/verdict.md
```

---

## 2. `f/awesome-chatgpt-prompts` — won't fit (prompt list, not skill list). Skip.

---

## 3. `Hannibal046/Awesome-LLM` — Awesome LLM

**Target file:** [`README.md`](https://github.com/Hannibal046/Awesome-LLM)

**Section:** "LLM Evaluation" or "Tools / Frameworks → Evaluation"

**Line to add:**

```markdown
- [deepeval-bcg](https://github.com/EvXata/deepeval-bcg) — Verbatim BCG analyst-rubric LLM evaluation with adversarial Skeptic Agent for sycophancy detection and 10-signal Novelty Stack. Anthropic skill format. No API keys.
```

**PR title:**

```
Add deepeval-bcg under Evaluation section
```

**PR body:**

```
Adds [deepeval-bcg](https://github.com/EvXata/deepeval-bcg) to the LLM Evaluation section.

This is the first LLM eval framework to ship:
1. A verbatim BCG analyst-promotion rubric (the same calibration language used in MBB promotion reviews)
2. An adversarial Skeptic Agent that runs named attacks (ambiguity probe, sycophancy probe, steelman-opposite)
3. A 10-signal Novelty Stack distinguishing wow insight from generic boilerplate
4. A built-in GitHub-native feedback loop (eval runs emit pre-filled feedback URLs; daily workflow aggregates community stats)

Claude-native (no external API keys). MIT.

Repo: https://github.com/EvXata/deepeval-bcg
Comparison vs Ragas / DeepEval / Prometheus / G-Eval / LangSmith: https://github.com/EvXata/deepeval-bcg/blob/main/docs/comparison.md
```

---

## 4. `gomate-community/awesome-llm-judge` — Awesome LLM Judge

**Target file:** [`README.md`](https://github.com/gomate-community/awesome-llm-judge) (if exists; otherwise skip)

**Section:** "Frameworks" or "Tools"

**Line to add:**

```markdown
- [deepeval-bcg](https://github.com/EvXata/deepeval-bcg) — LLM-as-judge framework using verbatim BCG analyst rubric. Includes adversarial Skeptic Agent and 10-signal Novelty Stack. Claude-native.
```

---

## 5. `EthicalML/awesome-production-machine-learning` — Awesome Production ML

**Target file:** [`README.md`](https://github.com/EthicalML/awesome-production-machine-learning)

**Section:** "Model Lifecycle" → "Evaluation" or "LLMs"

**Line to add:**

```markdown
- [deepeval-bcg](https://github.com/EvXata/deepeval-bcg) - Production-ready LLM agent evaluation with BCG-grade rubric, adversarial Skeptic Agent, and 10-signal Novelty Stack. Anthropic skill format. No vendor API keys required.
```

---

## 6. `dair-ai/ML-Papers-of-the-Week` or similar — not a fit (papers, not tools).

---

## 7. `iAdityaEmpire/Awesome-AI-Tools` — Awesome AI Tools

**Target file:** [`README.md`](https://github.com/iAdityaEmpire/Awesome-AI-Tools)

**Section:** "Evaluation" or "Developer Tools"

**Line to add:**

```markdown
- [deepeval-bcg](https://github.com/EvXata/deepeval-bcg) — BCG-rubric LLM evaluation framework. Sycophancy + ambiguity detection. Claude-native, no API keys.
```

---

## 8. `kelvins/awesome-mlops` — Awesome MLOps

**Target file:** [`README.md`](https://github.com/kelvins/awesome-mlops)

**Section:** "Model Lifecycle" → "Model Evaluation"

**Line to add:**

```markdown
- [deepeval-bcg](https://github.com/EvXata/deepeval-bcg) - LLM agent output evaluation using verbatim BCG rubric. Adversarial Skeptic Agent for sycophancy detection.
```

---

## 9. `tensorchord/Awesome-LLMOps` — Awesome LLMOps

**Target file:** [`README.md`](https://github.com/tensorchord/Awesome-LLMOps)

**Section:** "Evaluation" or "Quality / Monitoring"

**Line to add:**

```markdown
- [deepeval-bcg](https://github.com/EvXata/deepeval-bcg) - BCG-calibrated LLM agent eval. Skeptic Agent for sycophancy / ambiguity. 10-signal Novelty Stack. No API keys.
```

---

## 10. Anthropic-specific lists

Search GitHub for "awesome-anthropic" and "awesome-claude-code" — these are emerging. As of writing, no clear leader, but submission targets to monitor:

- [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) (if exists)
- [travisvn/awesome-claude](https://github.com/travisvn/awesome-claude) (if exists)

---

## Submission workflow checklist

For each list above:

1. **Verify the repo still exists and is actively maintained** (last commit < 90 days).
2. **Fork** the target repo to your account.
3. **Find the right section** — read the README's `## Contents` table of contents. Don't put the entry in a random section.
4. **Preserve alphabetical / chronological order** if the existing list uses one.
5. **Match formatting exactly** — bullet style, em-dash vs colon, link style, description length.
6. **Commit message:** `Add deepeval-bcg under {SECTION}`
7. **Open PR** with body from above.
8. **Be patient** — awesome-list maintainers often take 2-4 weeks to merge.
9. **Don't push for merge** — annoying maintainers gets PRs ignored or closed.

---

## Other discovery surfaces (non-awesome)

Beyond awesome-* lists:

- **r/LocalLLaMA** — high-quality LLM-eval discussion. Show-and-tell post when stars > 100.
- **r/MachineLearning** — "[P] Project" tag, weekly thread. Higher bar; needs polished demo.
- **r/Anthropic** — relevant audience but smaller community.
- **Twitter / X** — tag @AnthropicAI, @AnthropicSkills. Best with a 60-second demo video.
- **LinkedIn** — strategy / consulting audience here. Higher conversion to enterprise interest.
- **Anthropic Discord** — `#community-showcase` channel.
- **Product Hunt** — submit after HN, gives a second discovery wave 24-48h later.
- **Hacker News Daily / Hacker Newsletter** — featured posts get follow-on traffic.
- **Indie Hackers** — submit as "Show IH" if monetization model emerges.
- **Dev.to / Hashnode** — long-form launch posts.

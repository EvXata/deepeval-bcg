# CLAUDE.md — DeepEval BCG project

## What this repo is

A standalone Anthropic skill (`deepeval`) that scores LLM-generated
strategic content against a BCG-calibrated 8-dimension rubric. Claude is
the only judge — no external API calls.

## Key architectural rule

**No external LLM SDK calls.** When Tier 2 (the LLM judge) needs to run,
the orchestrator prepares a structured prompt and writes it to a file.
Claude (the runtime in this session) reads the prompt, applies the
rubric, and emits the JSON verdict inline. No `anthropic.messages.create`,
no `openai.chat.completions.create`, no `genai.generate_content`.

## Skill commands

When the user types one of these, follow the workflow in
`.claude/skills/deepeval/SKILL.md`:

| Command | What to do |
|---|---|
| `/deepeval-init` | Walk user through setup |
| `/deepeval-run <artifact>` | Full T0+T1+T2 stack on one artifact |
| `/deepeval-gate <gate> <engagement>` | Gate-level aggregation |
| `/deepeval-amazon` | Demo eval on `bcg-team/research/amazon---27.03.2026/` |
| `/deepeval-novelty <artifact>` | Run only novelty stack |
| `/deepeval-skeptic <artifact>` | Run only Skeptic Agent attacks |

## Tier execution pattern

1. Run `scripts/eval_tier0.py` via Bash — deterministic, returns JSON
2. Run `scripts/eval_tier1.py` via Bash — heuristic, returns JSON
3. Run `scripts/prepare_judge_prompt.py` to compose the T2 prompt
4. **Claude (you) reads the prompt + artifact + upstream context**
5. **Claude emits the JSON verdict directly into output file** — no SDK call
6. Optionally run Skeptic + Novelty in the same pattern

## Style

- Concise. Each Tier outputs JSON. Compose into a final verdict markdown.
- Russian for user-facing chat; English for code, configs, file content.
- BCG rubric anchors must be used VERBATIM — never paraphrased.

## Cadence rule

Hard rule: no eval bucket exceeds 30 days. If user asks for 90/180/365-day
metrics, redirect them to the leading-indicator proxies in
`.claude/skills/deepeval/references/cadence-day-week-30day.md`.

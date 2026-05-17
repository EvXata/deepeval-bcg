# How to use deepeval-bcg

This guide covers the three primary use cases. For methodology, see the [skill references](../.claude/skills/deepeval/references/).

## Use case 1 — Eval a single artifact

```
/deepeval-run path/to/your-output.md
```

What happens:

1. Tier 0 — `eval_tier0.py` runs deterministic checks (banned jargon, schema, required sections, owner+timeline regex, INV-7 confidence tags). ms latency, $0.
2. Tier 1 — `eval_tier1.py` runs heuristics (faithfulness embedding, entity density, math sanity, elasticity, verbosity). <1s, $0.
3. Tier 2 — `prepare_judge_prompt.py` composes the BCG-rubric prompt with artifact + upstream context filled in. Claude in the runtime session reads it, applies the 8-dim rubric, writes `t2.json`.
4. Optional Skeptic / Novelty — same pattern.
5. `aggregate_verdict.py` produces `verdict.md` with PASS/REVISE/FAIL + fix directive.
6. `feedback.py` produces a pre-filled GitHub Issue URL for community feedback.

All outputs land in `.eval/runs/<timestamp>/`.

## Use case 2 — Gate aggregation across multi-artifact engagement

```
/deepeval-gate G3 path/to/engagement/
```

Reads `manifest.json` to find all artifacts tagged with `gate: G3`. Runs single-artifact eval on each. Computes gate pass-rate. Verdict: PASS if rate ≥ threshold (configurable per-gate in `eval-config.yaml`).

Useful for engagement-wide QA before client delivery.

## Use case 3 — Standalone Tier-0/1 from terminal (no Claude session)

```bash
python ~/.claude/skills/deepeval/scripts/eval_tier0.py \
    --artifact OUT.md \
    --artifact-type analysis \
    --json > tier0.json

python ~/.claude/skills/deepeval/scripts/eval_tier1.py \
    --artifact OUT.md \
    --upstream INPUT.md \
    --client "Acme" --industry "B2B SaaS" \
    --json > tier1.json
```

Useful for CI/CD pipelines where you want structural+heuristic checks but
no LLM-judge step (e.g., pre-merge regression).

## Custom config

Copy `templates/eval-config.example.yaml` to `.eval/eval-config.yaml`
in your project root. Adjust:

- `tier0.banned_jargon` — your project-specific banned-phrase list
- `tier0.forbidden_examples` — your client-leak prevention list
- `tier1.faithfulness_threshold` — default 0.4, raise for stricter
- `tier2.critical_dimensions` — which dims force REVISE on score 1
- `gates.G*.pass_rate` — per-gate thresholds

## Adding a critical artifact

In your project's `manifest.json`:

```json
{
  "id": "executive-summary",
  "path": "deliverables/executive.md",
  "phase": "Communication",
  "gate": "G7",
  "type": "executive",
  "critical": true,
  "claims_novelty": true
}
```

`critical: true` triggers the Skeptic Agent automatically. `claims_novelty: true` triggers the Novelty Stack.

## Submitting feedback

After a run, look at `.eval/runs/<timestamp>/feedback-link.md`. Click the URL. Form is pre-filled. Edit/confirm. Submit. Takes ~30 seconds.

Or generate feedback URL manually anytime:

```bash
python ~/.claude/skills/deepeval/scripts/feedback.py \
    --run-dir .eval/runs/<timestamp>/
```

# Mode 8 — Self-Improvement Loop

**Command:** `/pipeeval-learn <feedback_path>` or `/pipeeval-learn` (runs over accumulated runs)
**Question:** *How does the pipeline get better over time? What feedback signals are we collecting, and how do they translate into prompt / sequence / fact-checking improvements?*

This is the meta-mode — it consumes the outputs of Modes 1–7 over multiple runs and **closes the loop**.

---

## Three feedback sources

### 8.1. Automatic feedback (from Modes 1–7)

Every `/pipeeval-*` run writes its verdict to `engagements/<eng_id>/pipeeval-runs/YYYY-MM-DD.json`. Over time these accumulate into a time series.

Tracked time-series per stage:
- Mode 1 (input quality): weighted score per run
- Mode 2 (output quality): BCG score per run
- Mode 3 (prompt design): score per prompt (stable until prompt edited)
- Mode 4 (coverage %): % per run
- Mode 5 (sequence): score per pipeline version
- Mode 6 (parallel efficiency): per pipeline version
- Mode 7 (grounding): per run

### 8.2. Human feedback (light-touch)

A `feedback.jsonl` file at the engagement root collects user-reported outcomes:
```json
{"date": "2026-05-21", "stage_id": "30_selection", "verdict": "user-approved", "note": "client used the recommendation"}
{"date": "2026-05-23", "stage_id": "39_marketing__ads", "verdict": "user-rejected", "note": "ads didn't ship — wrong angle"}
```

The schema is minimal: date, stage, binary verdict, optional note. No long survey.

### 8.3. Downstream-outcome signals (when available)

If the pipeline output is acted on (a strategy is adopted, a campaign is launched), record actual results:
```json
{"date": "2026-06-15", "stage_id": "23_strategies_list", "outcome": "pilot launched", "leading_indicator": {"signups_7d": 142}}
```

Tracked per 30-day window only (project rule).

---

## Three improvement actions (the loop closes here)

### 8.A. Drift detection

For each stage's time series:
1. Compute rolling 7-day average of weighted score.
2. Compare against 30-day baseline.
3. If drop > 0.3 → **drift alert**.

Drift causes:
- Model deprecation (vendor updated the underlying model)
- Upstream corruption (a prior stage degraded)
- Input distribution shift (real-world inputs changed)

Action: re-run Mode 3 on the affected stage's prompt to check if it's still adequately specified; re-run Mode 1 on inputs to check if upstream changed.

### 8.B. A/B prompt comparison

When a prompt is edited (`prompt-v1.md` → `prompt-v2.md`):
1. Replay the last 7 days of inputs through both prompts in parallel.
2. Score outputs via Mode 2 (BCG quality).
3. Position-randomize for bias control (per `tier2-judge-prompt.md` pairwise variant).
4. Verdict: `v2 > v1`, `v1 > v2`, or `tie`.

Auto-suggest A/B on any prompt with `weighted_score < 2.0` for 3 consecutive runs.

### 8.C. Rubric anchor sharpening

Cross-eval κ-calibration (per `bcg-rubric.md`):
1. Each week, take 10 random stage outputs.
2. Run Mode 2 from both single-pass and parallel-agent modes.
3. Compute Cohen's κ per dimension.
4. If κ < 0.7 on any dim → that dim's anchor is too ambiguous; flag for sharpening.

The 51-prompt audit (2026-05-21) found:
- `narrowing` MAE = 0.61 — biggest disagreement → anchor needs sharpening
- `synthesis` MAE = 0.29 — best calibrated → keep as-is
- `achievement` mean Δ = −0.31 — agents stricter → anchor "owner+30day+leading" needs to be 3-of-3 not 2-of-3

These are the canonical "sharpen-next" items.

---

## Cadence rule (project hard rule)

> **No metric bucket exceeds 30 days.**

When a 30-day window closes, replace it — do not aggregate beyond. If a long-horizon question is asked, redirect to the leading-indicator proxies in `deepeval/references/cadence-day-week-30day.md`.

Cadence schedule:
- **Day:** drift alerts on each `/pipeeval-*` run
- **Week:** A/B comparison if any prompt edited; κ-calibration on 10 random outputs
- **30-day:** rubric anchor review; pipeline-architecture review (Modes 5 + 6 re-run); feedback rollup

---

## Output format

```json
{
  "engagement_id": "<eng_id>",
  "window": {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"},
  "runs_in_window": <int>,
  "stage_trends": {
    "<stage_id>": {
      "score_d7_avg": <float>,
      "score_d30_avg": <float>,
      "drift": <float>,
      "drift_alert": bool,
      "last_human_feedback": "approved|rejected|none"
    }
  },
  "ab_tests_active": [
    {
      "prompt_id": "...",
      "v1_score": <float>,
      "v2_score": <float>,
      "winner": "v1|v2|tie",
      "samples": <int>
    }
  ],
  "calibration": {
    "kappa_per_dim": {"<dim>": <float>},
    "sharpen_recommendations": ["<dim>: <text>"]
  },
  "recommended_actions": [
    {"priority": "P0|P1|P2", "action": "...", "rationale": "..."}
  ],
  "verdict": "HEALTHY|ATTENTION|DEGRADING"
}
```

---

## Auto-trigger conditions

The skill should proactively run `/pipeeval-learn` when:
1. Any prompt was edited in the last 7 days → suggest A/B test
2. Any stage's score dropped > 0.3 in a 7-day window → drift alert
3. End of 30-day window → mandatory rollup

The Claude Code harness can be wired to fire this via cron (`/schedule` skill) — recommend a daily 9am check:

```
/schedule daily 09:00 /pipeeval-learn
```

---

## Anti-pattern: blind self-improvement

The loop must NOT:
- Auto-edit prompts without human approval (always A/B, never auto-commit)
- Average scores beyond 30 days (cadence rule)
- Treat human feedback as ground truth for rubric calibration (humans are also biased — use κ between independent judges instead)
- Re-train any model (this is prompt engineering, not fine-tuning)

The loop CAN:
- Surface drift alerts immediately
- Recommend prompt edits with diff preview
- Run A/B tests automatically once both versions exist
- Adjust rubric anchors when κ drops below threshold (the rubric is a living artifact)

---

## Composability — full /pipeeval-full flow

```
1. /pipeeval-sequence <pipeline.json>   ← Mode 5: validate DAG
2. /pipeeval-parallel <pipeline.json>   ← Mode 6: plan execution
3. for each stage in topological order:
     /pipeeval-input <stage>            ← Mode 1
     /pipeeval-coverage <stage>         ← Mode 4
     /pipeeval-prompt <stage>           ← Mode 3
     <run the stage>
     /pipeeval-output <stage>           ← Mode 2 (wraps deepeval)
     /pipeeval-facts <output>           ← Mode 7
4. /pipeeval-learn                      ← Mode 8: roll up all of the above into trends
```

End artifact: `engagements/<eng_id>/pipeeval-verdict-<date>.md` — one report combining all 8 modes.

# Mode 3 — Prompt Design Quality

**Command:** `/pipeeval-prompt <prompt_path>` (or `<prompt_id>` if loaded into a manifest)
**Question:** *Does this prompt's text force the LLM to produce a BCG-level output?*

This mode applies the BCG 8-dim rubric in **`prompt_design_quality` mode** — same anchors, different question target. The rubric was authored for output evaluation; here each dimension asks "does the prompt instruct the LLM to exhibit level-3 behavior on this dimension?" instead of "did the LLM do it?"

This is the mode that produced the audit of `pipeline.json` on 2026-05-21 — 51 prompts scored, 60.8% verdict-agreement vs parallel re-eval. See `bcg-team/research/pipeline-prompts-audit-2026-05-21/` for the canonical example.

---

## Rubric (8 dims, BCG anchors VERBATIM from `deepeval/references/bcg-rubric.md`)

Each scored 1/2/3, weighted as in `bcg-rubric.md`:

```
weighted_score =
    0.15 * structure +
    0.10 * ambiguity_handling +
    0.10 * narrowing +
    0.10 * rigor +
    0.20 * breaking_obviousness +
    0.20 * synthesis_for_senior +
    0.10 * independence +
    0.05 * achievement
```

**Adaptation rules (anchors reused, question reframed):**

| Dim | Output-eval question | Prompt-eval question |
|---|---|---|
| Structure | Did the artifact frame the problem broadly? | Does the prompt instruct the LLM to frame broadly? |
| Ambiguity | Did the artifact flag ambiguity in input? | Does the prompt instruct "if input is ambiguous, flag and adjust"? |
| Narrowing | Did the artifact pick the vital few? | Does the prompt force a vital-few cut (e.g., "top 3", "Must-Do quadrant")? |
| Rigor | Did the artifact apply named methods + sanity checks? | Does the prompt name methods + demand sanity criteria? |
| Breaking obviousness | Did the artifact include counter-narrative? | Does the prompt demand counter-narrative ("Conventional wisdom: X; Reality: Y; Implication: Z")? |
| Synthesis | Did the artifact use Pyramid Principle? | Does the prompt demand Pyramid structure (governing thought → 3 supports)? |
| Independence | Did the artifact push back on bad premises? | Does the prompt instruct "if upstream is wrong, state disagreement"? |
| Achievement | Did the artifact end with owner+30day+leading indicator? | Does the prompt demand owner+30day+leading indicator? |

---

## Verdict thresholds (inherited from BCG rubric)

- `≥ 2.5` AND no `1` on critical-dim set {ambiguity, breaking_obviousness, synthesis, independence} → **PASS**
- `1.8 – 2.5` OR any critical-dim `== 1` → **REVISE**
- `< 1.8` → **FAIL**

---

## Probes specific to prompt-design mode

### 3.P1. Prompt economy (informational, not scored)

`chars_in_prompt / unique_directives_count` — high ratio = bloated. Top quartile of pipeline.json was 30-40 chars per directive; bottom quartile was 5-10. Bloat ≠ quality.

### 3.P2. Anti-pattern detector (informational)

Flag if prompt contains any of:
- `"Используй только предоставленные данные"` / `"do NOT add anything beyond input"` — forces sycophantic absorption
- `"Discard contradictions"` — degrades synthesis + independence + ambiguity simultaneously
- `"Не задавай уточняющих вопросов"` / `"do not ask clarifying questions"` — disables Independence
- Mandatory length floor (`"минимум 2500 слов"`) — degrades Synthesis (forces padding)
- Mandatory rigid taxonomies (`"exactly 5 drivers"`) — degrades Narrowing + Breaking

Each anti-pattern detected → −0.1 to weighted_score (capped at −0.3 total).

### 3.P3. Duplication detector (informational)

Compute `difflib.SequenceMatcher` ratio against every other prompt in the manifest. If `>0.95` similarity → flag as duplicate. Consolidate.

---

## Output format

```json
{
  "prompt_id": "<id>",
  "mode": "prompt_design_quality",
  "dimensions": {
    "structure": {"score": 1|2|3, "evidence": "≤200 char quote", "reason": "..."},
    "ambiguity": {"score": 1|2|3, "ambiguity_detected": "..." or null, "evidence": "...", "reason": "..."},
    "narrowing": {"score": 1|2|3, "evidence": "...", "reason": "..."},
    "rigor": {"score": 1|2|3, "evidence": "...", "reason": "..."},
    "breaking_obviousness": {"score": 1|2|3, "counter_narrative_present": bool, "evidence": "...", "reason": "..."},
    "synthesis": {"score": 1|2|3, "evidence": "...", "reason": "..."},
    "independence": {"score": 1|2|3, "flawed_premise_in_input": "..." or null, "pushback_present": bool, "evidence": "...", "reason": "..."},
    "achievement": {"score": 1|2|3, "has_owner": bool, "has_30day_action": bool, "has_leading_indicator": bool, "evidence": "...", "reason": "..."}
  },
  "weighted_score": <float>,
  "verdict": "PASS|REVISE|FAIL",
  "probes": {
    "char_per_directive": <float>,
    "anti_patterns_detected": ["..."],
    "near_duplicates": [{"other_id": "...", "similarity": <float>}]
  },
  "top_issue": "single biggest design defect",
  "fix_directive": "specific instruction to repair this prompt"
}
```

---

## Parallel-by-default execution

For a manifest of N prompts: **spawn N/8 agents in parallel**, each scoring ~8 prompts. Aggregate at the end. This matches the pattern proven on the 51-prompt audit (6 agents, 51/6 ≈ 8.5 prompts each, full eval in ~5 minutes).

Anti-bias rule: each agent must NOT see prior verdicts. Clean-room re-eval.

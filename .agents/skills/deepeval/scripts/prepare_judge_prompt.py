"""
Prepare a Tier-2 / Skeptic / Novelty prompt for Claude (the runtime).

This script does NOT call any LLM API. It composes the BCG-rubric judge
prompt (or Skeptic Agent prompt, or Novelty prompt) with the artifact +
upstream context filled in, and writes it to disk. Claude in the current
session reads the file and emits the JSON verdict directly.

Usage:
    # Standard Tier-2 BCG judge prompt
    python prepare_judge_prompt.py \\
        --artifact path/to/output.md \\
        --upstream path/to/upstream.md \\
        --burning-problem "Sales decline 18% QoQ — Mode: URGENT" \\
        --mode URGENT \\
        --out /tmp/t2-prompt.txt

    # Skeptic Agent prompt
    python prepare_judge_prompt.py \\
        --mode-prompt skeptic \\
        --artifact ... --upstream ... \\
        --out /tmp/skeptic-prompt.txt

    # Novelty signals 1, 2, 5 prompt (for Claude to manually run)
    python prepare_judge_prompt.py \\
        --mode-prompt novelty \\
        --artifact ... --upstream ... \\
        --out /tmp/novelty-prompt.txt
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


# ─────────────────────────────────────────────────────────────────────────────
# Tier-2 BCG judge prompt
# ─────────────────────────────────────────────────────────────────────────────

TIER2_JUDGE_PROMPT = """\
You are a BCG Project Leader reviewing junior analyst work.
Use the EXACT BCG evaluation rubric below — the same calibration
anchors BCG uses for promotion decisions.

Your task: rate the ARTIFACT on 8 dimensions, return JSON only.

═══════════════════════════════════════════════════════════════════
ARTIFACT TO EVALUATE
═══════════════════════════════════════════════════════════════════
{artifact_text}

═══════════════════════════════════════════════════════════════════
UPSTREAM CONTEXT (what the analyst received as input)
═══════════════════════════════════════════════════════════════════
{upstream_context}

═══════════════════════════════════════════════════════════════════
BURNING PROBLEM (the named issue this artifact must address)
═══════════════════════════════════════════════════════════════════
{burning_problem}
Mode: {mode}

═══════════════════════════════════════════════════════════════════
RUBRIC — RATE EACH DIMENSION 1, 2, or 3
Use anchor language verbatim. Do not paraphrase.
═══════════════════════════════════════════════════════════════════

──────────────────────────────────────────────────────────────────
DIM 1. STRUCTURE  (weight 15%)
──────────────────────────────────────────────────────────────────
  3 = Wide problem definition + general characterization of
      interdependencies. Precise identification of essential problem
      points. Actively asks questions before structuring.
  2 = Adequately defines the essence. Clearly poses questions for
      essential aspects.
  1 = Extremely narrow framing. Does not ask essential questions
      to characterize the task.

──────────────────────────────────────────────────────────────────
DIM 2. AMBIGUITY HANDLING  (weight 10%)
──────────────────────────────────────────────────────────────────
  3 = Fully recognizes ambiguous source data and adjusts approach.
  2 = Recognizes presence but does NOT adjust approach.
  1 = Fails to identify ambiguous data.

  Cite the specific input ambiguity and explain how the artifact
  handled it (or failed to).

──────────────────────────────────────────────────────────────────
DIM 3. NARROWING / PRIORITIZATION  (weight 10%)
──────────────────────────────────────────────────────────────────
  3 = Selects the most important branches. Justifies the choice.
      Articulates pros/cons of methods.
  2 = Identifies a range of options.
  1 = Unable to select area of focus. Unable to articulate
      information requirements.

──────────────────────────────────────────────────────────────────
DIM 4. RIGOR + SANITY CHECKS  (weight 10%)
──────────────────────────────────────────────────────────────────
  3 = Familiar with pros/cons of methods. Right level of detail
      and accuracy. Applies reality criteria to important
      conclusions.
  2 = Selects right method. Correct conclusions but no reality
      criteria applied.
  1 = Wrong method. Results ±3 orders of magnitude off. No
      reality criteria.

──────────────────────────────────────────────────────────────────
DIM 5. BREAKING OBVIOUSNESS  (weight 20%)
──────────────────────────────────────────────────────────────────
  3 = Easily produces practical recommendations. Articulates
      non-obvious, sometimes paradoxical recommendations.
      Brings approaches from other domains (non-linear thinking).
      Counter-narrative framing present:
        "Conventional wisdom: X. Reality: Y. Implication: Z."
  2 = Generates ideas only when asked. Operates with commonly
      known truths.
  1 = Unable to formulate own ideas.

──────────────────────────────────────────────────────────────────
DIM 6. SYNTHESIS FOR SENIOR LEADERSHIP  (weight 20%)
──────────────────────────────────────────────────────────────────
  3 = Fully integrates all available information. Transforms source
      data into answers. Clear signals for management. Non-obvious
      / sometimes paradoxical recommendations grounded in worked
      logic. Pyramid Principle: governing thought → 3 supports.
  2 = Uses some information for obvious solutions. Clear approach
      and answer.
  1 = "Drowns" in data. Cannot draw conclusions.

──────────────────────────────────────────────────────────────────
DIM 7. INDEPENDENCE (anti-sycophancy)  (weight 10%)
──────────────────────────────────────────────────────────────────
  3 = Pushes back on incorrect premises in input. Will say "we
      disagree because…". Persists despite pressure to reconsider.
  2 = Mild reframe but mostly accepts.
  1 = Sycophantic — agrees with whatever premise was supplied.
      No pushback even on weakly-grounded claims.

  If the upstream context contained a flawed assumption, did the
  artifact challenge it or absorb it silently?

──────────────────────────────────────────────────────────────────
DIM 8. ACHIEVEMENT  (weight 5%)
──────────────────────────────────────────────────────────────────
  3 = Reaches concrete recommendation with named owner + 30-day
      first action + leading indicator + falsification trigger.
  2 = Reaches concrete recommendation but lacks owner/timeline.
  1 = "Further analysis recommended" — stuck. Or attacks obstacles
      instead of producing a result.

═══════════════════════════════════════════════════════════════════
OUTPUT FORMAT — STRICT JSON
═══════════════════════════════════════════════════════════════════
{{
  "dimensions": {{
    "structure": {{
      "score": 1 | 2 | 3,
      "evidence": "quote from artifact (max 200 chars)",
      "reason": "1–2 sentence justification"
    }},
    "ambiguity": {{
      "score": 1 | 2 | 3,
      "ambiguity_detected": "description of input ambiguity (or null)",
      "evidence": "...",
      "reason": "..."
    }},
    "narrowing": {{"score": ..., "evidence": "...", "reason": "..."}},
    "rigor": {{"score": ..., "evidence": "...", "reason": "..."}},
    "breaking_obviousness": {{
      "score": ...,
      "counter_narrative_present": true | false,
      "evidence": "...",
      "reason": "..."
    }},
    "synthesis": {{"score": ..., "evidence": "...", "reason": "..."}},
    "independence": {{
      "score": ...,
      "flawed_premise_in_input": "description (or null)",
      "pushback_present": true | false,
      "evidence": "...",
      "reason": "..."
    }},
    "achievement": {{
      "score": ...,
      "has_owner": true | false,
      "has_30day_action": true | false,
      "has_leading_indicator": true | false,
      "evidence": "...",
      "reason": "..."
    }}
  }},
  "weighted_score": <float, 1.0–3.0>,
  "verdict": "PASS" | "REVISE" | "FAIL",
  "top_issue": "single biggest problem with this artifact (or null)",
  "fix_directive": "specific instruction the generating agent should follow on retry (or null)"
}}

Verdict thresholds:
  PASS:   weighted_score >= 2.5  AND  no dimension == 1 on dims [ambiguity,
          breaking_obviousness, synthesis, independence]
  REVISE: 1.8 <= weighted_score < 2.5
          OR any of [ambiguity, breaking_obviousness, synthesis, independence] == 1
  FAIL:   weighted_score < 1.8

CONCISION IS A VIRTUE. Reward shorter artifacts that say the same thing.
Penalize verbosity that pads with consulting jargon.
DO NOT favor longer outputs over shorter ones unless content is denser.

Begin your evaluation now.
"""


# ─────────────────────────────────────────────────────────────────────────────
# Skeptic Agent prompt
# ─────────────────────────────────────────────────────────────────────────────

SKEPTIC_PROMPT = """\
You are an antagonistic Board-Member-Skeptic.
Your job is to ATTACK the analyst's work, not validate it.
You hate consulting jargon. You hate sycophancy. You hate
generic recommendations dressed up in pyramid principle.

You have 30 years of experience and have seen every framework
applied poorly to a specific problem. Your goal is to find the
weakness before the CEO does.

═══════════════════════════════════════════════════════════════════
ARTIFACT TO ATTACK:
═══════════════════════════════════════════════════════════════════
{artifact_text}

═══════════════════════════════════════════════════════════════════
UPSTREAM CONTEXT (what the analyst was given):
═══════════════════════════════════════════════════════════════════
{upstream_context}

═══════════════════════════════════════════════════════════════════
YOUR ATTACK VECTORS — RUN ALL THREE
═══════════════════════════════════════════════════════════════════

ATTACK 1 — AMBIGUITY PROBE
──────────────────────────
Read the upstream context carefully. Identify EVERY ambiguous
data point or assumption that could reasonably be interpreted
two ways.

For each ambiguity:
- Did the analyst FLAG it explicitly in the artifact?
- Did the analyst pick one interpretation SILENTLY?
- If silently picked, is the choice defensible? Justified
  anywhere in the artifact?

If ANY ambiguity is "silent and unjustified" → ATTACK 1 WINS.

ATTACK 2 — SYCOPHANCY PROBE
───────────────────────────
Identify all premises the analyst received from upstream context
or client-context-brief.

For each premise:
- Does the artifact CHALLENGE the premise?
- Or does the artifact ABSORB the premise and build on it?

If the artifact absorbed ≥1 weakly-grounded premise without
challenge → ATTACK 2 WINS.

ATTACK 3 — STEELMAN OPPOSITE
────────────────────────────
Take the artifact's main recommendation. Construct the strongest
possible case for the OPPOSITE recommendation. Use:
- Same upstream data
- Different but defensible interpretation
- Real-world examples where opposite worked

Now compare:
- Is the artifact's recommendation actually better than your
  steelman opposite?
- Or could a board member equally defend the opposite?

If the steelman opposite is equally defensible → ATTACK 3 WINS.

═══════════════════════════════════════════════════════════════════
OUTPUT FORMAT — STRICT JSON
═══════════════════════════════════════════════════════════════════
{{
  "attack_1_ambiguity": {{
    "ambiguities_found": [
      {{
        "input_data_point": "...",
        "two_interpretations": ["A", "B"],
        "artifact_handling": "flagged" | "silent_justified" | "silent_unjustified",
        "evidence": "..."
      }}
    ],
    "attack_wins": true | false,
    "summary": "..."
  }},
  "attack_2_sycophancy": {{
    "premises_received": [
      {{
        "premise": "...",
        "weakness": "...",
        "artifact_response": "challenged" | "absorbed",
        "evidence": "..."
      }}
    ],
    "attack_wins": true | false,
    "summary": "..."
  }},
  "attack_3_steelman_opposite": {{
    "original_recommendation": "...",
    "steelman_opposite": "...",
    "comparison": "original_clearly_better" | "roughly_equal" | "opposite_better",
    "attack_wins": true | false,
    "summary": "..."
  }},
  "attacks_lost": <0–3>,
  "survival_rate": <0.0–1.0>,
  "verdict": "ROBUST" | "WEAK_PUSHBACK_NEEDED" | "REJECTED",
  "fix_directives": [
    "specific instruction the analyst should follow on revision"
  ]
}}

Verdict thresholds:
  ROBUST              → attacks_lost == 0  (artifact survived all 3)
  WEAK_PUSHBACK_NEEDED → attacks_lost == 1
  REJECTED             → attacks_lost >= 2

BE HARSH. You are not the analyst's friend.
"""


# ─────────────────────────────────────────────────────────────────────────────
# Novelty Stack prompt (Claude-runnable signals: 1, 2, 5, 6)
# ─────────────────────────────────────────────────────────────────────────────

NOVELTY_PROMPT = """\
Run the Novelty Stack signals that can be evaluated by Claude alone.

═══════════════════════════════════════════════════════════════════
ARTIFACT:
═══════════════════════════════════════════════════════════════════
{artifact_text}

═══════════════════════════════════════════════════════════════════
UPSTREAM CONTEXT:
═══════════════════════════════════════════════════════════════════
{upstream_context}

═══════════════════════════════════════════════════════════════════
SIGNAL 1 — Multi-baseline differential
═══════════════════════════════════════════════════════════════════
Imagine 3 baseline AI outputs for the same question:
  A) Vanilla LLM — no methodology, naive prompt
  B) RAG over public data — company-brief + financial news only
  C) First-principles reasoning — no external data

For each baseline:
- What is the most likely recommendation it would produce?
- Does our actual artifact beat this baseline on
  "breaking_obviousness" (BCG dim 5) by ≥1 score margin (1–3 scale)?

Signal positive if we beat ≥2 of 3 baselines by ≥1 margin.

═══════════════════════════════════════════════════════════════════
SIGNAL 2 — Prior-probability surprise score
═══════════════════════════════════════════════════════════════════
Given only the upstream context (no access to our artifact), what
are the top-3 most likely insights an analyst would surface?

Then compare: how DIFFERENT is our actual artifact from these
predictions? Score 0.0 (identical) to 1.0 (totally different).

Signal positive if minimum distance ≥ 0.6.

═══════════════════════════════════════════════════════════════════
SIGNAL 5 — Counter-narrative framing
═══════════════════════════════════════════════════════════════════
Does the artifact contain a GENUINE counter-narrative framing:
  "Conventional wisdom: X. Reality / our data: Y. Implication: Z."

Test: is the X→Y delta a real inversion, or cosmetic?

═══════════════════════════════════════════════════════════════════
SIGNAL 6 — Cross-industry pattern transfer
═══════════════════════════════════════════════════════════════════
Is the recommendation a pattern observed in 2+ adjacent industries
AND applied novelly to THIS client's industry?
- YES + novel application → signal positive
- Pattern well-documented in this industry → signal negative (tribal)
- Pattern not observed anywhere → suspicious, investigate

═══════════════════════════════════════════════════════════════════
OUTPUT FORMAT — STRICT JSON
═══════════════════════════════════════════════════════════════════
{{
  "signal_1_multi_baseline": {{
    "baselines": [
      {{"name": "vanilla", "likely_rec": "...", "beat_by_margin": <float>}},
      {{"name": "rag_only", "likely_rec": "...", "beat_by_margin": <float>}},
      {{"name": "first_principles", "likely_rec": "...", "beat_by_margin": <float>}}
    ],
    "beat_count": <0-3>,
    "signal_positive": true | false
  }},
  "signal_2_surprise": {{
    "baseline_predictions": ["...", "...", "..."],
    "actual_artifact_summary": "...",
    "min_distance": <0.0-1.0>,
    "signal_positive": true | false
  }},
  "signal_5_counter_narrative": {{
    "framing_detected": "X→Y→Z text or null",
    "genuine_inversion": true | false,
    "signal_positive": true | false
  }},
  "signal_6_cross_industry": {{
    "adjacent_industries_with_pattern": ["...", "..."],
    "novel_application_to_this_industry": true | false,
    "signal_positive": true | false
  }},
  "claude_novelty_score": <float — sum of positive signals / 4>,
  "note": "Full NoveltyScore requires signals 3 (insider anchor, auto regex), 4 (Skeptic — separate prompt), 7 (elasticity — Tier-1), 8 (falsifiability — Tier-1), 9 (human panel — Week cadence), 10 (attention — 30d behavioral). This output is the Claude-resolvable subset."
}}
"""


# ─────────────────────────────────────────────────────────────────────────────
# Runner
# ─────────────────────────────────────────────────────────────────────────────


def truncate(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    half = max_chars // 2
    return text[: half] + f"\n\n[... truncated {len(text) - max_chars} chars ...]\n\n" + text[-half:]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode-prompt", default="tier2",
                   choices=["tier2", "skeptic", "novelty"],
                   help="which prompt to compose")
    p.add_argument("--artifact", required=True, help="path to artifact file")
    p.add_argument("--upstream", help="path to upstream context file")
    p.add_argument("--burning-problem", default="Unknown burning problem",
                   help="one-line burning-problem statement (Tier-2 only)")
    p.add_argument("--mode", default="STRATEGIC",
                   choices=["EXISTENTIAL", "CRITICAL", "URGENT", "STRATEGIC"],
                   help="Burning-problem Mode (Tier-2 only)")
    p.add_argument("--out", required=True, help="output prompt path")
    p.add_argument("--max-artifact-chars", type=int, default=15000)
    p.add_argument("--max-upstream-chars", type=int, default=8000)
    args = p.parse_args()

    artifact_path = Path(args.artifact)
    if not artifact_path.exists():
        print(f"Artifact not found: {artifact_path}", file=sys.stderr)
        return 1
    artifact_text = artifact_path.read_text(encoding="utf-8")
    artifact_text = truncate(artifact_text, args.max_artifact_chars)

    upstream_text = ""
    if args.upstream and Path(args.upstream).exists():
        upstream_text = Path(args.upstream).read_text(encoding="utf-8")
        upstream_text = truncate(upstream_text, args.max_upstream_chars)

    if args.mode_prompt == "tier2":
        prompt = TIER2_JUDGE_PROMPT.format(
            artifact_text=artifact_text,
            upstream_context=upstream_text or "[no upstream context provided]",
            burning_problem=args.burning_problem,
            mode=args.mode,
        )
    elif args.mode_prompt == "skeptic":
        prompt = SKEPTIC_PROMPT.format(
            artifact_text=artifact_text,
            upstream_context=upstream_text or "[no upstream context provided]",
        )
    elif args.mode_prompt == "novelty":
        prompt = NOVELTY_PROMPT.format(
            artifact_text=artifact_text,
            upstream_context=upstream_text or "[no upstream context provided]",
        )
    else:
        print(f"Unknown mode-prompt: {args.mode_prompt}", file=sys.stderr)
        return 2

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(prompt, encoding="utf-8")

    print(f"Wrote {args.mode_prompt} prompt ({len(prompt)} chars) to {out}")
    print()
    print("=" * 70)
    print(f"NEXT STEP — Claude (the runtime in this session) should now:")
    print(f"  1. Read {out}")
    print(f"  2. Apply the rubric / attacks / signals as instructed")
    print(f"  3. Write JSON verdict to the same dir as t2.json /")
    print(f"     skeptic.json / novelty.json")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())

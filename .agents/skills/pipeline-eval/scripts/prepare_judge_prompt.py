#!/usr/bin/env python3
"""Compose a Claude-as-judge prompt for any of the 8 modes.

Reads:
- mode (1=input, 2=output, 3=prompt, 7=facts) — only these need Claude
- artifact path (the thing being scored)
- upstream context path (optional, for output/facts)
- the relevant reference file from `references/`

Writes:
- /tmp/pipeeval-prompt.txt — Claude reads this and emits JSON inline (no SDK call)
"""
import argparse
import json
from pathlib import Path

SKILL_ROOT = Path(__file__).parent.parent
REFS = SKILL_ROOT / "references"

MODE_REFS = {
    1: REFS / "1-input-quality.md",
    2: REFS / "2-output-quality.md",
    3: REFS / "3-prompt-design.md",
    7: REFS / "7-fact-grounding.md",
}

OUTPUT_FORMAT = (REFS / "output-format.md").read_text() if (REFS / "output-format.md").exists() else ""
BCG_RUBRIC_PATH = SKILL_ROOT.parent / "deepeval" / "references" / "bcg-rubric.md"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", type=int, required=True, choices=[1, 2, 3, 7])
    ap.add_argument("--artifact", required=True, help="Path to artifact to evaluate")
    ap.add_argument("--upstream", help="Path to upstream context (optional)")
    ap.add_argument("--out", default="/tmp/pipeeval-prompt.txt")
    ap.add_argument("--stage-id", required=True)
    args = ap.parse_args()

    artifact = Path(args.artifact).read_text()
    upstream = Path(args.upstream).read_text() if args.upstream else ""
    ref = MODE_REFS[args.mode].read_text()
    rubric = BCG_RUBRIC_PATH.read_text() if BCG_RUBRIC_PATH.exists() else ""

    mode_names = {1: "input_quality", 2: "output_quality",
                  3: "prompt_design_quality", 7: "fact_grounding"}
    mode_name = mode_names[args.mode]

    prompt = f"""You are a BCG Project Leader applying the pipeline-eval Mode {args.mode} rubric.

═══════════════════════════════════════════════════════════════════
MODE: {mode_name}
STAGE: {args.stage_id}
═══════════════════════════════════════════════════════════════════

MODE RUBRIC:
{ref}

═══════════════════════════════════════════════════════════════════
BCG 8-DIM ANCHOR (use VERBATIM, do not paraphrase):
═══════════════════════════════════════════════════════════════════
{rubric}

═══════════════════════════════════════════════════════════════════
UPSTREAM CONTEXT (what the stage received as input):
═══════════════════════════════════════════════════════════════════
{upstream or '(none provided)'}

═══════════════════════════════════════════════════════════════════
ARTIFACT TO EVALUATE:
═══════════════════════════════════════════════════════════════════
{artifact}

═══════════════════════════════════════════════════════════════════
OUTPUT FORMAT (strict JSON, no markdown wrapper):
═══════════════════════════════════════════════════════════════════
{OUTPUT_FORMAT}

Begin your evaluation now. CONCISION IS A VIRTUE — penalize verbosity.
Every score MUST include an `evidence` field with a quote ≤200 chars from the artifact.
"""

    Path(args.out).write_text(prompt)
    print(f"Wrote prompt to {args.out}")
    print(f"Mode: {mode_name}")
    print(f"Stage: {args.stage_id}")
    print(f"\nNext step: Claude (the runtime) reads {args.out} and emits the JSON verdict inline.")
    print("No SDK call — Claude-native judging per the pipeline-eval architectural rule.")


if __name__ == "__main__":
    main()

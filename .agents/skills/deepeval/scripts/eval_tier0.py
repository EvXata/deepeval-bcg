"""
Tier-0 structural eval — deterministic regex / JSON-schema / required-section checks.

No LLM calls, no API costs, ms latency.
Catches ~50% of all quality problems.

Usage:
    python eval_tier0.py --artifact path/to/output.md
    python eval_tier0.py --artifact path/to/output.md --rubric bcg --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path


# ─────────────────────────────────────────────────────────────────────────────
# Default banned-jargon list (BCG INV-18 + standard consulting jargon)
# Override via eval-config.yaml `banned_phrases` field
# ─────────────────────────────────────────────────────────────────────────────

DEFAULT_BANNED_JARGON = [
    r"\bsynergies\b",
    r"\bleverage\b",
    r"\btransform(ation)?\b",
    r"\bcapability\b",
    r"\boptimi[sz]e\b",
    r"\bstakeholder[s]?\b",
    r"\bbest[- ]in[- ]class\b",
    r"\bvalue proposition\b",
    r"\bstrategic imperative\b",
    r"\bcore competen(ce|cies)\b",
    r"\blow[- ]hanging fruit\b",
    r"\bdeep dive\b",
    r"\bholistic\b",
    r"\bparadigm\b",
    r"\bunlock\b",
    r"\bseamless\b",
    r"\bomnichannel\b",
    r"\brobust\b",
    r"\bcircle back\b",
]


# ─────────────────────────────────────────────────────────────────────────────
# Required artifact patterns
# ─────────────────────────────────────────────────────────────────────────────

# INV-7 confidence tags on numerical claims (✅/⚠️/❌ + DD-MMM-YYYY)
CONFIDENCE_TAG_PATTERN = re.compile(
    r"(✅\s*VERIFIED|⚠️\s*ESTIMATED|❌\s*NOT FOUND)"
    r".*?\d{1,2}[-\s][A-Z][a-z]{2}[-\s]\d{4}",
    re.DOTALL,
)

# INV-16 action-bias footer block
ACTION_FOOTER_PATTERN = re.compile(
    r"\[ACTION BIAS.*?\]",
    re.DOTALL | re.IGNORECASE,
)

# Named owner: role title (CEO / CRO / CMO / CPO / COO / VP X / Director Y)
OWNER_ROLE_PATTERN = re.compile(
    r"\b(CEO|CFO|CRO|CMO|CPO|COO|VP\s+\w+|Director\s+\w+|Head\s+of\s+\w+|"
    r"Manager\s+\w+|Lead\s+\w+|Owner:\s*\w+)\b"
)

# 30-day action verb + timeline
THIRTY_DAY_ACTION_PATTERN = re.compile(
    r"(?:by\s+T\+?(\d{1,2})\s*(?:days?|d)\b|"
    r"within\s+(\d{1,2})\s+days?|"
    r"first[- ]week|"
    r"Monday\s+morning|"
    r"this\s+week|next\s+week|"
    r"T\+(7|14|21|30)\b)",
    re.IGNORECASE,
)

# Numeric claim (currency, %, count) without nearby source citation
NUMERIC_NEAR_SOURCE = re.compile(
    r"(\$[\d,]+\.?\d*[KMB]?|\d+\.?\d*\s*%|\d{1,3}(?:,\d{3})+)"
    r"(?:.{0,200}?\[.+?\s*[-—]\s*\d{1,2}[-\s][A-Z][a-z]{2}[-\s]\d{4}\])?",
    re.DOTALL,
)

# Section headers — common artifact types
REQUIRED_SECTIONS = {
    "analysis": ["So What", "Hypothesis Status Update"],
    "strategy": ["Recommendation", "Risk", "Falsification"],
    "executive": ["Situation", "Complication", "Question", "Answer"],
}

# Counter-narrative framing (Novelty Signal #5 — soft check at T0)
COUNTER_NARRATIVE_PATTERN = re.compile(
    r"(conventional\s+wisdom|typical\s+assumption|common\s+framing|"
    r"market\s+believes?|industry\s+thinks?|widely\s+(?:held|assumed))"
    r"[^.]*\.\s*"
    r"(however|but|reality|our\s+data|in\s+fact|actually)",
    re.IGNORECASE | re.DOTALL,
)


# ─────────────────────────────────────────────────────────────────────────────
# Result types
# ─────────────────────────────────────────────────────────────────────────────


@dataclass
class CheckResult:
    name: str
    passed: bool
    severity: str  # "fatal" | "error" | "warning"
    detail: str = ""
    count: int = 0


@dataclass
class Tier0Report:
    artifact_path: str
    passed: bool
    fatal_failures: int = 0
    error_failures: int = 0
    warnings: int = 0
    checks: list[CheckResult] = field(default_factory=list)

    def add(self, result: CheckResult) -> None:
        self.checks.append(result)
        if not result.passed:
            if result.severity == "fatal":
                self.fatal_failures += 1
                self.passed = False
            elif result.severity == "error":
                self.error_failures += 1
                self.passed = False
            elif result.severity == "warning":
                self.warnings += 1

    def to_dict(self) -> dict:
        return asdict(self)


# ─────────────────────────────────────────────────────────────────────────────
# Individual checks
# ─────────────────────────────────────────────────────────────────────────────


def check_min_length(text: str, min_chars: int = 300) -> CheckResult:
    n = len(text.strip())
    return CheckResult(
        name="min_length",
        passed=(n >= min_chars),
        severity="error",
        detail=f"length={n} (min={min_chars})",
        count=n,
    )


def check_banned_jargon(text: str, banned: list[str] | None = None) -> CheckResult:
    banned = banned or DEFAULT_BANNED_JARGON
    matches = []
    for pattern in banned:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            # skip if inside quoted span
            if _inside_quotes(text, m.start()):
                continue
            matches.append((pattern, m.group(0), m.start()))

    return CheckResult(
        name="banned_jargon",
        passed=(len(matches) == 0),
        severity="error",
        detail=(
            "OK — no banned jargon"
            if not matches
            else f"{len(matches)} hits: "
            + ", ".join(f"{m[1]}@{m[2]}" for m in matches[:5])
        ),
        count=len(matches),
    )


def check_confidence_tags(text: str) -> CheckResult:
    """INV-7: every numerical claim has confidence tag + date."""
    # Count numerical claims
    numerics = re.findall(r"[\$\d][\d,\.]*\s*(?:%|K|M|B|million|billion)", text)
    n_numeric = len(numerics)
    n_tagged = len(CONFIDENCE_TAG_PATTERN.findall(text))

    # Tolerate if no numerics
    if n_numeric == 0:
        return CheckResult(
            name="confidence_tags",
            passed=True,
            severity="warning",
            detail="no numerical claims to tag",
            count=0,
        )

    coverage = n_tagged / max(1, n_numeric)
    return CheckResult(
        name="confidence_tags",
        passed=(coverage >= 0.90),
        severity="error",
        detail=f"tagged {n_tagged}/{n_numeric} ({coverage:.0%}, need ≥90%)",
        count=n_tagged,
    )


def check_action_footer(text: str) -> CheckResult:
    """INV-16: action-bias footer block present."""
    m = ACTION_FOOTER_PATTERN.search(text)
    return CheckResult(
        name="action_footer",
        passed=bool(m),
        severity="error",
        detail="OK" if m else "missing [ACTION BIAS — ...] block",
    )


def check_owner_role(text: str) -> CheckResult:
    """Achievement (BCG dim 8): named owner role present."""
    matches = OWNER_ROLE_PATTERN.findall(text)
    return CheckResult(
        name="owner_role",
        passed=(len(matches) >= 1),
        severity="error",
        detail=(
            f"OK — {len(matches)} named owner roles"
            if matches
            else "no named owner role found (CEO/CRO/VP/Director/etc.)"
        ),
        count=len(matches),
    )


def check_30day_action(text: str) -> CheckResult:
    """Cadence rule: action must resolve within 30 days."""
    m = THIRTY_DAY_ACTION_PATTERN.search(text)
    return CheckResult(
        name="thirty_day_action",
        passed=bool(m),
        severity="error",
        detail=(
            f"OK — found '{m.group(0)}'"
            if m
            else "no Monday-morning / T+N (≤30) action found"
        ),
    )


def check_counter_narrative(text: str) -> CheckResult:
    """Novelty Signal #5 soft check — counter-narrative framing."""
    m = COUNTER_NARRATIVE_PATTERN.search(text)
    return CheckResult(
        name="counter_narrative_framing",
        passed=bool(m),
        severity="warning",  # warning, not error — not every artifact needs novelty
        detail=(
            "OK — counter-narrative framing detected"
            if m
            else "no counter-narrative framing (only matters for 'insight' claims)"
        ),
    )


def check_required_sections(
    text: str, artifact_type: str = "analysis"
) -> CheckResult:
    """Required headers for artifact type."""
    required = REQUIRED_SECTIONS.get(artifact_type, [])
    if not required:
        return CheckResult(
            name="required_sections",
            passed=True,
            severity="warning",
            detail=f"no required sections defined for '{artifact_type}'",
        )

    missing = [s for s in required if s.lower() not in text.lower()]
    return CheckResult(
        name="required_sections",
        passed=(len(missing) == 0),
        severity="error",
        detail=(
            f"OK — all required sections present"
            if not missing
            else f"missing: {missing}"
        ),
    )


def check_meta_intro_outro(text: str) -> CheckResult:
    """INV-10: no 'Here is...' intros or 'Let me know if...' outros."""
    bad_intro = re.search(
        r"^\s*(here is|i prepared|i've prepared|below is|i hope this)",
        text,
        re.IGNORECASE | re.MULTILINE,
    )
    bad_outro = re.search(
        r"(let me know if|i hope this (is useful|helps)|hope this helps)",
        text,
        re.IGNORECASE,
    )
    failures = []
    if bad_intro:
        failures.append(f"intro: {bad_intro.group(0)!r}")
    if bad_outro:
        failures.append(f"outro: {bad_outro.group(0)!r}")
    return CheckResult(
        name="no_meta_intro_outro",
        passed=(not failures),
        severity="warning",
        detail="OK" if not failures else "; ".join(failures),
    )


def check_forbidden_examples(text: str, forbidden: list[str] | None = None) -> CheckResult:
    """INV-11: no data-leak examples (Tesla, Cascade, ServiceNow, etc.)."""
    forbidden = forbidden or [
        "Tesla",
        "Megapack",
        "Starlink",
        "Optimus",
        "xAI",
        "Cascade",
        "ServiceNow",
        "PJM",
        "ERCOT",
    ]
    hits = []
    for f in forbidden:
        if re.search(rf"\b{re.escape(f)}\b", text):
            # skip if quoted
            if not _inside_quotes(text, text.find(f)):
                hits.append(f)
    return CheckResult(
        name="forbidden_examples",
        passed=(len(hits) == 0),
        severity="fatal",
        detail="OK" if not hits else f"data leak: {hits}",
        count=len(hits),
    )


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────


def _inside_quotes(text: str, pos: int) -> bool:
    """Crude check: is `pos` inside a "..." quote span?"""
    quotes_before = text[:pos].count('"')
    return quotes_before % 2 == 1


# ─────────────────────────────────────────────────────────────────────────────
# Main runner
# ─────────────────────────────────────────────────────────────────────────────


def run_tier0(
    artifact_path: str | Path,
    artifact_type: str = "analysis",
    config: dict | None = None,
) -> Tier0Report:
    path = Path(artifact_path)
    text = path.read_text(encoding="utf-8")
    config = config or {}

    report = Tier0Report(artifact_path=str(path), passed=True)

    # Run all checks
    report.add(check_min_length(text, config.get("min_length", 300)))
    report.add(check_forbidden_examples(text, config.get("forbidden_examples")))
    report.add(check_banned_jargon(text, config.get("banned_jargon")))
    report.add(check_confidence_tags(text))
    report.add(check_action_footer(text))
    report.add(check_owner_role(text))
    report.add(check_30day_action(text))
    report.add(check_meta_intro_outro(text))
    report.add(check_required_sections(text, artifact_type))
    report.add(check_counter_narrative(text))

    return report


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--artifact", required=True, help="path to artifact file")
    p.add_argument(
        "--artifact-type",
        default="analysis",
        choices=list(REQUIRED_SECTIONS.keys()) + ["other"],
    )
    p.add_argument("--json", action="store_true", help="emit JSON report")
    p.add_argument("--config", help="path to eval-config.yaml")
    args = p.parse_args()

    config = {}
    if args.config and Path(args.config).exists():
        try:
            import yaml

            config = yaml.safe_load(Path(args.config).read_text()) or {}
        except ImportError:
            print("warning: pyyaml not installed; using defaults", file=sys.stderr)

    report = run_tier0(args.artifact, args.artifact_type, config.get("tier0", {}))

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        verdict = "PASS" if report.passed else "FAIL"
        print(f"TIER-0 {verdict}  ({report.fatal_failures}F / {report.error_failures}E / {report.warnings}W)")
        for c in report.checks:
            icon = "OK " if c.passed else f"!{c.severity[0].upper()}"
            print(f"  [{icon}] {c.name:30s} {c.detail}")

    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())

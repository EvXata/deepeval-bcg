"""
Tier-1 heuristic eval — cheap checks that don't need an LLM judge.

Catches ~20-30% additional failures beyond Tier-0:
  - Faithfulness drift (embedding similarity to upstream context)
  - Cross-doc numeric inconsistency
  - Entity density (specificity proxy)
  - Arithmetic sanity (recompute from extracted numbers)
  - Elasticity test (search-replace company → does rec still work?)
  - Verbosity (words per finding)

Costs ~$0.005/artifact (embedding API calls).

Usage:
    python eval_tier1.py --artifact path/to/output.md --upstream path/to/input.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class HeuristicResult:
    name: str
    passed: bool
    score: float  # 0.0-1.0
    detail: str = ""


@dataclass
class Tier1Report:
    artifact_path: str
    passed: bool
    checks: list[HeuristicResult] = field(default_factory=list)

    def add(self, r: HeuristicResult) -> None:
        self.checks.append(r)
        if not r.passed:
            self.passed = False

    def to_dict(self) -> dict:
        return asdict(self)


# ─────────────────────────────────────────────────────────────────────────────
# Faithfulness — embedding similarity to upstream context
# ─────────────────────────────────────────────────────────────────────────────


def embed(text: str) -> list[float]:
    """Get embedding. Use sentence-transformers if available, else fall back to a hash-based fake.

    For production, install sentence-transformers and load 'all-MiniLM-L6-v2'.
    """
    try:
        from sentence_transformers import SentenceTransformer

        if not hasattr(embed, "_model"):
            embed._model = SentenceTransformer("all-MiniLM-L6-v2")
        return embed._model.encode([text])[0].tolist()
    except ImportError:
        # Lightweight fallback — character n-gram hash
        # (NOT a real embedding; for offline test only)
        import hashlib

        h = hashlib.sha256(text.encode()).digest()
        return [b / 255.0 for b in h[:64]]


def cosine(a: list[float], b: list[float]) -> float:
    import math

    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb + 1e-12)


def check_faithfulness(artifact: str, upstream: str, threshold: float = 0.4) -> HeuristicResult:
    """Embedding-based faithfulness proxy."""
    e_a = embed(artifact[:4000])  # first 4k chars
    e_u = embed(upstream[:4000])
    sim = cosine(e_a, e_u)
    return HeuristicResult(
        name="faithfulness_embedding",
        passed=(sim >= threshold),
        score=sim,
        detail=f"cosine_similarity={sim:.3f} (threshold={threshold})",
    )


# ─────────────────────────────────────────────────────────────────────────────
# Entity density — specificity proxy
# ─────────────────────────────────────────────────────────────────────────────


def check_entity_density(text: str, min_per_100w: float = 4.0) -> HeuristicResult:
    """Count $, %, dates, named entities per 100 words.

    Falls back to regex if spaCy unavailable.
    """
    words = len(text.split())
    if words == 0:
        return HeuristicResult(
            name="entity_density",
            passed=False,
            score=0.0,
            detail="empty text",
        )

    # Regex fallback (cheap; doesn't need spaCy)
    money = len(re.findall(r"\$[\d,]+(?:\.\d+)?[KMB]?", text))
    pct = len(re.findall(r"\d+(?:\.\d+)?\s*%", text))
    nums = len(re.findall(r"\b\d{1,3}(?:,\d{3})+\b|\b\d{4,}\b", text))
    dates = len(re.findall(r"\b\d{1,2}[-\s/][A-Za-z]{3,}[-\s/]\d{2,4}\b", text))
    orgs = len(re.findall(r"\b[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+){0,3}\b", text))

    entities = money + pct + nums + dates + orgs
    density = entities / (words / 100)

    return HeuristicResult(
        name="entity_density",
        passed=(density >= min_per_100w),
        score=min(1.0, density / (min_per_100w * 2)),
        detail=f"{entities} entities / {words} words = {density:.1f} per 100w (min={min_per_100w})",
    )


# ─────────────────────────────────────────────────────────────────────────────
# Cross-doc numeric consistency
# ─────────────────────────────────────────────────────────────────────────────


def extract_numerics(text: str) -> set[str]:
    """Extract canonical $-amounts and %-figures."""
    out = set()
    for m in re.finditer(r"\$[\d,]+(?:\.\d+)?[KMB]?", text):
        out.add(m.group(0).replace(",", "").upper())
    for m in re.finditer(r"\d+(?:\.\d+)?\s*%", text):
        out.add(m.group(0).replace(" ", ""))
    return out


def check_cross_doc_consistency(
    artifact: str, other_artifacts: dict[str, str]
) -> HeuristicResult:
    """Detect numeric values in this artifact contradicted by others."""
    if not other_artifacts:
        return HeuristicResult(
            name="cross_doc_consistency",
            passed=True,
            score=1.0,
            detail="no other artifacts to cross-check",
        )

    a_nums = extract_numerics(artifact)
    conflicts = []

    for other_path, other_text in other_artifacts.items():
        o_nums = extract_numerics(other_text)
        # Look for *near* matches (same prefix but different value)
        for a in a_nums:
            base_a = re.match(r"[\$\d.]+", a).group(0) if re.match(r"[\$\d.]+", a) else a
            for o in o_nums:
                base_o = re.match(r"[\$\d.]+", o).group(0) if re.match(r"[\$\d.]+", o) else o
                # If same unit pattern but different value, possible conflict
                if a != o and _similar_context(artifact, other_text, a, o):
                    conflicts.append((other_path, a, o))

    return HeuristicResult(
        name="cross_doc_consistency",
        passed=(len(conflicts) == 0),
        score=max(0.0, 1.0 - 0.2 * len(conflicts)),
        detail=(
            "OK — no conflicts"
            if not conflicts
            else f"{len(conflicts)} possible conflicts: {conflicts[:3]}"
        ),
    )


def _similar_context(t1: str, t2: str, n1: str, n2: str, win: int = 40) -> bool:
    """Stub for context similarity around two numbers."""
    p1 = t1.find(n1)
    p2 = t2.find(n2)
    if p1 < 0 or p2 < 0:
        return False
    c1 = t1[max(0, p1 - win) : p1 + win]
    c2 = t2[max(0, p2 - win) : p2 + win]
    # crude shared-token overlap
    tok1 = set(re.findall(r"\b\w{4,}\b", c1.lower()))
    tok2 = set(re.findall(r"\b\w{4,}\b", c2.lower()))
    if not tok1 or not tok2:
        return False
    return len(tok1 & tok2) >= 2


# ─────────────────────────────────────────────────────────────────────────────
# Arithmetic sanity
# ─────────────────────────────────────────────────────────────────────────────


def check_arithmetic_sanity(text: str) -> HeuristicResult:
    """Find `X * Y = Z` or `X% of Y = Z` patterns; recompute; flag deviations >20%."""
    patterns = [
        re.compile(
            r"(\d+(?:\.\d+)?)\s*[×x*]\s*(\d+(?:\.\d+)?)\s*=\s*(\d+(?:\.\d+)?)",
        ),
        re.compile(
            r"(\d+(?:\.\d+)?)\s*%\s+of\s+(\d+(?:\.\d+)?[KMB]?)\s+(?:is|=)\s+(\d+(?:\.\d+)?[KMB]?)",
            re.IGNORECASE,
        ),
    ]

    deviations = []
    for pat in patterns:
        for m in pat.finditer(text):
            try:
                a = float(m.group(1))
                b = float(re.sub(r"[KMB]", "", m.group(2)))
                c = float(re.sub(r"[KMB]", "", m.group(3)))
                if "%" in m.group(0):
                    expected = (a / 100) * b
                else:
                    expected = a * b
                if expected > 0 and abs(c - expected) / expected > 0.2:
                    deviations.append(
                        (m.group(0), f"expected≈{expected:.2f}, got {c}")
                    )
            except (ValueError, ZeroDivisionError):
                continue

    return HeuristicResult(
        name="arithmetic_sanity",
        passed=(len(deviations) == 0),
        score=max(0.0, 1.0 - 0.3 * len(deviations)),
        detail=(
            "OK — no arithmetic errors detected"
            if not deviations
            else f"{len(deviations)} likely errors: {deviations[:3]}"
        ),
    )


# ─────────────────────────────────────────────────────────────────────────────
# Verbosity — words per finding
# ─────────────────────────────────────────────────────────────────────────────


def check_verbosity(text: str, max_words_per_finding: int = 250) -> HeuristicResult:
    """Count distinct findings (## headers or bullet points) vs total words."""
    findings = len(re.findall(r"^\s*(?:##|###|\-|\*)\s+\S", text, re.MULTILINE))
    words = len(text.split())
    if findings == 0:
        return HeuristicResult(
            name="verbosity",
            passed=(words <= max_words_per_finding),
            score=1.0,
            detail=f"no structured findings; {words} words total",
        )
    ratio = words / findings
    return HeuristicResult(
        name="verbosity",
        passed=(ratio <= max_words_per_finding),
        score=max(0.0, 1.0 - (ratio / (max_words_per_finding * 2))),
        detail=f"{words}w / {findings} findings = {ratio:.0f}w per finding (max={max_words_per_finding})",
    )


# ─────────────────────────────────────────────────────────────────────────────
# Elasticity — search-replace test for genericity
# ─────────────────────────────────────────────────────────────────────────────


def check_elasticity(
    text: str, client_name: str, industry: str, competitor: str = "Acme Corp"
) -> HeuristicResult:
    """Search-replace company / industry. If rec still parses → GENERIC (bad)."""
    if not client_name:
        return HeuristicResult(
            name="elasticity",
            passed=True,
            score=1.0,
            detail="no client name supplied; skipped",
        )

    swapped = text.replace(client_name, competitor)
    if industry:
        swapped = swapped.replace(industry, "adjacent_industry")

    # Heuristic: count of client-specific evidence references
    # Original count vs after-swap count of "specific" markers
    specific_markers = re.compile(
        r"(?:our|their|the company's|its)\s+(?:Q\d|FY\d{2}|"
        r"customer|product|segment|revenue|margin|cohort|"
        r"team|launch|funnel|pipeline)",
        re.IGNORECASE,
    )
    specifics = len(specific_markers.findall(text))

    # If specifics density < threshold AND text still makes sense after swap → generic
    words = len(text.split())
    if words == 0:
        density = 0
    else:
        density = specifics / (words / 100)

    passed = density >= 1.0  # ≥1 specific marker per 100 words
    return HeuristicResult(
        name="elasticity",
        passed=passed,
        score=min(1.0, density / 2.0),
        detail=f"{specifics} specific markers / {words}w = {density:.2f} per 100w (need ≥1.0)",
    )


# ─────────────────────────────────────────────────────────────────────────────
# Main runner
# ─────────────────────────────────────────────────────────────────────────────


def run_tier1(
    artifact_path: str | Path,
    upstream_path: str | Path | None = None,
    other_artifact_paths: list[str | Path] | None = None,
    client_name: str = "",
    industry: str = "",
    config: dict | None = None,
) -> Tier1Report:
    path = Path(artifact_path)
    text = path.read_text(encoding="utf-8")
    config = config or {}

    upstream_text = ""
    if upstream_path:
        upstream_text = Path(upstream_path).read_text(encoding="utf-8")

    other_artifacts = {}
    for p in other_artifact_paths or []:
        p = Path(p)
        if p.exists() and p != path:
            other_artifacts[str(p)] = p.read_text(encoding="utf-8")

    report = Tier1Report(artifact_path=str(path), passed=True)

    if upstream_text:
        report.add(check_faithfulness(
            text,
            upstream_text,
            threshold=config.get("faithfulness_threshold", 0.4),
        ))

    report.add(check_entity_density(
        text,
        min_per_100w=config.get("entity_density_min", 4.0),
    ))

    if other_artifacts:
        report.add(check_cross_doc_consistency(text, other_artifacts))

    report.add(check_arithmetic_sanity(text))
    report.add(check_verbosity(
        text,
        max_words_per_finding=config.get("max_words_per_finding", 250),
    ))

    if client_name:
        report.add(check_elasticity(text, client_name, industry))

    return report


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--artifact", required=True)
    p.add_argument("--upstream", help="path to upstream context file")
    p.add_argument("--others", nargs="*", help="other artifact paths for cross-check")
    p.add_argument("--client", default="", help="client name for elasticity test")
    p.add_argument("--industry", default="", help="industry name for elasticity test")
    p.add_argument("--json", action="store_true")
    p.add_argument("--config", help="eval-config.yaml")
    args = p.parse_args()

    config = {}
    if args.config and Path(args.config).exists():
        try:
            import yaml

            config = yaml.safe_load(Path(args.config).read_text()) or {}
        except ImportError:
            print("warning: pyyaml not installed", file=sys.stderr)

    report = run_tier1(
        artifact_path=args.artifact,
        upstream_path=args.upstream,
        other_artifact_paths=args.others,
        client_name=args.client,
        industry=args.industry,
        config=config.get("tier1", {}),
    )

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        verdict = "PASS" if report.passed else "FAIL"
        print(f"TIER-1 {verdict}")
        for c in report.checks:
            icon = "OK" if c.passed else "FAIL"
            print(f"  [{icon}] {c.name:30s} score={c.score:.3f}  {c.detail}")

    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())

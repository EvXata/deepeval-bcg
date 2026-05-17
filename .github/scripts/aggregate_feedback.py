"""
Aggregate eval-feedback issues → community-stats.md.

Runs daily via GitHub Action. Reads all issues with label `eval-feedback`
(open + closed), parses the structured fields from the issue template,
emits rolling stats.

Usage (inside GH Action):
    python aggregate_feedback.py --repo EvXata/deepeval-bcg --output community-stats.md

Works without external deps — uses `gh` CLI which is preinstalled on
GitHub-hosted runners.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def gh(args: list[str]) -> str:
    """Run a gh CLI command, return stdout."""
    res = subprocess.run(["gh"] + args, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        print(f"gh {args} failed: {res.stderr}", file=sys.stderr)
        return ""
    return res.stdout


def fetch_feedback_issues(repo: str, limit: int = 1000) -> list[dict]:
    """Fetch all eval-feedback issues (open + closed)."""
    out = gh([
        "issue", "list",
        "--repo", repo,
        "--label", "eval-feedback",
        "--state", "all",
        "--limit", str(limit),
        "--json", "number,title,body,state,createdAt,closedAt,labels,author",
    ])
    if not out.strip():
        return []
    return json.loads(out)


# Issue template uses GitHub Issue Forms — body is markdown with section
# headers like "### Tier-2 verdict (Claude judge)" followed by the value.
SECTION_RE = re.compile(r"^### (.+?)\n+(.*?)(?=^### |\Z)", re.MULTILINE | re.DOTALL)


def parse_issue_body(body: str) -> dict:
    """Pull structured fields from a GH Issue Forms body."""
    out = {}
    for m in SECTION_RE.finditer(body or ""):
        label = m.group(1).strip()
        value = m.group(2).strip()
        # Remove "_No response_" placeholders
        if value in ("_No response_", "_No response", ""):
            continue
        out[label.lower()] = value
    return out


def normalize_verdict(s: str) -> str:
    s = (s or "").strip().upper()
    for v in ("PASS", "REVISE", "FAIL", "INCOMPLETE"):
        if v in s:
            return v
    return "UNKNOWN"


def normalize_agreement(s: str) -> str:
    s = (s or "").upper()
    if "AGREE" in s and "DIS" not in s:
        return "AGREE"
    if "PARTIAL" in s:
        return "PARTIAL"
    if "DISAGREE" in s:
        return "DISAGREE"
    if "MIXED" in s:
        return "MIXED"
    return "UNKNOWN"


def render_stats(issues: list[dict]) -> str:
    n = len(issues)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    if n == 0:
        return f"""# Community Eval Feedback — Rolling Stats

_Last refreshed: {now}_

No feedback received yet. Be the first to submit:

[**→ Open a feedback issue ←**](https://github.com/EvXata/deepeval-bcg/issues/new?template=eval-feedback.yml)

This page auto-updates daily via [aggregate-feedback workflow](.github/workflows/aggregate-feedback.yml).
"""

    verdicts = Counter()
    agreements = Counter()
    domains = Counter()
    artifact_types = Counter()
    weighted_scores = []
    reviewer_roles = Counter()
    skeptic_ran_count = 0

    for issue in issues:
        parsed = parse_issue_body(issue.get("body", ""))
        verdicts[normalize_verdict(parsed.get("tier-2 verdict (claude judge)", ""))] += 1
        agreements[normalize_agreement(parsed.get("do you agree with the verdict?", ""))] += 1

        d = parsed.get("domain / vertical", "").strip()
        if d:
            domains[d.lower()] += 1

        at = parsed.get("artifact type", "").strip()
        if at:
            artifact_types[at.lower()] += 1

        ws = parsed.get("weighted score (bcg rubric)", "").strip()
        try:
            weighted_scores.append(float(ws))
        except (TypeError, ValueError):
            pass

        rr = parsed.get("your role (optional)", "").strip()
        if rr:
            reviewer_roles[rr.lower()] += 1

        if parsed.get("did the skeptic agent run on this artifact?", "").lower().startswith("yes"):
            skeptic_ran_count += 1

    # Compute κ-proxy: % agreement between Claude verdict and human feedback
    if n > 0:
        agree_rate = (agreements["AGREE"] + 0.5 * agreements["PARTIAL"]) / n
    else:
        agree_rate = 0.0

    avg_weighted = sum(weighted_scores) / len(weighted_scores) if weighted_scores else 0.0
    median_weighted = sorted(weighted_scores)[len(weighted_scores) // 2] if weighted_scores else 0.0

    open_count = sum(1 for i in issues if i.get("state") == "OPEN")
    closed_count = n - open_count

    md = []
    md.append("# Community Eval Feedback — Rolling Stats")
    md.append("")
    md.append(f"_Last refreshed: {now} · {n} total feedback issues ({open_count} open, {closed_count} closed)_")
    md.append("")
    md.append(f"**[→ Submit feedback ←](https://github.com/EvXata/deepeval-bcg/issues/new?template=eval-feedback.yml)**")
    md.append("")
    md.append("## Verdict distribution")
    md.append("")
    md.append("| Verdict | Count | Share |")
    md.append("|---|---|---|")
    for v in ["PASS", "REVISE", "FAIL", "INCOMPLETE", "UNKNOWN"]:
        c = verdicts[v]
        share = f"{c / n:.0%}" if n else "—"
        md.append(f"| {v} | {c} | {share} |")
    md.append("")

    md.append("## Judge ↔ human agreement (κ-proxy)")
    md.append("")
    md.append("| Outcome | Count | Share |")
    md.append("|---|---|---|")
    for v in ["AGREE", "PARTIAL", "DISAGREE", "MIXED", "UNKNOWN"]:
        c = agreements[v]
        share = f"{c / n:.0%}" if n else "—"
        md.append(f"| {v} | {c} | {share} |")
    md.append("")
    md.append(f"**Weighted agreement proxy:** {agree_rate:.0%}")
    md.append(f"({'AGREE counted 1.0, PARTIAL counted 0.5, others counted 0'})")
    md.append("")
    md.append(f"Target: ≥70% (Krippendorff α ≥0.7 equivalent). Current: {agree_rate:.0%} → "
              f"{'OK — judge runs unsupervised' if agree_rate >= 0.7 else 'Review rubric anchors'}")
    md.append("")

    md.append("## Score distribution")
    md.append("")
    md.append(f"- Average weighted score: **{avg_weighted:.2f} / 3.00**")
    md.append(f"- Median weighted score: **{median_weighted:.2f} / 3.00**")
    md.append(f"- Sample size: {len(weighted_scores)}")
    md.append("")

    if domains:
        md.append("## Top domains")
        md.append("")
        md.append("| Domain | Feedback count |")
        md.append("|---|---|")
        for d, c in domains.most_common(10):
            md.append(f"| {d} | {c} |")
        md.append("")

    if artifact_types:
        md.append("## Artifact types")
        md.append("")
        md.append("| Type | Feedback count |")
        md.append("|---|---|")
        for t, c in artifact_types.most_common(10):
            md.append(f"| {t} | {c} |")
        md.append("")

    if reviewer_roles:
        md.append("## Reviewer roles")
        md.append("")
        md.append("| Role | Feedback count |")
        md.append("|---|---|")
        for r, c in reviewer_roles.most_common(10):
            md.append(f"| {r} | {c} |")
        md.append("")

    md.append("## Skeptic Agent utilization")
    md.append("")
    md.append(f"- Ran on {skeptic_ran_count} / {n} artifacts ({skeptic_ran_count / n * 100:.0f}%)")
    md.append("")

    md.append("---")
    md.append("")
    md.append("_Auto-generated by [aggregate-feedback workflow](.github/workflows/aggregate-feedback.yml). "
              "Source: closed `eval-feedback` issues parsed by [aggregate_feedback.py](.github/scripts/aggregate_feedback.py)._")
    return "\n".join(md)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--repo", required=True)
    p.add_argument("--output", default="community-stats.md")
    args = p.parse_args()

    issues = fetch_feedback_issues(args.repo)
    print(f"Fetched {len(issues)} eval-feedback issues")

    md = render_stats(issues)
    Path(args.output).write_text(md, encoding="utf-8")
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# Troubleshooting

## "Skill not appearing in Claude Code"

Verify the skill directory exists at one of these paths:

```bash
ls ~/.claude/skills/deepeval/SKILL.md           # user-level install
ls $(pwd)/.claude/skills/deepeval/SKILL.md      # per-project install
```

If neither exists, re-run the installer:

```bash
curl -fsSL https://raw.githubusercontent.com/EvXata/deepeval-bcg/main/install.sh | bash
```

Then **restart Claude Code** (skills are scanned at session start).

## "python3: command not found"

The skill works partially without Python — Tier 2 (Claude judge) doesn't
need Python. But Tier 0 / Tier 1 do.

Install Python 3.10+:

```bash
# macOS
brew install python@3.12

# Ubuntu/Debian
sudo apt-get install python3 python3-pip

# Verify
python3 --version
```

## "sentence-transformers not installed"

Tier 1 faithfulness check uses embeddings. Without `sentence-transformers`
it falls back to a hash-based stub (less accurate but still runs).

To install:

```bash
pip3 install --user sentence-transformers
```

## "Tier-0 reports too many false positives on banned jargon"

The default banned-jargon list is opinionated. Override in your project's
`.eval/eval-config.yaml`:

```yaml
tier0:
  banned_jargon:
    - "\\bsynergies\\b"
    # add your own; omit ones that don't apply
```

## "Tier-2 verdict seems wrong"

Two reasons this happens:

1. **Rubric anchor drift** — the verbatim BCG anchors don't perfectly map
   to your domain. Open an [eval-feedback issue](https://github.com/EvXata/deepeval-bcg/issues/new?template=eval-feedback.yml)
   with which dimensions were scored wrong and why. The maintainers
   review weekly and revise anchors when ≥3 reports agree.

2. **Session context bias** — if Claude in your session has already
   produced the artifact being evaluated, self-preference bias may inflate
   scores. Run the eval in a **fresh** Claude Code session for cleanest
   results.

## "Skeptic Agent is being too harsh"

The Skeptic role prompt is intentionally antagonistic. If it's flagging
too many false positives, check the `attack_wins` field per attack — only
attacks that win count toward the REJECTED verdict. Single attack-win
gives WEAK_PUSHBACK_NEEDED (advisory), not REJECTED.

## "How do I run the demo?"

```
# Inside Claude Code session, in a project with the skill installed:
/deepeval-amazon
```

This runs the full T0+T1+T2+Skeptic+Novelty stack on the bundled Amazon
strategic engagement, then shows the verdict.

## "GitHub Action 'aggregate-feedback' fails"

Check:

1. The action has `contents: write` permission (set in workflow YAML).
2. The repo has at least one `eval-feedback` labeled issue.
3. The `gh` CLI is preinstalled on `ubuntu-latest` (it is) and the token
   has issues:read scope (default `GITHUB_TOKEN` does).

For other issues, open a [bug report](https://github.com/EvXata/deepeval-bcg/issues/new?template=bug.yml).

## "Where do I report a problem with this troubleshooting doc?"

[Bug report](https://github.com/EvXata/deepeval-bcg/issues/new?template=bug.yml) — area: Documentation.

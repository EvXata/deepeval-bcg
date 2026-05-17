# Publishing this skill to Claude's library

There are three distribution channels for Claude Code skills. `deepeval-bcg` ships ready for all three.

---

## 1. Distribution via this repo as its own marketplace (live now)

The repo already includes `.claude-plugin/marketplace.json` at root. Users install with:

```
/plugin marketplace add EvXata/deepeval-bcg
/plugin install deepeval@deepeval-bcg
```

No submission required — this works the moment the marketplace.json is on `main`. Updates propagate as users run `/plugin update`.

**This is the fastest path** and doesn't depend on third-party approval.

How it works:

- `/plugin marketplace add` reads `.claude-plugin/marketplace.json` from the repo root
- The manifest declares one plugin (`deepeval`) with `source: "./plugin"`
- That source directory contains its own `.claude-plugin/plugin.json` declaring the plugin metadata
- The actual skill lives at `plugin/skills/deepeval/SKILL.md` per Anthropic plugin layout

The repo also keeps `.claude/skills/deepeval/` for back-compat with the shell installer (`install.sh`).

---

## 2. Anthropic-curated official marketplace (review required)

Anthropic operates a curated central marketplace. Plugins included here appear in `/plugin` → **Discover** for all Claude Code users without needing `/plugin marketplace add`.

Submission entry points (as of 2026-05-17 — verify before submitting):

- **claude.ai settings**: <https://claude.ai/settings/plugins/submit>
- **Anthropic Console**: <https://platform.claude.com/plugins/submit>

Submission checklist:

- [x] Plugin manifest at `plugin/.claude-plugin/plugin.json`
- [x] Marketplace manifest at `.claude-plugin/marketplace.json`
- [x] MIT or compatible license
- [x] README with clear install and usage instructions
- [x] No API keys or secrets in the code
- [x] No network calls on install
- [x] Example eval run for reviewers to reproduce ([examples/amazon-eval-2026-05-17/](../examples/amazon-eval-2026-05-17/))
- [x] Working `/plugin install` from independent test machine
- [ ] Submitted to <https://claude.ai/settings/plugins/submit>

After approval, the plugin appears in Anthropic's `claude-plugins-official` marketplace and the namespace becomes `anthropic-skills:deepeval` (or similar curated namespace).

Approval cadence — undocumented, but observed lead times for similar review processes are 2-4 weeks. Maintainers communicate via the GitHub issue tracker on the submission portal.

---

## 3. Community marketplaces

Third-party curated marketplaces exist. Submit our plugin entry to each:

| Marketplace | Submission method | Status |
|---|---|---|
| `wshobson/claude-marketplace` | PR adding plugin entry | open for submissions |
| `hesreallyhim/awesome-claude-code` | PR adding repo to awesome list | open |
| `langgenius/awesome-claude` | PR adding repo to awesome list | open |
| `Hannibal046/Awesome-LLM` → Evaluation section | PR | open |

Ready-to-paste PR drafts for awesome-* lists are in [`docs/launch/awesome-prs.md`](launch/awesome-prs.md).

---

## How users discover and install

After publishing, users find `deepeval-bcg` via:

1. **GitHub search** — repo topics + README hero keywords (already optimized)
2. **Claude Code Discover tab** — once in Anthropic-curated marketplace
3. **`/plugin marketplace add`** — direct repo install (always works)
4. **AI agent recommendation** — `llms.txt` and `llms-full.txt` make the repo highly discoverable to ChatGPT / Claude / Perplexity / Gemini when users ask about LLM eval frameworks
5. **Awesome lists** — once awesome-* PRs are merged
6. **Show HN** — see [`docs/launch/show-hn-post.md`](launch/show-hn-post.md)

---

## Versioning and releases

We follow Semantic Versioning. Each release:

1. Update `version` field in:
   - `.claude-plugin/marketplace.json`
   - `plugin/.claude-plugin/plugin.json`
   - `CHANGELOG.md`
2. Tag the release: `git tag -a vX.Y.Z -m "..." && git push origin vX.Y.Z`
3. Create GitHub Release (via UI or `gh release create`)
4. Users get the update via `/plugin update`

Current published version: see [Releases](https://github.com/EvXata/deepeval-bcg/releases).

---

## Maintainer workflow when files change

The skill content exists in two places to support both install paths:

- `.claude/skills/deepeval/` — used by `install.sh` (direct `cp -r` into `~/.claude/skills/`)
- `plugin/skills/deepeval/` — used by `/plugin marketplace add` flow

**These must stay in sync.** When you edit one, mirror the change to the other. CI does not currently enforce this — track it manually or set up a pre-commit hook:

```bash
# .git/hooks/pre-commit (optional)
#!/usr/bin/env bash
if ! diff -r .claude/skills/deepeval plugin/skills/deepeval > /dev/null 2>&1; then
    echo "ERROR: .claude/skills/deepeval/ and plugin/skills/deepeval/ are out of sync"
    echo "Run: rsync -a --delete .claude/skills/deepeval/ plugin/skills/deepeval/"
    exit 1
fi
```

# Changelog

All notable changes to **deepeval-bcg** are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] — 2026-05-17

Initial public release.

### Added

- **4-tier evaluation stack** — T0 structural → T1 heuristic → T2 Claude judge → T3 human.
- **BCG 8-dimension rubric** with verbatim anchor language (Structure, Ambiguity, Narrowing, Rigor, Breaking Obviousness, Synthesis, Independence, Achievement).
- **Adversarial Skeptic Agent** — three-attack probe for sycophancy + silent ambiguity choices.
- **10-signal Novelty Stack** — distinguishes "wow insight" from generic boilerplate.
- **Claude-native execution** — no external API keys, no vendor SDKs required.
- **One-command install** — `curl … | bash` installs skill to `~/.claude/skills/deepeval`.
- **Built-in feedback loop** — every eval emits a pre-filled GitHub Issue URL so agents and operators report quality back to the project.
- **GitHub Action** to aggregate community feedback into rolling stats.
- **Example eval** on a real strategic engagement (Amazon, 2026-03-27).
- **D/W/30-day cadence** — no 90/180/365-day metrics; long-horizon outcomes mapped to ≤30-day leading-indicator proxies.

[Unreleased]: https://github.com/EvXata/deepeval-bcg/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/EvXata/deepeval-bcg/releases/tag/v0.1.0

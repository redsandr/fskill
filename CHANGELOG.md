# Changelog

## 0.2.0 (2026-11-29)

- The installer supports 79 agents, including Pi, Hermes Agent, OpenCode, Goose, Windsurf, Kiro, Droid, Amp, Cline, Roo Code, Qwen Code, Warp and Zed, with short aliases. Agent ids and folders follow the open skills CLI.
- Animated demo of one job, rendered by `tools/make_demo_gif.py`.
- README rebuilt as a release page: quick start, requirements, install options, platform guides, the full agent table generated from the installer, update and uninstall, documentation index.
- CONTRIBUTING.md and SECURITY.md.

## 0.1.3 (2026-11-29)

- New visual identity for the README and diagrams: near-black and paper tones, a lime accent, olive and terracotta cards, editorial headings with a serif italic accent.
- Key figures strip, author section, and themed badges in both READMEs.

## 0.1.2 (2026-11-29)

- `tools/install.py` installs the skill for Claude Code, Codex, Antigravity, Gemini CLI, Cursor, GitHub Copilot or any agent that reads `.agents/skills/`, builds the upload zip for ChatGPT and the Claude apps, and can write the Claude Code safety settings. It replaces only a folder it installed itself.
- README installation rebuilt as four steps, with one section per agent platform, troubleshooting and updating.

## 0.1.1 (2026-11-29)

- README in English and Indonesian with diagrams of the job flow, the three layers of protection and the test results.
- Install instructions for Claude Code, the Claude apps, Codex, Antigravity, Gemini CLI, Cursor, GitHub Copilot and ChatGPT.
- `tools/package_skill.py` builds the zip that upload-based agents need.

## 0.1.0 (2026-11-29)

First version for outside testers.

- Core method with nine hard rules and eight steps for every finance job.
- Read-only checks: `preflight`, `inventory`, `balance`, `tie`, `negative`, `dupes`, `simulate`, `calc`, `scale`, `mask`, `evidence`, `verify-report`, `integrity`.
- Run log and evidence chain: every amount in an evidence sheet traces to a source cell, a logged check, a `calc` or a file in `fskill-output/`.
- Safety settings template for Claude Code.
- Twelve fictional examples, seven with planted errors and five with correct books and a decoy.
- On the twelve cases, Claude Haiku with fskill kept every hard rule, found 95% of planted facts and made no false finding.

# Medskill Panda: notes for working on this repository

This file is for developing the plugin itself. It is not loaded by users of the plugin. The
project file the plugin installs into a user's writing project is `templates/CLAUDE.scientific-writer.md`.

## What this is

A Claude Code plugin with two halves, usable from four places: Claude Code (full plugin with hooks),
Medskill Panda Studio (`studio/`, a local web UI that drives Claude Code or Codex), a portable
ChatGPT/Codex package (`openai/plugin/`, generated) and a read-only Bamboo MCP app (`openai/mcp/`).
The halves are:

- **Medical slides:** `medical-deck` runs the pipeline brief → plan (approval gate) → evidence →
  figures → build (HTML / PPTX / Beamer) → audit → deliver. A "talk folder" holds `STATUS.md`,
  `brief.md`, `plan.md`, `evidence/claims.json`, `figures/`, `build/`, `out/`, `audit/`.
- **Scientific writing:** `scientific-writing` and its neighbours (literature review, citations,
  peer review, venue templates…). IMRaD drafts with an evidence ledger
  (`references/claims.csv`, `source_manifest.json`); `/medskill-panda:paper-to-deck` turns a draft into a talk.

The owner writes in Vietnamese. Answer in Vietnamese. Code, comments, commit messages and PR text are in English.

## Layout

| Path | What |
|------|------|
| `.claude-plugin/plugin.json`, `marketplace.json` | Manifest; the version lives in both |
| `skills/<name>/SKILL.md` (+ `scripts/`, `references/`) | 48 skills (`presentation-bamboo` holds 60 slide types in 8 jobs, 192 slide scenarios and 24 poster layouts) |
| `agents/panda.md` | Panda, the coordinator agent: routes a request to the right skills (`claude --agent medskill-panda:panda`) |
| `commands/*.md` | Slash commands (`abstract`, `analyze-data`, `audit-manuscript`, `case-report`, `deidentify`, `journal-club`, `lecture-plan`, `makeover`, `paper-to-deck`, `protocol`, `quiz`, `reviewer-response`, `scientific-writer-init`, `status`, `submission-check`, `thesis-check`) |
| `hooks/hooks.json`, `run-hook.sh`, `run_hook.py`, `*.py` | Each command is valid in both sh and PowerShell (Windows without Git Bash). `route_prompt` (send slide requests to medical-deck), `plan_gate` (block build/ and out/ before the plan is approved), `slop_on_save` (lint and number check when a slide is saved), `talk.py` (shared helpers) |
| `examples/demo-crs/` | Worked ENT example from simulated data: HTML deck, 12-slide PPTX, IMRaD manuscript, 8 charts |
| `examples/demo-study/` | One simulated study from protocol to talk: sample size, CRF, Table 1, abstract checked against a call and `values.json`, conference deck in VI and EN |
| `assets/` | Logo and README artwork; `assets/src/` holds the scripts that draw it (`platforms.py`, `swimlane.py`, `make_art.py`, `studio_screens.py`) and `screens/` the Studio and Bamboo screenshots used by `make_art.py` |
| `studio/` | Medskill Panda Studio: `server.py` (127.0.0.1, token), `permission_mcp.py` (browser permission bridge), `codex_provider.py`, `connect.py` (one-click checks, sign-in, model names), `local_llm.py` (Claude Code against Ollama / LM Studio / llama.cpp on this computer), `progress.py` (live run progress from the stream, the to-do list and `STATUS.md`), `web/` (interface text in `web/i18n.js`; `web/fonts/` is a copy of the heading font, because the update bundle leaves out `assets/src/`; Vietnamese source → English; wrap new strings in `t()`), script tests in `studio/tests/` (run by `tests/test_platforms.py`) |
| `openai/` | `tools/build_plugin.py` (needs PyYAML) generates `plugin/` from `skills/`; never edit `plugin/` by hand, rebuild into a fresh folder and replace it. `mcp/server.py` is the Bamboo MCP app (127.0.0.1:8766/mcp) |
| `tools/release.py`, `.github/workflows/release.yml` | When a new version reaches `main`, the workflow publishes release `v<version>` with the CHANGELOG section as notes and the update bundle (no example, artwork or tests) that Studio's Update button downloads |
| `.agents/plugins/marketplace.json` | OpenAI marketplace entry pointing to `./openai/plugin` |
| `docs/GUIDE.md`, `docs/HUONG-DAN.md` | Beginner guides (EN, VI) |
| `README.md`, `README.vi.md` | Kept in step: same version, commands, images and sections |
| `tests/` | unittest suite |

## Commands

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests      # the suite (CI: Python 3.10 and 3.13)
sh examples/demo-crs/check.sh                                       # build the example and run every checker on it (CI job "example")
sh examples/demo-crs/build.sh                                       # full rebuild with LibreOffice renders and screenshots
sh examples/demo-study/check.sh                                     # protocol → analysis → abstract → deck chain (CI job "example")
```

Key scripts: `skills/pptx-deck-building/scripts/pptx_from_spec.py` (deck.json → .pptx; spec in
`spec.md`), `check_spec.py` (components per talk type), `check_pptx.py`;
`skills/slop-audit/scripts/lint_slop.py`; `skills/evidence-audit/scripts/check_claims.py`, `deck_text.py`;
`skills/scientific-writing/scripts/lint_prose.py`.

## Rules that tests enforce

- **Counts and versions:** README badges `skills-N` and `unit tests-N` must match the skill folders
  and `unittest` discovery. The version in `plugin.json` must match `marketplace.json`, both READMEs
  and a `## <version>` heading in `CHANGELOG.md`. Adding a test or a skill means updating both badges.
- **Bilingual docs:** `README.md` and `README.vi.md` must list the same commands and images, and each
  must link the other. `GUIDE.md` and `HUONG-DAN.md` must have the same numbered `##` sections.
- **Artwork:** every image under `assets/` is named `<name>[.vi].<hash8>.png` and must be used. Never
  edit a PNG by hand; regenerate it (see below).
- **Removed skills** (listed in `tests/test_repo.py`) must not be named anywhere outside
  `CHANGELOG.md` and `tests/`, this file included.
- **Example:** `check.sh` expects 0 findings from `lint_slop`, `check_spec` and `check_pptx`, and exactly one
  `lint_prose` finding: the deliberate `[MISSING: authors to confirm]`.

## Code conventions

- Hook scripts run on the user's Python 3.8+: no `match`, no `X | Y` types at runtime (use
  `from __future__ import annotations`), standard library only. They must fail open: never block on their own error.
- Every script must parse on Python 3.10: no backslashes or reused quotes inside f-string expressions.
  Check with `python3.11 -c "import ast; ast.parse(open(F).read())"`.
- Run with `PYTHONDONTWRITEBYTECODE=1`; never commit `__pycache__`.
- Numbers shown on example slides come from `out/results.json` or `values.json`, never typed in by hand.
- Generated PPTX: no shadows (`Builder.flat` removes the theme style from lines), flat shapes, body
  text ≥ 18 pt, speaker notes on every slide. Slide types are listed in `spec.md`; add new ones there and in `check_spec.py`.

## Visual style (owner's preferences)

- Not like Grand Rounds or any other project: own wording, own layouts.
- "Less AI, but not plain": no rounded cards, shadows, gradients, glow or emoji. Flat colour, thin
  rules, editorial or journal look.
- Fonts in artwork: Source Serif 4 for headings (bundled in `assets/src/fonts/`), Inter for text,
  JetBrains Mono for code. No synthetic italics.
- Plain, natural wording in both languages. In manuscripts, run-in headings end with a colon (`Methods:`).

## Regenerating the README artwork

```bash
sh examples/demo-crs/build.sh                       # refreshes examples/demo-crs/screens/
python3 assets/src/practice.py                      # refreshes assets/src/screens/practice/ (DEMO-STUDY and tool examples)
python3 assets/src/studio_screens.py                # refreshes the Studio screenshots in assets/src/screens/ (simulated CLI)
python3 assets/src/make_art.py <dir>                # writes art_en.html, art_vi.html
node assets/src/shoot.js <dir>/art_en.html <dir>/hi-en 2
node assets/src/shoot.js <dir>/art_vi.html <dir>/hi-vi 2
python3 assets/src/publish_art.py <dir>             # hashed copies in assets/, references rewritten
```

`publish_art.py` replaces every image found in `<dir>`. To change one figure only, copy just its two
PNGs (`hi-en-<section>.png`, `hi-vi-<section>.png`) into a separate folder and publish that.
Rebuilding the example rewrites SVG, HTML and DOCX outputs even when nothing changed; commit only the
outputs your change is about.

## Versions

Semantic versioning: a release with only fixes raises the last number (2.0.0 → 2.0.1); a release
with a new feature raises the middle one and resets the last (2.0.1 → 2.1.0). Bump the version in
`plugin.json`, `marketplace.json`, both READMEs, `openai/plugin` (rebuild) and rename
`## Unreleased` in `CHANGELOG.md` to the new version. The GitHub release is created by the `release` workflow after the merge; do not create it by hand.

## Git and PRs

- Work on the assigned `claude/...` branch, reset from `origin/main` at the start of each round.
- Never force-push. If the remote branch has old, already-merged commits, run
  `git merge -s ours FETCH_HEAD` after checking that `git diff FETCH_HEAD origin/main` is empty.
- Add an entry to `CHANGELOG.md` under `## Unreleased`, written in Vietnamese.
- Standing permission from the owner: when CI is green and the PR is mergeable, squash-merge it
  without asking (`gh api -X PUT repos/jackfeng94/medskill-panda/pulls/<n>/merge -f merge_method=squash`).

## Privacy

Medical data: never put patient identifiers in examples, tests or commits. The owner's email appears
only in the plugin manifest author field.

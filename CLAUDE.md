# dev-journal: contributor guide

This repository is the **source** of the `dev-journal` Agent Skill. You are working on the skill itself, not running it. To run it, install `dev-journal/` as described in the README and use it from any project folder.

## Rules for changes

1. **Only `dev-journal/` ships.** Anything a user needs at runtime lives inside it. Outside it the repository holds only the README, this file, the LICENSE, `.gitignore`, `tests/` and `.github/` (cover image and CI).
2. **The skill is self-contained.** Nothing inside `dev-journal/` may depend on files outside it. Paths in skill files are relative to the skill folder.
3. **No personal setup in the skill.** No real paths, audiences, content strategies, Notion links or names. Anything user-specific belongs in the user's config file (schema in `references/config.md`), never in `SKILL.md`, the scripts or the examples.
4. **No personal or client data.** Examples use invented projects and the `/Users/demo` home. Never commit real transcripts, digests or journal entries.
5. **Scripts use the Python standard library only**, run on Python 3.10+, never touch the network, and only read transcripts and the config. Writing the entry is the agent's job, not a script's.
6. **One source of truth per contract.** The config schema lives in `references/config.md` and the defaults in `scripts/journal_config.py`; keep them in sync and point to them instead of restating them.

## Before you commit

- `python3 -m unittest discover tests` passes.
- After changing `collect_sessions.py`, regenerate the demo digest with the command in `dev-journal/examples/demo/README.md` and review the diff of `expected/digest.md`.
- After changing the entry structure in `SKILL.md`, update `examples/demo/expected/entry.md` to match.
- After changing the config schema, update `references/config.md`, `assets/config.example.json` and the defaults in `journal_config.py` together.

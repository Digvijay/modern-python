# AGENTS.md

Instructions for coding agents working in this repository. Humans are welcome to read it too.

## What this is
A course on modern Python for developers whose first draft is written by an AI assistant. Each folder in
`lessons/` has a chapter (`README.md`), the programs it runs and a `verify.sh` that proves its claims.

## Commands
- Run a program: `uv run python lessons/05-functions/fixed.py`
- Check one lesson: `bash lessons/05-functions/verify.sh`
- Follow a chapter's commands in order: `python3 scripts/replay.py lessons/05-functions/README.md | bash`
- Check all lessons: `bash scripts/verify_all.sh`
- Grade the capstone: `bash capstone/check.sh solution`
- Check links and structure: `python3 scripts/check_repo.py`
- Rebuild the glossary after editing a word table: `python3 scripts/build_glossary.py`

## Conventions
- Follow [CONTRIBUTING.md](CONTRIBUTING.md). Lesson 05 is the reference.
- Files named `draft` and `broken` are flawed on purpose. Do not repair them.
- Python 3.15. Packages are pinned in `uv.lock`; change them with `uv add`.

## Boundaries
- Never commit secrets, keys or tokens.
- All scenario data is fictional. Keep it that way.
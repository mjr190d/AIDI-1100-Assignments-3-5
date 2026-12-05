# AGENTS.md

Course project for AIDI-1100: Queens home-sale classifier, built across Assignments 3, 4 and 5.

> Harness is still being built. Until it is, follow this file only.

## Where things are
- `harness/` — the harness: stages, skills, checks, glossary. **Read `harness/README.md` first.**
- `projects/assignment-N/` — one folder per assignment. `brief.md` is the instructor's spec (read-only). The submission file (`A3.md`, …) lives beside it.
- `data/raw/` — 2024 + 2025 Queens sales workbooks and PLUTO 24v2 CSV. Shared by all assignments. Gitignored; never edit raw files.

## Current focus
- Assignment 3 (`projects/assignment-3/`). Assignments 4 and 5 are not started.

## Rules
- Python via `uv` (`uv run ...`, `uv add ...`). Python 3.12.
- Don't read `pluto_24v2.csv` whole into context (368 MB); query it with code.
- The user makes the decisions; ask before choosing anything that goes into a submission.

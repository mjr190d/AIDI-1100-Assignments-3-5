# AGENTS.md

Course project for AIDI-1100 (instructor: Bipin). Given a Queens address and a proposed sale date, predict whether the sale will be above the ZIP median of the preceding 12 months. One project across Assignments 3, 4 and 5.

## Start here (every session)
1. Read [`harness/voice.md`](harness/voice.md): how to talk to the user.
2. Read [`GLOSSARY.md`](GLOSSARY.md): use its terms exactly.
3. Find the current assignment below, then open **only** the stage contract its route names.

## Current focus
**Assignment 5** (next): FastAPI serving and ETL. Brief: [`projects/assignment-5/brief.md`](projects/assignment-5/brief.md). A3 and A4 are done; A4 hand-off is in `artifacts/` (model, metadata, saved example).
**Current stage: [03_build](harness/stages/03_build/CONTEXT.md)** for A5, in progress: code and tests built 2026-12-15, the user is rewriting `A5.md` Part 1. (A4 finished 2026-12-12: 04_validate review passed, recording linked, pushed.) Update this line when a stage ends.

## Routes
| Work | Stages, in order | Ends with |
|---|---|---|
| **A3** · framing, decisions, features | [01_understand](harness/stages/01_understand/CONTEXT.md) → [02_design](harness/stages/02_design/CONTEXT.md) | `uv run python harness/checks/a3_check.py` passes, then the user reads `A3.md` |
| A4 · training pipeline, experiments (done) | [03_build](harness/stages/03_build/CONTEXT.md) → [04_validate](harness/stages/04_validate/CONTEXT.md) | `uv run pytest` passes, then the user reads `A4.md` |
| **A5** · FastAPI serving, ETL | [03_build](harness/stages/03_build/CONTEXT.md) → [04_validate](harness/stages/04_validate/CONTEXT.md) | `uv run pytest` passes, then the user reads `A5.md` |
| Change the harness itself | [`harness/README.md`](harness/README.md) | `doc-check` skill |

## Where things are
| Path | What |
|---|---|
| `harness/` | Stages, checks, voice, references. Map: [`harness/README.md`](harness/README.md) |
| `harness/references/lectures/` | Bipin's lecture notes (Nov 10, 12, 24, 26, Dec 1). Read its README before planning or changing the harness |
| `harness/references/pluto-data-dictionary.md` | PLUTO columns. Use it instead of the PDF |
| `.claude/skills/` | Skills (list in `harness/README.md`) |
| `projects/assignment-N/` | `brief.md` (read-only) and the submission (`A3.md`, …) |
| `data/raw/` | Sales workbooks + PLUTO 24v2. Gitignored; never edit |
| `src/queens/` | Project code: `pipeline` (labelled table), `features` (shared with A5), `experiment`, `train_final`, `holdout`, `explain`; A5: `etl` (DuckDB import), `address`, `serving`, `api` (`/predict`) |
| `lab/runs/<run>/` | One experiment each: `config.yaml` + `results.json`. `lab/holdout/` is scored once and locked; never delete it |
| `artifacts/` | A4 hand-off for A5: `model.joblib`, `metadata.json`, `example.json` |
| `tests/` | `uv run pytest` |

## Rules
- **The user decides.** Act on routine work. Ask before anything that goes into a submission (`human-call` skill).
- Plans: 3–5 bullets, then work.
- Python via `uv` (`uv run …`). Python 3.12 or later (runs on 3.14).
- Never load `pluto_24v2.csv` (368 MB) into context; query it with code.
- Submissions are jot notes in the user's words, at most 4 per decision.
- Commit at meaningful checkpoints (end of a stage), not after every edit.
- At about 60% context, run `handoff` and start a fresh session.

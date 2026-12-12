# 03_build · Implement the decisions

One job: build exactly what 02_design decided. Status: **in progress** (A4, from 2026-12-11). A5 not started.

## Inputs
- The decisions in the previous submission (`A3.md` for A4; `A3.md` + `A4.md` for A5) and the current brief.
- [`GLOSSARY.md`](../../../GLOSSARY.md).

Do not load: 01_understand, 02_design, the lecture notes.

## Process
1. Short plan (3–5 bullets); the user agrees.
2. A4: training-data pipeline, then models and experiments in an ML lab folder (data, experiments, evaluate), with configs and results saved.
3. A5: FastAPI endpoint and the pipeline that builds features from a **Request**. Training and serving share the same feature code.
4. Small, checkable steps; write a test for each rule the brief sets.
5. A decision that changes what `A3.md` said goes back to the user first.

## Outputs
- Code and configs in the repo; the submission file (`A4.md`, `A5.md`).

## Check
- Tests pass (`uv run pytest`). Then 04_validate.

_To be detailed when A4 starts._

# 03_build · Implement the decisions

One job: build exactly what 02_design decided. Status: A4 **done** (2026-12-11 → 12). A5 **in progress** (2026-12-15: ETL, lookup, /predict and tests built; spec with the user).

## Inputs
- The decisions in the previous submission (`A3.md` for A4; `A3.md` + `A4.md` for A5) and the current brief.
- [`GLOSSARY.md`](../../../GLOSSARY.md).

Do not load: 01_understand, 02_design, the lecture notes.

## Process
1. Short plan (3–5 bullets); the user agrees.
2. A4 (as done): Part 1 spec drafted in `A4.md` first, for the user to rewrite → `queens.pipeline` (one command; reference counts as tests) → one `lab/runs/<run>/config.yaml` per run; a comparison refuses to run until the user's `expected` line is filled → user picks the model → `queens.train_final` saves `artifacts/` → `queens.holdout` scores Jul–Dec once and locks → `queens.explain` (SHAP, PSI).
3. A5: FastAPI endpoint and the pipeline that builds features from a **Request**. Training and serving share the same feature code.
4. Small, checkable steps; write a test for each rule the brief sets.
5. A decision that changes what `A3.md` said goes back to the user first.
6. Tune once in the base run and reuse its settings (`params_from`), so each comparison changes one thing.
7. Never delete `lab/holdout/holdout.json` or rerun the holdout.

## Outputs
- Code and configs in the repo; the submission file (`A4.md`, `A5.md`).

## Check
- Tests pass (`uv run pytest`). Then 04_validate.


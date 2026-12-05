# 02_design · Decide how we will build it

One job: make the research decisions and pick the features, each with a *why* that fits the data and the chosen models.

## Inputs
- Settled framing from 01_understand (Part 2 of the submission file).
- The brief's design parts (A3: Parts 3 and 4).
- [`GLOSSARY.md`](../../../GLOSSARY.md), [`pluto-data-dictionary.md`](../../references/pluto-data-dictionary.md).
- Lecture guidance only if needed: [`lectures/2026-11-26.md`](../../references/lectures/2026-11-26.md) (baseline, metric, holdout, features at prediction time).

Do not load: 03_build or 04_validate, the PLUTO CSV whole.

## Process
1. Go through the decisions one at a time. For each: 2–3 options, a recommendation, and the data check behind it (e.g. share of 1s, outlier counts, PSI between periods). Use a sub-agent for web research so the main context stays small.
2. Keep decisions consistent with each other: preprocessing fits the models; the metric fits the user's decision; validation respects time order.
3. Features: only ones buildable from an address and a **Proposed sale date**. Confirm each PLUTO column exists in 24v2.
4. The user makes each call. Write it as jot notes (at most 4).
5. A decision that is hard to reverse and surprising gets a short record in `harness/decisions/` (see `domain-modeling`).

## Outputs
- A3: **Parts 3 and 4** of `projects/assignment-3/A3.md`. EDA screenshots in `projects/assignment-3/eda/`.

## Check
- `uv run python harness/checks/a3_check.py` passes: jot notes, PLUTO columns, label counts.
- The user reads Parts 3–4 and says yes.
- Run `doc-check`. Then commit: this is the end of A3's route.

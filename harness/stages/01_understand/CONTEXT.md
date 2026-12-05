# 01_understand · Frame the problem

One job: agree what we are predicting, for whom, and from what, before any design.

## Inputs
- The assignment brief (`projects/assignment-N/brief.md`): the parts on framing.
- [`GLOSSARY.md`](../../../GLOSSARY.md).
- Data facts: query `data/raw/` with code; column meanings from [`pluto-data-dictionary.md`](../../references/pluto-data-dictionary.md).
- Earlier notes, e.g. [`projects/assignment-3/notes/`](../../../projects/assignment-3/notes/).

Do not load: other stages, all three lecture files, the PLUTO CSV whole.

## Process
1. Run `in-your-own-words`: restate the goal and problem; the user confirms.
2. Run `grilling` + `domain-modeling` on the framing questions, in this order: user and decision → example request and response → what one row is → a feature that would leak.
3. Check every factual claim against the data with code (counts, shares, column names). Record the numbers.
4. Update `GLOSSARY.md` the moment a term is settled.
5. The user writes or approves each answer as jot notes (at most 4) in the submission file.

## Outputs
- A3: **Part 2** of `projects/assignment-3/A3.md`. Working notes in `projects/assignment-3/notes/`.
- An updated `GLOSSARY.md`.

## Check
- The user reads Part 2 and says yes.
- `uv run python harness/checks/a3_check.py` passes the jot-note and label checks.
- Run `doc-check`.

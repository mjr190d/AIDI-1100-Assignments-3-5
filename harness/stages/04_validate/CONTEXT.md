# 04_validate · Prove it works

One job: show the built work matches the decisions and the brief, with evidence the user can check quickly. Status: A4 **done** (2026-12-12, all checks passed). A5 **not started**.

## Inputs
- What 03_build produced, the brief's marking table, the decisions it implements.

Do not load: 01_understand, the lecture notes.

## Process
1. Review in a fresh session (not the one that wrote the code).
2. Run the checks the brief asks for; record exact commands and results.
3. A4: holdout evaluated once, at the end. A5: a good address and a problem address.
4. List what was not checked.
5. A4 (as done): rerun the pipeline, `pytest`, every `lab/runs` config (copy `results.json` aside; put the originals back if only time stamps changed), the holdout refusal, and the `artifacts/` load; check every `A4.md` number against its result file. Report problems; never edit the user's wording.

## Outputs
- Evidence (commands and results) reported to the user; fixes to the submission only with their yes.

## Check
- The user reviews the evidence and says it is enough. Run `doc-check`, then commit.


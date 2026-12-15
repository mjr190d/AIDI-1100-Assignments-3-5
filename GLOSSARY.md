# Queens home-sale classifier

Shared language for the project, so the user and the agent mean the same thing. Terms only: decisions live in `A3.md`, PLUTO's columns in [`harness/references/pluto-data-dictionary.md`](harness/references/pluto-data-dictionary.md). Maintained with the `domain-modeling` skill.

## Data

**Sale**:
One row of a Department of Finance sales workbook (2024 or 2025): a recorded transfer of a property, with a **Sale date** and a **Sale price**.
_Avoid_: transaction, deal

**Sale date**:
The date the **Sale** was recorded in the workbook.
_Avoid_: closing date

**Sale price**:
The price recorded for a **Sale**.
_Avoid_: value, assessed value

**Lot**:
One NYC tax lot, identified by its **BBL**. PLUTO has one row per **Lot**.
_Avoid_: parcel, property (when you mean the record)

**BBL**:
Borough, block and lot: the key that joins a **Sale** to its **Lot** in PLUTO. Queens is borough 4.
_Avoid_: ID, address

**PLUTO ZIP**:
The ZIP code PLUTO gives a **Lot**. The only ZIP used for **Comparison sales**, not the workbook's ZIP.
_Avoid_: postal code, neighbourhood

**Building class category**:
The workbook's text category of a **Sale**, e.g. `01 ONE FAMILY DWELLINGS`. Categories `01`–`03` are one- to three-family homes.
_Avoid_: building class (that is PLUTO's two-letter `bldgclass`)

## Labels

**Eligible sale**:
A **Sale** in **Building class category** `01`–`03`, with a **Sale price** of $10,000 or more, that matches a **Lot** with a valid **PLUTO ZIP**.
_Avoid_: valid sale, clean sale

**Comparison window**:
The 12 months before a **Sale**, ending the day before its **Sale date**.
_Avoid_: lookback, recent

**Comparison sales**:
The **Eligible sales** in the same **PLUTO ZIP** during the **Comparison window**. Taken from 2024 and 2025.
_Avoid_: comps, neighbours

**Label**:
For a 2025 **Eligible sale**: `1` if its **Sale price** is above the median of its **Comparison sales**, `0` if equal or below.
_Avoid_: target, class (when you mean the column)

**Labelled sale**:
A 2025 **Eligible sale** with at least 20 **Comparison sales**, so it has a **Label**. 7,894 in the data.
_Avoid_: training example

## Prediction

**Request**:
What `/predict` receives in A5: an address (or a **BBL**, the way out of an ambiguous address) and a **Proposed sale date**. Nothing else.
_Avoid_: query, input row

**Proposed sale date**:
The date in a **Request** that the user wants a prediction for. Plays the role of the **Sale date**.
_Avoid_: prediction date

**Leak**:
A feature known in the data but not at the time of a **Request**.
_Avoid_: data leakage (fine in prose), cheating feature

**Development period**:
**Labelled sales** dated January–June 2025, used for training and cross-validation.
_Avoid_: train set

**Holdout period**:
**Labelled sales** dated July–December 2025, used once for the final evaluation.
_Avoid_: test set, validation set

## Experiments

**Run**:
One experiment, defined by a `config.yaml` in `lab/runs/<run>/` with its `results.json` beside it. Named `r…` for base runs and `c…` for comparisons.
_Avoid_: trial (that is one Optuna setting inside a run), job

**Benchmark**:
The run that always predicts the training share of `1`s. Every model must beat its Brier score.
_Avoid_: baseline model, dummy

**Comparison**:
A run that changes one thing from the run it `compares_to`, with the user's `expected` line written before it runs.
_Avoid_: test (that word is kept for the **Holdout period** and for `pytest`)

**Chosen model**:
The model the user picked from the comparisons (A4: `r2_catboost`), fitted on the whole **Development period** and saved in `artifacts/`.
_Avoid_: best model, final model (in prose fine)

**Saved example**:
One **Lot** and date stored in `artifacts/example.json` with its raw inputs, features and prediction, so serving can prove it builds the same features.
_Avoid_: test case, sample

## Serving

**Data contract**:
The rules a record must pass before the import loads it, e.g. a 10-digit Queens **BBL**, a five-digit **PLUTO ZIP**, a parseable **Sale date**, a non-negative **Sale price**. Set in `queens.etl`.
_Avoid_: validation (fine in prose), schema (that is the table's columns and types)

**Rejected record**:
A record that broke the **Data contract**. It goes to the `rejects` table with its reason, never into `lots` or `sales`.
_Avoid_: error row, bad data (fine in prose)

**Feature parity**:
The features the serving path builds for the **Saved example** equal the ones training built, exactly.
_Avoid_: consistency check

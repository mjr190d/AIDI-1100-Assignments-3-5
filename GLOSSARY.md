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
What the model receives in A5: an address and a **Proposed sale date**. Nothing else.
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

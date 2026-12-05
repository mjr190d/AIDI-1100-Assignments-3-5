# Part 2 · Framing: working notes

Status: **options only, not decided yet.** Final decisions go in `../A3.md` as jot notes, in my own words.

## Data check (run 2026-12-01)

Labels rebuilt from the raw files with the task rules. All four counts match the reference counts in the A4 brief.

| Check | Ours | Reference |
|---|---|---|
| 2025 eligible sales joined to PLUTO | 7,908 | 7,908 |
| Labelled rows (≥ 20 comparison sales) | 7,894 | 7,894 |
| Jan–Jun · share of 1s | 3,750 · 54.1% | 3,750 · 54.1% |
| Jul–Dec · share of 1s | 4,144 · 53.1% | 4,144 · 53.1% |

Also found:
- 239 lots have more than one labelled 2025 sale. One lot has 34.
- 484 date + price pairs appear on more than one lot, likely one deed covering several lots.
- 35 labelled rows have `yearbuilt = 0`.

Data notes:
- The workbook header is on row 7. Rows 1–6 are titles.
- `BUILDING CLASS CATEGORY` is text, e.g. `01 ONE FAMILY DWELLINGS`.
- PLUTO `zipcode` loads as a float, and 591 Queens lots have no ZIP.

## 1. The user and their decision

- **Options:** a homeowner deciding whether to list now and at what price; a buyer judging an offer; an agent pricing a listing; a lender sanity-checking a deal.
- **Recommended:** the homeowner or seller choosing listing price and timing. The sale date is the lever they control.
- **Class or probability:** both. The class is the quick answer. The probability says how confident to be (0.52 is a coin flip, 0.85 is a reason to price high). It also sets up probability metrics in Part 3.8.
- **Decision:** a **seller** deciding when to list and at what price; the model returns **both** a class and a probability (user, 2026-12-05).

## 2. Example input and output

```json
// request
{ "address": "70-03 WOODSIDE AVENUE, Queens, NY 11377", "sale_date": "2025-03-15" }

// response (probability is illustrative)
{ "bbl": "4013100...", "zip": "11377", "prob_above_median": 0.41, "class": 0,
  "comparison_sales": 139, "model_version": "...", "pluto_version": "24v2" }
```

- The address is a real PLUTO lot, with a real 2025 sale (2025-01-16, $876,000, label 0).
- **Open:** should the response include the ZIP median price? It would help the seller, but A5 would then also need the sales data, not just PLUTO.
- **Decision:** include the ZIP median price in the response (user, 2026-12-05). For this request: ZIP 11377, 146 comparison sales, median **$1,035,000** (checked with `harness/checks/labels.py`). Consequence: A5 also loads the sales data, not just PLUTO.
- The user asked about postal code M1V 2M2: it is Canadian (Toronto), outside the Queens data, so it can't be the example.

## 3. What one training row represents

- **Options:**
  - **One eligible, labelled 2025 sale (a sale event, not a lot).** Recommended: the label belongs to a sale on a date, and the same house can land on different sides of the median at different times.
  - One lot, using only its latest sale. Simpler, but it throws away data and departs from the reference counts.
- **Several sales of the same lot:**
  - Keep all of them, which matches the reference 7,894 (recommended).
  - Or drop the multi-lot deeds. That is a deliberate difference from the reference, and `A4.md` must explain it.
- **Either way:** keep a lot's sales on the same side of each CV split, so the model isn't scored on a house it has already seen.
- **Decision:** one row per labelled 2025 sale; keep repeat sales of the same lot (user, 2026-12-05). Matches the reference 7,894.

## 4. One feature that would leak

- **ZIP price level computed over all of 2025** (recommended). It looks like a harmless neighbourhood feature, but it uses sales after the prediction date, and possibly the sale itself.
- **The sales workbook's own fields** (`GROSS SQUARE FEET`, `TAX CLASS AT TIME OF SALE`). They exist only because the sale was recorded; a request gives only an address and a date.
- **Assessed value from a later PLUTO release.** It can reflect the sale itself.
- **Decision:** the ZIP price level computed over all of 2025 (user, 2026-12-05).

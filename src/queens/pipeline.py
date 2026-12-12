"""Rebuild the labelled table from the raw files in one command:

    uv run python -m queens.pipeline

raw workbooks + PLUTO -> Eligible sales -> 2025 sales with >= 20 Comparison sales
-> Label + features (features.py) -> data/processed/labelled.parquet
"""

import pandas as pd

from queens.data import ROOT, eligible_sales, load_pluto
from queens.features import ALL_FEATURES, build_features, comparison_prices

OUT = ROOT / "data" / "processed" / "labelled.parquet"
MIN_COMPS = 20
LABEL_YEAR = 2025


def period(date: pd.Timestamp) -> str:
    """Development period (Jan-Jun 2025) or Holdout period (Jul-Dec 2025)."""
    return "development" if date.month <= 6 else "holdout"


def build_labelled_table() -> tuple[pd.DataFrame, dict]:
    pluto = load_pluto()
    sales = eligible_sales(pluto)
    lots = pluto.set_index("bbl").to_dict("index")
    target = sales[sales["date"].dt.year == LABEL_YEAR]

    rows = []
    by_zip = {z: g for z, g in sales.groupby("zip")}
    for sale in target.itertuples(index=False):
        zip_sales = by_zip[sale.zip]  # same result as passing all sales; just faster
        comps = comparison_prices(zip_sales, sale.zip, sale.date)
        if len(comps) < MIN_COMPS:
            continue
        median = float(pd.Series(comps).median())
        feats = build_features(lots[sale.bbl], sale.date, zip_sales)
        rows.append({
            "bbl": sale.bbl, "address": sale.address, "date": sale.date,
            "price": sale.price, "period": period(sale.date),
            "n_comps": len(comps), "comp_median": median,
            "label": int(sale.price > median),  # equal -> 0
            **feats,
        })

    table = pd.DataFrame(rows)
    counts = {"eligible_2025_joined": len(target), "labelled": len(table)}
    for p in ("development", "holdout"):
        part = table[table["period"] == p]
        counts[p] = len(part)
        counts[f"{p}_share_1"] = round(100 * part["label"].mean(), 1)
    return table, counts


def main() -> None:
    table, counts = build_labelled_table()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    table.to_parquet(OUT, index=False)
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(table)} rows, features {ALL_FEATURES}")
    for k, v in counts.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()

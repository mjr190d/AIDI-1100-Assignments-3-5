"""Rebuild the A3 labels from the raw files, using the rules in GLOSSARY.md.

Used by a3_check.py to confirm our label counts match the reference counts in the A4 brief.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PLUTO = RAW / "pluto_24v2" / "pluto_24v2.csv"


def load_sales(year: int) -> pd.DataFrame:
    df = pd.read_excel(RAW / f"{year}_queens.xlsx", header=6)  # header is on row 7
    df.columns = [" ".join(str(c).split()) for c in df.columns]
    return df.rename(columns={
        "BLOCK": "block", "LOT": "lot", "SALE PRICE": "price", "SALE DATE": "date",
        "BUILDING CLASS CATEGORY": "category", "ADDRESS": "address",
    })[["block", "lot", "price", "date", "category", "address"]]


def load_pluto_zip() -> pd.DataFrame:
    p = pd.read_csv(PLUTO, usecols=["borough", "block", "lot", "zipcode"], low_memory=False)
    p = p[(p["borough"] == "QN") & p["zipcode"].notna()]
    p["zip"] = p["zipcode"].astype(int).astype(str).str.zfill(5)
    return p[["block", "lot", "zip"]]


def eligible_sales() -> pd.DataFrame:
    """Eligible sales from 2024 and 2025, joined to their PLUTO ZIP."""
    s = pd.concat([load_sales(2024), load_sales(2025)], ignore_index=True)
    s["date"] = pd.to_datetime(s["date"])
    s = s[s["category"].astype(str).str[:2].isin(["01", "02", "03"])]
    s = s[s["price"] >= 10_000]
    return s.merge(load_pluto_zip(), on=["block", "lot"], how="inner")


def labelled_sales(min_comps: int = 20) -> pd.DataFrame:
    """2025 eligible sales with >= min_comps comparison sales, plus their label."""
    s = eligible_sales().sort_values("date").reset_index(drop=True)
    out = []
    for _, g in s.groupby("zip"):
        dates, prices = g["date"].to_numpy(), g["price"].to_numpy()
        for i, row in g[g["date"].dt.year == 2025].iterrows():
            end = row["date"]  # window ends the day before the sale
            start = end - pd.DateOffset(months=12)
            lo = dates.searchsorted(start.to_datetime64(), "left")
            hi = dates.searchsorted(end.to_datetime64(), "left")
            comps = prices[lo:hi]
            if len(comps) >= min_comps:
                med = float(pd.Series(comps).median())
                out.append({**row.to_dict(), "n_comps": len(comps), "comp_median": med,
                            "label": int(row["price"] > med)})
    return pd.DataFrame(out)


if __name__ == "__main__":
    lab = labelled_sales()
    print(len(lab), "labelled sales; share of 1s:", round(lab["label"].mean(), 3))

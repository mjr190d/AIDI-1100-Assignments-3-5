"""Load the raw files and find the Eligible sales (GLOSSARY.md).

Raw files live in data/raw/ and are never edited. PLUTO is read column by column,
never whole.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PLUTO_CSV = RAW / "pluto_24v2" / "pluto_24v2.csv"
PLUTO_VERSION = "24v2"

# PLUTO columns the features read (see features.py), plus the join keys.
PLUTO_COLUMNS = ["borough", "block", "lot", "bbl", "zipcode", "bldgclass", "lotarea",
                 "bldgarea", "numfloors", "unitsres", "assesstot", "yearbuilt"]

MIN_PRICE = 10_000
CATEGORIES = ("01", "02", "03")  # one- to three-family homes


SALES_RENAME = {
    "BLOCK": "block", "LOT": "lot", "SALE PRICE": "price", "SALE DATE": "date",
    "BUILDING CLASS CATEGORY": "category", "ADDRESS": "address",
}


def read_sales_workbook(year: int) -> pd.DataFrame:
    """One year's workbook as recorded: columns renamed, values not parsed yet.

    The A5 ETL checks the values itself, so a bad date is rejected instead of crashing.
    """
    df: pd.DataFrame = pd.read_excel(RAW / f"{year}_queens.xlsx", header=6)  # header: row 7
    df.columns = [SALES_RENAME.get(" ".join(str(c).split()), str(c)) for c in df.columns]
    return df.loc[:, list(SALES_RENAME.values())]


def load_sales(year: int) -> pd.DataFrame:
    """One year's Department of Finance Queens sales workbook."""
    df = read_sales_workbook(year)
    df["date"] = pd.to_datetime(df["date"])
    return df


def load_pluto() -> pd.DataFrame:
    """Queens lots with a valid PLUTO ZIP, one row per Lot, keyed by BBL."""
    p = pd.read_csv(PLUTO_CSV, usecols=PLUTO_COLUMNS, low_memory=False)
    p = p[(p["borough"] == "QN") & p["zipcode"].notna()].copy()
    p["zip"] = p["zipcode"].astype(int).astype(str).str.zfill(5)
    p["bbl"] = p["bbl"].astype("int64").astype(str)
    return p.drop(columns=["borough"]).reset_index(drop=True)


def eligible_sales(pluto: pd.DataFrame | None = None) -> pd.DataFrame:
    """Eligible sales from 2024 and 2025, each with its Lot's BBL and PLUTO ZIP.

    Category 01-03, price >= $10,000, and a match to a Lot with a valid PLUTO ZIP.
    A price recorded on several lots stays as several rows (matches the reference counts).
    """
    pluto = load_pluto() if pluto is None else pluto
    s = pd.concat([load_sales(2024), load_sales(2025)], ignore_index=True)
    s = s[s["category"].astype(str).str[:2].isin(CATEGORIES)]
    s = s[s["price"] >= MIN_PRICE]
    s = s.merge(pluto[["block", "lot", "bbl", "zip"]], on=["block", "lot"], how="inner")
    return s.sort_values("date", kind="stable").reset_index(drop=True)

"""The feature module: one Lot's PLUTO record + a date + past Eligible sales -> features.

Training (pipeline.py) and serving (A5) both call build_features(), so the features
can't drift apart. Rules are from A3.md Parts 3-4:
- yearbuilt, bldgarea, unitsres of 0 are recording errors -> missing
- building age = the date's year - yearbuilt
- floor area per unit = bldgarea / unitsres
- ZIP median price = median of the Comparison sales (same ZIP, 12 months before the date)
- assess_to_zip_median = assesstot / ZIP median price (A4 comparison C4, not in A3)
"""

from collections.abc import Mapping

import numpy as np
import pandas as pd

# Order matters: the model is trained on columns in this order (saved in A4 Part 5 metadata).
# FEATURES = the 9 from A3 Part 4. ALL_FEATURES adds candidates a comparison may test;
# a run's config picks its list, and the chosen model's list is saved for A5.
FEATURES = [
    "bldgarea", "lotarea", "building_age", "area_per_unit", "numfloors",
    "assesstot", "zip", "bldgclass", "zip_median_price",
]
ALL_FEATURES = FEATURES + ["assess_to_zip_median"]
CATEGORICAL = ["zip", "bldgclass"]

ZERO_MEANS_MISSING = ("yearbuilt", "bldgarea", "unitsres")


def comparison_prices(sales: pd.DataFrame, zip_code: str, date) -> np.ndarray:
    """Prices of the Comparison sales for a ZIP and date.

    Window: from 12 months before the date up to the day before it. Sales on the date
    itself, or later, are never used (that would be a Leak).
    """
    date = pd.Timestamp(date)
    start = date - pd.DateOffset(months=12)
    s = sales[sales["zip"] == zip_code]
    in_window = (s["date"] >= start) & (s["date"] < date)
    return s.loc[in_window, "price"].to_numpy(dtype=float)


def _num(lot: Mapping, key: str) -> float:
    v = lot.get(key)
    if v is None or pd.isna(v):
        return np.nan
    v = float(v)
    if key in ZERO_MEANS_MISSING and v == 0:
        return np.nan
    return v


def _zip(lot: Mapping) -> str:
    z = lot["zipcode"]
    return str(int(float(z))).zfill(5)


def build_features(lot: Mapping, date, sales: pd.DataFrame) -> dict:
    """Features for one Lot on one date, in ALL_FEATURES order.

    lot: a PLUTO record (column names as in PLUTO: bldgarea, lotarea, yearbuilt, ...).
    date: the Sale date (training) or Proposed sale date (A5).
    sales: Eligible sales with columns zip, date, price. Only those before the date are used.
    """
    date = pd.Timestamp(date)
    zip_code = _zip(lot)
    yearbuilt = _num(lot, "yearbuilt")
    bldgarea = _num(lot, "bldgarea")
    unitsres = _num(lot, "unitsres")
    comps = comparison_prices(sales, zip_code, date)
    bldgclass = lot.get("bldgclass")
    zip_median = float(np.median(comps)) if len(comps) else np.nan
    assesstot = _num(lot, "assesstot")

    feats = {
        "bldgarea": bldgarea,
        "lotarea": _num(lot, "lotarea"),
        "building_age": date.year - yearbuilt,  # NaN if yearbuilt missing
        "area_per_unit": bldgarea / unitsres,  # NaN if either missing
        "numfloors": _num(lot, "numfloors"),
        "assesstot": assesstot,
        "zip": zip_code,
        "bldgclass": None if bldgclass is None or pd.isna(bldgclass) else str(bldgclass),
        "zip_median_price": zip_median,
        "assess_to_zip_median": assesstot / zip_median,  # NaN if either missing
    }
    return {f: feats[f] for f in ALL_FEATURES}

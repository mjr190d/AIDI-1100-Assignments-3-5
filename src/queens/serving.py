"""Request -> Lot -> features -> prediction (A5 Part 3). The API (api.py) is a thin layer on this.

1. Find the lot: normalize the address, match lots.address_norm (within the ZIP if given).
   Result: one lot, no lot (LotNotFound) or several (AmbiguousAddress). A BBL skips the match.
2. Load its data from DuckDB (data/queens.duckdb, built by queens.etl), not the raw files.
3. Build features with queens.features.build_features, the function A4 trained with.
4. Predict with artifacts/model.joblib, columns in metadata.json's order.
"""

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import duckdb
import joblib
import numpy as np
import pandas as pd

from queens.address import normalize, split_zip, variants
from queens.data import ROOT
from queens.etl import DB
from queens.features import build_features, comparison_prices
from queens.pipeline import MIN_COMPS

ART = ROOT / "artifacts"


class LotNotFound(Exception):
    pass


class AmbiguousAddress(Exception):
    def __init__(self, message: str, bbls: list[str]):
        super().__init__(message)
        self.bbls = bbls


class TooFewComparisonSales(Exception):
    pass


@dataclass
class Prediction:
    bbl: str
    address: str | None
    zip: str
    zip_median_price: float
    comparison_sales: int
    prob_above_median: float
    class_: int
    model_version: str
    pluto_version: str


LOT_COLS = ("bbl, block, lot, address, zip, zip AS zipcode, bldgclass, lotarea, bldgarea, "
            "numfloors, unitsres, assesstot, yearbuilt, pluto_version")


class Server:
    """Holds the model, its metadata and a read-only DuckDB connection."""

    def __init__(self, db: Path = DB, artifacts: Path = ART):
        if not db.exists():
            raise FileNotFoundError(f"{db} not found: run `uv run python -m queens.etl` first")
        self.con = duckdb.connect(str(db), read_only=True)
        self.model = joblib.load(artifacts / "model.joblib")
        self.meta = json.loads((artifacts / "metadata.json").read_text())

    # 1. find the lot
    def find_lot(self, address: str) -> dict:
        street, zip_code = split_zip(address)
        norm = normalize(street)
        where_zip = f" in ZIP {zip_code}" if zip_code else ""
        cur = self.con.cursor()
        rows = pd.DataFrame()
        for form in variants(norm):
            sql = f"SELECT {LOT_COLS} FROM lots WHERE address_norm = ?"
            params = [form]
            if zip_code:
                sql += " AND zip = ?"
                params.append(zip_code)
            rows = cur.execute(sql + " ORDER BY bbl", params).df()
            if len(rows):
                break
        if rows.empty:
            raise LotNotFound(f"No Queens lot matches '{norm}'{where_zip}. "
                              "Check the house number and street, or send the BBL.")
        if len(rows) > 1:
            bbls = rows["bbl"].tolist()
            raise AmbiguousAddress(f"'{norm}' matches {len(bbls)} lots: {', '.join(bbls)}. "
                                   "Send one as bbl.", bbls)
        return rows.iloc[0].to_dict()

    # 2. load its data (by BBL)
    def lot_by_bbl(self, bbl: str) -> dict:
        rows = self.con.cursor().execute(
            f"SELECT {LOT_COLS} FROM lots WHERE bbl = ?", [bbl]).df()
        if rows.empty:
            raise LotNotFound(f"No Queens lot has BBL {bbl}. Check the borough, block and lot.")
        return rows.iloc[0].to_dict()

    def zip_sales(self, zip_code: str) -> pd.DataFrame:
        s = self.con.cursor().execute(
            "SELECT zip, date, price FROM sales WHERE eligible AND zip = ?", [zip_code]).df()
        s["date"] = pd.to_datetime(s["date"])
        return s

    # 3. features, the A4 way
    def features(self, lot: dict, proposed: date) -> tuple[dict, np.ndarray]:
        sales = self.zip_sales(lot["zip"])
        comps = comparison_prices(sales, lot["zip"], proposed)
        return build_features(lot, proposed, sales), comps

    # 4. predict
    def predict(self, lot: dict, proposed: date) -> Prediction:
        feats, comps = self.features(lot, proposed)
        if len(comps) < MIN_COMPS:
            raise TooFewComparisonSales(
                f"Only {len(comps)} comparison sales in ZIP {lot['zip']} before {proposed}; "
                f"at least {MIN_COMPS} are needed for a fair median.")
        cols = self.meta["features"]
        X = pd.DataFrame([{f: feats[f] for f in cols}])
        prob = float(self.model.predict_proba(X)[:, 1][0])
        return Prediction(
            bbl=lot["bbl"], address=lot["address"], zip=lot["zip"],
            zip_median_price=feats["zip_median_price"], comparison_sales=len(comps),
            prob_above_median=prob, class_=int(prob > self.meta["decision_threshold"]),
            model_version=self.meta["model_version"], pluto_version=lot["pluto_version"])

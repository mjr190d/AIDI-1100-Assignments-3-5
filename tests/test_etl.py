"""Data contract (A5 Part 5): bad records are rejected with a reason; a rerun doesn't duplicate."""

from pathlib import Path

import pandas as pd
import pytest

from queens import etl

FIXTURE = Path(__file__).parent / "fixtures" / "bad_sales.csv"

GOOD_LOT = {"block": 1310, "lot": 90, "bbl": 4013100090.0, "zipcode": 11377.0,
            "address": "70-03 WOODSIDE AVENUE", "bldgclass": "B1", "lotarea": 1500.0,
            "bldgarea": 1400.0, "numfloors": 2.0, "unitsres": 2.0, "assesstot": 52140.0,
            "yearbuilt": 1955.0}


def lots_frame(*changes: dict) -> pd.DataFrame:
    rows = [GOOD_LOT] + [{**GOOD_LOT, "block": 2000 + i, "lot": 1,
                          "bbl": 4020000001.0 + i * 100000, **c} for i, c in enumerate(changes)]
    return pd.DataFrame(rows)


@pytest.mark.parametrize("change, reason", [
    ({"bbl": 3013100090.0}, "BBL is not 10 digits starting with 4 (Queens)"),
    ({"bbl": None}, "BBL is not 10 digits starting with 4 (Queens)"),
    ({"zipcode": None}, "ZIP is missing or not five digits"),
    ({"zipcode": 113770.0}, "ZIP is missing or not five digits"),
    ({"lotarea": -10.0}, "lotarea is negative"),
    ({"assesstot": "lots"}, "assesstot is not a number"),
    ({"yearbuilt": 2050.0}, "yearbuilt is after 2026"),
])
def test_bad_lot_rejected_with_reason(change, reason):
    good, rejects = etl.check_lots(lots_frame(change))
    assert good["bbl"].tolist() == ["4013100090"]
    assert rejects["reason"].tolist() == [reason]


def test_duplicate_bbl_rejected():
    good, rejects = etl.check_lots(pd.DataFrame([GOOD_LOT, GOOD_LOT]))
    assert good.empty
    assert set(rejects["reason"]) == {"BBL appears more than once"}


def test_bad_sales_fixture_rejected_with_reasons():
    lots, _ = etl.check_lots(lots_frame())
    good, rejects, skipped = etl.check_sales(etl.extract_extra(FIXTURE), "extra", lots)
    assert good["address"].tolist() == ["70-03 WOODSIDE AVENUE"]
    assert rejects["reason"].tolist() == [
        "sale date is missing or can't be parsed",
        "sale price is negative",
        "block is not a positive whole number",
        "block and lot match no Queens lot with a valid ZIP",
    ]
    assert skipped == 0


def test_out_of_scope_category_skipped_not_rejected():
    lots, _ = etl.check_lots(lots_frame())
    raw = etl.extract_extra(FIXTURE).head(1).assign(category="10 COOPS - ELEVATOR APARTMENTS")
    good, rejects, skipped = etl.check_sales(raw, "extra", lots)
    assert (len(good), len(rejects), skipped) == (0, 0, 1)


def test_rerun_does_not_duplicate(tmp_path):
    con = etl.connect(tmp_path / "t.duckdb")
    raw_lots = lots_frame({"zipcode": None})
    raw_sales = {"extra": etl.extract_extra(FIXTURE)}
    counts = [etl.load(con, raw_lots, raw_sales) for _ in range(2)]
    assert counts[0] == counts[1]
    sizes = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
             for t in ("lots", "sales", "rejects")}
    assert sizes == {"lots": 1, "sales": 1, "rejects": 5}  # 1 bad lot + 4 bad sales
    assert con.execute("SELECT count(*) FROM import_log").fetchone()[0] == 4  # 2 sources x 2 runs
    # rejects never reach the main tables
    assert con.execute("SELECT count(*) FROM sales WHERE price < 0").fetchone()[0] == 0

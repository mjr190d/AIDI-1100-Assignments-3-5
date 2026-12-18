"""Feature parity and the endpoint (A5 Part 5). Uses data/queens.duckdb (built if missing)."""

import json
import warnings

import pandas as pd
import pytest

from queens import etl
from queens.data import ROOT, eligible_sales, load_pluto

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from fastapi.testclient import TestClient

ART = ROOT / "artifacts"


@pytest.fixture(scope="module", autouse=True)
def database():
    if not etl.DB.exists():
        etl.main([])


@pytest.fixture(scope="module")
def example():
    return json.loads((ART / "example.json").read_text())


@pytest.fixture(scope="module")
def server():
    from queens.serving import Server
    return Server()


@pytest.fixture(scope="module")
def client():
    from queens.api import app
    with TestClient(app) as c:
        yield c


# ---------- feature parity: the most important test ----------

def assert_same_features(built: dict, saved: dict, names: list[str]):
    for f in names:
        if saved[f] is None:
            assert built[f] is None or pd.isna(built[f]), f
        else:
            assert built[f] == saved[f], f   # exact, not approx


def test_parity_serving_features_equal_training_features(server, example):
    """The saved A4 example, rebuilt through the serving path (DuckDB), gives the saved features."""
    lot = server.lot_by_bbl(example["request"]["bbl"])
    built, _ = server.features(lot, pd.Timestamp(example["request"]["proposed_sale_date"]).date())
    assert_same_features(built, example["features"], server.meta["features"])


def test_parity_through_the_address(server, example):
    lot = server.find_lot("70-03 Woodside Ave, Queens, NY 11377")
    assert lot["bbl"] == example["request"]["bbl"]
    built, comps = server.features(lot, pd.Timestamp("2025-03-15").date())
    assert_same_features(built, example["features"], server.meta["features"])
    assert len(comps) == example["comparison_sales"]["n"]


def test_database_sales_equal_training_sales(server):
    """The eligible sales in DuckDB are exactly the ones A4 trained on."""
    db = server.con.cursor().execute("SELECT bbl, zip, date, price FROM sales WHERE eligible").df()
    ref = eligible_sales(load_pluto())[["bbl", "zip", "date", "price"]]

    def key(d):
        d = d.assign(date=pd.to_datetime(d["date"]), price=d["price"].astype(float))
        return d.sort_values(["bbl", "date", "price"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(key(db), key(ref), check_dtype=False)


def test_saved_prediction_reproduces(server, example):
    p = server.predict(server.lot_by_bbl("4013100090"), pd.Timestamp("2025-03-15").date())
    assert p.prob_above_median == pytest.approx(example["prob_above_median"], abs=1e-12)


# ---------- endpoint: the acceptance examples in A5.md Part 1 ----------

GOOD = {"address": "70-03 Woodside Ave, Queens, NY 11377", "proposed_sale_date": "2025-03-15"}


def test_good_request(client):
    r = client.post("/predict", json=GOOD)
    assert r.status_code == 200
    assert r.json() == {
        "bbl": "4013100090", "address": "70-03 WOODSIDE AVENUE", "zip": "11377",
        "zip_median_price": 1035000.0, "comparison_sales": 146,
        "prob_above_median": 0.3353, "class": 0,
        "model_version": "r2_catboost-v1", "pluto_version": "24v2",
    }


@pytest.mark.parametrize("body", [
    {"address": "7003 woodside avenue", "proposed_sale_date": "2025-03-15"},
    {"address": "70-03 WOODSIDE AVE.", "proposed_sale_date": "2025-03-15"},
    {"bbl": "4013100090", "proposed_sale_date": "2025-03-15"},
])
def test_other_supported_formats_find_the_same_lot(client, body):
    r = client.post("/predict", json=body)
    assert r.status_code == 200 and r.json()["bbl"] == "4013100090"


@pytest.mark.parametrize("body, status, detail", [
    ({"address": "1 Fake Street, Queens, NY 11377", "proposed_sale_date": "2025-03-15"}, 404,
     "No Queens lot matches '1 FAKE STREET' in ZIP 11377. Check the house number and street, "
     "or send the BBL."),
    ({"address": "104-26 126 Street, Queens, NY 11419", "proposed_sale_date": "2025-03-15"}, 409,
     "'104-26 126 STREET' matches 2 lots: 4095790019, 4095810021. Send one as bbl."),
    ({**GOOD, "proposed_sale_date": "2025-02-30"}, 422,
     "proposed_sale_date must be a real date as YYYY-MM-DD."),
    ({**GOOD, "proposed_sale_date": "15/03/2025"}, 422,
     "proposed_sale_date must be a real date as YYYY-MM-DD."),
    ({**GOOD, "proposed_sale_date": "2027-01-01"}, 422,
     "proposed_sale_date must be between 2025-01-01 and 2026-06-30: outside that, there are "
     "too few past sales to compare with."),
    ({"address": "84 Nassau Road, Queens, NY 11021", "proposed_sale_date": "2025-03-15"}, 422,
     "Only 1 comparison sales in ZIP 11021 before 2025-03-15; at least 20 are needed for a "
     "fair median."),
    ({"address": "25-01 Jackson Avenue, Queens, NY 11101", "proposed_sale_date": "2025-03-15"},
     422, "Lot 4000790030 is building class O4, not a one- to three-family home "
     "(PLUTO classes A, B, C0, S0-S2). The model only covers those homes."),
    ({"bbl": "4001350135", "proposed_sale_date": "2025-03-15"}, 422,
     "Lot 4001350135 is building class V0, not a one- to three-family home "
     "(PLUTO classes A, B, C0, S0-S2). The model only covers those homes."),
    ({"bbl": "4999999999", "proposed_sale_date": "2025-03-15"}, 404,
     "No Queens lot has BBL 4999999999. Check the borough, block and lot."),
    ({"address": "70-03 Woodside Ave", "bbl": "4013100090", "proposed_sale_date": "2025-03-15"},
     422, "Send exactly one of address or bbl."),
    ({"address": "70-03 Woodside Ave"}, 422, "proposed_sale_date is required."),
])
def test_problem_requests(client, body, status, detail):
    r = client.post("/predict", json=body)
    assert (r.status_code, r.json()) == (status, {"detail": detail})


def test_home_rule_covers_the_training_sales():
    """The rule keeps every Development-period class except vacant land (V0): 3,733 of 3,750."""
    from queens.serving import is_home
    t = pd.read_parquet(ROOT / "data" / "processed" / "labelled.parquet")
    dev = t[t["period"] == "development"]
    kept = dev["bldgclass"].map(is_home)
    assert (int(kept.sum()), len(dev)) == (3733, 3750)
    assert set(dev.loc[~kept, "bldgclass"]) == {"V0"}


def test_app_survives_errors(client):
    client.post("/predict", json={"address": "1 Fake Street", "proposed_sale_date": "2025-03-15"})
    assert client.post("/predict", json=GOOD).status_code == 200
    assert client.get("/").status_code == 200

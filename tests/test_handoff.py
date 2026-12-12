"""The A4 Part 5 hand-off loads and reproduces itself, as A5 will need."""

import json
import math

import joblib
import pandas as pd
import pytest

from queens.data import ROOT, eligible_sales, load_pluto
from queens.features import build_features
from queens.train_final import predict_one

ART = ROOT / "artifacts"


@pytest.fixture(scope="module")
def meta():
    return json.loads((ART / "metadata.json").read_text())


@pytest.fixture(scope="module")
def example():
    return json.loads((ART / "example.json").read_text())


def test_metadata_has_what_a5_needs(meta):
    for key in ("model_version", "training_dates", "pluto_version", "features",
                "decision_threshold"):
        assert key in meta
    assert meta["pluto_version"] == "24v2"
    assert meta["training_dates"][1] < "2025-07-01"  # trained on Jan-Jun only


def test_saved_example_prediction_reproduces(meta, example):
    model = joblib.load(ART / "model.joblib")
    feats = {f: (math.nan if v is None else v) for f, v in example["features"].items()}
    assert predict_one(model, feats, meta["features"]) == pytest.approx(
        example["prob_above_median"], abs=1e-12)


def test_saved_example_features_rebuild_from_raw(meta, example):
    """Feature parity: rebuilding from the raw files gives the saved features."""
    pluto = load_pluto()
    lot = pluto.set_index("bbl").loc[example["request"]["bbl"]].to_dict()
    built = build_features(lot, example["request"]["proposed_sale_date"],
                           eligible_sales(pluto))
    for f in meta["features"]:
        saved, again = example["features"][f], built[f]
        if saved is None:
            assert again is None or pd.isna(again), f
        else:
            assert again == saved, f


def test_holdout_scored_once():
    out = ROOT / "lab" / "holdout" / "holdout.json"
    assert out.exists()
    assert json.loads(out.read_text())["n_rows"] == 4144

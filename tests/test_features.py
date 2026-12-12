"""Unit tests for the feature rules (fast, no raw files)."""

import math

import pandas as pd

from queens.features import ALL_FEATURES, build_features, comparison_prices

LOT = {"zipcode": 11377.0, "bldgclass": "B1", "lotarea": 2000, "bldgarea": 2400,
       "numfloors": 2, "unitsres": 2, "assesstot": 50_000, "yearbuilt": 1930}


def sales(*rows):
    return pd.DataFrame(rows, columns=["zip", "date", "price"]).assign(
        date=lambda d: pd.to_datetime(d["date"]))


def test_features_come_in_fixed_order():
    f = build_features(LOT, "2025-03-15", sales(("11377", "2025-01-01", 1)))
    assert list(f) == ALL_FEATURES


def test_engineered_features():
    f = build_features(LOT, "2025-03-15", sales(("11377", "2025-01-01", 1)))
    assert f["building_age"] == 2025 - 1930
    assert f["area_per_unit"] == 1200
    assert f["zip"] == "11377"


def test_zero_means_missing():
    lot = {**LOT, "yearbuilt": 0, "bldgarea": 0, "unitsres": 0}
    f = build_features(lot, "2025-03-15", sales(("11377", "2025-01-01", 1)))
    assert math.isnan(f["building_age"])
    assert math.isnan(f["bldgarea"])
    assert math.isnan(f["area_per_unit"])


def test_window_has_no_leak():
    """Only sales from 12 months before up to the day before count; same ZIP only."""
    s = sales(
        ("11377", "2024-03-14", 999),  # just over 12 months before: out
        ("11377", "2024-03-15", 100),  # exactly 12 months before: in
        ("11377", "2025-03-14", 300),  # day before: in
        ("11377", "2025-03-15", 999),  # the date itself: out (Leak)
        ("11377", "2025-06-01", 999),  # later: out (Leak)
        ("11101", "2025-01-01", 999),  # other ZIP: out
    )
    assert sorted(comparison_prices(s, "11377", "2025-03-15")) == [100, 300]
    assert build_features(LOT, "2025-03-15", s)["zip_median_price"] == 200


def test_assessed_to_zip_median_ratio():
    f = build_features(LOT, "2025-03-15", sales(("11377", "2025-01-01", 500_000)))
    assert f["assess_to_zip_median"] == 50_000 / 500_000

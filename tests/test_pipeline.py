"""The pipeline rebuilt from the raw files must hit the A4 brief's reference counts.

Slow (~45 s): reads both workbooks and PLUTO once for the whole module.
"""

import pandas as pd
import pytest

from queens.data import eligible_sales, load_pluto
from queens.features import ALL_FEATURES, build_features
from queens.pipeline import build_labelled_table


@pytest.fixture(scope="module")
def built():
    return build_labelled_table()


def test_reference_counts(built):
    _, counts = built
    assert counts == {  # A4 brief, Part 2
        "eligible_2025_joined": 7908,
        "labelled": 7894,
        "development": 3750, "development_share_1": 54.1,
        "holdout": 4144, "holdout_share_1": 53.1,
    }


def test_periods_split_by_date(built):
    table, _ = built
    assert table.loc[table["period"] == "development", "date"].max() < pd.Timestamp("2025-07-01")
    assert table.loc[table["period"] == "holdout", "date"].min() >= pd.Timestamp("2025-07-01")


def test_zip_median_feature_is_the_label_median(built):
    table, _ = built
    assert (table["zip_median_price"] == table["comp_median"]).all()


def test_features_rebuild_from_all_sales(built):
    """Calling build_features with the full sales table (as A5 will) gives the same row."""
    table, _ = built
    pluto = load_pluto()
    sales = eligible_sales(pluto)
    lots = pluto.set_index("bbl").to_dict("index")
    for row in table.sample(50, random_state=0).itertuples(index=False):
        again = build_features(lots[row.bbl], row.date, sales)
        stored = {f: getattr(row, f) for f in ALL_FEATURES}
        assert pd.Series(again).equals(pd.Series(stored)), row.bbl

"""Time-ordered cross-validation on the Development period, and the metrics (A3 Part 3).

Folds are expanding monthly windows: train Jan-Feb -> test Mar, Jan-Mar -> Apr,
Jan-Apr -> May, Jan-May -> Jun. A test sale whose Lot (BBL) already sold in the training
months is dropped, so the model is never scored on a house it has seen.
The Holdout period (Jul-Dec) is never touched here.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score

TEST_MONTHS = (3, 4, 5, 6)


def development(table: pd.DataFrame) -> pd.DataFrame:
    dev = table[table["period"] == "development"]
    assert dev["date"].max() < pd.Timestamp("2025-07-01"), "holdout rows in development"
    return dev.reset_index(drop=True)


def monthly_folds(dev: pd.DataFrame):
    """Yield (month, train_index, test_index, n_dropped_repeat_lots)."""
    month = dev["date"].dt.month
    for m in TEST_MONTHS:
        train = dev.index[month < m]
        test = dev.index[month == m]
        seen = set(dev.loc[train, "bbl"])
        keep = ~dev.loc[test, "bbl"].isin(seen)
        yield m, train, test[keep.to_numpy()], int((~keep).sum())


def scores(y, p) -> dict:
    """Brier is primary (are the probabilities right?); ROC AUC is the ranking check."""
    return {"brier": float(brier_score_loss(y, p)), "roc_auc": float(roc_auc_score(y, p))}


def cross_validate(make_model, dev: pd.DataFrame, features: list[str]) -> dict:
    """Fit a fresh model per fold; return per-fold and mean scores."""
    folds = []
    for m, tr, te, dropped in monthly_folds(dev):
        model = make_model()
        model.fit(dev.loc[tr, features], dev.loc[tr, "label"])
        p = model.predict_proba(dev.loc[te, features])[:, 1]
        folds.append({"test_month": m, "n_train": len(tr), "n_test": len(te),
                      "dropped_repeat_lots": dropped, **scores(dev.loc[te, "label"], p)})
    return {
        "folds": folds,
        "mean_brier": float(np.mean([f["brier"] for f in folds])),
        "std_brier": float(np.std([f["brier"] for f in folds])),
        "mean_roc_auc": float(np.mean([f["roc_auc"] for f in folds])),
    }

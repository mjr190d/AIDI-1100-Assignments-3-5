"""Explainability and split checks for A4 Part 4 (items 4 and 5).

    uv run python -m queens.explain

- SHAP (CatBoost's own TreeSHAP) on the Development period: mean |SHAP| per feature, and
  whether higher values push the probability up or down (Spearman of value vs SHAP).
- Class share per split, PSI of key features between Jan-Jun and Jul-Dec, and the
  typical ZIP median price in each half.
  PSI reads features only, never labels or predictions.
Writes lab/final/explain.json.
"""

import json

import joblib
import numpy as np
import pandas as pd
from catboost import Pool

from queens.data import ROOT
from queens.models import categories_as_text
from queens.pipeline import OUT as TABLE

ART = ROOT / "artifacts"
OUT = ROOT / "lab" / "final" / "explain.json"
PSI_FEATURES = ["zip_median_price", "bldgarea", "assesstot", "building_age"]


def psi(expected: pd.Series, actual: pd.Series, bins: int = 10) -> float:
    """Population stability index, with bins at the Jan-Jun deciles. Missing values dropped."""
    e, a = expected.dropna(), actual.dropna()
    edges = np.unique(np.quantile(e, np.linspace(0, 1, bins + 1)))
    edges[0], edges[-1] = -np.inf, np.inf
    pe = np.histogram(e, edges)[0] / len(e)
    pa = np.histogram(a, edges)[0] / len(a)
    pe, pa = np.clip(pe, 1e-6, None), np.clip(pa, 1e-6, None)
    return float(np.sum((pa - pe) * np.log(pa / pe)))


def main() -> None:
    meta = json.loads((ART / "metadata.json").read_text())
    feats = meta["features"]
    model = joblib.load(ART / "model.joblib")
    cb = model.named_steps["model"]
    table = pd.read_parquet(TABLE)
    dev = table[table["period"] == "development"]
    hold = table[table["period"] == "holdout"]

    X = categories_as_text(dev[feats])
    shap = cb.get_feature_importance(Pool(X, cat_features=meta["categorical"]),
                                     type="ShapValues")[:, :-1]  # last column = base value
    rows = []
    for i, f in enumerate(feats):
        row = {"feature": f, "mean_abs_shap": float(np.abs(shap[:, i]).mean())}
        if f not in meta["categorical"]:
            v = dev[f].to_numpy(dtype=float)
            ok = ~np.isnan(v)
            row["value_vs_shap_spearman"] = float(
                pd.Series(v[ok]).corr(pd.Series(shap[ok, i]), method="spearman"))
        rows.append(row)
    rows.sort(key=lambda r: -r["mean_abs_shap"])

    result = {
        "model_version": meta["model_version"],
        "shap_on": "development (Jan-Jun 2025)",
        "shap": rows,
        "class_share": {"development": float(dev["label"].mean()),
                        "holdout": float(hold["label"].mean())},
        "psi_jan_jun_vs_jul_dec": {f: psi(dev[f], hold[f]) for f in PSI_FEATURES},
        # Which way the ZIP median shift went (A4.md Part 4 item 5).
        "median_zip_median_price": {"development": float(dev["zip_median_price"].median()),
                                    "holdout": float(hold["zip_median_price"].median())},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

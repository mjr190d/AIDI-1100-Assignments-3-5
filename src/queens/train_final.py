"""Fit the chosen model on the whole Development period and save the A5 hand-off (Part 5).

    uv run python -m queens.train_final

Writes to artifacts/:
- model.joblib   the fitted R2 CatBoost pipeline
- metadata.json  version, training dates, PLUTO version, features in order, threshold
- example.json   one lot's raw inputs, the features built from them, and the prediction
Rerunnable: same config + seed -> same model. Does not read the Holdout period.
"""

import json
import subprocess
from datetime import date

import joblib
import numpy as np
import pandas as pd
import yaml

from queens import models
from queens.data import PLUTO_VERSION, ROOT, eligible_sales, load_pluto
from queens.evaluate import development
from queens.features import build_features, comparison_prices
from queens.pipeline import OUT as TABLE

CHOSEN_RUN = "r2_catboost"
MODEL_VERSION = "r2_catboost-v1"
THRESHOLD = 0.5  # class = 1 when probability > 0.5 (no tuned threshold: A3 reports both)
ART = ROOT / "artifacts"

# The A3 Part 2 example request: 70-03 Woodside Avenue, 11377, proposed 2025-03-15.
EXAMPLE_BBL, EXAMPLE_DATE = "4013100090", "2025-03-15"


def chosen() -> tuple[dict, dict]:
    run_dir = ROOT / "lab" / "runs" / CHOSEN_RUN
    cfg = yaml.safe_load((run_dir / "config.yaml").read_text())
    res = json.loads((run_dir / "results.json").read_text())
    return cfg, res


def _clean(v):
    """JSON-safe value: NaN -> null, numpy -> python."""
    if isinstance(v, (float, np.floating)) and np.isnan(v):
        return None
    if isinstance(v, np.generic):
        return v.item()
    return v


def predict_one(model, features: dict, feature_list: list[str]) -> float:
    X = pd.DataFrame([{f: features[f] for f in feature_list}])
    return float(model.predict_proba(X)[:, 1][0])


def main() -> None:
    cfg, res = chosen()
    feats = cfg["features"]
    dev = development(pd.read_parquet(TABLE))
    model = models.make(cfg["model"], feats, **res["best_params"])
    model.fit(dev[feats], dev["label"])

    ART.mkdir(exist_ok=True)
    joblib.dump(model, ART / "model.joblib")
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
    meta = {
        "model_version": MODEL_VERSION, "run": CHOSEN_RUN, "model": cfg["model"],
        "params": res["best_params"],
        "training_dates": [str(dev["date"].min().date()), str(dev["date"].max().date())],
        "n_training_rows": len(dev), "pluto_version": PLUTO_VERSION,
        "features": feats, "categorical": [f for f in feats if f in models.CATEGORICAL],
        "decision_threshold": THRESHOLD, "cv_brier": res["mean_brier"],
        "cv_roc_auc": res["mean_roc_auc"], "trained_on": str(date.today()),
        "git_commit": commit,
    }
    (ART / "metadata.json").write_text(json.dumps(meta, indent=2))

    # Saved example for A5's feature-parity test.
    pluto = load_pluto()
    sales = eligible_sales(pluto)
    lot = pluto.set_index("bbl").loc[EXAMPLE_BBL].to_dict()
    built = build_features(lot, EXAMPLE_DATE, sales)
    comps = comparison_prices(sales, built["zip"], EXAMPLE_DATE)
    prob = predict_one(model, built, feats)
    example = {
        "request": {"bbl": EXAMPLE_BBL, "proposed_sale_date": EXAMPLE_DATE},
        "pluto_record": {k: _clean(v) for k, v in lot.items()},
        "comparison_sales": {"n": len(comps), "prices": sorted(float(p) for p in comps)},
        "features": {f: _clean(built[f]) for f in feats},
        "prob_above_median": prob, "class": int(prob > THRESHOLD),
        "model_version": MODEL_VERSION,
    }
    (ART / "example.json").write_text(json.dumps(example, indent=2))
    print(f"Saved {MODEL_VERSION} to artifacts/ ({len(dev)} rows, {meta['training_dates']})")
    print(f"Example {EXAMPLE_BBL} on {EXAMPLE_DATE}: {len(comps)} comparison sales, "
          f"ZIP median {built['zip_median_price']:,.0f}, probability {prob:.3f}")


if __name__ == "__main__":
    main()

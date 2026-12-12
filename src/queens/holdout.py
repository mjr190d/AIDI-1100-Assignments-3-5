"""Score the chosen model on the Holdout period (Jul-Dec 2025) ONE time.

    uv run python -m queens.holdout

Loads the saved model from artifacts/ (fitted on Jan-Jun only) and writes
lab/holdout/holdout.json. If that file exists the command refuses to run, so a second
look can't happen unseen. The benchmark (Jan-Jun share of 1s) is scored alongside it as
context; nothing is tuned or chosen from these numbers.
"""

import json
import sys
from datetime import datetime

import joblib
import numpy as np
import pandas as pd

from queens.data import ROOT
from queens.evaluate import scores
from queens.pipeline import OUT as TABLE

ART = ROOT / "artifacts"
OUT = ROOT / "lab" / "holdout" / "holdout.json"


def main() -> None:
    if OUT.exists():
        sys.exit(f"Holdout already scored on {json.loads(OUT.read_text())['scored_at']}; "
                 f"see {OUT.relative_to(ROOT)}. Not scoring it again.")
    meta = json.loads((ART / "metadata.json").read_text())
    model = joblib.load(ART / "model.joblib")
    table = pd.read_parquet(TABLE)
    dev = table[table["period"] == "development"]
    hold = table[table["period"] == "holdout"]

    p = model.predict_proba(hold[meta["features"]])[:, 1]
    bench = np.full(len(hold), dev["label"].mean())
    result = {
        "model_version": meta["model_version"], "n_rows": len(hold),
        "share_1": float(hold["label"].mean()),
        "model": scores(hold["label"], p),
        "benchmark": {"brier": scores(hold["label"], bench)["brier"]},
        "cv_brier_for_comparison": meta["cv_brier"],
        "share_predicted_1": float((p > meta["decision_threshold"]).mean()),
        "scored_at": datetime.now().isoformat(timespec="seconds"),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

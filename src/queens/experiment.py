"""Run one experiment from its config; save the results next to it.

    uv run python -m queens.experiment lab/runs/<run>/config.yaml

A comparison (a config with `compares_to`) will not run until its `expected` line is
filled in, so the expectation is on record before the result exists.
Tuning (A3 Part 3.7): `grid` for logistic regression, `optuna` for CatBoost, both scored by
mean CV Brier. `params_from: <run>` reuses another run's tuned settings, so a comparison
changes only one thing. Only the Development period is used.
"""

import itertools
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import optuna
import pandas as pd
import yaml

from queens import models
from queens.evaluate import cross_validate, development
from queens.pipeline import OUT as TABLE

LAB = Path(__file__).resolve().parents[2] / "lab" / "runs"


def load_config(path: Path) -> dict:
    cfg = yaml.safe_load(path.read_text())
    if cfg.get("compares_to") and not str(cfg.get("expected") or "").strip():
        sys.exit(f"{path}: write your `expected` line before running this comparison.")
    return cfg


def tuned_params_from(run: str) -> dict:
    results = json.loads((LAB / run / "results.json").read_text())
    return results["best_params"]


def tune(cfg: dict, dev: pd.DataFrame) -> tuple[dict, list]:
    kind, feats, model_cfg = cfg["model"], cfg["features"], cfg.get("params", {})
    tuning = cfg.get("tuning") or {}
    method = tuning.get("method")

    if method == "grid":
        keys = list(tuning["grid"])
        trials = []
        for values in itertools.product(*tuning["grid"].values()):
            p = {**model_cfg, **dict(zip(keys, values))}
            cv = cross_validate(lambda: models.make(kind, feats, **p), dev, feats)
            trials.append({"params": dict(zip(keys, values)), "mean_brier": cv["mean_brier"]})
        best = min(trials, key=lambda t: t["mean_brier"])["params"]
        return {**model_cfg, **best}, trials

    if method == "optuna":
        space = tuning["space"]

        def objective(trial):
            p = dict(model_cfg)
            for name, spec in space.items():
                if spec["type"] == "int":
                    p[name] = trial.suggest_int(name, spec["low"], spec["high"])
                else:
                    p[name] = trial.suggest_float(name, spec["low"], spec["high"],
                                                  log=spec.get("log", False))
            return cross_validate(lambda: models.make(kind, feats, **p), dev, feats)["mean_brier"]

        optuna.logging.set_verbosity(optuna.logging.WARNING)
        study = optuna.create_study(direction="minimize",
                                    sampler=optuna.samplers.TPESampler(seed=models.SEED))
        study.optimize(objective, n_trials=tuning["n_trials"])
        trials = [{"params": t.params, "mean_brier": t.value} for t in study.trials]
        return {**model_cfg, **study.best_params}, trials

    if cfg.get("params_from"):
        return {**tuned_params_from(cfg["params_from"]), **model_cfg}, []
    return dict(model_cfg), []


def run(path: Path) -> dict:
    cfg = load_config(path)
    dev = development(pd.read_parquet(TABLE))
    start = time.time()
    best, trials = tune(cfg, dev)
    cv = cross_validate(lambda: models.make(cfg["model"], cfg["features"], **best),
                        dev, cfg["features"])
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
    results = {
        "run": cfg["name"], "compares_to": cfg.get("compares_to"),
        "mean_brier": cv["mean_brier"], "std_brier": cv["std_brier"],
        "mean_roc_auc": cv["mean_roc_auc"], "folds": cv["folds"],
        "best_params": best, "n_tuning_trials": len(trials), "tuning_trials": trials,
        "n_development_rows": len(dev), "seconds": round(time.time() - start, 1),
        "ran_at": datetime.now().isoformat(timespec="seconds"), "git_commit": commit,
    }
    (path.parent / "results.json").write_text(json.dumps(results, indent=2))
    return results


def main() -> None:
    for arg in sys.argv[1:]:
        r = run(Path(arg))
        print(f"{r['run']}: CV Brier {r['mean_brier']:.4f} (± {r['std_brier']:.4f}), "
              f"ROC AUC {r['mean_roc_auc']:.3f}, {r['seconds']} s")


if __name__ == "__main__":
    main()

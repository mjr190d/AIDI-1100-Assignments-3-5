"""Data checks behind the Part 3 decisions. Run: uv run python projects/assignment-3/eda/part3_checks.py"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "checks"))
from labels import PLUTO, labelled_sales  # noqa: E402

FEATS = ["lotarea", "bldgarea", "resarea", "numfloors", "unitsres", "unitstotal", "lotfront",
         "lotdepth", "bldgfront", "bldgdepth", "yearbuilt", "yearalter1", "assessland", "assesstot",
         "bldgclass", "landuse", "zonedist1", "bsmtcode", "proxcode", "irrlotcode", "lottype",
         "latitude", "longitude", "builtfar", "residfar"]


def psi(a: pd.Series, b: pd.Series, bins: int = 10) -> float:
    """Population stability index of b against a (numeric: deciles of a; categorical: shares)."""
    if not pd.api.types.is_numeric_dtype(a):
        pa, pb = a.value_counts(normalize=True), b.value_counts(normalize=True)
        idx = pa.index.union(pb.index)
        pa, pb = pa.reindex(idx, fill_value=0), pb.reindex(idx, fill_value=0)
    else:
        edges = np.unique(np.nanquantile(a, np.linspace(0, 1, bins + 1)))
        edges[0], edges[-1] = -np.inf, np.inf
        pa = pd.cut(a, edges).value_counts(normalize=True, sort=False)
        pb = pd.cut(b, edges).value_counts(normalize=True, sort=False)
    pa, pb = pa.clip(lower=1e-4), pb.clip(lower=1e-4)
    return float(((pb - pa) * np.log(pb / pa)).sum())


def main() -> None:
    lab = labelled_sales()
    p = pd.read_csv(PLUTO, usecols=["borough", "block", "lot"] + FEATS, low_memory=False)
    p = p[p["borough"] == "QN"].drop(columns="borough")
    d = lab.merge(p, on=["block", "lot"], how="left")
    d["age"] = d["date"].dt.year - d["yearbuilt"].where(d["yearbuilt"] > 0)
    d["half"] = np.where(d["date"].dt.month <= 6, "H1", "H2")
    h1, h2 = d[d.half == "H1"], d[d.half == "H2"]

    print("## Class balance")
    print(f"all {d.label.mean():.3f} · H1 {h1.label.mean():.3f} · H2 {h2.label.mean():.3f}")
    print("ZIPs:", d.zip.nunique(), "· share of 1s by ZIP, 10th–90th pct:",
          d.groupby("zip").label.mean().quantile([.1, .9]).round(2).tolist())

    print("\n## Missing or zero (labelled rows)")
    for c in ["lotarea", "bldgarea", "numfloors", "unitsres", "yearbuilt", "lotfront", "assesstot"]:
        print(f"{c}: missing {d[c].isna().sum()}, zero {(d[c] == 0).sum()}")

    print("\n## Skew and extremes")
    for c in ["lotarea", "bldgarea", "assesstot", "age", "numfloors", "unitsres"]:
        s = d[c].dropna()
        print(f"{c}: skew {s.skew():.1f}, p1 {s.quantile(.01):.0f}, median {s.median():.0f}, "
              f"p99 {s.quantile(.99):.0f}, max {s.max():.0f}")
    print("sale price: p1", d.price.quantile(.01), "median", d.price.median(), "p99",
          d.price.quantile(.99), "max", d.price.max(), "· under $100k:", (d.price < 100_000).sum())

    print("\n## Drift H1 → H2 (PSI; <0.1 stable, 0.1–0.25 watch, >0.25 shifted)")
    for c in ["lotarea", "bldgarea", "age", "numfloors", "unitsres", "assesstot", "bldgclass", "zip",
              "comp_median"]:
        a, b = h1[c], h2[c]
        if pd.api.types.is_numeric_dtype(a):
            a, b = a.dropna(), b.dropna()
        print(f"{c}: {psi(a.astype(str) if c in ('bldgclass', 'zip') else a, b.astype(str) if c in ('bldgclass', 'zip') else b):.3f}")

    print("\n## Correlation (Spearman) among numeric candidates")
    num = ["lotarea", "bldgarea", "resarea", "numfloors", "unitsres", "age", "assesstot", "lotfront", "builtfar"]
    corr = d[num].corr(method="spearman")
    pairs = [(a, b, corr.loc[a, b]) for i, a in enumerate(num) for b in num[i + 1:] if abs(corr.loc[a, b]) >= 0.7]
    for a, b, r in sorted(pairs, key=lambda x: -abs(x[2])):
        print(f"{a} ~ {b}: {r:.2f}")

    print("\n## Single-feature signal (Spearman with label)")
    for c in num + ["comp_median"]:
        print(f"{c}: {d[[c, 'label']].corr(method='spearman').iloc[0, 1]:.3f}")


if __name__ == "__main__":
    main()

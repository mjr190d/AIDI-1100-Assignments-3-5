"""Load PLUTO lots and the sales into DuckDB, checking each record first (A5 Part 2).

    uv run python -m queens.etl                                   # full import
    uv run python -m queens.etl --extra-sales tests/fixtures/bad_sales.csv   # + extra records

Tables in data/queens.duckdb:
- lots     one row per Queens Lot, key bbl
- sales    one row per 2024-25 workbook sale in categories 01-03, key sale_id; eligible flag
- rejects  records that broke the data contract, with the reason; never in lots or sales
- import_log  one row per source per run

Rerunnable: each run replaces lots, sales and rejects in one transaction, and the keys are
PRIMARY KEYs, so running twice never duplicates a row.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

import duckdb
import pandas as pd

from queens.address import normalize
from queens.data import (CATEGORIES, MIN_PRICE, PLUTO_COLUMNS, PLUTO_CSV, PLUTO_VERSION, ROOT,
                         read_sales_workbook)

DB = ROOT / "data" / "queens.duckdb"
SALES_YEARS = (2024, 2025)  # the workbooks the A4 model was built from; add 2026 when it lands
MAX_YEAR_BUILT = 2026

SCHEMA = """
CREATE TABLE IF NOT EXISTS lots (
    bbl          VARCHAR PRIMARY KEY,   -- 10 digits, Queens = starts with 4
    block        INTEGER NOT NULL,
    lot          INTEGER NOT NULL,
    address      VARCHAR,               -- as PLUTO writes it
    address_norm VARCHAR,               -- address.normalize(address), what the lookup matches
    zip          VARCHAR NOT NULL,      -- PLUTO ZIP, 5 digits
    bldgclass    VARCHAR,
    lotarea      DOUBLE, bldgarea DOUBLE, numfloors DOUBLE, unitsres DOUBLE,
    assesstot    DOUBLE, yearbuilt DOUBLE,
    pluto_version VARCHAR NOT NULL
);
CREATE TABLE IF NOT EXISTS sales (
    sale_id   VARCHAR PRIMARY KEY,      -- source:row, e.g. 2025:1234
    bbl       VARCHAR NOT NULL,         -- the Lot it joins to
    zip       VARCHAR NOT NULL,         -- that Lot's PLUTO ZIP
    date      DATE NOT NULL,
    price     DOUBLE NOT NULL,
    category  VARCHAR NOT NULL,
    address   VARCHAR,
    eligible  BOOLEAN NOT NULL          -- price >= $10,000 (GLOSSARY: Eligible sale)
);
CREATE TABLE IF NOT EXISTS rejects (
    source     VARCHAR NOT NULL,        -- pluto_24v2, sales_2025, extra:<file>
    record_key VARCHAR NOT NULL,        -- bbl or sale_id
    reason     VARCHAR NOT NULL,
    record     VARCHAR NOT NULL         -- the raw record as JSON
);
CREATE TABLE IF NOT EXISTS import_log (
    run_at   TIMESTAMP NOT NULL,
    source   VARCHAR NOT NULL,
    loaded   INTEGER NOT NULL,
    rejected INTEGER NOT NULL,
    skipped  INTEGER NOT NULL           -- sales outside categories 01-03: out of scope, not bad
);
"""

NUMERIC_LOT = ["lotarea", "bldgarea", "numfloors", "unitsres", "assesstot", "yearbuilt"]


# ---------- data contract ----------

def _first_reason(checks: list[tuple[pd.Series, str]], index) -> pd.Series:
    """The first failed check's reason per row ('' if the row passes them all)."""
    reason = pd.Series("", index=index, dtype=object)
    for failed, why in checks:
        reason = reason.where((reason != "") | ~failed.fillna(False), why)
    return reason


def check_lots(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split raw PLUTO Queens rows into (good lots, rejects with reason)."""
    df = raw.copy()
    bbl_num = pd.to_numeric(df["bbl"], errors="coerce")
    df["bbl"] = bbl_num.map(lambda v: "" if pd.isna(v) or v != int(v) else str(int(v)))
    zip_num = pd.to_numeric(df["zipcode"], errors="coerce")
    df["zip"] = zip_num.map(lambda v: "" if pd.isna(v) or v != int(v) else str(int(v)).zfill(5))
    nums = {c: pd.to_numeric(df[c], errors="coerce") for c in NUMERIC_LOT}

    checks = [
        (~df["bbl"].str.fullmatch(r"4\d{9}"), "BBL is not 10 digits starting with 4 (Queens)"),
        (~df["zip"].str.fullmatch(r"\d{5}") | (df["zip"] == "00000"), "ZIP is missing or not five digits"),
        (pd.to_numeric(df["block"], errors="coerce").isna(), "block is missing"),
        (pd.to_numeric(df["lot"], errors="coerce").isna(), "lot is missing"),
    ]
    for c in NUMERIC_LOT:
        checks.append((df[c].notna() & nums[c].isna(), f"{c} is not a number"))
        checks.append((nums[c] < 0, f"{c} is negative"))
    checks.append((nums["yearbuilt"] > MAX_YEAR_BUILT, f"yearbuilt is after {MAX_YEAR_BUILT}"))
    checks.append((df["bbl"].duplicated(keep=False) & (df["bbl"] != ""), "BBL appears more than once"))

    reason = _first_reason(checks, df.index)
    bad = reason != ""
    rejects = _rejects(raw[bad], f"pluto_{PLUTO_VERSION}", df.loc[bad, "bbl"].where(
        df.loc[bad, "bbl"] != "", "?"), reason[bad])

    good = df[~bad].copy()
    for c in NUMERIC_LOT:
        good[c] = nums[c][~bad].astype(float)
    good["block"] = good["block"].astype(int)
    good["lot"] = good["lot"].astype(int)
    good["address_norm"] = good["address"].map(lambda a: normalize(a) if isinstance(a, str) else None)
    good["pluto_version"] = PLUTO_VERSION
    cols = ["bbl", "block", "lot", "address", "address_norm", "zip", "bldgclass",
            *NUMERIC_LOT[:-1], "yearbuilt", "pluto_version"]
    return good[cols].reset_index(drop=True), rejects


def check_sales(raw: pd.DataFrame, source: str, lots: pd.DataFrame
                ) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Split raw workbook rows into (good sales, rejects with reason, n skipped).

    raw needs columns block, lot, price, date, category, address and a sale_id.
    Sales outside categories 01-03 are skipped: they're not wrong, just out of scope.
    """
    in_scope = raw["category"].astype(str).str[:2].isin(CATEGORIES)
    skipped = int((~in_scope).sum())
    df = raw[in_scope].copy()

    block = pd.to_numeric(df["block"], errors="coerce")
    lot = pd.to_numeric(df["lot"], errors="coerce")
    price = pd.to_numeric(df["price"], errors="coerce")
    date = pd.to_datetime(df["date"], errors="coerce", format="mixed")
    keys = pd.Series(list(zip(block, lot)), index=df.index)
    lot_keys = lots.set_index(["block", "lot"])
    match = keys.map(lambda k: k in lot_keys.index)

    checks = [
        (block.isna() | (block <= 0) | (block != block.round()), "block is not a positive whole number"),
        (lot.isna() | (lot <= 0) | (lot != lot.round()), "lot is not a positive whole number"),
        (date.isna(), "sale date is missing or can't be parsed"),
        (price.isna(), "sale price is missing or not a number"),
        (price < 0, "sale price is negative"),
        (~match, "block and lot match no Queens lot with a valid ZIP"),
    ]
    reason = _first_reason(checks, df.index)
    bad = reason != ""
    rejects = _rejects(df[bad].drop(columns="sale_id"), source, df.loc[bad, "sale_id"], reason[bad])

    g = df[~bad].copy()
    g["block"], g["lot"] = block[~bad].astype(int), lot[~bad].astype(int)
    g["price"], g["date"] = price[~bad].astype(float), date[~bad].dt.normalize()
    g = g.merge(lots[["block", "lot", "bbl", "zip"]], on=["block", "lot"], how="inner")
    g["category"] = g["category"].astype(str)
    g["eligible"] = g["price"] >= MIN_PRICE
    cols = ["sale_id", "bbl", "zip", "date", "price", "category", "address", "eligible"]
    return g[cols], rejects, skipped


def _rejects(rows: pd.DataFrame, source: str, keys: pd.Series, reasons: pd.Series) -> pd.DataFrame:
    def as_json(r):
        return json.dumps({k: (None if pd.isna(v) else str(v)) for k, v in r.items()})
    return pd.DataFrame({
        "source": source, "record_key": keys.astype(str).to_numpy(),
        "reason": reasons.to_numpy(),
        "record": [as_json(r) for _, r in rows.iterrows()],
    })


# ---------- extract ----------

def extract_pluto() -> pd.DataFrame:
    p = pd.read_csv(PLUTO_CSV, usecols=PLUTO_COLUMNS + ["address"], low_memory=False)
    return p[p["borough"] == "QN"].drop(columns="borough").reset_index(drop=True)


def extract_sales(year: int) -> pd.DataFrame:
    df = read_sales_workbook(year)
    df.insert(0, "sale_id", [f"{year}:{i}" for i in range(len(df))])
    return df


def extract_extra(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str)
    df.insert(0, "sale_id", [f"extra:{path.name}:{i}" for i in range(len(df))])
    return df


# ---------- load ----------

def connect(path: Path = DB) -> duckdb.DuckDBPyConnection:
    path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(path))
    con.execute(SCHEMA)
    return con


def load(con, raw_lots: pd.DataFrame, raw_sales: dict[str, pd.DataFrame]) -> dict:
    """Check and load everything in one transaction. Returns counts per source."""
    lots, lot_rejects = check_lots(raw_lots)
    checked = {src: check_sales(df, src, lots) for src, df in raw_sales.items()}
    sales = pd.concat([c[0] for c in checked.values()], ignore_index=True)
    rejects = pd.concat([lot_rejects, *[c[1] for c in checked.values()]], ignore_index=True)

    now = datetime.now()
    log = pd.DataFrame(
        [{"run_at": now, "source": f"pluto_{PLUTO_VERSION}", "loaded": len(lots),
          "rejected": len(lot_rejects), "skipped": 0}]
        + [{"run_at": now, "source": src, "loaded": len(c[0]), "rejected": len(c[1]),
            "skipped": c[2]} for src, c in checked.items()])

    con.execute("BEGIN")
    try:
        for table, df in (("lots", lots), ("sales", sales), ("rejects", rejects)):
            con.execute(f"DELETE FROM {table}")   # replace, never append: reruns can't duplicate
            con.register("df_in", df)
            con.execute(f"INSERT INTO {table} SELECT * FROM df_in")
            con.unregister("df_in")
        con.register("df_in", log)
        con.execute("INSERT INTO import_log SELECT * FROM df_in")
        con.unregister("df_in")
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise
    return {r["source"]: {k: r[k] for k in ("loaded", "rejected", "skipped")}
            for r in log.to_dict("records")}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", type=Path, default=DB)
    ap.add_argument("--extra-sales", type=Path, action="append", default=[],
                    help="a CSV of extra sale records (block,lot,price,date,category,address)")
    args = ap.parse_args(argv)

    raw_sales = {f"sales_{y}": extract_sales(y) for y in SALES_YEARS}
    for p in args.extra_sales:
        raw_sales[f"extra:{p.name}"] = extract_extra(p)
    con = connect(args.db)
    counts = load(con, extract_pluto(), raw_sales)
    for src, c in counts.items():
        print(f"{src:>28}: loaded {c['loaded']:>7,}  rejected {c['rejected']:>6,}  skipped {c['skipped']:>6,}")
    for row in con.execute("SELECT source, reason, count(*) FROM rejects "
                           "GROUP BY ALL ORDER BY 3 DESC").fetchall():
        print(f"  reject  {row[0]:<26} {row[2]:>6,}  {row[1]}")
    print(f"Wrote {args.db.relative_to(ROOT) if args.db.is_relative_to(ROOT) else args.db}")


if __name__ == "__main__":
    main()

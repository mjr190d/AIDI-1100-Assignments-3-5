"""End-of-stage check for Assignment 3.

    uv run python harness/checks/a3_check.py           # all checks
    uv run python harness/checks/a3_check.py --links   # links only (fast; used by doc-check)

Writes projects/assignment-3/check.md: first line `pass` or `fail: <why>`.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A3 = ROOT / "projects" / "assignment-3" / "A3.md"
OUT = ROOT / "projects" / "assignment-3" / "check.md"
PLUTO = ROOT / "data" / "raw" / "pluto_24v2" / "pluto_24v2.csv"
MAX_NOTES = 4
REFERENCE = {"labelled": 7894, "h1": 3750, "h1_share": 54.1, "h2": 4144, "h2_share": 53.1}  # A4 brief


def check_links() -> list[str]:
    """Every relative link in the repo's markdown files points at something that exists."""
    bad = []
    skip = {".git", ".venv", "data", "node_modules"}
    for md in ROOT.rglob("*.md"):
        if skip & set(md.relative_to(ROOT).parts):
            continue
        text = re.sub(r"```.*?```", "", md.read_text(), flags=re.S)  # examples in code blocks aren't links
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if target.startswith(("http", "#", "mailto:")):
                continue
            path = target.split("#")[0]
            if path and not (md.parent / path).exists():
                bad.append(f"{md.relative_to(ROOT)} → {target}")
    return bad


def check_jot_notes() -> list[str]:
    """No decision (### heading) in A3.md has more than MAX_NOTES top-level bullets."""
    bad, heading, count = [], None, 0
    for line in A3.read_text().splitlines() + ["### end"]:
        if line.startswith("#"):
            if heading and count > MAX_NOTES:
                bad.append(f"{heading}: {count} notes (max {MAX_NOTES})")
            heading, count = line.strip("# ").strip(), 0
        elif re.match(r"^[-*] ", line):
            count += 1
    return bad


def check_pluto_columns() -> list[str]:
    """Every `backticked` name in Part 4's Source column is a PLUTO 24v2 column."""
    header = set(PLUTO.open().readline().strip().split(","))
    part4 = A3.read_text().split("## Part 4", 1)[-1]
    rows = [r for r in part4.splitlines() if r.startswith("|") and not re.match(r"^\|\s*(Feature|-)", r)]
    bad = [] if len(rows) >= 5 else [f"Part 4: {len(rows)} features listed (brief asks for at least 5)"]
    for row in part4.splitlines():
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) >= 2 and "PLUTO" in cells[1]:
            for col in re.findall(r"`([^`]+)`", cells[1]):
                if col not in header:
                    bad.append(f"Part 4: `{col}` is not a PLUTO 24v2 column")
    return bad


def check_labels() -> list[str]:
    """Our labels reproduce the reference counts."""
    sys.path.insert(0, str(Path(__file__).parent))
    from labels import labelled_sales

    lab = labelled_sales()
    h1, h2 = lab[lab["date"].dt.month <= 6], lab[lab["date"].dt.month > 6]
    ours = {"labelled": len(lab), "h1": len(h1), "h1_share": round(h1["label"].mean() * 100, 1),
            "h2": len(h2), "h2_share": round(h2["label"].mean() * 100, 1)}
    print("labels:", ours)
    return [f"labels: {k} is {ours[k]}, reference {v}" for k, v in REFERENCE.items() if ours[k] != v]


def main() -> int:
    checks = [("links", check_links)]
    if "--links" not in sys.argv:
        checks += [("jot notes", check_jot_notes), ("PLUTO columns", check_pluto_columns),
                   ("labels", check_labels)]
    failures = []
    for name, fn in checks:
        found = fn()
        print(f"{'PASS' if not found else 'FAIL'}  {name}")
        for f in found:
            print("      ", f)
        failures += found
    if "--links" not in sys.argv:
        first = "pass" if not failures else f"fail: {len(failures)} problem(s)"
        OUT.write_text("\n".join([first, "", *[f"- {f}" for f in failures]]) + "\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

"""Address clean-up shared by the ETL (PLUTO addresses) and the lookup (Request addresses).

PLUTO writes Queens addresses like "70-03 WOODSIDE AVENUE" and "91-57 91 STREET":
upper case, full street words, numbered streets without "TH". Both sides go through
normalize() so they meet in the same form.

Supported request formats (A5.md Part 1):
- "70-03 Woodside Ave"                       street address only
- "70-03 Woodside Ave, Queens, NY 11377"     with city, state and ZIP (ZIP narrows the match)
- "7003 Woodside Ave"                        house number without the hyphen (tried as 70-03)
Not supported: unit or apartment numbers, PO boxes, other boroughs.
"""

import re

# Street-word abbreviations -> PLUTO's full words.
WORDS = {
    "ST": "STREET", "STR": "STREET", "AVE": "AVENUE", "AV": "AVENUE", "RD": "ROAD",
    "BLVD": "BOULEVARD", "BLV": "BOULEVARD", "DR": "DRIVE", "PL": "PLACE", "LN": "LANE",
    "CT": "COURT", "PKWY": "PARKWAY", "PKY": "PARKWAY", "TPKE": "TURNPIKE", "HWY": "HIGHWAY",
    "TER": "TERRACE", "TERR": "TERRACE", "EXPY": "EXPRESSWAY", "SQ": "SQUARE", "CIR": "CIRCLE",
    "N": "NORTH", "S": "SOUTH", "E": "EAST", "W": "WEST",
}
ORDINAL = re.compile(r"^(\d+)(ST|ND|RD|TH)$")  # 86TH -> 86
ZIP = re.compile(r"\b(\d{5})(?:-\d{4})?\b")
PLACE_WORDS = {"QUEENS", "NY", "NEW YORK", "NYC", "USA", "QUEENS COUNTY"}


def split_zip(raw: str) -> tuple[str, str | None]:
    """'70-03 Woodside Ave, Queens, NY 11377' -> ('70-03 Woodside Ave', '11377').

    The street part is everything before the first comma; a ZIP is looked for after it.
    """
    parts = [p.strip() for p in raw.split(",")]
    street, rest = parts[0], " ".join(parts[1:])
    m = ZIP.search(rest)
    if m is None and len(parts) == 1:
        # No commas: "70-03 Woodside Ave Queens NY 11377". Take a trailing ZIP only,
        # then drop trailing place words ("QUEENS", "NY"), with or without the ZIP.
        m = re.search(r"\s(\d{5})$", street)
        if m:
            street = street[: m.start()]
        street = street.upper().rstrip()
        stripped = True
        while stripped:
            stripped = False
            for w in sorted(PLACE_WORDS, key=len, reverse=True):
                if re.search(rf"\s{w}$", street):
                    street, stripped = re.sub(rf"\s{w}$", "", street).rstrip(), True
    return street, (m.group(1) if m else None)


def normalize(street: str) -> str:
    """One street address in PLUTO's form: '70-03 Woodside Ave.' -> '70-03 WOODSIDE AVENUE'."""
    s = street.upper().replace(".", " ").replace("#", " ")
    s = re.sub(r"\s*-\s*", "-", s)          # "70 - 03" -> "70-03"
    s = re.sub(r"[^A-Z0-9\- ]", " ", s)
    out = []
    for i, tok in enumerate(s.split()):
        m = ORDINAL.match(tok)
        if m:
            tok = m.group(1)
        elif i > 0 and tok in WORDS:        # never rewrite the house number
            tok = WORDS[tok]
        out.append(tok)
    return " ".join(out)


def variants(street_norm: str) -> list[str]:
    """Forms to try, in order. '7003 WOODSIDE AVENUE' also tries '70-03 WOODSIDE AVENUE'."""
    out = [street_norm]
    first, _, rest = street_norm.partition(" ")
    if rest and first.isdigit() and len(first) in (4, 5):
        out.append(f"{first[:-2]}-{first[-2:]} {rest}")
    return out

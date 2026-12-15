"""Address clean-up: the supported request formats all reach PLUTO's form."""

import pytest

from queens.address import normalize, split_zip, variants


@pytest.mark.parametrize("raw, street, zip_code", [
    ("70-03 Woodside Ave, Queens, NY 11377", "70-03 WOODSIDE AVENUE", "11377"),
    ("70-03 Woodside Ave", "70-03 WOODSIDE AVENUE", None),
    ("70-03 Woodside Ave Queens NY 11377", "70-03 WOODSIDE AVENUE", "11377"),
    ("70-03 Woodside Ave Queens NY", "70-03 WOODSIDE AVENUE", None),
    ("70-03 Woodside Ave, Queens", "70-03 WOODSIDE AVENUE", None),
    ("91-57 91st St., Queens, NY 11421", "91-57 91 STREET", "11421"),
])
def test_supported_formats(raw, street, zip_code):
    s, z = split_zip(raw)
    assert (normalize(s), z) == (street, zip_code)


def test_house_number_without_hyphen_also_tried():
    assert variants("7003 WOODSIDE AVENUE") == ["7003 WOODSIDE AVENUE", "70-03 WOODSIDE AVENUE"]


def test_house_number_never_rewritten():
    assert normalize("1 ST JOHNS ROAD").split()[0] == "1"

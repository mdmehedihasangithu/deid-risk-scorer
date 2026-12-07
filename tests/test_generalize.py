import math
from datetime import date

import pandas as pd
import pytest

from deid_risk_scorer import generalize


@pytest.mark.parametrize("age, width, expected", [
    (34, None, "34"),
    (89, None, "89"),
    (90, None, "90+"),
    (104, None, "90+"),
    (34.9, None, "34"),
    (34, 10, "30-39"),
    (89, 10, "80-89"),
    (95, 10, "90+"),
    (87, 5, "85-89"),
    (0, 5, "0-4"),
])
def test_generalize_age(age, width, expected):
    assert generalize.generalize_age(age, band_width=width) == expected


def test_generalize_age_missing_and_invalid():
    assert generalize.generalize_age(None) is None
    assert generalize.generalize_age(math.nan) is None
    with pytest.raises(ValueError):
        generalize.generalize_age(-1)


@pytest.mark.parametrize("zip_code, expected", [
    ("02139", "021"),
    ("02139-4307", "021"),
    (2139, "021"),          # integer that lost its leading zero
    ("10001", "100"),
    ("03601", "000"),       # 036 is a restricted three-digit area
    ("89301", "000"),       # 893 is restricted
    ("abc", None),
    ("1234", None),
    (None, None),
])
def test_generalize_zip(zip_code, expected):
    assert generalize.generalize_zip(zip_code) == expected


@pytest.mark.parametrize("value, expected", [
    ("2027-03-14", 2027),
    (date(1999, 12, 31), 1999),
    (pd.Timestamp("2026-11-02 10:30"), 2026),
    (None, None),
])
def test_generalize_date(value, expected):
    assert generalize.generalize_date(value) == expected


def test_generalize_date_rejects_garbage():
    with pytest.raises(ValueError):
        generalize.generalize_date("not a date")


@pytest.mark.parametrize("birth, expected", [
    ("1980-06-01", "1980"),
    ("1937-03-02", "1937"),     # 89 on 2027-03-01
    ("1937-03-01", "90+"),      # turns 90 on 2027-03-01
    ("1936-01-01", "90+"),
    (None, None),
])
def test_generalize_birth_date(birth, expected):
    assert generalize.generalize_birth_date(birth, "2027-03-01") == expected


def _records():
    return pd.DataFrame({
        "name": ["Test Patient A", "Test Patient B"],
        "age": [34, 92],
        "zip": ["02139", "03601"],
        "admit": ["2027-03-14", "2026-11-02"],
        "dob": ["1993-01-05", "1935-02-02"],
        "diagnosis": ["flu", "asthma"],
    })


def test_apply_safe_harbor():
    df = _records()
    before = df.copy()
    spec = {"age": "age", "zip": "zip", "admit": "date", "dob": "birth_date"}
    out = generalize.apply_safe_harbor(df, spec, drop=["name"], reference_date="2027-03-01")
    pd.testing.assert_frame_equal(df, before)
    assert list(out.columns) == ["age", "zip", "admit", "dob", "diagnosis"]
    assert list(out["age"]) == ["34", "90+"]
    assert list(out["zip"]) == ["021", "000"]
    assert list(out["admit"]) == [2027, 2026]
    assert list(out["dob"]) == ["1993", "90+"]
    assert list(out["diagnosis"]) == ["flu", "asthma"]


def test_apply_safe_harbor_with_bands():
    out = generalize.apply_safe_harbor(_records(), {"age": "age"}, band_width=10)
    assert list(out["age"]) == ["30-39", "90+"]


def test_birth_date_needs_reference_date():
    with pytest.raises(ValueError):
        generalize.apply_safe_harbor(_records(), {"dob": "birth_date"})

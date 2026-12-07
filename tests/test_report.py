import math

import pandas as pd
import pytest

from deid_risk_scorer import report
from deid_risk_scorer.identifiers import IdentifierType as T

QIS = ["age", "zip", "sex"]


def _before():
    return pd.DataFrame({
        "age": [34, 36, 38, 45, 47, 52],
        "zip": ["02139", "02141", "02139", "02139", "02142", "10001"],
        "sex": ["F", "F", "F", "M", "M", "F"],
        "diagnosis": ["flu", "asthma", "flu", "diabetes", "diabetes", "flu"],
    })


def _after():
    # The same records with 10-year age bands and 3-digit ZIP codes.
    return pd.DataFrame({
        "age": ["30-39", "30-39", "30-39", "40-49", "40-49", "50-59"],
        "zip": ["021", "021", "021", "021", "021", "100"],
        "sex": ["F", "F", "F", "M", "M", "F"],
        "diagnosis": ["flu", "asthma", "flu", "diabetes", "diabetes", "flu"],
    })


def test_compare_risk():
    table = report.compare_risk(_before(), _after(), QIS, sensitive="diagnosis", threshold=0.4)
    assert list(table.index) == ["before", "after"]
    assert list(table.columns) == list(report.RISK_COLUMNS)
    before, after = table.loc["before"], table.loc["after"]
    # Before: every record is unique on (age, zip, sex).
    assert before["n_records"] == 6
    assert before["k"] == 1 and before["l"] == 1
    assert before["avg_risk"] == pytest.approx(1.0)
    assert before["pct_unique"] == pytest.approx(1.0)
    assert before["pct_at_risk"] == pytest.approx(1.0)
    # After: classes of size 3, 2, 1.
    assert after["k"] == 1 and after["l"] == 1
    assert after["max_risk"] == pytest.approx(1.0)
    assert after["avg_risk"] == pytest.approx(0.5)
    assert after["pct_unique"] == pytest.approx(1 / 6)
    assert after["pct_at_risk"] == pytest.approx(0.5)


def test_compare_risk_without_sensitive_column():
    table = report.compare_risk(_before(), _after(), QIS)
    assert math.isnan(table.loc["after", "l"])


def test_render_report():
    scan = pd.DataFrame({
        "column": ["patient_name", "notes"],
        "identifier_type": [T.NAME, T.PHONE],
        "source": ["column_name", "values"],
        "n_rows_hit": [None, 1],
        "hit_rate": [None, 0.25],
    })
    risk_table = report.compare_risk(_before(), _after(), QIS, sensitive="diagnosis")
    text = report.render_report(scan, risk_table)
    assert isinstance(text, str)
    for expected in ("patient_name", "notes", "before", "after"):
        assert expected in text

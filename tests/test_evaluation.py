import math
import re

import pandas as pd
import pytest

from deid_risk_scorer import evaluation, scanner
from deid_risk_scorer.identifiers import IdentifierType as T

FAKE_FORMATS = {
    T.SSN: r"000-\d{2}-\d{4}",
    T.PHONE: r"\(\d{3}\) 555-01\d{2}",
    T.EMAIL: r"[A-Za-z0-9._%+-]+@example\.(com|org|net)",
    T.IP_ADDRESS: r"(192\.0\.2|198\.51\.100|203\.0\.113)\.\d{1,3}",
    T.URL: r"https://example\.org/\S*[^\s.]",
    T.DATE: r"\d{2}/\d{2}/\d{4}",
    T.MRN: r"\d{8}",
}


def _notes(n=20):
    texts = ["Patient stable.", "No acute distress.", "Follow up in two weeks.",
             "Continue current medication."]
    return pd.DataFrame({"note": [texts[i % len(texts)] for i in range(n)],
                         "glucose": range(90, 90 + n)},
                        index=range(100, 100 + n))


def test_injection_leaves_input_unchanged_and_records_truth():
    df = _notes()
    before = df.copy()
    new, truth = evaluation.inject_identifiers(df, "note", rate=0.5, seed=0)
    pd.testing.assert_frame_equal(df, before)
    assert list(truth.columns) == list(evaluation.TRUTH_COLUMNS)
    assert len(truth) > 0
    for row, kind, value in truth.itertuples(index=False):
        assert value in new.loc[row, "note"]
        assert re.fullmatch(FAKE_FORMATS[kind], value), (kind, value)
    untouched = sorted(set(df.index) - set(truth["row"]))
    pd.testing.assert_frame_equal(new.loc[untouched], df.loc[untouched])


def test_rate_one_injects_every_type_in_every_row():
    df = _notes(5)
    _, truth = evaluation.inject_identifiers(df, "note", rate=1.0, seed=1)
    assert len(truth) == 5 * len(evaluation.DEFAULT_INJECTED_TYPES)
    assert set(truth["identifier_type"]) == set(evaluation.DEFAULT_INJECTED_TYPES)


def test_detection_scores():
    truth = [(1, T.SSN, "000-12-3456"), (1, T.PHONE, "555-123-4567"),
             (2, T.EMAIL, "a@example.com"), (3, T.SSN, "000-98-7654")]
    predicted = [(1, T.SSN, "000-12-3456"), (2, T.EMAIL, "a@example.com"),
                 (2, T.PHONE, "555-000-1111"), (3, T.PHONE, "000-98-7654")]
    scores = evaluation.detection_scores(predicted, truth)
    assert list(scores.columns) == ["n_true", "n_predicted", "precision", "recall"]
    assert scores.loc[T.SSN, "precision"] == pytest.approx(1.0)
    assert scores.loc[T.SSN, "recall"] == pytest.approx(0.5)
    assert scores.loc[T.PHONE, "precision"] == pytest.approx(0.0)
    assert scores.loc[T.PHONE, "recall"] == pytest.approx(0.0)
    assert scores.loc[T.EMAIL, "precision"] == pytest.approx(1.0)
    assert scores.loc["overall", "precision"] == pytest.approx(0.5)
    assert scores.loc["overall", "recall"] == pytest.approx(0.5)
    assert scores.index[-1] == "overall"


def test_precision_is_nan_without_predictions():
    scores = evaluation.detection_scores([], [(1, T.SSN, "000-12-3456")])
    assert math.isnan(scores.loc[T.SSN, "precision"])
    assert scores.loc[T.SSN, "recall"] == pytest.approx(0.0)


def test_scanner_finds_every_injected_identifier():
    new, truth = evaluation.inject_identifiers(_notes(), "note", rate=0.5, seed=3)
    predicted = scanner.scan_text_column(new, "note")
    scores = evaluation.detection_scores(predicted, truth)
    assert scores.loc["overall", "recall"] == pytest.approx(1.0)
    assert scores.loc["overall", "precision"] == pytest.approx(1.0)

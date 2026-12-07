import numpy as np
import pandas as pd
import pytest

from deid_risk_scorer import risk

QIS = ["age_band", "zip3", "sex"]


def _generalized():
    # Classes: A = rows 0-2 (size 3), B = rows 3-4 (size 2), C = row 5 (size 1)
    return pd.DataFrame({
        "age_band": ["30-39", "30-39", "30-39", "40-49", "40-49", "50-59"],
        "zip3": ["021", "021", "021", "021", "021", "100"],
        "sex": ["F", "F", "F", "M", "M", "F"],
        "diagnosis": ["flu", "asthma", "flu", "diabetes", "diabetes", "flu"],
    }, index=[10, 11, 12, 13, 14, 15])


def test_equivalence_class_sizes():
    sizes = risk.equivalence_class_sizes(_generalized(), QIS)
    assert list(sizes.index) == [10, 11, 12, 13, 14, 15]
    assert list(sizes) == [3, 3, 3, 2, 2, 1]


def test_missing_values_form_their_own_class():
    df = pd.DataFrame({"age": [np.nan, np.nan, 30.0], "zip3": ["021", "021", "021"]})
    assert list(risk.equivalence_class_sizes(df, ["age", "zip3"])) == [2, 2, 1]


def test_k_anonymity():
    df = _generalized()
    assert risk.k_anonymity(df, QIS) == 1
    assert risk.k_anonymity(df.drop(index=15), QIS) == 2
    assert risk.k_anonymity(df, ["zip3"]) == 1
    assert risk.k_anonymity(df.drop(index=15), ["zip3"]) == 5


def test_k_anonymity_of_empty_table_raises():
    with pytest.raises(ValueError):
        risk.k_anonymity(_generalized().iloc[0:0], QIS)


def test_l_diversity():
    df = _generalized()
    # A has {flu, asthma}; B has {diabetes}; C has {flu}
    assert risk.l_diversity(df, QIS, "diagnosis") == 1
    assert risk.l_diversity(df.loc[[10, 11, 12]], QIS, "diagnosis") == 2


def test_records_below_k():
    below = risk.records_below_k(_generalized(), QIS, k=3)
    assert below.to_dict() == {10: False, 11: False, 12: False, 13: True, 14: True, 15: True}


def test_reidentification_risk():
    result = risk.reidentification_risk(_generalized(), QIS, threshold=0.4)
    # record risks: 1/3, 1/3, 1/3, 1/2, 1/2, 1
    assert result["max_risk"] == pytest.approx(1.0)
    assert result["avg_risk"] == pytest.approx(0.5)        # 3 classes / 6 records
    assert result["pct_unique"] == pytest.approx(1 / 6)
    assert result["pct_at_risk"] == pytest.approx(0.5)      # risks above 0.4

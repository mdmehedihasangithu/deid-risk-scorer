"""Re-identification risk: k-anonymity, l-diversity, and record-level risk.

Quasi-identifiers (QIs) are fields that are not identifiers on their own but
can single a person out in combination, such as age, sex, ZIP code, and
dates. Records that share the same values on every QI form an
*equivalence class*.

- k-anonymity: the size of the smallest equivalence class. k = 1 means at
  least one record is unique on its QIs.
- l-diversity (distinct): the smallest number of distinct sensitive values
  (for example diagnoses) within any class. l = 1 means everyone in some
  class shares the same sensitive value, so knowing the QIs reveals it.
- Record risk (prosecutor model): 1 / class size for each record.

Missing values in a QI are treated as a value of their own (records with a
missing ZIP code form their own group).

Milestone: weeks 5-8 (k-anonymity module).
"""
from __future__ import annotations

from collections.abc import Sequence

import pandas as pd


def equivalence_class_sizes(df: pd.DataFrame, quasi_identifiers: Sequence[str]) -> pd.Series:
    """Integer Series aligned with ``df.index``: the size of each record's
    equivalence class on ``quasi_identifiers``."""
    raise NotImplementedError("equivalence_class_sizes")


def k_anonymity(df: pd.DataFrame, quasi_identifiers: Sequence[str]) -> int:
    """Size of the smallest equivalence class. Raise ``ValueError`` for an
    empty DataFrame."""
    raise NotImplementedError("k_anonymity")


def l_diversity(df: pd.DataFrame, quasi_identifiers: Sequence[str], sensitive: str) -> int:
    """Smallest number of distinct values of ``sensitive`` within any
    equivalence class (distinct l-diversity)."""
    raise NotImplementedError("l_diversity")


def records_below_k(df: pd.DataFrame, quasi_identifiers: Sequence[str], k: int) -> pd.Series:
    """Boolean Series aligned with ``df.index``: True for records whose
    equivalence class has fewer than ``k`` members."""
    raise NotImplementedError("records_below_k")


def reidentification_risk(df: pd.DataFrame, quasi_identifiers: Sequence[str],
                          threshold: float = 0.2) -> dict[str, float]:
    """Summary of prosecutor-model risk, with record risk = 1 / class size:

    - ``max_risk``: highest record risk (= 1 / k).
    - ``avg_risk``: mean record risk (= number of classes / number of records).
    - ``pct_unique``: share of records in a class of size 1.
    - ``pct_at_risk``: share of records whose risk is above ``threshold``
      (0.2 corresponds to classes smaller than 5).
    """
    raise NotImplementedError("reidentification_risk")

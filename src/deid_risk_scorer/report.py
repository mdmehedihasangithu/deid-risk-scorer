"""Risk report: identifiers found, and risk before and after generalization.

The report is meant for the person deciding whether a dataset can be shared.
It states what was found and how risk changed; it does not decide whether a
dataset is de-identified under HIPAA. That determination belongs to the data
owner (and, for the Expert Determination route, to a qualified expert).

Milestone: weeks 9-12 (risk report).
"""
from __future__ import annotations

from collections.abc import Sequence

import pandas as pd

RISK_COLUMNS = ("n_records", "k", "l", "max_risk", "avg_risk", "pct_unique", "pct_at_risk")


def compare_risk(before: pd.DataFrame, after: pd.DataFrame,
                 quasi_identifiers: Sequence[str], sensitive: str | None = None,
                 threshold: float = 0.2) -> pd.DataFrame:
    """Risk measures for the original and the generalized dataset.

    Return a DataFrame with index ``["before", "after"]`` and columns
    ``RISK_COLUMNS``: ``k`` from ``risk.k_anonymity``, ``l`` from
    ``risk.l_diversity`` (NaN when ``sensitive`` is None), and the four
    measures from ``risk.reidentification_risk`` with ``threshold``.
    """
    raise NotImplementedError("compare_risk")


def render_report(scan_summary: pd.DataFrame, risk_table: pd.DataFrame,
                  title: str = "De-identification risk report") -> str:
    """Markdown report with three sections: identifiers found (one line per
    column and identifier type from ``scanner.scan_dataframe``), risk before
    and after generalization (``risk_table`` as a Markdown table, with the
    row labels ``before`` and ``after``), and a closing note that the report
    is decision support and not a HIPAA de-identification determination.
    Never print data values in the report, only column names and counts."""
    raise NotImplementedError("render_report")

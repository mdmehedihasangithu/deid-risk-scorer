"""Generalization helpers: coarsen quasi-identifiers the way Safe Harbor does.

- Ages: exact ages up to 89 may stay (or be banded); every age of 90 or more
  becomes the single category "90+".
- ZIP codes: keep the first three digits, unless that three-digit area has
  20,000 or fewer people, in which case use "000" (``RESTRICTED_ZIP3``).
- Dates: keep the year only.
- Birth dates: keep the year only, except when the year would reveal an age
  of 90 or more; then "90+".

Generalization lowers re-identification risk but also removes information;
compare risk before and after with ``report.compare_risk``.

Milestone: weeks 5-8 (k-anonymity module).
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date

import pandas as pd

from .identifiers import AGE_TOP_CODE, RESTRICTED_ZIP3

GENERALIZATION_KINDS = ("age", "zip", "date", "birth_date")


def generalize_age(age, band_width: int | None = None,
                   top_code: int = AGE_TOP_CODE) -> str | None:
    """Return the age as a string, or its band, with ages >= ``top_code``
    grouped.

    - ``band_width=None``: ``34 -> "34"``, ``89 -> "89"``, ``90 -> "90+"``.
    - ``band_width=10``: ``34 -> "30-39"``, ``89 -> "80-89"``, ``95 -> "90+"``.
      Bands start at multiples of ``band_width`` (``band_width=5``:
      ``87 -> "85-89"``).
    - Missing (None or NaN) -> None. Negative ages raise ``ValueError``.
    Float ages are truncated to whole years first.
    """
    raise NotImplementedError("generalize_age")


def generalize_zip(zip_code, restricted: frozenset[str] = RESTRICTED_ZIP3) -> str | None:
    """First three digits of a U.S. ZIP code, or ``"000"`` when those three
    digits are in ``restricted``.

    Accepts ``"02139"``, ``"02139-4307"``, and integers that lost their
    leading zero (``2139 -> "021"``). Anything that is not a 5-digit or
    ZIP+4 code (after zero-padding integers to 5 digits) -> None.
    """
    raise NotImplementedError("generalize_zip")


def generalize_date(value) -> int | None:
    """Year of a date given as an ISO string, ``datetime``/``date``, or
    ``pandas.Timestamp``. Missing -> None. Unparseable strings raise
    ``ValueError``."""
    raise NotImplementedError("generalize_date")


def generalize_birth_date(birth_date, reference_date,
                          top_code: int = AGE_TOP_CODE) -> str | None:
    """Birth year as a string, or ``"90+"`` when the person's age on
    ``reference_date`` (in completed years) is ``top_code`` or more.

    Example with reference 2027-03-01: born 1980-06-01 -> ``"1980"``;
    born 1937-03-02 (age 89) -> ``"1937"``; born 1937-03-01 (age 90) ->
    ``"90+"``. Missing -> None.
    """
    raise NotImplementedError("generalize_birth_date")


def apply_safe_harbor(df: pd.DataFrame, spec: Mapping[str, str],
                      drop: Sequence[str] = (), reference_date: str | date | None = None,
                      band_width: int | None = None) -> pd.DataFrame:
    """Return a generalized copy of ``df`` (the input is not modified).

    ``spec`` maps a column name to one of ``GENERALIZATION_KINDS``; each
    column is transformed with the matching helper (``band_width`` is passed
    to ``generalize_age``; ``reference_date`` to ``generalize_birth_date`` and
    is required if any column is ``"birth_date"``, else ``ValueError``).
    Columns in ``drop`` are removed. Other columns are left unchanged and the
    column order is otherwise kept.
    """
    raise NotImplementedError("apply_safe_harbor")

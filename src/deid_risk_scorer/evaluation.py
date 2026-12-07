"""Evaluation of the identifier scanner with injected synthetic identifiers.

Synthea records contain synthetic identifiers in their own columns, but no
free-text notes with identifiers in them. To measure how well the scanner
finds identifiers in text, fake identifiers are inserted into a text column
at known positions, and the scanner's output is compared with that answer
key (precision and recall per identifier type).

All injected values must be obviously fake:

- SSN: ``000-dd-dddd`` (area number 000 is never issued).
- PHONE: ``(NXX) 555-01dd`` (555-0100 to 555-0199 is reserved for fiction).
- EMAIL: addresses at ``example.com``, ``example.org``, or ``example.net``.
- IP_ADDRESS: documentation ranges ``192.0.2.x``, ``198.51.100.x``,
  ``203.0.113.x`` (RFC 5737).
- URL: ``https://example.org/...``.
- DATE: ``MM/DD/YYYY``; MRN: ``MRN: dddddddd`` (the value is the 8 digits).

Milestones: weeks 1-4 (injection) and 9-12 (scoring for the report).
"""
from __future__ import annotations

from collections.abc import Iterable, Sequence

import pandas as pd

from .identifiers import IdentifierType

TRUTH_COLUMNS = ("row", "identifier_type", "value")

DEFAULT_INJECTED_TYPES = (
    IdentifierType.SSN,
    IdentifierType.PHONE,
    IdentifierType.EMAIL,
    IdentifierType.IP_ADDRESS,
    IdentifierType.URL,
    IdentifierType.DATE,
    IdentifierType.MRN,
)


def inject_identifiers(df: pd.DataFrame, text_column: str,
                       identifier_types: Sequence[IdentifierType] = DEFAULT_INJECTED_TYPES,
                       rate: float = 0.5, seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return ``(new_df, truth)``.

    - ``new_df`` is a copy of ``df``; the input is not modified.
    - Each row is selected with probability ``rate``. For each selected row,
      one fake identifier of every type in ``identifier_types`` is appended
      to the row's text as a short sentence (for example
      ``" Contact (617) 555-0142."``). Unselected rows are unchanged.
    - ``truth`` has columns ``TRUTH_COLUMNS``: the row's index label, the
      ``IdentifierType``, and the exact injected value (as the scanner
      should report it).
    - Values follow the fake formats in the module docstring.
    """
    raise NotImplementedError("inject_identifiers")


def detection_scores(predicted: pd.DataFrame | Iterable[tuple],
                     truth: pd.DataFrame | Iterable[tuple]) -> pd.DataFrame:
    """Precision and recall of the scanner, per identifier type and overall.

    Both inputs are collections of ``(row, identifier_type, value)`` items
    (DataFrames with ``TRUTH_COLUMNS``, or iterables of tuples). An item is a
    true positive when the same triple is in both (duplicates are counted
    once). Return a DataFrame indexed by identifier type (every type in
    either input) plus a final row ``"overall"`` (micro-averaged), with
    columns ``n_true``, ``n_predicted``, ``precision``, ``recall``.
    Precision is NaN when ``n_predicted`` is 0; recall is NaN when ``n_true``
    is 0.
    """
    raise NotImplementedError("detection_scores")

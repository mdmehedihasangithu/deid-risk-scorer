"""Identifier scanner: find Safe Harbor identifiers in columns and free text.

Three sources of evidence:

1. Column names (``column_name_hints``): a column called ``patient_name`` or
   ``zip_code`` is an identifier column whatever its values look like.
2. Patterns in values (``find_identifiers_in_text``): regular expressions
   (standard-library ``re``) for structured identifiers such as phone
   numbers, e-mail addresses, Social Security numbers, URLs, IP addresses,
   dates, and keyword-anchored record numbers.
3. Names in free text: ``find_known_names`` (names already present in the
   dataset's own name columns) and, optionally, named-entity recognition
   (``detect_names_ner``, which needs spaCy; not a required dependency).

The scanner flags identifier-shaped values even when they are not valid
issued numbers (for example SSNs starting with 000), because placeholder and
test values must also be caught before data is shared.

Milestone: weeks 1-4 (identifier scanner).
"""
from __future__ import annotations

from collections.abc import Iterable, Sequence

import pandas as pd

from .identifiers import IdentifierType, Match

# Column-name fragments that indicate an identifier column. A hint matches a
# column when every token of the hint is a token of the column name (tokens
# are lowercase runs of letters and digits). Extend this table as needed and
# record additions in docs/methods.md. The hints are deliberately broad
# ("name" also matches "drug_name"); a person reviews the scan before sharing.
COLUMN_NAME_HINTS: dict[str, IdentifierType] = {
    "name": IdentifierType.NAME,
    "first": IdentifierType.NAME,
    "last": IdentifierType.NAME,
    "surname": IdentifierType.NAME,
    "maiden": IdentifierType.NAME,
    "address": IdentifierType.GEOGRAPHIC,
    "street": IdentifierType.GEOGRAPHIC,
    "city": IdentifierType.GEOGRAPHIC,
    "county": IdentifierType.GEOGRAPHIC,
    "zip": IdentifierType.GEOGRAPHIC,
    "zipcode": IdentifierType.GEOGRAPHIC,
    "postal": IdentifierType.GEOGRAPHIC,
    "lat": IdentifierType.GEOGRAPHIC,
    "lon": IdentifierType.GEOGRAPHIC,
    "birthdate": IdentifierType.DATE,
    "birth": IdentifierType.DATE,
    "dob": IdentifierType.DATE,
    "date": IdentifierType.DATE,
    "deathdate": IdentifierType.DATE,
    "phone": IdentifierType.PHONE,
    "telephone": IdentifierType.PHONE,
    "fax": IdentifierType.FAX,
    "email": IdentifierType.EMAIL,
    "ssn": IdentifierType.SSN,
    "social security": IdentifierType.SSN,
    "mrn": IdentifierType.MRN,
    "medical record": IdentifierType.MRN,
    "drivers": IdentifierType.LICENSE_NUMBER,
    "license": IdentifierType.LICENSE_NUMBER,
    "passport": IdentifierType.OTHER_UNIQUE_ID,
    "account": IdentifierType.ACCOUNT_NUMBER,
    "url": IdentifierType.URL,
    "ip": IdentifierType.IP_ADDRESS,
}

SCAN_COLUMNS = ("column", "identifier_type", "source", "n_rows_hit", "hit_rate")


def column_name_hints(column: str) -> set[IdentifierType]:
    """Identifier types suggested by a column name, using
    ``COLUMN_NAME_HINTS``. Split the name and each hint into lowercase tokens
    (runs of letters and digits; ``"Zip_Code"`` -> ``{"zip", "code"}``); a
    hint matches when all its tokens are in the column's tokens. Return an
    empty set when nothing matches."""
    raise NotImplementedError("column_name_hints")


def find_identifiers_in_text(text: str,
                             types: Iterable[IdentifierType] | None = None) -> list[Match]:
    """Find structured identifiers in one string; return matches sorted by
    ``start``. ``types`` limits the search (default: all supported types).

    Must support at least:

    - PHONE: U.S. 10-digit numbers written ``555-123-4567``,
      ``(555) 123-4567``, ``555.123.4567``, or ``+1 555 123 4567``. The
      match covers the number as written, including parentheses.
    - FAX: a phone number preceded within 10 characters by "fax"
      (any case); reported as FAX instead of PHONE.
    - EMAIL: ``local@domain.tld``.
    - SSN: ``ddd-dd-dddd``, or nine digits right after the keyword "SSN".
    - URL: starting with ``http://``, ``https://``, or ``www.``.
    - IP_ADDRESS: dotted IPv4 (four numbers 0-255).
    - DATE: ``MM/DD/YYYY``, ``YYYY-MM-DD``, and month-name forms such as
      ``March 14, 1950`` or ``14 Mar 1950``. A bare year is not a date
      element under Safe Harbor and is not reported.
    - MRN, HEALTH_PLAN_ID, ACCOUNT_NUMBER: a run of digits/letters after a
      keyword ("MRN", "medical record number", "member ID", "account");
      the match covers the number only, not the keyword.

    Rules: never include trailing punctuation (a sentence-ending period) in
    a match; when matches overlap, keep the longest; numbers in clinical
    context such as ``120/80`` or ``95 mg/dL`` must not match.
    """
    raise NotImplementedError("find_identifiers_in_text")


def find_known_names(text: str, names: Iterable[str]) -> list[Match]:
    """NAME matches for every occurrence of any string in ``names`` in
    ``text``: case-insensitive, whole words only (``"Test Patient"`` does not
    match inside ``"Testing Patients"``). ``Match.text`` keeps the casing of
    ``text``. Sorted by ``start``."""
    raise NotImplementedError("find_known_names")


def detect_names_ner(text: str, model: str = "en_core_web_sm") -> list[Match]:
    """Optional: person names found by a spaCy named-entity model (entities
    labeled ``PERSON``), as NAME matches sorted by ``start``. Import spaCy
    inside this function; it is not a required dependency. Record the model
    and version in docs/methods.md."""
    raise NotImplementedError("detect_names_ner")


def scan_text_column(df: pd.DataFrame, column: str,
                     known_names: Sequence[str] | None = None) -> pd.DataFrame:
    """Run ``find_identifiers_in_text`` (and ``find_known_names`` when
    ``known_names`` is given) on every non-missing value of ``column``.
    Return one row per match with columns ``row`` (the DataFrame index
    label), ``identifier_type`` (an ``IdentifierType``), and ``value`` (the
    matched text), in row order then position order. These are the same
    columns as ``evaluation.TRUTH_COLUMNS``."""
    raise NotImplementedError("scan_text_column")


def scan_dataframe(df: pd.DataFrame, known_names: Sequence[str] | None = None) -> pd.DataFrame:
    """Column-level scan of a whole table. Columns of the result:
    ``SCAN_COLUMNS``.

    - For every column and every type from ``column_name_hints``, one row
      with ``source = "column_name"`` (``n_rows_hit`` and ``hit_rate``
      missing).
    - For every column and every type found in its values (each non-missing
      value converted to ``str`` and passed to ``find_identifiers_in_text``,
      plus ``find_known_names`` if given), one row with
      ``source = "values"``, ``n_rows_hit`` = number of values with at least
      one match of that type, and ``hit_rate`` = ``n_rows_hit`` / number of
      non-missing values.
    - Columns with no evidence do not appear.
    - ``identifier_type`` holds ``IdentifierType`` members, not strings.
    """
    raise NotImplementedError("scan_dataframe")

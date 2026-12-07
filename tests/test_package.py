import deid_risk_scorer
from deid_risk_scorer import identifiers, scanner
from deid_risk_scorer.identifiers import IdentifierType


def test_version_is_set():
    assert deid_risk_scorer.__version__


def test_there_are_18_safe_harbor_identifiers():
    entries = identifiers.SAFE_HARBOR_IDENTIFIERS
    assert len(entries) == 18
    assert [letter for letter, _, _ in entries] == list("ABCDEFGHIJKLMNOPQR")
    assert {t for _, t, _ in entries} == set(IdentifierType)


def test_restricted_zip3_are_three_digit_strings():
    assert len(identifiers.RESTRICTED_ZIP3) == 17
    assert all(len(z) == 3 and z.isdigit() for z in identifiers.RESTRICTED_ZIP3)


def test_column_hints_point_to_identifier_types():
    assert set(scanner.COLUMN_NAME_HINTS.values()) <= set(IdentifierType)
    assert all(hint == hint.lower() for hint in scanner.COLUMN_NAME_HINTS)


def test_match_is_a_plain_record():
    m = identifiers.Match(IdentifierType.EMAIL, 0, 16, "test@example.com")
    assert m.end - m.start == len(m.text)

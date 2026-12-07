import pandas as pd
import pytest

from deid_risk_scorer import scanner
from deid_risk_scorer.identifiers import IdentifierType as T

# All values below are synthetic: 555 phone numbers, SSNs starting with 000,
# example.com addresses, and documentation IP ranges.


def _found(text, **kwargs):
    matches = scanner.find_identifiers_in_text(text, **kwargs)
    for m in matches:
        assert text[m.start:m.end] == m.text
    assert [m.start for m in matches] == sorted(m.start for m in matches)
    return {(m.identifier_type, m.text) for m in matches}


# --- Column names -------------------------------------------------------------------
@pytest.mark.parametrize("column, expected", [
    ("patient_name", {T.NAME}),
    ("Zip_Code", {T.GEOGRAPHIC}),
    ("DOB", {T.DATE}),
    ("home phone", {T.PHONE}),
    ("SSN", {T.SSN}),
    ("glucose_mg_dl", set()),
    ("diagnosis_code", set()),
])
def test_column_name_hints(column, expected):
    assert scanner.column_name_hints(column) == expected


# --- Patterns in text -------------------------------------------------------------------
def test_structured_identifiers_in_text():
    text = ("Call 555-123-4567 or email test.patient@example.com. SSN 000-12-3456. "
            "Portal https://example.com/portal from 192.0.2.10.")
    assert _found(text) == {
        (T.PHONE, "555-123-4567"),
        (T.EMAIL, "test.patient@example.com"),
        (T.SSN, "000-12-3456"),
        (T.URL, "https://example.com/portal"),
        (T.IP_ADDRESS, "192.0.2.10"),
    }


def test_dates_and_record_numbers():
    text = "Born March 14, 1950. Admitted 03/14/2027, discharged 2027-03-20. MRN: 00123456."
    assert _found(text) == {
        (T.DATE, "March 14, 1950"),
        (T.DATE, "03/14/2027"),
        (T.DATE, "2027-03-20"),
        (T.MRN, "00123456"),
    }


@pytest.mark.parametrize("phone", [
    "555-123-4567", "(555) 123-4567", "555.123.4567", "+1 555 123 4567"])
def test_phone_formats(phone):
    found = _found(f"Reach the family at {phone} after 5pm.")
    assert len(found) == 1
    kind, value = found.pop()
    assert kind == T.PHONE
    assert value.endswith("4567")


def test_fax_is_not_reported_as_phone():
    assert _found("Fax: 555-123-9876") == {(T.FAX, "555-123-9876")}


def test_clinical_numbers_are_not_identifiers():
    text = "BP 120/80, glucose 95 mg/dL, take 2 tablets daily for 10 days in 2027."
    assert _found(text) == set()


def test_types_argument_limits_the_search():
    text = "SSN 000-12-3456, email test.patient@example.com"
    assert _found(text, types=[T.EMAIL]) == {(T.EMAIL, "test.patient@example.com")}


# --- Names -------------------------------------------------------------------------------
def test_find_known_names_whole_words_any_case():
    text = "Test Patient was seen; test patient called back. Testing Patients is fine."
    matches = scanner.find_known_names(text, ["Test Patient"])
    assert [(m.identifier_type, m.start, m.end, m.text) for m in matches] == [
        (T.NAME, 0, 12, "Test Patient"),
        (T.NAME, 23, 35, "test patient"),
    ]


def test_detect_names_ner_returns_name_matches():
    pytest.importorskip("spacy")
    pytest.importorskip("en_core_web_sm")
    text = "The patient was seen by Dr. Jane Doe at the clinic."
    for m in scanner.detect_names_ner(text):
        assert m.identifier_type == T.NAME
        assert text[m.start:m.end] == m.text


# --- Whole tables -------------------------------------------------------------------------
def _table():
    return pd.DataFrame({
        "patient_name": ["Test Patient A", "Test Patient B", "Test Patient C", "Test Patient D"],
        "ssn": ["000-12-3456", "000-98-7654", None, "000-11-2222"],
        "zip_code": ["02139", "10001", "60601", "94105"],
        "notes": ["Call 555-123-4567 tomorrow", "no issues",
                  "email test.d@example.com", "stable"],
        "glucose": [95, 110, 102, 88],
    })


def test_scan_dataframe():
    summary = scanner.scan_dataframe(_table())
    assert list(summary.columns) == list(scanner.SCAN_COLUMNS)
    rows = set(zip(summary["column"], summary["identifier_type"], summary["source"]))
    assert rows == {
        ("patient_name", T.NAME, "column_name"),
        ("ssn", T.SSN, "column_name"),
        ("ssn", T.SSN, "values"),
        ("zip_code", T.GEOGRAPHIC, "column_name"),
        ("notes", T.PHONE, "values"),
        ("notes", T.EMAIL, "values"),
    }
    by_key = summary.set_index(["column", "identifier_type", "source"])
    assert by_key.loc[("ssn", T.SSN, "values"), "n_rows_hit"] == 3
    assert by_key.loc[("ssn", T.SSN, "values"), "hit_rate"] == pytest.approx(1.0)
    assert by_key.loc[("notes", T.PHONE, "values"), "hit_rate"] == pytest.approx(0.25)


def test_scan_text_column():
    df = pd.DataFrame({"note": ["SSN 000-12-3456", None, "nothing here"]}, index=[7, 8, 9])
    found = scanner.scan_text_column(df, "note")
    assert list(zip(found["row"], found["identifier_type"], found["value"])) == [
        (7, T.SSN, "000-12-3456")]

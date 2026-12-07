"""The 18 HIPAA Safe Harbor identifier categories and related constants.

Source: 45 CFR 164.514(b)(2)(i)(A)-(R). The descriptions below are short
paraphrases; read the regulation and the HHS de-identification guidance
(https://www.hhs.gov/hipaa/for-professionals/special-topics/de-identification/index.html)
for the exact wording. Safe Harbor also requires that the covered entity has
no actual knowledge that the remaining information could identify a person
(164.514(b)(2)(ii)); no software can check that condition.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class IdentifierType(str, Enum):
    NAME = "name"
    GEOGRAPHIC = "geographic"
    DATE = "date"
    PHONE = "phone"
    FAX = "fax"
    EMAIL = "email"
    SSN = "ssn"
    MRN = "medical_record_number"
    HEALTH_PLAN_ID = "health_plan_beneficiary_number"
    ACCOUNT_NUMBER = "account_number"
    LICENSE_NUMBER = "certificate_license_number"
    VEHICLE_ID = "vehicle_identifier"
    DEVICE_ID = "device_identifier"
    URL = "url"
    IP_ADDRESS = "ip_address"
    BIOMETRIC = "biometric"
    PHOTO = "full_face_photo"
    OTHER_UNIQUE_ID = "other_unique_identifier"


# (paragraph of 164.514(b)(2)(i), identifier type, short description)
SAFE_HARBOR_IDENTIFIERS: tuple[tuple[str, IdentifierType, str], ...] = (
    ("A", IdentifierType.NAME, "Names"),
    ("B", IdentifierType.GEOGRAPHIC,
     "Geographic subdivisions smaller than a state (street address, city, county, "
     "precinct, ZIP code and equivalent geocodes), except the first three digits of a "
     "ZIP code when the area they cover has more than 20,000 people"),
    ("C", IdentifierType.DATE,
     "All elements of dates (except year) directly related to an individual, such as "
     "birth, admission, discharge, and death dates; and all ages over 89 and date "
     "elements (including year) indicating such an age, unless aggregated into a single "
     "category of age 90 or older"),
    ("D", IdentifierType.PHONE, "Telephone numbers"),
    ("E", IdentifierType.FAX, "Fax numbers"),
    ("F", IdentifierType.EMAIL, "Electronic mail addresses"),
    ("G", IdentifierType.SSN, "Social Security numbers"),
    ("H", IdentifierType.MRN, "Medical record numbers"),
    ("I", IdentifierType.HEALTH_PLAN_ID, "Health plan beneficiary numbers"),
    ("J", IdentifierType.ACCOUNT_NUMBER, "Account numbers"),
    ("K", IdentifierType.LICENSE_NUMBER, "Certificate/license numbers"),
    ("L", IdentifierType.VEHICLE_ID,
     "Vehicle identifiers and serial numbers, including license plate numbers"),
    ("M", IdentifierType.DEVICE_ID, "Device identifiers and serial numbers"),
    ("N", IdentifierType.URL, "Web Universal Resource Locators (URLs)"),
    ("O", IdentifierType.IP_ADDRESS, "Internet Protocol (IP) address numbers"),
    ("P", IdentifierType.BIOMETRIC, "Biometric identifiers, including finger and voice prints"),
    ("Q", IdentifierType.PHOTO, "Full-face photographs and any comparable images"),
    ("R", IdentifierType.OTHER_UNIQUE_ID,
     "Any other unique identifying number, characteristic, or code"),
)

# Three-digit ZIP prefixes that must be replaced with "000" because the area
# they cover has 20,000 or fewer people. This list is the one published in the
# HHS de-identification guidance, based on 2000 Census data. Check the current
# guidance and Census data before relying on it, and record the source used in
# docs/methods.md.
RESTRICTED_ZIP3 = frozenset({
    "036", "059", "063", "102", "203", "556", "692", "790", "821",
    "823", "830", "831", "878", "879", "884", "890", "893",
})

# Ages above 89 must be grouped into a single category "90 or older".
AGE_TOP_CODE = 90


@dataclass(frozen=True)
class Match:
    """One identifier found in a piece of text: ``text == source[start:end]``."""

    identifier_type: IdentifierType
    start: int
    end: int
    text: str

# deid-risk-scorer

**Scanning health datasets for HIPAA Safe Harbor identifiers and estimating re-identification risk before sharing.**

![tests](https://github.com/mdmehedihasangithu/deid-risk-scorer/actions/workflows/tests.yml/badge.svg)
License: Apache-2.0 · Status: in development (pre-release)

## Problem

Health datasets are shared for research, public-health reporting, and
quality improvement. Before sharing, the HIPAA Privacy Rule's Safe Harbor
method (45 CFR 164.514(b)(2)) requires removing 18 kinds of identifiers,
from names and Social Security numbers to dates more precise than a year and
ZIP codes beyond their first three digits. In practice identifiers hide in
unexpected places, such as a phone number typed into a free-text note, and a
dataset with no direct identifiers can still single people out through
combinations of age, ZIP code, and dates.

This tool does two things before a dataset leaves its owner: it scans
columns and free text for the 18 Safe Harbor identifier categories (pattern
matching, names already known from the dataset, and optional named-entity
recognition), and it measures re-identification risk on quasi-identifiers
with k-anonymity, l-diversity, and record-level risk, before and after
generalization (age bands, 3-digit ZIP codes, year-only dates, ages over 89
grouped).

It is part of an open-source program on secure, explainable AI for real-time
risk detection in U.S. financial and healthcare information systems, and
builds on:

> Rahman, M. A., Jim, M. M. I., Uzzaman, A., & Hasan, M. M. (2024). Addressing
> privacy and ethical considerations in health information management systems
> (IMS). *International Journal of Health and Medical, 1*(2), 1–13.

## Installation

```bash
git clone https://github.com/mdmehedihasangithu/deid-risk-scorer.git
cd deid-risk-scorer
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
pip install -e .
pytest
```

Requires Python 3.12 or later. Named-entity recognition for names in free
text is optional and needs spaCy and an English model installed separately.

## Quick start (planned API for v0.1)

```python
import pandas as pd

from deid_risk_scorer import generalize, report, scanner

df = pd.read_csv("data/synthea/csv/patients.csv", dtype={"ZIP": str})

# 1. Which columns contain Safe Harbor identifiers?
scan = scanner.scan_dataframe(df)
print(scan)

# 2. How identifiable are the remaining quasi-identifiers?
df["AGE"] = (pd.Timestamp("2027-03-01") - pd.to_datetime(df["BIRTHDATE"])).dt.days // 365
generalized = generalize.apply_safe_harbor(
    df, {"AGE": "age", "ZIP": "zip", "BIRTHDATE": "birth_date"},
    drop=["SSN", "DRIVERS", "PASSPORT", "FIRST", "LAST", "ADDRESS"],
    reference_date="2027-03-01", band_width=10)
risk_table = report.compare_risk(df, generalized, ["AGE", "ZIP", "GENDER"])
print(report.render_report(scan, risk_table))
```

## Datasets

Only synthetic data is used. Nothing is redistributed in this repository;
see [data/README.md](data/README.md) for download links and licenses.

| Dataset | What it provides | Notes |
|---|---|---|
| Synthea (MITRE) | Synthetic patient records with synthetic names, addresses, SSN-shaped numbers, and dates | Generated locally; no real people |
| Injected identifiers (`evaluation.inject_identifiers`) | Fake identifiers inserted into free text at known positions | Answer key for precision and recall |

## Evaluation

| Metric | Why it matters |
|---|---|
| Identifier detection recall, per type | Missed identifiers are the main privacy failure |
| Identifier detection precision, per type | False hits make reviewers distrust the scan and over-remove data |
| k, l, and record-level risk before and after generalization | How much generalization reduces risk on the quasi-identifiers |

Recall and precision are measured on injected identifiers whose positions
are known. Risk is reported both before and after generalization so the
trade-off between privacy and detail is visible.

## Results

No results yet. This table will be filled from `results/` once experiments
are run, with the commit and random seed used for each row.

| Dataset | Identifier recall | Identifier precision | k before → after | Records unique before → after (%) |
|---|---|---|---|---|
| — | — | — | — | — |

## Limitations

- Pattern matching finds structured identifiers (numbers, e-mail, URLs,
  dates) far more reliably than names, addresses, and free-form
  descriptions. Biometric identifiers and photographs (categories P and Q)
  are not detected at all, and category R ("any other unique identifying
  number, characteristic, or code") cannot be detected in general.
- Injected identifiers follow formats the project chose, so recall on them
  is an upper bound for messy real-world text.
- k-anonymity and l-diversity depend on which columns are treated as
  quasi-identifiers; an attacker may know other attributes.
- The list of restricted three-digit ZIP areas comes from HHS guidance based
  on 2000 Census data and should be checked against current guidance.

## Responsible use

This is research software for decision support. A clean scan and a low risk
score do not mean that a dataset is de-identified under HIPAA: Safe Harbor
also requires that the data owner has no actual knowledge that the remaining
information could identify someone, and the alternative Expert
Determination route requires a qualified expert. Using this tool does not
make any organization compliant with HIPAA or any other rule. Review every
scan by hand, and use only synthetic data unless you have approval to
process real data. Companion tools in this program: `ehr-access-anomaly`
(inappropriate access to records) and `fhir-integrity-validator` (data
quality of exchanged records).

## How to cite

Use the "Cite this repository" button on GitHub, which reads
[CITATION.cff](CITATION.cff). Each release is archived on Zenodo with a DOI.

## License

Apache License 2.0. See [LICENSE](LICENSE).

# Data

Datasets are **not** stored in this repository. Generate or download them
into this folder; `.gitignore` keeps everything here except this file out of
git. Do not re-upload the files anywhere.

**Only synthetic data is used.** No real patient records. Synthea records
look realistic (names, addresses, SSN-shaped numbers), which is why they are
useful for testing the scanner, but they describe no real people.

| Dataset | Official source | File(s) to place here | License / terms |
|---|---|---|---|
| Synthea synthetic patient generator (MITRE) | https://github.com/synthetichealth/synthea | `synthea/csv/patients.csv`, `synthea/csv/encounters.csv` | Apache License 2.0 (the generator) |
| Synthea pre-generated sample data (optional) | https://synthea.mitre.org/downloads | same CSV files | See the terms on the source page |
| HHS guidance on de-identification (reference only) | https://www.hhs.gov/hipaa/for-professionals/special-topics/de-identification/index.html | nothing to download | U.S. government publication; see the source page |

Generating the data yourself is preferred, because the seed and population
size can then be recorded and the data regenerated exactly. Record the
Synthea version (git commit), seed, population size, and generation date in
`docs/methods.md`.

## Generating Synthea CSV files

Synthea needs a Java JDK; see the Synthea README for the required version.

```bash
git clone https://github.com/synthetichealth/synthea.git
cd synthea
./run_synthea -s 12345 -p 5000 --exporter.csv.export true    # Windows: run_synthea.bat
```

Copy `output/csv/patients.csv` and `encounters.csv` into `data/synthea/csv/`
in this repository.

## Injected identifiers

Free text with injected fake identifiers is generated with
`evaluation.inject_identifiers`, not downloaded. If you save it for reuse,
put it under `data/injected/` (ignored by git) together with the answer key
and the seed.

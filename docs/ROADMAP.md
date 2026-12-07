# Roadmap to v0.1

Project D, tool D2. Work begins **December 2026**. Every function below
currently raises `NotImplementedError`, and its tests are skipped until you
implement it; once implemented, the tests run and must pass.

## Before you start
- [x] GitHub repository created and this starter kit pushed as the first
      commit.
- [ ] Add your ORCID iD to CITATION.cff.
- [ ] Create a virtual environment, install `requirements.txt`, and confirm
      `pytest` runs. If pip reports a version conflict, adjust the pins and
      note the change in CHANGELOG.md.
- [ ] Connect the repository to Zenodo (zenodo.org → GitHub → enable this
      repo) so each GitHub release gets a DOI.

## Weeks 1–4: identifier scanner
- [ ] Generate Synthea CSV data (see `data/README.md`)
- [ ] `scanner.column_name_hints`
- [ ] `scanner.find_identifiers_in_text`
- [ ] `scanner.find_known_names`
- [ ] `scanner.scan_text_column`, `scanner.scan_dataframe`
- [ ] `evaluation.inject_identifiers`, `evaluation.detection_scores`
- [ ] Optional: `scanner.detect_names_ner` (spaCy; keep it optional)
- [ ] Notebook `01_scanner.ipynb`: scan of Synthea tables and detection
      precision/recall on injected text; table saved to `results/`

## Weeks 5–8: k-anonymity module
- [ ] `generalize.generalize_age`, `generalize.generalize_zip`
- [ ] `generalize.generalize_date`, `generalize.generalize_birth_date`
- [ ] `generalize.apply_safe_harbor`
- [ ] `risk.equivalence_class_sizes`, `risk.k_anonymity`, `risk.l_diversity`
- [ ] `risk.records_below_k`, `risk.reidentification_risk`
- [ ] Notebook `02_risk.ipynb`: risk on Synthea quasi-identifiers for several
      generalization settings; table saved to `results/`

## Weeks 9–12: risk report, release
- [ ] `report.compare_risk`, `report.render_report`
- [ ] Example report on Synthea data saved to `results/` (column names and
      counts only, no data values)
- [ ] Fill the Results table in README.md from `results/`
- [ ] Complete `docs/methods.md`, including what did not work
- [ ] Update CHANGELOG.md, set `version` in pyproject.toml and CITATION.cff
      to 0.1.0, and publish GitHub release `v0.1.0` (Zenodo mints the DOI)
- [ ] Add the DOI to CITATION.cff and README.md
- [ ] Short methods write-up or preprint that cites the repository and DOI

## Ground rules
- Commit your own work as you go; never backdate commits or releases.
- Synthetic data only; never commit data files or real patient records.
- Report results honestly, including limitations and negative results.

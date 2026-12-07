# Method notes

Working notes on design decisions. Write down what you tried, what you chose,
and why, including approaches that did not work. These notes become the
methods section of the write-up.

## 1. Data preparation
- Synthea version (git commit), seed, population size, and generation date:
- Columns used, and which are treated as direct identifiers, quasi-identifiers,
  and sensitive attributes:
- Free-text column used for injection, and how its base text was produced:

## 2. Identifier scanner
- Column-name hints added or removed, and why:
- Regular expressions for each identifier type, with examples they must and
  must not match:
- Rules for overlapping matches and trailing punctuation:
- Name detection: known-name lists, and (if used) the spaCy model and version:
- Identifier categories the scanner cannot detect, stated plainly:

## 3. Generalization
- Age band width(s) compared:
- Source and date of the restricted three-digit ZIP list:
- Reference date used for ages and birth years:

## 4. Re-identification risk
- Quasi-identifier sets compared, and the reasoning behind each:
- Sensitive attribute(s) used for l-diversity:
- Risk threshold for "records at risk", and justification:

## 5. Evaluation
- Identifier types injected, injection rate, seeds:
- How a detected identifier is matched to the answer key:
- Risk before and after generalization: which tables and settings:

## 6. What did not work
-

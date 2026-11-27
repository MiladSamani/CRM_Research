# Stage 0 - Step 2: Schema Audit

- Run at: 2026-11-27T16:31:19.819910+01:00
- Raw CSV SHA-256: FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F
- Data dictionary SHA-256: 519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552
- CSV records (excluding header): 588662
- CSV column count: 11
- Data dictionary column count: 11
- pandas version: 3.1.1
- openpyxl version: 3.1.5

## Schema discrepancies

- CSV headers (in order): `Unique Key`, `Agency Acronym`, `Agency Name`, `Complaint Type`, `Descriptor`, `Borough`, `Resolution Description`, `Survey Year`, `Survey Month`, `Satisfaction Response`, `Dissatisfaction Reason`
- Dictionary headers (in order): `Unique Key`, `Agency Acronym`, `Agency Name`, `Complaint Type`, `Descriptor`, `Borough`, `Resolution Description`, `Survey Year`, `Survey Month`, `Satisfaction Response`, `Dissatisfaction Reason`
- In dictionary but absent from CSV: None
- In CSV but absent from dictionary: None
- Exact column-name set match: True
- Exact column order match: True
- Satisfaction Response present: True
- Agency Acronym present: True
- Agency Name present: True

## Documentation observations

- The dictionary gives Survey Month the same description as Survey Year; the description refers to a year. No correction was made.
- Protocol identifiers `complaint_type`, `descriptor`, and `resolution_description` correspond to the observed headers `Complaint Type`, `Descriptor`, and `Resolution Description` when present. Headers were not renamed.

## Counting conventions

- Missing: a CSV field with exactly zero characters after CSV parsing (quoted or unquoted empty field).
- Literal `N/A` and whitespace-only nonempty values are not classified as missing; separate counts are reported. This is an operational audit convention, not a judgment that every nonempty value is valid.
- Unique counts use exact nonempty field strings, without case, whitespace, or numeric normalization. The inclusive count adds one if any empty field exists.
- Missing percentages use all 588662 CSV records as the denominator (rounded to six decimal places).
- `pandas_dtype` is an inferred read-time type with only empty strings recognized as NA; it is not an official or assigned data type.
- No records were changed, deleted, imputed, or recoded. Both input hashes were reverified.

## Decision

- PASS: exact column-name match and required fields present.
- Detailed counts: `audit/schema_audit.csv`
- Run log: `audit/schema_audit_20261127_163119_819910.log`

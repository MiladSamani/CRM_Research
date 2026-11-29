# Stage 0 - Step 4A: Agency Audit and Full DEP

- Run at: 2026-11-27T17:10:04.662429+01:00
- Raw CSV SHA-256: FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F
- Data dictionary SHA-256: 519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552
- Records: 588662
- Step 3 authorization: student attested that supervisor authorized entry to Step 4; prior REVIEW report preserved. No retrospective numeric threshold assigned.
- Source and prerequisite checks: PASS

## Full dataset and agency identification

- Distinct exact nonempty agency acronyms: 19
- Distinct exact nonempty agency names: 20
- Empty agency acronym fields: 1
- Empty agency name fields: 101
- DEP selection: exact CSV `Agency Acronym == 'DEP'`, documented in frozen dictionary. No inferred aliases or name-based recoding.
- Observed full DEP rows: 41508
- Percent of entire dataset: 7.051245
- Actual full names paired with DEP (exact raw strings):
- '': 8
- 'Department of Environmental Protection': 41500
- Other codes sharing an exact nonempty DEP name (not added to DEP):
- None observed.
- DEP distinct complaint types (nonempty): 13
- DEP distinct descriptors (nonempty): 81

## Counting conventions

- Exactly empty parsed CSV fields are missing; other strings are unchanged. No deletion, imputation, renaming or recoding.
- Agency counts are shown by exact acronym/name pair, and separately by each field. Percentages use all 588662 records.
- Dissatisfaction count uses exact labels ('Disagree', 'Strongly Disagree'), as indicated in the frozen dictionary's Dissatisfaction Reason description. Neutral is not included in this count. No binary target is created.
- The temporal fields remain exact strings in descriptive tables. For coverage only, valid year/month pairs are interpreted as calendar months. Invalid pairs are separately reported; they are not silently repaired.
- Operational interpretation (not an explicit definition in the protocol): three years of continuous coverage means at least 36 consecutive calendar months with at least one nonmissing satisfaction response each. This is a proposed interpretation to confirm with the supervisor. Complete calendar-year runs and runs using any response are also provided. This does not evaluate the stricter Step 6 split requirement.
- Tables containing a `level` column have independent aggregation levels. Do not sum across levels. Blank dimension cells at an aggregate level mean the dimension is not grouped; at a level grouping that dimension, an empty cell is the exact missing field.
- Source hashes verified again after scanning. No source was modified.

## Full DEP temporal evidence

- Longest consecutive months with any response: 51 (2022-09 to 2026-11)
- Longest consecutive months with nonmissing target: 51 (2022-09 to 2026-11)
- Full calendar years with nonmissing target in all twelve months: [2023, 2024, 2025]
- Longest consecutive complete calendar years: 3
- Rows with invalid or missing year/month for temporal coverage: 0

## Full DEP feasibility

| Criterion | Threshold | Observed | Result |
|---|---:|---:|---|
| nonmissing satisfaction responses | 5000 | 41508 | PASS |
| dissatisfied responses | 500 | 24813 | PASS |
| consecutive calendar months with nonmissing target | 36 | 51 | PASS |

## Water/wastewater subset

- NOT EVALUATED. No subset definition, selection, or subset-specific feasibility thresholds were computed.
- The complete complaint type/descriptor inventory is in `audit/dep_complaint_types.csv`. Propose a definition from this inventory only after the full DEP checks are reviewed; record supervisor approval before any subset calculations.

## Decision

- HOLD: full DEP meets the three numerical thresholds under the stated interpretation. Step 4B awaits supervisor-approved water/wastewater definition; Step 4 is not yet complete.

## Outputs

- `audit/agency_counts.csv`
- `audit/agency_code_counts.csv`
- `audit/agency_name_counts.csv`
- `audit/dep_target_counts.csv`
- `audit/dep_by_year_month_borough.csv`
- `audit/dep_complaint_types.csv`
- `audit/dep_temporal_coverage.csv`
- `audit/dep_invalid_temporal_values.csv`
- `audit/dep_step4_checks.csv`
- `audit/agency_audit_20261127_171004_662429.log`

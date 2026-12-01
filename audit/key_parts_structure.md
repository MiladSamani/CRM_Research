# Task 2 / Work 1C: Two-part Unique Key structure

- Run started: 2026-12-01T08:49:58.555791+01:00
- Log: audit/task2_work1c_20261201_084958_555791.log
- Original Step 5 STOP remains in force. Work 1C only.

## Predeclared definitions (before reading snapshot)

- Use exact raw strings and scope v1.0; no record modification or linkage.
- Split on literal hyphen. A key is structurally usable if it has exactly two nonempty parts. Retain leading zeroes for equality, length and frequency. Only nonempty ASCII digit strings are numeric (no stripping or coercion). Malformed keys are counted, not repaired; excluded from part-level counts and make affected group metrics ineligible.
- Part distributions count distinct exact part values by number of source rows per value (1, 2, 3-5, >5). Also report the rows in each bin. Year ranges are for the entire snapshot and use parseable numeric parts only.
- Repeated groups are exact equality on all 10 non-key fields, size >=2, within full DEP or water/wastewater v1.0. Denominator = all repeated groups, each group once, not number of rows. Part equality compares exact strings. Numeric closeness of part 1 requires all adjacent gaps after numeric sorting to be <=1000, including zero; it is descriptive only.
- STOP if >=50% of all repeated groups have identical part 1 OR identical part 2 in EITHER scope. Compare integer counts, not rounded percentages. The existing exact duplicate Unique Key STOP also remains. Ineligible groups are reported with bounds; uncertainty is not a PASS.
- Run items 1-3 before the item 4 top-profile scan. If STOP or an integrity discrepancy is found, report it and do not create the top-profile table.
- X = exactly the seven specified fields; top table contains only those fields and row count for every v1.0 water/wastewater profile of size >50. Compare against Work 1B group-size output, never force the expected count.
- Original Step 5 STOP remains until supervisor review and recorded amendment. No satisfaction table by Descriptor or family, no model, no Work 2-5.

## Source and prior report SHA-256

- 311_resolution_satisfaction_survey.csv: FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F
- 311_Resolution_Satisfaction_Survey_Data_Dictionary.xlsx: 519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552
- water_wastewater_scope.md: F0EC4B40E7ECAE7AC4BE473FF0E48639C92E85742447814453CDCF11A31B9A24
- snapshot_info.md: 394747C756A730A25F1A7A1BCB8573B1C2B007E3D548C10A95BDB006CBD71EDC
- quality_audit.md: 694442CED067BFBC84A0BA8EC7F73D8FD0EEB67C9FFFFEF617AEA50038694635
- quality_duplicates.csv: 9F9F897FC952A6871969ECDA3B10B318513ECA228243FCC7A5962C5831D9DDE5
- step4_checks.csv: 46A4F6A03D06C243B179560AFED38B58F3BB2044F6476DAABC23B1946D4BDCA5
- water_wastewater_audit_notes.md: 631915651F1282F96C65B56799F5AEF7EBB26EAB8597F74F9AF5563A0A67F0E0
- dup_key_structure.md: F45D3FA446AE684B0706DD325E07112E967A6E6F6E66C5FCC90D81D634607905
- x_profiles.csv: 00E48CEDB9FDB1D425BDF408873CFD44B36F3FE230FBD349D6031569B4CC8F03
- x_profile_group_sizes.csv: 86549E942C2F33B08FF109998E97E56CCCB3D6BBA2559A0F0366E5257F311AD4
- task2_01_duplicate_profiles.py: 5865022E2294EC0423CF13EB5F1E0FD1FAD42C00FB2C5322ACAA2AADCEBE6729

## Key structure

- records: 588662
- distinct_exact_keys: 588662
- duplicate_key_excess: 0
- empty_keys: 0
- malformed_keys: 0
- structurally_usable_keys: 588662

## Part-level structure (all organizations)

| Part | Usable rows | Unique exact strings | Digit-only rows | Non-digit rows | All usable values digit-only |
|---|---:|---:|---:|---:|---|
| part_1 | 588662 | 586748 | 588662 | 0 | True |
| part_2 | 588662 | 588662 | 588662 | 0 | True |

### part_1

- Length distribution (length: row count): 8: 588662

| Rows per value | Distinct part values | % of distinct values | Source rows | % of usable rows |
|---|---:|---:|---:|---:|
| 1 | 584839 | 99.674647 | 584839 | 99.350561 |
| 2 | 1904 | 0.3245 | 3808 | 0.646891 |
| 3-5 | 5 | 0.000852 | 15 | 0.002548 |
| >5 | 0 | 0.0 | 0 | 0.0 |

### part_2

- Length distribution (length: row count): 8: 588662

| Rows per value | Distinct part values | % of distinct values | Source rows | % of usable rows |
|---|---:|---:|---:|---:|
| 1 | 588662 | 100.0 | 588662 | 100.0 |
| 2 | 0 | 0.0 | 0 | 0.0 |
| 3-5 | 0 | 0.0 | 0 | 0.0 |
| >5 | 0 | 0.0 | 0 | 0.0 |

## Numeric min/max by Survey Year (all organizations)

| survey_year | key_part | total_rows | numeric_rows | nonnumeric_usable_rows | malformed_key_rows | numeric_min | numeric_max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | part_1 | 37937 | 37937 | 0 | 0 | 10001811 | 99998698 |
| 2022 | part_2 | 37937 | 37937 | 0 | 0 | 1 | 40023 |
| 2023 | part_1 | 111910 | 111910 | 0 | 0 | 10001252 | 99999674 |
| 2023 | part_2 | 111910 | 111910 | 0 | 0 | 38944 | 153394 |
| 2024 | part_1 | 141552 | 141552 | 0 | 0 | 10000394 | 99999259 |
| 2024 | part_2 | 141552 | 141552 | 0 | 0 | 153395 | 297555 |
| 2025 | part_1 | 159927 | 159927 | 0 | 0 | 10000736 | 99999079 |
| 2025 | part_2 | 159927 | 159927 | 0 | 0 | 297024 | 458003 |
| 2026 | part_1 | 137336 | 137336 | 0 | 0 | 10000243 | 99999339 |
| 2026 | part_2 | 137336 | 137336 | 0 | 0 | 458004 | 599807 |

## Repeated groups excluding full Unique Key

- Percentages use all repeated groups. Incomplete eligibility gives a confirmed lower bound; an empty percentage means not assessable. Upper bounds are supplied in the CSV.

| scope | records | distinct_nonkey_profiles | repeated_groups | equality_eligible_groups | same_part_1_groups | same_part_1_percent_all_groups | same_part_2_groups | same_part_2_percent_all_groups | numeric_part_1_eligible_groups | close_part_1_groups | close_part_1_percent_all_groups |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full DEP | 41508 | 28308 | 6180 | 6180 | 0 | 0.0 | 0 | 0.0 | 6180 | 0 | 0.0 |
| water/wastewater | 26700 | 17975 | 3890 | 3890 | 0 | 0.0 | 0 | 0.0 | 3890 | 0 | 0.0 |

## Cross-checks against previous audits

- All record and non-key group counts match Step 5.

## Water/wastewater v1.0 X profiles >50 rows

- records: 26700 (prior Work 1B: 26700)
- unique_x_profiles: 10465 (prior Work 1B: 10465)
- profile_count: 11 (prior Work 1B: 11)
- row_count: 785 (prior Work 1B: 785)
- See audit/top_water_profiles.csv for seven exact X fields and count only.
- No satisfaction or dissatisfaction values included.

## Decision

- No confirmed 50% stop threshold exceeded or reached under declared definitions.
- All four requested outputs generated.
- HOLD: awaiting supervisor review. Original Step 5 STOP remains in force.
- Frozen input and prior report hashes unchanged after scans.
- No record modified, deleted, merged, imputed or linked. No amendment or further work.

## Outputs

- audit/key_parts_structure.md
- audit/key_parts_by_year.csv
- audit/dup_groups_key_parts.csv
- audit/top_water_profiles.csv
- audit/task2_work1c_20261201_084958_555791.log

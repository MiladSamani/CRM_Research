# Task 2 / Work 1: Duplicate key structure and X profiles

- Run started: 2026-11-30T10:17:17.129701+01:00
- Log: audit/task2_work1_20261130_101717_129701.log
- Original Step 5 STOP remains in force. Work 1 only.
- Scope: unchanged approved water/wastewater v1.0, not v1.1.

## Predeclared definitions (logged before scanning data)

- Close group: exact non-key group of >=2 rows, all integer-like keys, every sorted adjacent numeric gap in [1, 1000]. Denominator = all non-key repeated groups within the scope; each group counts once.
- Sequential key (proposed operational interpretation): all keys integer-like and strictly increasing or strictly decreasing in original CSV row order. File order is not proof of the key-generation process.
- STOP if an exact Unique Key is repeated, or if the sequential-key condition and >=50% close groups in either DEP or approved v1.0 water/wastewater hold. Non-numeric keys, missing keys, numeric aliases, or high proximity without monotonic order require review; no automatic authorization.
- X = exactly the seven protocol fields, excluding agency name, ID, satisfaction and dissatisfaction reason. Empty strings preserved. Homogeneity uses Disagree/Strongly Disagree versus other documented labels, includes singletons; multi-member-only statistic also reported.

## Frozen input and prior report hashes

- 311_resolution_satisfaction_survey.csv: FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F
- 311_Resolution_Satisfaction_Survey_Data_Dictionary.xlsx: 519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552
- water_wastewater_scope.md: F0EC4B40E7ECAE7AC4BE473FF0E48639C92E85742447814453CDCF11A31B9A24
- snapshot_info.md: 394747C756A730A25F1A7A1BCB8573B1C2B007E3D548C10A95BDB006CBD71EDC
- quality_audit.md: 694442CED067BFBC84A0BA8EC7F73D8FD0EEB67C9FFFFEF617AEA50038694635
- quality_duplicates.csv: 9F9F897FC952A6871969ECDA3B10B318513ECA228243FCC7A5962C5831D9DDE5
- step4_checks.csv: 46A4F6A03D06C243B179560AFED38B58F3BB2044F6476DAABC23B1946D4BDCA5
- water_wastewater_audit_notes.md: 631915651F1282F96C65B56799F5AEF7EBB26EAB8597F74F9AF5563A0A67F0E0

## Key structure

- CSV records: 588662
- Stored type: CSV field string (no type assigned to raw data).
- All keys integer-like: False
- Empty key fields: 0
- Non-integer-like key fields (including empty): 588662
- Distinct exact keys (including empty if present): 588662
- Exact duplicate key excess: 0
- Distinct parsed integer values: 0
- Parsed integer excess (includes exact repeated integer-like keys): 0
- Integer min/max among parseable keys: None / None
- Lexical min/max of original strings: '10000243-00568539' / '99999674-00132201'
- Lexical adjacent comparisons (increase/equal/decrease): 294330/0/294331
- Lexically nondecreasing in original order: False
- Numeric adjacent comparisons (increase/equal/decrease, parseable pairs only): 0/0/0
- Numerically nondecreasing in original order: False
- Numerically strictly increasing: False
- Numerically strictly decreasing: False
- Operational sequential-key flag: False

## Repeated non-key groups

| Scope | Rows | Distinct non-key profiles | Repeated groups | Excess | Members | Numeric eligible groups | Close groups | Close % of all groups | Upper bound % if noneligible groups were close |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| full DEP | 41508 | 28308 | 6180 | 13200 | 19380 | 0 | 0 | 0.0 | 100.0 |
| water/wastewater | 26700 | 17975 | 3890 | 8725 | 12615 | 0 | 0 | 0.0 | 100.0 |

- Prior Step 5 DEP and approved v1.0 subset non-key group counts: exact match.
- Closeness alone does not establish duplicate submissions; lack of file monotonicity does not establish a non-serial generation process.

## X profile summaries

| Scope | Rows | Unique X profiles | Homogeneous groups | Homogeneous rows | Homogeneous rows % | Multi-member rows | Homogeneous multi-member rows % |
|---|---:|---:|---:|---:|---:|---:|---:|
| all | 588662 | 132652 | 95802 | 177021 | 30.071756 | 519447 | 20.753994 |
| full DEP | 41508 | 16215 | 12595 | 19696 | 47.451094 | 32225 | 32.313421 |
| water/wastewater | 26700 | 10465 | 8007 | 11221 | 42.026217 | 20412 | 24.167157 |

- Group-size distribution: audit/x_profile_group_sizes.csv.
- Aggregate audit only; no satisfaction table by Descriptor or service family.
- All frozen input and prior report hashes unchanged after scans.

## Decision

- REVIEW: Non-integer-like or empty keys; numeric proximity is not fully assessable.
- Work 1 outputs generated. No explicit STOP under the operational key definition.
- HOLD: original Step 5 STOP remains in force until supervisor reviews Work 1.
- No amendment, scope v1.1, temporal audit, cleaning or modelling performed.

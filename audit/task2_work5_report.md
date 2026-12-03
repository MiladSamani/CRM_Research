# Task 2 Work 5 audit

- Status: STOP
- Run: 2026-12-03T20:29:39.139693+01:00
- Log: audit/task2_work5_20261203_202939_139693.log

## Predeclared definitions
- Only the eight supervisor-authorized raw columns with pandas usecols, all strings, exact empties retained. No satisfaction or dissatisfaction fields loaded; assert exact projection. Raw bytes may be hashed without decoding.
- Frozen raw hash and approved scope v1.1; exact DEP acronym. Core and Extended complaint types per scope. Prior Step 3 has zero target missing; no target read or negative class verification at this stage.
- Calendar axis 2022-09 to 2026-11 inclusive, zero-fill aggregate cells only. Boundary months flagged, not counted as valid. Valid month >=30 rows and not a boundary; low month <30 rows, including zero.
- Monthly output contains all and full DEP only. Recompute and verify every Core and Extended month against Work 4D year_month_by_scope_counts.csv, then reference that existing file; no duplicate monthly count table for those scopes. Plot all four scopes.
- Anomaly counts by exact acronym (including empty), July-November 2023; all observed agencies shown even if zero in window, plus all-agency total. Report observed counts only, no causal or outage attribution.
- Resolution missingness in Extended: exact empty text only; type-by-month grid and separate type, month and overall margins. Percent within stratum and share of all missing rows; no threshold for concentration, report top counts and shares.
- Part 2 of Unique Key: two exact 8-digit ASCII parts, part 2 positive and unique. Monthly min/max, and missing integers in [1, monthly maximum] relative to all observed keys in the frozen snapshot, not within the month or elapsed time. Global summary for [1, global max]. No feature or precise time ordering.
- Full calendar year = all 12 months valid. Strict coverage interpretation: at least three consecutive complete calendar training years before a later full calendar test year. Also list 36+ valid training months with full-calendar test, and rolling 36+12 month alternatives separately, not chosen or accepted as substitutes.
- Final coverage gate after requested descriptive outputs: if no strict Core calendar split, STOP; Extended reported as sensitivity. If strict coverage possible, HOLD until negative-class check after SAP. No negative class count or outcome table now. Work 4E is independent.
- Official documentation search 2026-12-03: NYC Open Data describes full Unique Key as survey-response identifier; no official definition for the second part located. Sources recorded, no inference of meaning.
- Stop on any prohibited field, scope/month/total/hash discrepancy. Never overwrite previous outputs; README append-only.

## Details
- all: rows=588662; low (<30) months=0; valid nonboundary months=49
- full DEP: rows=41508; low (<30) months=0; valid nonboundary months=49
- Core: rows=23082; low (<30) months=1; valid nonboundary months=49
- Extended: rows=26700; low (<30) months=0; valid nonboundary months=49
- Core/Extended: every monthly row count matched Work 4D. Refer to audit/year_month_by_scope_counts.csv; monthly_counts.csv stores all/DEP only.
- September 2023 counts (descriptive, no causal attribution): all=893, full DEP=77, Core=54, Extended=57.
- Extended empty resolution text: 821/26700 (3.074906%).
- Highest empty count by type: Lead, 715 of 821 empty rows (87.088916%). Within-stratum empty percent=28.577138.
- Highest empty count by month: 2024-11, 299 of 821 empty rows (36.419001%). Within-stratum empty percent=38.382542.
- Highest empty count by type_month: Lead/2024-11, 298 of 821 empty rows (36.297199%). Within-stratum empty percent=83.707865.
- Lead / 2024-11: 298 empty of 356 rows (83.707865%).
- Part 2 global numeric min/max=1/599807; 11145 integers absent in [1,599807] in this frozen snapshot. Not a time sequence or feature.
- Official meaning of second part: یافت نشد (not found). Accessed 2026-12-03: https://data.cityofnewyork.us/City-Government/311-Resolution-Satisfaction-Survey/5ijn-vbdv and https://www.nyc.gov/site/311reporting/311-reports/resolution-satisfaction.page . Full key documented only as survey-response ID; no inference for individual parts.
- Strict calendar split options Core=0, Extended=0. Alternatives listed, not selected.
- Negative class: not checked; only after supervisor SAP.

## Input SHA-256 (before / after)
| Input | Before | After |
|---|---|---|
| data/raw/311_resolution_satisfaction_survey.csv | FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F | FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F |
| audit/water_wastewater_scope_v1_1.md | 356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44 | 356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44 |
| audit/target_audit_notes.md | E9066AA7D4DD430525AA4B968F2F24C0B2008F86D747CC4E42BF424C7ED4D193 | E9066AA7D4DD430525AA4B968F2F24C0B2008F86D747CC4E42BF424C7ED4D193 |
| audit/task2_work4d_report.md | 3C201E9D401702956A1C5E00B5AFD2BCDAD96F175E2E704D67BA69B59FC6D6B5 | 3C201E9D401702956A1C5E00B5AFD2BCDAD96F175E2E704D67BA69B59FC6D6B5 |
| audit/year_month_by_scope_counts.csv | 6DF7B4388C17C3986A992145182F34B5492189563D7AB3E56D6290001303A0B2 | 6DF7B4388C17C3986A992145182F34B5492189563D7AB3E56D6290001303A0B2 |
| audit/student_task2_work5_and_4E.md | 224DB5B706B561E4FBE4F47C6C2AD664D83884B2747BFD73D0A4D446B2021006 | 224DB5B706B561E4FBE4F47C6C2AD664D83884B2747BFD73D0A4D446B2021006 |
| audit/task2_05_temporal_audit_v2.py | 8EF78F46989D86BB0A2FC034E25237FAC487071781DE6776F2E32B0AB3CAC2CC | 8EF78F46989D86BB0A2FC034E25237FAC487071781DE6776F2E32B0AB3CAC2CC |
| README.md | FE66C907951010D4A3660883EB5962BD9E76B70A0EFF203BF757A73C63A02D1B | B4D90C2E4D454D13EC0CF65DB32693148AB1ADE7C68521C385F53DD8B389029D |

## Discrepancies
- Temporal coverage: no strict three complete training calendar years plus one later complete test year in Core. Alternatives require supervisor decision/amendment.

## Outputs (this run)
- audit/monthly_counts.csv
- audit/monthly_plot.png
- audit/anomaly_2023_09.csv
- audit/low_months.csv
- audit/split_options.md
- audit/resolution_missing_by_month.csv
- audit/key_part2_serial_gaps.csv
- audit/task2_work5_report.md
- audit/task2_work5_20261203_202939_139693.log

- No source record modified, deleted, merged, imputed or linked. No modelling or outcome table. No outcome fields requested by the code. Review log for executed column assertions.

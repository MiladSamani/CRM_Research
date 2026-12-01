# Task 2 - task2_work3_report

- Status: PASS
- Run: 2026-12-01T09:32:32.240184+01:00
- Log: audit/task2_work3_20261201_093232_240184.log

## Details
- Core: rows=23082; nonmissing=23082; dissatisfied=12130; valid months total=49; longest consecutive=49 (2022-10 to 2026-10).
- Extended: rows=26700; nonmissing=26700; dissatisfied=12938; valid months total=49; longest consecutive=49 (2022-10 to 2026-10).
- Extended descriptive layer Core services: 23082 rows (no satisfaction breakdown).
- Extended descriptive layer Lead test kit (separate): 2502 rows (no satisfaction breakdown).
- Extended descriptive layer Other water: 81 rows (no satisfaction breakdown).
- Extended descriptive layer Water Conservation: 1035 rows (no satisfaction breakdown).
- Agency identification: all_missing_agency_name = 101.
- Agency identification: dep_name_missing_code = 0.
- Agency identification: dep_name_other_nonempty_code = 0.
- Agency identification: dep_code_missing_name = 8.
- Agency identification: dep_code_other_nonempty_name = 0.
- Only exact DEP acronym selects records; agency-name anomalies are reported, not repaired.
- Monthly threshold uses nonmissing target; boundary months flagged and excluded from continuity only.
- Layer counts are descriptive record counts, not satisfaction by complaint type. Levels are independent; do not sum across levels.
- Extended counts and monthly margins match v1.0. No sensitivity analysis performed.

## Input SHA-256 (before / after)

| Input | Before | After |
|---|---|---|
| data/raw/311_resolution_satisfaction_survey.csv | FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F | FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F |
| data/metadata/311_Resolution_Satisfaction_Survey_Data_Dictionary.xlsx | 519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552 | 519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552 |
| audit/water_wastewater_scope.md | F0EC4B40E7ECAE7AC4BE473FF0E48639C92E85742447814453CDCF11A31B9A24 | F0EC4B40E7ECAE7AC4BE473FF0E48639C92E85742447814453CDCF11A31B9A24 |
| audit/student_task2_works2to6.md | 3EE82943894C15458128A0114D3872594B8384C2D2AD9FD5807CB81E8014A31C | 3EE82943894C15458128A0114D3872594B8384C2D2AD9FD5807CB81E8014A31C |
| audit/task2_work2_report.md | F8A3C73682EB5F56C642CCCB360144CB7EF01292712A41E237F537CA9F9A4ACE | F8A3C73682EB5F56C642CCCB360144CB7EF01292712A41E237F537CA9F9A4ACE |
| audit/amendment_1.md | B210B03010ED8074AFE825905E30F8B9E59F8AB520A03E503D596E0FCF871691 | B210B03010ED8074AFE825905E30F8B9E59F8AB520A03E503D596E0FCF871691 |
| audit/quality_audit.md | 94113A2958A90960EF5EAC071EA8F73C948143E5896922F9963A341ABA1D198B | 94113A2958A90960EF5EAC071EA8F73C948143E5896922F9963A341ABA1D198B |
| README.md | B0BEEF4DDF5A832AD4A1AE4C5E36ED21EE291852F2801833E384A72872856FD6 | 65283746121CAD2BE5FF149DEBAE97E963BDCD6DA38353EE5FE8B0DC9B6170F2 |
| audit/water_wastewater_complaint_types.csv | 6090440DE4279FE26C82BA92F32A287FDEB77AD9E924274000E27D5F18802441 | 6090440DE4279FE26C82BA92F32A287FDEB77AD9E924274000E27D5F18802441 |
| audit/water_wastewater_temporal_coverage.csv | 3EDAE317323772BABEC1BC2C4DD4C0028D741FF86CC0E9425CB31F89DD21469E | 3EDAE317323772BABEC1BC2C4DD4C0028D741FF86CC0E9425CB31F89DD21469E |
| audit/step4_checks.csv | 46A4F6A03D06C243B179560AFED38B58F3BB2044F6476DAABC23B1946D4BDCA5 | 46A4F6A03D06C243B179560AFED38B58F3BB2044F6476DAABC23B1946D4BDCA5 |

## Authorized append-only documentation changes
- E:\Programming\CRM_Research\README.md: B0BEEF4DDF5A832AD4A1AE4C5E36ED21EE291852F2801833E384A72872856FD6 -> 65283746121CAD2BE5FF149DEBAE97E963BDCD6DA38353EE5FE8B0DC9B6170F2

## Discrepancies
- None observed.

## Outputs
- audit/water_wastewater_scope_v1_1.md
- audit/step4_checks_v1_1.csv
- audit/water_wastewater_core_extended_counts.csv
- audit/task2_work3_report.md
- audit/task2_work3_20261201_093232_240184.log

- No source record modified, deleted, merged, imputed or linked. No modelling or satisfaction table by Descriptor/service family.

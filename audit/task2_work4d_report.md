# Task 2 Work 4D - Feature-only counts

- Status: PASS
- Run: 2026-12-03T18:44:56.393362+01:00
- Log: audit/task2_work4d_20261203_184456_393362.log

## Predeclared definitions
- Raw pandas.read_csv uses only the seven named usecols, dtype=str, keep_default_na=False, na_filter=False. Assert exact loaded columns and absence of forbidden fields; independently require the same even if Python assertions are disabled. Hash raw bytes opaquely for integrity, never decode excluded values.
- Exact DEP acronym, three approved Core types and seven Extended types; all descriptors and all 51 snapshot months, including the two incomplete boundary months. No satisfaction availability or validity filter.
- Assign family via exact (Complaint Type, Descriptor) lookup in the approved v1.2 aggregate map, in memory only. This is classification, not linkage with another dataset. No row-level output or raw alteration.
- Compare all 46 pair counts against the independent v1.0 inventory and verify v1.2 is exactly the approved single-family revision of v1.1. Verify nine family volumes and prior Work 3 monthly row counts using count columns only.
- Exact strings, including whitespace and literal N/A, remain separate; exact empty field displayed as (خالی). category_kind distinguishes empty, exact value, and other aggregate. Count distinct year-month pairs, not month numbers alone; count distinct v1.2 families.
- Top 40 Core resolution texts ranked by descending count, ties by ascending exact Unicode string. Empty eligible as a category. Remaining exact texts aggregated into one display row بقیه, not merged records. Wide count tables show all nine approved family columns, including zero columns outside Core, and row totals.
- Rare categories use strictly less than 10,20,30,50,100. Empty is one category if present. Thresholds nested, not additive. Report total categories and rows, rare and complementary counts, and empty rows; no threshold selected or category merged.
- If Work 5 monthly_counts.csv already exists, read only scope/calendar_month/response_count and reconcile Core/Extended, then reference it instead of creating a duplicate. Otherwise create year_month_by_scope_counts.csv for later reconciliation. Never run Work 5 here.
- Expected raw=588662, DEP=41508, Core=23082, Extended=26700, 46 exact pairs. Check every table margin, cross-tab family margins, rare+complement totals, and monthly scope margins. Stop on mismatch or forbidden loaded column. Never overwrite prior outputs; README append-only.

## Details
- Core: rows=23082; resolution text categories=79 (empty rows=75); observed family categories=7; monthly rows sum=23082.
- Extended: rows=26700; resolution text categories=104 (empty rows=821); observed family categories=9; monthly rows sum=26700.
- Core resolution x family: 41 display rows, total=23082, remainder rows=191.
- Core borough x family: 6 categories, total=23082.
- Rare category report: 15 rows; each threshold row reconciles separately to 23082; rows must not be summed across thresholds.
- 46 raw pair counts reconcile to v1.2 and independent inventory; all family and month margins verified.
- Work 5 monthly output absent; separate count-only monthly file generated for subsequent reconciliation.
- No outcomes loaded: raw usecols and loaded column assertion recorded in log. Prior monthly tables restricted to row-count columns only.

## Input SHA-256 (before / after)
| Input | Before | After |
|---|---|---|
| data/raw/311_resolution_satisfaction_survey.csv | FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F | FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F |
| audit/student_task2_work4D.md | 096F5C1D2963532EF366F7AB09FBF61B8531DBF1088C13B37186ABE7CA2C2926 | 096F5C1D2963532EF366F7AB09FBF61B8531DBF1088C13B37186ABE7CA2C2926 |
| audit/water_wastewater_scope_v1_1.md | 356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44 | 356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44 |
| audit/descriptor_family_map.csv | F449610A06AFAB27642556509268FEE98CEA078C5F3604568F0F50483A9D0216 | F449610A06AFAB27642556509268FEE98CEA078C5F3604568F0F50483A9D0216 |
| audit/descriptor_family_map_v1_1.csv | 209BE71E50A98EA8EBF6938EC716F7FAD47D7C854C7BEE249C393BDB07108023 | 209BE71E50A98EA8EBF6938EC716F7FAD47D7C854C7BEE249C393BDB07108023 |
| audit/descriptor_family_map_v1_2.csv | DE71A7390016B857B35884FA3F5A80731E750B3D79ED1FF11FF92C14269BAB0D | DE71A7390016B857B35884FA3F5A80731E750B3D79ED1FF11FF92C14269BAB0D |
| audit/family_volume_v1_2.csv | 217D8BFD88BC1A4826D831E9AF6E07451B639CD14D1AC2DDD1AE531C6A4664A5 | 217D8BFD88BC1A4826D831E9AF6E07451B639CD14D1AC2DDD1AE531C6A4664A5 |
| audit/family_map_diff_v1_1_to_v1_2.csv | BC83A45C241DF6C2C634BC7F9E5E3FF3018C39832A1AD024E6B19F33B9FB89ED | BC83A45C241DF6C2C634BC7F9E5E3FF3018C39832A1AD024E6B19F33B9FB89ED |
| audit/task2_work4c_report.md | D6892ECD12BFF545506FC6FEB6636929C12119AF86841387A9C1E017953D3BD0 | D6892ECD12BFF545506FC6FEB6636929C12119AF86841387A9C1E017953D3BD0 |
| audit/water_wastewater_complaint_types.csv | 6090440DE4279FE26C82BA92F32A287FDEB77AD9E924274000E27D5F18802441 | 6090440DE4279FE26C82BA92F32A287FDEB77AD9E924274000E27D5F18802441 |
| audit/water_wastewater_core_extended_counts.csv | CE4D0D1A3BA83D42DF2835C82D5DDD8E04E2ABA3BFF190834B41FC36EDA1874F | CE4D0D1A3BA83D42DF2835C82D5DDD8E04E2ABA3BFF190834B41FC36EDA1874F |
| README.md | 97B7624349851C255DAD7FB504CB61525C3D7093B235D47EDFA7027D0AD59131 | 5EEB88F584600EFAD582EA706A20FB6196DB19C4727B12B938F2EF5BCDCF235A |
| audit/task2_04d_feature_counts.py | AE0313E0BA3F9ABEADF635629505C12FAE376288C5DBC03AC9DA3A09FC17D3B2 | AE0313E0BA3F9ABEADF635629505C12FAE376288C5DBC03AC9DA3A09FC17D3B2 |

- README is the only permitted append-only modification.

## Discrepancies
- None observed.

## Outputs (this run)
- audit/resolution_text_counts.csv
- audit/resolution_by_family_counts.csv
- audit/borough_by_family_counts.csv
- audit/rare_categories_report.csv
- audit/year_month_by_scope_counts.csv
- audit/task2_work4d_report.md
- audit/task2_work4d_20261203_184456_393362.log

- No source record modified, deleted, merged, imputed or linked. No model or outcome table. No pooling threshold selected.
- No satisfaction or dissatisfaction values loaded; see exact usecols assertion in log.

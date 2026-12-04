
## Stage 0 - Feasibility Audit

| Step | Status | Main output |
|---|---|---|
| 1 - Snapshot | PASS | audit/snapshot_info.md |
| 2 - Schema | PASS | audit/schema_audit.csv |
| 3 - Target | Supervisor authorized continuation | audit/target_audit_notes.md |
| 4 - Agency and scope v1.0 | PASS | audit/step4_checks.csv |
| 5 - Data quality | STOP | audit/quality_audit.md |

## Task 2 - Article A Preparation

### Work 1 - Duplicate key structure and X profiles

- Date: 2026-11-30
- Status: HOLD - awaiting supervisor review
- Exact duplicate keys: 0
- Numeric key proximity: not assessable
- Unique X profiles (all): 132652
- Unique X profiles (DEP): 16215
- Unique X profiles (water/wastewater): 10465

Outputs:
- audit/task2_01_duplicate_profiles.py
- audit/dup_key_structure.md
- audit/x_profiles.csv
- audit/x_profile_group_sizes.csv
- audit/task2_work1_20261130_101717_129701.log

No records modified or deleted.
Amendment 1 has not been applied.
Work 2-5 are pending.


### Work 1C - Two-part Unique Key structure

- Date: 2026-12-01
- Status: HOLD - awaiting supervisor review
- Exact duplicate keys: 0
- Malformed keys: 0
- Both key parts: 8 digits
- Unique part 1 values: 586748
- Unique part 2 values: 588662
- Repeated groups sharing either key part: 0%
- Close part 1 groups: 0%
- New 50% stop threshold: not triggered
- Water/wastewater profiles with more than 50 rows: 11
- Total rows in these profiles: 785

Outputs:
- audit/task2_01c_key_parts.py
- audit/key_parts_structure.md
- audit/key_parts_by_year.csv
- audit/dup_groups_key_parts.csv
- audit/top_water_profiles.csv
- audit/task2_work1c_20261201_084958_555791.log

No records modified or linked.
Original Step 5 STOP remains in force.
Amendment 1 has not been applied.



### Task 2 Work 2 — Amendment 1 (retrospective)

- Date: 2026-12-01
- Work 2: PASS
- Step 5: STOP ← عبور با اصلاحیه‌ی ۱
- [Amendment 1](audit/amendment_1.md)
- [Work 2 report](audit/task2_work2_report.md)
- [Supervisor directive](audit/student_task2_works2to6.md)
- [Work 1](audit/dup_key_structure.md), [Work 1C](audit/key_parts_structure.md)
- Original audit preserved; no raw records changed.


### Task 2 Work 3 — Scope v1.1

- Work 3: PASS
- [Scope v1.1](audit/water_wastewater_scope_v1_1.md)
- [Checks](audit/step4_checks_v1_1.csv)
- [Counts](audit/water_wastewater_core_extended_counts.csv)
- [Report](audit/task2_work3_report.md)
- Scope v1.0 preserved; no raw records changed.


### Task 2 Work 4 — Proposed descriptor families

- Work 4: PASS (mapping completeness only); family assignment awaits supervisor approval and SAP.
- [Proposed descriptor map](audit/descriptor_family_map.csv)
- [Report](audit/task2_work4_report.md)
- No satisfaction breakdown or raw record changes.


### Task 2 Work 4B - Family map v1.1

- Status: PASS
- Supervisor directive: [Work 4B / Work 5](audit/student_task2_work4B_work5.md)
- [Audit report](audit/task2_work4b_report.md)
- [Family map v1.1](audit/descriptor_family_map_v1_1.csv)
- [Changes](audit/family_map_diff_v1_0_to_v1_1.csv)
- [Volumes only](audit/family_volume_v1_1.csv)
- Official-definition flag(s) await supervisor decision. No family satisfaction tables or models before SAP. Work 5 is separate.


### Task 2 Work 4C - Family map v1.2

- Status: PASS
- [Supervisor directive](audit/student_task2_work4C.md)
- [Audit report](audit/task2_work4c_report.md)
- Work 4B accepted. Catch Basin Search (448 responses) assigned to its own family before outcome analysis.
- [Family map v1.2](audit/descriptor_family_map_v1_2.csv)
- [v1.1 to v1.2 diff](audit/family_map_diff_v1_1_to_v1_2.csv)
- [Family volumes only](audit/family_volume_v1_2.csv)
- Prior maps preserved; Work 5 remains separate. No satisfaction tables or models before SAP.


### Task 2 Work 4D - Feature-only counts

- Status: PASS
- [Directive](audit/student_task2_work4D.md)
- [Script](audit/task2_04d_feature_counts.py)
- [Audit report](audit/task2_work4d_report.md)
- [resolution_text_counts.csv](audit/resolution_text_counts.csv)
- [resolution_by_family_counts.csv](audit/resolution_by_family_counts.csv)
- [borough_by_family_counts.csv](audit/borough_by_family_counts.csv)
- [rare_categories_report.csv](audit/rare_categories_report.csv)
- [year_month_by_scope_counts.csv](audit/year_month_by_scope_counts.csv)
- Work 5 remains separate. No threshold selected, no outcome analysis or record changes.


### Task 2 Work 4E - Resolution group proposal verification

- Status: PASS (proposal remains unapproved for analysis)
- No outcome fields loaded; no text reassigned.
- audit/resolution_group_counts_verified.csv
- audit/resolution_group_disagreements.csv
- audit/task2_work4e_report.md
- audit/task2_work4e_20261203_202858_322488.log


### Task 2 Work 5 - Count-only temporal audit (updated directive)

- Status: STOP
- No outcome fields loaded; no split selected. Class presence pending SAP.
- Core/Extended monthly counts: audit/year_month_by_scope_counts.csv (Work 4D, independently reconciled).
- audit/monthly_counts.csv
- audit/monthly_plot.png
- audit/anomaly_2023_09.csv
- audit/low_months.csv
- audit/split_options.md
- audit/resolution_missing_by_month.csv
- audit/key_part2_serial_gaps.csv
- audit/task2_work5_report.md
- audit/task2_work5_20261203_202939_139693.log


### Task 3 Section 1 — Lock mapping and record Amendment 2

- Status: PASS
- Work 5: STOP ← عبور با اصلاحیه‌ی 2
- Locked mapping byte-identical to original proposal. No real outcome read. SAP registration and simulation pending.
- audit/resolution_group_map_locked_v1_0.csv
- audit/amendment_2.md
- audit/resolution_group_disagreements_for_sensitivity.md
- audit/task3_section1_lock_report.md
- audit/task3_section1_lock_20261204_082732_589959.log


### Task 3 Section 2 — Work 4F reference domain count audit

- Status: PASS
- Eligibility applied by count rule only. No real outcome fields loaded. SAP registration remains a separate step.
- audit/agency_audit_v2.csv
- audit/agency_name_map.csv
- audit/complaint_types_by_agency.csv
- audit/reference_domain_summary.md
- audit/task3_section2_4f_report.md
- audit/task3_section2_4f_20261204_082947_974674.log

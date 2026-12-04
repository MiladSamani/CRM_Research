# Task 3 section2_4f

- Status: PASS
- Run: 2026-12-04T08:29:47.974674+01:00
- Log: audit/task3_section2_4f_20261204_082947_974674.log

## Predeclared definitions
- Section 1 PASS, locked and original proposal both match approved hash; amendment and original Work 5 STOP preserved. No SAP or simulation execution.
- Raw SHA-256 fixed; use only seven allowed raw columns: ['Agency Acronym', 'Agency Name', 'Complaint Type', 'Descriptor', 'Borough', 'Survey Year', 'Survey Month']. All exact strings, exact empties kept. Assert loaded columns and absence of outcomes. Raw bytes hashed only for integrity.
- Scope rules fixed: exact DEP acronym; Core three approved complaint types and Extended seven. Check raw=588662, DEP=41508, Core=23082, Extended=26700. No missing-target filter.
- Each exact Agency Acronym including blank is a category. Eligibility: >=5000 responses and >=36 distinct valid months in 2022-10..2026-10, each >=30 rows. Primary volume uses all snapshot rows; also compute window volume and test both interpretations. STOP if eligibility differs. No manual inclusion/exclusion.
- Counts by acronym, exact complaint type and exact Borough include empty as a distinct category. Valid months need not be consecutive. All observed months retained in descriptive totals, boundary months separately counted. No source filtering export.
- Reference cell count = observed distinct (Agency Acronym, Complaint Type, Borough, calendar month) for eligible agencies over full snapshot; additionally report nonboundary and agency-valid-month cell counts to make scope explicit. No simulation cell file at this stage.
- Agency-name discrepancies: count exact nonempty names per code and exact nonempty codes per name; blank values flagged separately; report all observed pairs. Do not repair or infer organization identity.
- Reconcile all/DEP monthly rows and validity/boundary flags with Work 5; Core/Extended counts with Work 4D; July-Nov 2023 agency counts with Work 5. All aggregate counts checked; any discrepancy STOP.
- No target, model, or satisfaction table. No overwrite; append README only.

## Details
- All four scope totals: {'all': 588662, 'full DEP': 41508, 'Core': 23082, 'Extended': 26700}.
- Monthly counts, validity/boundary flags and July-November 2023 agency counts matched Work 4D/5 exactly.
- Exact acronym categories: 20 (nonempty=19, empty rows=1).
- Reference eligible agencies=9; acronyms=['DEP', 'DOB', 'DOF', 'DOHMH', 'DOT', 'DPR', 'DSNY', 'HPD', 'NYPD']; all-snapshot rows=573596 (97.440637% of all); observed cells=24722.
- Nonboundary reference rows=569296, cells=24148; agency-valid-month rows=569257, cells=24121.
- Codes with multiple nonempty names=4; names with multiple nonempty codes=1; missing-name with code rows=100; missing-code with name rows=0; both missing rows=1.
- Both interpretations of the 5000-row threshold gave the same membership; no manual agency changes.

## Input SHA-256 (before / after)
| Input | Before | After |
|---|---|---|
| data/raw/311_resolution_satisfaction_survey.csv | FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F | FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F |
| audit/resolution_group_map_locked_v1_0.csv | E2A3DF5C7F38E327CC4B6F78F621372795073A8A3D6CE47B6AC14E99851D84EC | E2A3DF5C7F38E327CC4B6F78F621372795073A8A3D6CE47B6AC14E99851D84EC |
| audit/resolution_group_map_proposal.csv | E2A3DF5C7F38E327CC4B6F78F621372795073A8A3D6CE47B6AC14E99851D84EC | E2A3DF5C7F38E327CC4B6F78F621372795073A8A3D6CE47B6AC14E99851D84EC |
| audit/amendment_2.md | F54D51EB3ECC73165CEE1EBAD7DBF5B350AA7EB71D30CEC5FD557F21AD8A039C | F54D51EB3ECC73165CEE1EBAD7DBF5B350AA7EB71D30CEC5FD557F21AD8A039C |
| audit/task3_section1_lock_report.md | 102D7758D237D7CE066A0B95A52EFE92496FA19AEF0EA3D7C5633F57E575779B | 102D7758D237D7CE066A0B95A52EFE92496FA19AEF0EA3D7C5633F57E575779B |
| audit/water_wastewater_scope_v1_1.md | 356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44 | 356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44 |
| audit/task2_work5_report.md | 283232F6126BEFEB33B2302787DE12D376B967B5E50985581961F62AC15F9C72 | 283232F6126BEFEB33B2302787DE12D376B967B5E50985581961F62AC15F9C72 |
| audit/task2_work4d_report.md | 3C201E9D401702956A1C5E00B5AFD2BCDAD96F175E2E704D67BA69B59FC6D6B5 | 3C201E9D401702956A1C5E00B5AFD2BCDAD96F175E2E704D67BA69B59FC6D6B5 |
| audit/monthly_counts.csv | 684126BDF4820670D86E42277B57F46892861384CC91E7F468440D3B55A8FBE5 | 684126BDF4820670D86E42277B57F46892861384CC91E7F468440D3B55A8FBE5 |
| audit/year_month_by_scope_counts.csv | 6DF7B4388C17C3986A992145182F34B5492189563D7AB3E56D6290001303A0B2 | 6DF7B4388C17C3986A992145182F34B5492189563D7AB3E56D6290001303A0B2 |
| audit/anomaly_2023_09.csv | 62BADAB25E971ED27AA0A49A8C474920BA50B721EC1544E2B2A49A97B68C80E9 | 62BADAB25E971ED27AA0A49A8C474920BA50B721EC1544E2B2A49A97B68C80E9 |
| audit/task3_02_reference_audit.py | 07F068AC5A72EDDB5F2ACA12966C72D742850635FD18276195B352E38B093EDD | 07F068AC5A72EDDB5F2ACA12966C72D742850635FD18276195B352E38B093EDD |
| audit/student_task3_v2_lock_audit_simulation.md | 961198D9F2294480361851E2A27D29FCA4BFBD4153B3B35C3CEA0D131725AF09 | 961198D9F2294480361851E2A27D29FCA4BFBD4153B3B35C3CEA0D131725AF09 |
| audit/task3_audit_common.py | EA37367C53C76545E8070B253D106D34B6FCC6A8E822B8E6FE36F84A6E1EE29E | EA37367C53C76545E8070B253D106D34B6FCC6A8E822B8E6FE36F84A6E1EE29E |
| README.md | 9FEAA0B021D256226133F915AB6A25116FDD5060576CB1DBCE251F7149E466BB | D8DB999B2E1AA572B0AD45BB5A086D40731EBA816CE5391406D788F87C87075B |

## Discrepancies
- None observed.

## Outputs (this run)
- audit/agency_audit_v2.csv
- audit/agency_name_map.csv
- audit/complaint_types_by_agency.csv
- audit/reference_domain_summary.md
- audit/task3_section2_4f_report.md
- audit/task3_section2_4f_20261204_082947_974674.log

- No raw record modified, deleted, merged, imputed or linked. No modelling, outcome table, or outcome column requested. README is the only permitted append-only input change.

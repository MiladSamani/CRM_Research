# Task 2 Work 4e audit

- Status: PASS
- Run: 2026-12-03T20:28:58.322488+01:00
- Log: audit/task2_work4e_20261203_202858_322488.log

## Predeclared definitions
- Use only frozen Work 4D aggregate text counts and the supplied supervisor proposal, no raw survey or outcome fields. Proposal SHA-256 at receipt: E2A3DF5C7F38E327CC4B6F78F621372795073A8A3D6CE47B6AC14E99851D84EC
- Exact string lookup, no normalization, no keyword rules, no reassignment. The literal display label (خالی) represents an empty field only when category_kind=empty; any collision with an exact nonempty label stops.
- Each of 104 Extended texts must appear once in the proposal, each with a group; Core has 79 observed categories. Absent Core text means zero, not a missing value. Counts must match independently for every text in both scopes.
- Expected group totals fixed by directive; ambiguity flag بله means ambiguous, blank means not flagged. Expected Core ambiguous rows=1632. No ambiguity or group changes.
- Optional disagreements are fixed exact-text annotations from reading the proposal, not keyword-based classification. Counts use the original proposal only. No disagreement changes PASS unless an actual verification condition fails.
- PASS verifies counts only; map remains PROPOSED until supervisor approves and commits the locked version. No overwrite; append README only.

## Details
- All 104 exact Extended texts matched; 79 observed Core categories. Both scope counts matched for every text.
- Core total=23082; Extended total=26700.
- Ambiguous proposal text categories=8; ambiguous Core rows=1632.
- R1: Core=5893, Extended=5903
- R2: Core=8004, Extended=8108
- R3: Core=2150, Extended=2152
- R4: Core=5601, Extended=5740
- R5: Core=985, Extended=1022
- R6: Core=285, Extended=295
- R7: Core=89, Extended=874
- R8: Core=0, Extended=1785
- R9: Core=75, Extended=821
- Exact-text reviewer disagreements=8; no assignments changed.
- The proposal remains PROPOSED; PASS is numerical verification only. Supervisor alone locks/approves the mapping.

## Input SHA-256 (before / after)
| Input | Before | After |
|---|---|---|
| audit/resolution_group_map_proposal.csv | E2A3DF5C7F38E327CC4B6F78F621372795073A8A3D6CE47B6AC14E99851D84EC | E2A3DF5C7F38E327CC4B6F78F621372795073A8A3D6CE47B6AC14E99851D84EC |
| audit/resolution_text_counts.csv | F5B773C6B68071087AEE26E36B49F23D43F03A50C65BE9F9F1AAE6E7DF484B25 | F5B773C6B68071087AEE26E36B49F23D43F03A50C65BE9F9F1AAE6E7DF484B25 |
| audit/task2_work4d_report.md | 3C201E9D401702956A1C5E00B5AFD2BCDAD96F175E2E704D67BA69B59FC6D6B5 | 3C201E9D401702956A1C5E00B5AFD2BCDAD96F175E2E704D67BA69B59FC6D6B5 |
| audit/student_task2_work5_and_4E.md | 224DB5B706B561E4FBE4F47C6C2AD664D83884B2747BFD73D0A4D446B2021006 | 224DB5B706B561E4FBE4F47C6C2AD664D83884B2747BFD73D0A4D446B2021006 |
| audit/task2_04e_resolution_groups.py | 5F997B76493078E930F3368ED75629B1416B4D01A1EE575969CC26A5DF355A84 | 5F997B76493078E930F3368ED75629B1416B4D01A1EE575969CC26A5DF355A84 |
| README.md | 5EEB88F584600EFAD582EA706A20FB6196DB19C4727B12B938F2EF5BCDCF235A | FE66C907951010D4A3660883EB5962BD9E76B70A0EFF203BF757A73C63A02D1B |

## Discrepancies
- None observed.

## Outputs (this run)
- audit/resolution_group_counts_verified.csv
- audit/resolution_group_disagreements.csv
- audit/task2_work4e_report.md
- audit/task2_work4e_20261203_202858_322488.log

- No source record modified, deleted, merged, imputed or linked. No modelling or outcome table. No outcome fields requested by the code. Review log for executed column assertions.

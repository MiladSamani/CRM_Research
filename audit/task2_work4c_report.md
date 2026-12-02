# Task 2 Work 4C - Family map v1.2

- Status: PASS
- Run: 2026-12-02T20:10:00.151490+01:00
- Log: audit/task2_work4c_20261202_201000_151490.log

## Predeclared definitions
- Run only after supervisor approval; --supervisor-approved is the student confirmation. The supplied directive records approval of Work 4B and the new family decision.
- Read only name/count aggregate maps and supporting documentation; never open raw survey data, satisfaction, or dissatisfaction reason columns; no linkage or modelling.
- Freeze inputs: before/after SHA-256 must match except the authorized README append. Validate previous map logical hashes and exact approved volume counts.
- Expected: 46 unique exact complaint_type/descriptor pairs, positive integer counts summing to 26700, exactly one pair changed: Sewer Maintenance / Catch Basin Search (448).
- Copy v1.1 columns exactly, add family_v1_2 for every pair and supervisor_decision_note (blank except the selected pair). Only Catch Basin Search changes family, to the new independent family. Its changed flag becomes yes; its official_conflict stays unchanged (yes).
- Preserve every other prior field and changed flag. The inherited changed column still records prior changes; it is not a v1.1-to-v1.2 indicator. The new diff uses comparison of family_v1_1 and family_v1_2, not the inherited flag.
- Expected v1.2: drainage=5225, item retrieval=448, Other=114, all six remaining previous family counts unchanged; nine families total. Percent denominator 26700; count only.
- Stop on any schema/count/content/hash discrepancy or unauthorized change. Never overwrite existing outputs; Work 5 remains separate.

## Details
- Unique pairs: 46.
- Rows represented: 26700.
- New family membership changes: 1; only Sewer Maintenance / Catch Basin Search.
- Catch Basin Search: 448 responses; official_conflict preserved as بله.
- Decision note: تصمیم سرپرست: خانواده‌ی مستقل بر پایه‌ی تعریف رسمی.
- Other prior fields, including previous ambiguity and sensitivity notes, unchanged. The inherited changed flag is not reset for other pairs; use the one-row diff to identify this revision.
- Previous v1.0 and v1.1 maps and counts verified against approved logical hashes, prior volume, prior diff, and independent inventory.

## Family volume (counts only)
| Family | Count | Percent of 26700 |
|---|---:|---:|
| شیر آتش‌نشانی | 4726 | 17.700375 |
| آبرو و زهکشی خیابانی | 5225 | 19.569288 |
| جست‌وجوی اموال در آبرو | 448 | 1.677903 |
| فاضلاب: برگشت، بو، سرریز manhole | 3914 | 14.659176 |
| کیفیت و کدری آب | 2988 | 11.191011 |
| نشتی، لوله‌ی اصلی، قطعی، فشار | 5955 | 22.303371 |
| کنتور، مصرف و حفاظت آب | 828 | 3.101124 |
| کیت سرب | 2502 | 9.370787 |
| سایر | 114 | 0.426966 |

## Input SHA-256 (before / after)
| Input | Before | After |
|---|---|---|
| audit/descriptor_family_map.csv | F449610A06AFAB27642556509268FEE98CEA078C5F3604568F0F50483A9D0216 | F449610A06AFAB27642556509268FEE98CEA078C5F3604568F0F50483A9D0216 |
| audit/descriptor_family_map_v1_1.csv | 209BE71E50A98EA8EBF6938EC716F7FAD47D7C854C7BEE249C393BDB07108023 | 209BE71E50A98EA8EBF6938EC716F7FAD47D7C854C7BEE249C393BDB07108023 |
| audit/family_volume_v1_1.csv | 02C1B75F835159291B90B6CEDADA76C4A079BF767D6C19735D28447EB0C7230B | 02C1B75F835159291B90B6CEDADA76C4A079BF767D6C19735D28447EB0C7230B |
| audit/family_map_diff_v1_0_to_v1_1.csv | 559DFE269FB1825D9EA23C0D5DFD5EE58729144A15E5C3E5D29FDEE2D731126E | 559DFE269FB1825D9EA23C0D5DFD5EE58729144A15E5C3E5D29FDEE2D731126E |
| audit/water_wastewater_complaint_types.csv | 6090440DE4279FE26C82BA92F32A287FDEB77AD9E924274000E27D5F18802441 | 6090440DE4279FE26C82BA92F32A287FDEB77AD9E924274000E27D5F18802441 |
| audit/task2_work4b_report.md | AE2974D474DFE19A5CA50019529BBA9B0C9DEB2722988CB89AA6196E0772FC77 | AE2974D474DFE19A5CA50019529BBA9B0C9DEB2722988CB89AA6196E0772FC77 |
| audit/student_task2_work4C.md | 9B75FB8CC44382FB0431BFD09E5948C5E0A28332A050A08AED19C0CD7581E5C1 | 9B75FB8CC44382FB0431BFD09E5948C5E0A28332A050A08AED19C0CD7581E5C1 |
| README.md | 98D2B53ED0B144ABEFC52F4EB32CA072E1CB34B023353D293EDF898FAEC6C7A8 | 97B7624349851C255DAD7FB504CB61525C3D7093B235D47EDFA7027D0AD59131 |
| audit/task2_04c_family_map_v1_2.py | 0EE784AD7B52E0914300458AAE023047FB2A445BE59260E668FEA2289B6241D9 | 0EE784AD7B52E0914300458AAE023047FB2A445BE59260E668FEA2289B6241D9 |

- README is the only authorized append-only modification.

## Discrepancies
- None observed.

## Outputs (this run)
- audit/descriptor_family_map_v1_2.csv
- audit/family_map_diff_v1_1_to_v1_2.csv
- audit/family_volume_v1_2.csv
- audit/task2_work4c_report.md
- audit/task2_work4c_20261202_201000_151490.log

- Raw survey not opened. No satisfaction values read or written. No source record modified, deleted, merged, imputed or linked. No modelling. Prior maps preserved. Work 5 is separate.

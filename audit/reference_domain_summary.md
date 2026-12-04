# Reference domain summary (count only)

- Eligibility: >=5000 rows; >=36 distinct months with >=30 rows in 2022-10..2026-10. No manual changes.
- All-snapshot totals include incomplete boundary months, valid-month counts do not.
- Both all-snapshot and nonboundary row-volume interpretations give identical eligibility.

- All four scope totals: {'all': 588662, 'full DEP': 41508, 'Core': 23082, 'Extended': 26700}.
- Monthly counts, validity/boundary flags and July-November 2023 agency counts matched Work 4D/5 exactly.
- Exact acronym categories: 20 (nonempty=19, empty rows=1).
- Reference eligible agencies=9; acronyms=['DEP', 'DOB', 'DOF', 'DOHMH', 'DOT', 'DPR', 'DSNY', 'HPD', 'NYPD']; all-snapshot rows=573596 (97.440637% of all); observed cells=24722.
- Nonboundary reference rows=569296, cells=24148; agency-valid-month rows=569257, cells=24121.
- Codes with multiple nonempty names=4; names with multiple nonempty codes=1; missing-name with code rows=100; missing-code with name rows=0; both missing rows=1.
- Both interpretations of the 5000-row threshold gave the same membership; no manual agency changes.

## Agency inclusion
| Exact acronym | Rows | Valid months | Included |
|---|---:|---:|---|
| (گمشده) | 1 | 0 | خیر |
| DCWP | 3671 | 48 | خیر |
| DEP | 41508 | 49 | بله |
| DFTA | 27 | 0 | خیر |
| DHS | 4829 | 43 | خیر |
| DOB | 12714 | 48 | بله |
| DOE | 188 | 0 | خیر |
| DOF | 21820 | 49 | بله |
| DOHMH | 10754 | 48 | بله |
| DORIS | 8 | 0 | خیر |
| DOT | 25211 | 49 | بله |
| DPR | 30560 | 49 | بله |
| DSNY | 68154 | 49 | بله |
| EDC | 1088 | 9 | خیر |
| HPD | 91417 | 49 | بله |
| NYCEM | 1 | 0 | خیر |
| NYPD | 271458 | 49 | بله |
| OOS | 89 | 0 | خیر |
| OTI | 421 | 0 | خیر |
| TLC | 4743 | 48 | خیر |

## Agency code/name discrepancies
- Multiple nonempty names per code: {'DPR': ['Department of Parks and Recreation', 'nyc311-prd'], 'DSNY': ['Department of Sanitation', 'nyc311-prd'], 'NYPD': ['New York City Police Department', 'nyc311-prd'], 'OTI': ['Office of Technology and Innovation', 'nyc311-prd']}
- Multiple nonempty codes per name: {'nyc311-prd': ['DPR', 'DSNY', 'NYPD', 'OTI']}
- Missing name with code (exact code, name, count): [('DEP', '', 8), ('DOB', '', 5), ('DOE', '', 2), ('DOF', '', 14), ('DOT', '', 5), ('DPR', '', 15), ('DSNY', '', 7), ('HPD', '', 28), ('NYPD', '', 16)]
- Missing code with name (exact code, name, count): None.
- Both missing: 1.
- These are observed inconsistencies, not repaired identities.

- No satisfaction or dissatisfaction fields loaded; no row modified; no model or new outcome analysis.

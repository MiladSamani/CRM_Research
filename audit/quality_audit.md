# Stage 0 - Step 5: Quality Audit

- Run at: 2026-11-27T20:51:36.518402+01:00
- Raw CSV SHA-256: FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F
- Data dictionary SHA-256: 519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552
- Approved scope SHA-256: F0EC4B40E7ECAE7AC4BE473FF0E48639C92E85742447814453CDCF11A31B9A24
- Previous gates and frequency tables rechecked: PASS
- Raw files and prior reports unchanged: PASS

## Counting conventions

- Exact CSV field strings; only empty fields are missing; no record removed or recoded.
- Full duplicate comparison includes all 11 fields. Second comparison excludes only Unique Key.
- Duplicate excess counts records beyond the first in each exact group. Duplicate members counts all records in those groups. Both use the scope's full record count.
- Protocol does not specify the duplicate denominator convention beyond DEP rows; both definitions are reported. A conflict at 20% is a HOLD, not an automatic PASS. The stop test uses full DEP, not the whole dataset or subset.
- Exact equality without the ID does not establish a repeated customer or service request.
- Rare: observed nonempty category with count <30 within the named scope. Identifier excluded; year/month included as audit categories.
- Missingness levels are independent, not additive. Agency groups use exact acronym/name pairs.
- Only documented closed categories and calendar format are checked for invalid values; fields lacking exhaustive domains are marked accordingly.
- Observed annual label presence is not proof of an unchanged survey instrument. Historical instrument changes cannot be independently ruled out from this snapshot.
- Resolution ambiguity candidates use a transparent text-reference/placeholder heuristic; the complete exact inventory is supplied for human review, not a judgment about individual cases.

## Duplicate audit

| Scope | Comparison | Rows | Distinct | Groups | Excess | Excess % | Members | Members % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | all_columns | 588662 | 588662 | 0 | 0 | 0.0 | 0 | 0.0 |
| all | excluding_Unique_Key | 588662 | 264875 | 77992 | 323787 | 55.00389 | 401779 | 68.252919 |
| full DEP | all_columns | 41508 | 41508 | 0 | 0 | 0.0 | 0 | 0.0 |
| full DEP | excluding_Unique_Key | 41508 | 28308 | 6180 | 13200 | 31.801099 | 19380 | 46.689795 |
| water/wastewater | all_columns | 26700 | 26700 | 0 | 0 | 0.0 | 0 | 0.0 |
| water/wastewater | excluding_Unique_Key | 26700 | 17975 | 3890 | 8725 | 32.677903 | 12615 | 47.247191 |

## Missingness by column and scope

| Scope | Column | Rows | Missing | Missing % |
| --- | --- | --- | --- | --- |
| all | Unique Key | 588662 | 0 | 0.0 |
| all | Agency Acronym | 588662 | 1 | 0.00017 |
| all | Agency Name | 588662 | 101 | 0.017158 |
| all | Complaint Type | 588662 | 0 | 0.0 |
| all | Descriptor | 588662 | 19321 | 3.282189 |
| all | Borough | 588662 | 9904 | 1.68246 |
| all | Resolution Description | 588662 | 2012 | 0.341792 |
| all | Survey Year | 588662 | 0 | 0.0 |
| all | Survey Month | 588662 | 0 | 0.0 |
| all | Satisfaction Response | 588662 | 0 | 0.0 |
| all | Dissatisfaction Reason | 588662 | 222948 | 37.873686 |
| full DEP | Unique Key | 41508 | 0 | 0.0 |
| full DEP | Agency Acronym | 41508 | 0 | 0.0 |
| full DEP | Agency Name | 41508 | 8 | 0.019273 |
| full DEP | Complaint Type | 41508 | 0 | 0.0 |
| full DEP | Descriptor | 41508 | 13 | 0.031319 |
| full DEP | Borough | 41508 | 21 | 0.050593 |
| full DEP | Resolution Description | 41508 | 1330 | 3.204202 |
| full DEP | Survey Year | 41508 | 0 | 0.0 |
| full DEP | Survey Month | 41508 | 0 | 0.0 |
| full DEP | Satisfaction Response | 41508 | 0 | 0.0 |
| full DEP | Dissatisfaction Reason | 41508 | 16736 | 40.319938 |
| water/wastewater | Unique Key | 26700 | 0 | 0.0 |
| water/wastewater | Agency Acronym | 26700 | 0 | 0.0 |
| water/wastewater | Agency Name | 26700 | 8 | 0.029963 |
| water/wastewater | Complaint Type | 26700 | 0 | 0.0 |
| water/wastewater | Descriptor | 26700 | 0 | 0.0 |
| water/wastewater | Borough | 26700 | 20 | 0.074906 |
| water/wastewater | Resolution Description | 26700 | 821 | 3.074906 |
| water/wastewater | Survey Year | 26700 | 0 | 0.0 |
| water/wastewater | Survey Month | 26700 | 0 | 0.0 |
| water/wastewater | Satisfaction Response | 26700 | 0 | 0.0 |
| water/wastewater | Dissatisfaction Reason | 26700 | 13788 | 51.640449 |

Full year/agency/year-by-agency counts: `quality_missingness.csv`.

## Rare and documented-category checks

| Scope | Rare nonempty category entries | Outside documented or invalid format entries | Reason entries documented in only one section |
| --- | --- | --- | --- |
| all | 810 | 0 | 0 |
| full DEP | 113 | 0 | 0 |
| water/wastewater | 80 | 0 | 0 |

- Reason labels in Expected/Allowed Values only: []
- Reason labels in Additional Notes only: []
- Documentation differences are not repaired.
- All individual categories and frequencies are in the two CSV tables.

## Satisfaction labels by year

| Scope | Year | Agree | Disagree | Neutral | Strongly Agree | Strongly Disagree | Missing | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 2022 | 4094 | 3496 | 2042 | 10079 | 18226 | 0 | 37937 |
| all | 2023 | 11618 | 9252 | 5682 | 29248 | 56110 | 0 | 111910 |
| all | 2024 | 13168 | 11584 | 6805 | 33819 | 76176 | 0 | 141552 |
| all | 2025 | 13217 | 11125 | 6859 | 37184 | 91542 | 0 | 159927 |
| all | 2026 | 11308 | 9272 | 5693 | 31499 | 79564 | 0 | 137336 |
| full DEP | 2022 | 294 | 322 | 155 | 631 | 1438 | 0 | 2840 |
| full DEP | 2023 | 929 | 861 | 499 | 1962 | 4241 | 0 | 8492 |
| full DEP | 2024 | 1075 | 1189 | 632 | 2512 | 5186 | 0 | 10594 |
| full DEP | 2025 | 1075 | 950 | 620 | 2805 | 4882 | 0 | 10332 |
| full DEP | 2026 | 917 | 915 | 540 | 2049 | 4829 | 0 | 9250 |
| water/wastewater | 2022 | 241 | 171 | 99 | 536 | 742 | 0 | 1789 |
| water/wastewater | 2023 | 732 | 465 | 312 | 1687 | 2065 | 0 | 5261 |
| water/wastewater | 2024 | 869 | 662 | 429 | 2205 | 2646 | 0 | 6811 |
| water/wastewater | 2025 | 866 | 567 | 433 | 2454 | 2423 | 0 | 6743 |
| water/wastewater | 2026 | 746 | 555 | 365 | 1788 | 2642 | 0 | 6096 |

Observed appearances/disappearances: None.
Annual documented-label-set differences (scope, year, absent, additional): None.

## Resolution Description

| Scope | Unique nonempty descriptions | Missing | Candidate values |
| --- | --- | --- | --- |
| all | 755 | 2012 | 6 |
| full DEP | 151 | 1330 | 1 |
| water/wastewater | 103 | 821 | 1 |

### all: top 10 nonempty descriptions

| Exact description (repr) | Count |
| --- | --- |
| "The Department of Housing Preservation and Development conducted or attempted to conduct an inspection.  More information about inspection results can be found through HPD's website at www.nyc.gov/hpd by using HPDONLINE (enter your address on the home page) and entering your SR number under the complaint status option." | 72120 |
| 'The Police Department responded to the complaint and took action to fix the condition.' | 56146 |
| 'The Police Department responded to the complaint and determined that police action was not necessary.' | 50117 |
| 'The Police Department responded to the complaint and with the information available observed no evidence of the violation at that time.' | 33286 |
| 'The Police Department issued a summons in response to the complaint.' | 24918 |
| "The New York City Police Department responded to the complaint and their investigation determined that no criminal violation existed. The condition was corrected without the need to issue a summons or effect an arrest. If the problem persists, please contact 311 to create another complaint. If possible, provide contact information so responding officers may reach out to you for more details. If necessary, your complaint may be referred to your local precinct's special operations units (Quality of Life, etc.). Thank you for your attention to this matter. We count on New Yorkers like yourself to maintain a safe City, so please let us know if you see other conditions that require our attention." | 21582 |
| 'The New York City Police Department responded to the complaint and their investigation determined that police action was not necessary. If the problem persists, please contact 311 to create another complaint. If possible, provide contact information so responding officers may reach out to you for more details. We count on New Yorkers like yourself to maintain a safe City, so please let us know if you see other conditions that require our attention.' | 20459 |
| 'The Police Department responded and upon arrival those responsible for the condition were gone.' | 20372 |
| 'The Department of Sanitation investigated this complaint and found no condition at the location.' | 14211 |
| 'The Department of Sanitation collected the requested items.' | 14003 |

### full DEP: top 10 nonempty descriptions

| Exact description (repr) | Count |
| --- | --- |
| 'The Department of Environmental Protection determined that this complaint is a duplicate of a previously filed complaint. The original complaint is being addressed.' | 7806 |
| 'The Department of Environment Protection inspected your complaint but could not find the problem you reported. If the condition persists, please call 311 (or 212-639-9675 if calling from a non-New York City area code) with more detailed information to submit a new complaint.' | 4186 |
| "The Department of Environmental Protection (DEP) didn't observe a violation of the NYC Air or Noise Code at the time of inspection and couldn't issue a summons.If the problem still exists, please go to nyc.gov/311 or call 311 to file a new Service Request. If you're outside of New York City, please call (212) NEW-YORK (212-639-9675)." | 3851 |
| "The Department of Environmental Protection (DEP) mailed you the free lead test kit you requested. The kit includes instructions for collecting a water sample and contact information for DEP's Lead Program Unit if you have any questions. Please use the included pre-paid label to mail the sample to the lab for analysis. It may take the lab up to 30 days to complete their analysis and mail you the test results. This Service Request is closed and no further status will be available from 311." | 1785 |
| 'The Department of Environmental Protection investigated this complaint and found it to be a temporary condition.' | 1768 |
| 'The Department of Environmental Protection did not observe a violation of the New York City Air/Noise Code at the time of inspection and could not issue a notice of violation. If the problem still exists, please call 311 and file a new complaint. If you are outside of New York City, please call (212) NEW-YORK (212-639-9675).' | 1602 |
| 'The Department of Environmental Protection investigated this complaint and found there was no sewer back up in the city system at the time of the inspection.' | 1570 |
| "The Department of Environmental Protection (DEP) didn't observe a violation of the NYC Air or Noise Code at the time of inspection and couldn't issue a summons.  If the problem still exists, please go to nyc.gov/311 or call 311 to file a new Service Request. If you're outside of New York City, please call (212) NEW-YORK (212-639-9675)." | 1518 |
| 'The Department of Environmental Protection researched this complaint and determined that it could be closed.' | 1319 |
| 'The Department of Environmental Protection investigated this complaint and shut the running hydrant.' | 1217 |

### water/wastewater: top 10 nonempty descriptions

| Exact description (repr) | Count |
| --- | --- |
| 'The Department of Environmental Protection determined that this complaint is a duplicate of a previously filed complaint. The original complaint is being addressed.' | 4834 |
| 'The Department of Environment Protection inspected your complaint but could not find the problem you reported. If the condition persists, please call 311 (or 212-639-9675 if calling from a non-New York City area code) with more detailed information to submit a new complaint.' | 4182 |
| "The Department of Environmental Protection (DEP) mailed you the free lead test kit you requested. The kit includes instructions for collecting a water sample and contact information for DEP's Lead Program Unit if you have any questions. Please use the included pre-paid label to mail the sample to the lab for analysis. It may take the lab up to 30 days to complete their analysis and mail you the test results. This Service Request is closed and no further status will be available from 311." | 1785 |
| 'The Department of Environmental Protection investigated this complaint and found it to be a temporary condition.' | 1768 |
| 'The Department of Environmental Protection investigated this complaint and found there was no sewer back up in the city system at the time of the inspection.' | 1570 |
| 'The Department of Environmental Protection investigated this complaint and shut the running hydrant.' | 1217 |
| 'The Department of Environmental Protection inspected your complaint and cleaned the catch basin or inlet. If the condition returns, please call 311 (or 212-639-9675 if calling from a non-New York City area code) to submit a new complaint.' | 1157 |
| 'The Department of Environmental Protection has determined that this issue was previously reported by another customer The original complaint is being addressed. If the condition persists, please call 311 (or 212-639-9675 if calling from a non-New York City area code) to submit a new complaint.' | 961 |
| 'The Department of Environmental Protection resolved this complaint by speaking to the complainant on the phone.' | 939 |
| 'The Department of Environmental Protection has investigated this complaint. Upon investigation, there was no indication of a city sewer issue and there is a suspected sewer backup due to an internal plumbing issue.' | 747 |

### Candidate descriptions (exact values)

| Scope | Description (repr) | Count | Candidate rule |
| --- | --- | --- | --- |
| all | 'See notes.' | 5875 | reference to notes/comments/details |
| all | '' | 2012 | empty field (listed separately) |
| all | 'See notes for information.' | 1144 | reference to notes/comments/details |
| all | 'The Department of Transportation (DOT) reviewed your complaint. Please see the Notes to Customer for details. Your service request has been closed.' | 134 | reference to notes/comments/details |
| all | 'See notes for more information' | 36 | reference to notes/comments/details |
| all | 'N/A' | 23 | generic literal / placeholder candidate |
| full DEP | '' | 1330 | empty field (listed separately) |
| water/wastewater | '' | 821 | empty field (listed separately) |

Full exact description inventory: `quality_resolution_descriptions.csv`.

## Decision

- STOP: full DEP duplicate excess exceeds 20% under at least one required comparison.
- No data modified, deleted, imputed, or recoded.
- Do not proceed to Step 6 until the Step 5 outputs and any stop/hold are reviewed.

## Outputs

- `audit/quality_duplicates.csv`
- `audit/quality_missingness.csv`
- `audit/quality_rare_categories.csv`
- `audit/quality_category_checks.csv`
- `audit/quality_scale_by_year.csv`
- `audit/quality_resolution_descriptions.csv`
- `audit/quality_resolution_candidates.csv`
- `audit/quality_audit.md`
- `audit/quality_audit_20261127_205136_518402.log`


## Task 2 Work 2 — Amendment 1 (retrospective)

- Date: 2026-12-01
- Status: STOP ← عبور با اصلاحیه‌ی ۱
- Original STOP and all numeric results preserved; see [Amendment 1](amendment_1.md).
- No records removed; no sensitivity analysis executed.

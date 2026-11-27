# Stage 0 - Step 3: Target Audit

- Run at: 2026-11-27T16:36:15.808211+01:00
- Raw CSV SHA-256: FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F
- Data dictionary SHA-256: 519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552
- Records: 588662
- Target missing count: 0
- Target missing percent: 0.0
- Target nonmissing count: 588662
- Distinct observed nonmissing target labels: 5
- Distinct observed nonmissing reason labels: 8
- Reason missing count: 222948
- Source and Step 2 integrity checks: PASS
- Crosstab margins checked against both frequency tables: PASS

## Official documentation and ordering

- Source: frozen data dictionary, `Column Information`, `Satisfaction Response` row.
- Documented question: Customers are asked to respond to the statement "Overall, I am satisfied with the way my Service Request was handled."
- Documented labels, in the order listed by the dictionary: ['Strongly Agree', 'Agree', 'Neutral', 'Disagree', 'Strongly Disagree']
- Interpretation: the document lists these labels but does not assign numeric ranks. The natural ordinal direction from stronger agreement to stronger disagreement is an interpretation based on the wording and documented list order, not an official numeric coding. No numeric scale was assigned.
- Observed labels not listed in the dictionary (exact strings): []
- Documented labels absent from the observed CSV: []

## Counting conventions

- Missing means an exactly empty parsed CSV field, as in Step 2. No case, spelling, or whitespace normalization was used.
- Both frequency files show exact raw strings and an explicit empty category even when its count is zero. `is_missing=True` distinguishes this category.
- `percent_of_all` uses all records as denominator. `percent_of_nonmissing` uses nonempty records for that field and is blank for the empty category (or an undefined denominator). Percentages are rounded to six decimal places.
- Crosstab cells contain counts only; `<EMPTY FIELD>` represents the empty category, `<TOTAL>` represents margins. Nonempty labels remain unchanged.
- No inference about the relationship between target and reasons is made here.
- No data were removed, imputed, recoded, or modified. Inputs were reverified after scanning.

## Decision

- At least two observed nonmissing categories: True
- Target missingness above 50%: False
- All observed nonempty labels documented: True
- Sufficient class frequency: pending; protocol specifies no numeric minimum for Step 3.
- REVIEW: descriptive audit complete; no observed undocumented target labels or missingness stop. Minimum sufficient class frequency is undefined in the protocol; supervisor approval is required before Step 4.

## Outputs

- `audit/target_audit.csv`
- `audit/reason_counts.csv`
- `audit/reason_crosstab.csv`
- `audit/target_audit_20261127_163615_808211.log`

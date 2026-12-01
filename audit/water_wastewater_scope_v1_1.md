# Article A - Water and Wastewater Scope v1.1

- وضعیت تأیید: «تأیید سرپرست، ۲۰۲۶-۱۲-۰۱، در گفتگوی پژوهش».
- Evidence: [supervisor directive](student_task2_works2to6.md); approval date 2026-12-01. Retain the original correspondence separately.
- [Amendment 1](amendment_1.md); [previous scope v1.0, unchanged](water_wastewater_scope.md).

## Exact inclusion rules

- Core: `Agency Acronym == 'DEP'` and `Complaint Type` in Water Maintenance, Sewer Maintenance, Water Quality.
- Extended: Core plus Water Conservation, Lead (separate lead-test-kit layer, reported separately from complaints), Waste Water Treatment Plant and Dry Weather Discharge (combined as an "Other water" analytical reporting layer only; original rows and strings unchanged).
- All descriptors included. Exclude Noise, Air Quality, Hazardous Material, Industrial Waste, Green Infrastructure, DEP Literature Request and all other DEP types outside the lists. No name-based selection or code imputation.
- Main dissatisfaction: `Disagree` or `Strongly Disagree`. Planned sensitivities: Strongly Disagree only; five-level ordinal model; Neutral included with dissatisfaction. Not executed here.
- Exact empty parsed fields are missing; no other string normalized. Apply all three thresholds separately to Core and Extended: >=5000 nonmissing satisfaction responses, >=500 dissatisfied responses, >=36 consecutive valid months.
- Valid month: >=30 nonmissing satisfaction responses within the respective scope. Mark 2022-09 and 2026-11 as incomplete boundary months and exclude them from continuity only, not from overall response counts. No record is removed.
- No model or satisfaction table by Descriptor/service family before the supervisor records and commits the SAP.

## تغییرات نسبت به v1.0

- Two nested scopes replace the former single scope; Extended retains the exact seven v1.0 complaint types. Core contains three types.
- Lead is a distinct test-kit layer and not counted as a complaint in the descriptive layer split; other water is an analytical grouping only.
- Valid-month threshold changes from >=1 to >=30 nonmissing responses and excludes two designated boundary months from continuity. Overall counts retain all months.
- Main dissatisfaction definition unchanged; three sensitivity definitions registered prospectively for future analysis, not evaluated.
- Approval date is 2026-12-01, replacing the date stated in the previous Task 2 directive, not retroactively changing v1.0.

## Machine-readable configuration

```json
{
  "scope_version": "1.1",
  "approval_date": "2026-12-01",
  "agency_acronym": "DEP",
  "core": [
    "Water Maintenance",
    "Sewer Maintenance",
    "Water Quality"
  ],
  "extended": [
    "Water Maintenance",
    "Sewer Maintenance",
    "Water Quality",
    "Water Conservation",
    "Lead",
    "Waste Water Treatment Plant",
    "Dry Weather Discharge"
  ],
  "descriptor_rule": "all",
  "missing_rule": "exact_empty_field",
  "dissatisfaction_labels": [
    "Disagree",
    "Strongly Disagree"
  ],
  "sensitivities": [
    "Strongly Disagree only",
    "five-level ordinal",
    "Neutral plus Disagree and Strongly Disagree"
  ],
  "min_nonmissing": 5000,
  "min_dissatisfied": 500,
  "min_consecutive_valid_months": 36,
  "min_month_nonmissing": 30,
  "excluded_boundary_months": [
    "2022-09",
    "2026-11"
  ],
  "lead_layer": [
    "Lead"
  ],
  "other_water_layer": [
    "Waste Water Treatment Plant",
    "Dry Weather Discharge"
  ]
}
```

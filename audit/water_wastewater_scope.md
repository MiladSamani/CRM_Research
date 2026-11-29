# Article A - Water and Wastewater Scope v1.0

## Approval record

- Status: APPROVED (student-reported supervisor authorization).
- Approval reported on: 2026-11-27.
- Evidence: The student reported the supervisor's affirmative response to the proposed seven complaint types and the 36-consecutive-month definition in the research conversation. The original supervisor message has not been independently inspected.
- This scope is recorded before the Step 4B subset-specific feasibility calculation. Retain the original approval correspondence separately if available.
- Source: frozen NYC 311 Resolution Satisfaction Survey (5ijn-vbdv), Step 4A inventory `audit/dep_complaint_types.csv`, and frozen data dictionary.

## Inclusion rule

Use exact raw strings: `Agency Acronym == 'DEP'` AND `Complaint Type` belongs to the following list. Include all descriptors (including empty descriptors, if present). No other agency or complaint type is included. This is a read-only selection for auditing, not a modification of the data.

- Water Maintenance
- Sewer Maintenance
- Water Conservation
- Water Quality
- Waste Water Treatment Plant
- Lead
- Dry Weather Discharge

Excluded observed DEP complaint types: Noise, Air Quality, Hazardous Material, Industrial Waste, Green Infrastructure, DEP Literature Request.

The scope focuses on conventional water/wastewater services, drinking-water testing, drainage, and treatment-plant services. It includes all observed descriptors within the seven named service categories, not just infrastructure failures. It does not attempt to include every environmental or stormwater-related activity.

## Counting rules and thresholds

- Exactly empty parsed CSV fields are missing; no other raw labels are normalized.
- Dissatisfaction is counted using the documented exact labels `Disagree` and `Strongly Disagree`. No binary target is created.
- Nonmissing satisfaction responses: at least 5000.
- Dissatisfied responses: at least 500.
- Continuous temporal coverage: at least 36 consecutive calendar months, each with at least one nonmissing satisfaction response.
- Apply all three checks separately to full DEP and the approved water/wastewater subset. Stop if any required threshold fails. Do not start Step 5 before Step 4 is complete.
- The separate Step 6 temporal train/test condition is not established by passing Step 4.

## Machine-readable configuration

```json
{
  "scope_version": "1.0",
  "approval_status": "student_reported_supervisor_approved",
  "approval_reported_on": "2026-11-27",
  "agency_acronym": "DEP",
  "complaint_types": [
    "Water Maintenance",
    "Sewer Maintenance",
    "Water Conservation",
    "Water Quality",
    "Waste Water Treatment Plant",
    "Lead",
    "Dry Weather Discharge"
  ],
  "descriptor_rule": "all",
  "missing_rule": "exact_empty_field",
  "dissatisfaction_labels": ["Disagree", "Strongly Disagree"],
  "min_nonmissing": 5000,
  "min_dissatisfied": 500,
  "min_consecutive_months": 36,
  "monthly_coverage_rule": "at_least_one_nonmissing_target"
}
```

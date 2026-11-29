"""Stage 0 / Step 4A: agency inventory and full-DEP feasibility audit.

Read-only: no water/wastewater subset is defined or evaluated in this script.
Run from the project with: python audit/04_agency_audit.py --supervisor-approved
"""

import argparse
import csv
import hashlib
import logging
import re
import stat
from collections import Counter
from datetime import datetime
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "audit"
RAW = ROOT / "data/raw/311_resolution_satisfaction_survey.csv"
DICTIONARY = ROOT / "data/metadata/311_Resolution_Satisfaction_Survey_Data_Dictionary.xlsx"
RUN_TIME = datetime.now().astimezone()
LOG = AUDIT / f"agency_audit_{RUN_TIME.strftime('%Y%m%d_%H%M%S_%f')}.log"
REPORT = AUDIT / "agency_audit_notes.md"

CODE = "Agency Acronym"
NAME = "Agency Name"
TARGET = "Satisfaction Response"
YEAR = "Survey Year"
MONTH = "Survey Month"
BOROUGH = "Borough"
COMPLAINT = "Complaint Type"
DESCRIPTOR = "Descriptor"
REQUIRED = (CODE, NAME, TARGET, YEAR, MONTH, BOROUGH, COMPLAINT, DESCRIPTOR)
DEP_CODE = "DEP"  # Documented acronym; must be checked against actual CSV.
NEGATIVE = ("Disagree", "Strongly Disagree")  # Documented dissatisfaction labels.
MIN_NONMISSING = 5000
MIN_DISSATISFIED = 500
MIN_CONSECUTIVE_MONTHS = 36  # Explicit operational interpretation of 3 continuous years.


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def snapshot_value(text, section, label):
    match = re.search(rf"(?ms)^## {re.escape(section)}\s*\n(.*?)(?=^## |\Z)", text)
    if match is None:
        raise RuntimeError(f"Snapshot section not found: {section}")
    field = re.search(rf"(?m)^- {re.escape(label)}: (.+)$", match.group(1))
    if field is None:
        raise RuntimeError(f"Snapshot field not found: {section} / {label}")
    return field.group(1).strip()


def verify_sources(raw_hash, dictionary_hash):
    if sha256(RAW) != raw_hash or sha256(DICTIONARY) != dictionary_hash:
        raise RuntimeError("An input SHA-256 differs from the frozen snapshot.")
    if RAW.stat().st_mode & stat.S_IWRITE:
        raise RuntimeError("The raw CSV is not read-only.")


def read_rows(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def read_prerequisites():
    snapshot = (AUDIT / "snapshot_info.md").read_text(encoding="utf-8-sig")
    if snapshot_value(snapshot, "Audit decision", "Snapshot verification") != "PASS":
        raise RuntimeError("Step 1 is not recorded as PASS.")
    raw_hash = snapshot_value(snapshot, "Raw file information", "SHA-256").upper()
    dictionary_hash = snapshot_value(snapshot, "Data dictionary", "SHA-256").upper()
    total = int(snapshot_value(snapshot, "Raw file information", "Local row count"))
    verify_sources(raw_hash, dictionary_hash)
    schema_report = (AUDIT / "schema_discrepancies.md").read_text(encoding="utf-8-sig")
    target_report = (AUDIT / "target_audit_notes.md").read_text(encoding="utf-8-sig")
    for report in (schema_report, target_report):
        for label, digest in (("Raw CSV SHA-256", raw_hash), ("Data dictionary SHA-256", dictionary_hash)):
            if f"- {label}: {digest}" not in report:
                raise RuntimeError(f"Prior report source reference differs: {label}")
    if "- PASS: exact column-name match and required fields present." not in schema_report:
        raise RuntimeError("Step 2 is not recorded as PASS.")
    for text in ("- At least two observed nonmissing categories: True",
                 "- Target missingness above 50%: False",
                 "- All observed nonempty labels documented: True"):
        if text not in target_report:
            raise RuntimeError("Step 3 prerequisite is not recorded as satisfied: " + text)
    if "- REVIEW: descriptive audit complete;" not in target_report:
        raise RuntimeError("Unexpected Step 3 decision; review before proceeding.")
    schema_rows = read_rows(AUDIT / "schema_audit.csv")
    headers = [row["column_name"] for row in schema_rows]
    if len(set(headers)) != len(headers) or not set(REQUIRED).issubset(headers):
        raise RuntimeError("Required columns missing or duplicate in Step 2.")
    schema = {row["column_name"]: row for row in schema_rows}
    target_rows = read_rows(AUDIT / "target_audit.csv")
    expected_target = {}
    for row in target_rows:
        key = row["raw_value"]
        if key in expected_target:
            raise RuntimeError("Duplicate target category in Step 3 output.")
        expected_target[key] = int(row["count"])
    if sum(expected_target.values()) != total:
        raise RuntimeError("Step 3 target total differs from snapshot.")
    logging.info("Step 1 and Step 2 prerequisites: PASS")
    logging.info("Step 3 descriptive checks: PASS; student attests supervisor authorized Step 4.")
    return raw_hash, dictionary_hash, total, headers, schema, expected_target


def read_documentation():
    wb = openpyxl.load_workbook(DICTIONARY, read_only=True, data_only=True)
    try:
        ws = wb["Column Information"]
        header = next(ws.iter_rows(min_row=2, max_row=2, max_col=5, values_only=True))
        if header[:3] != ("Column Name", "Column Description", "Expected/Allowed Values"):
            raise RuntimeError("Unexpected dictionary header.")
        fields = {}
        for row in ws.iter_rows(min_row=4, max_col=5, values_only=True):
            if row[0] in REQUIRED:
                if row[0] in fields:
                    raise RuntimeError(f"Duplicate dictionary field: {row[0]}")
                fields[row[0]] = row
        if not set(REQUIRED).issubset(fields):
            raise RuntimeError("Required fields absent from dictionary.")
        allowed = [x.strip() for x in fields[TARGET][2].split(",")]
        if not set(NEGATIVE).issubset(allowed):
            raise RuntimeError("Expected dissatisfaction labels not documented.")
        reason_desc = [row[1] for row in ws.iter_rows(min_row=4, max_col=5, values_only=True)
                       if row[0] == "Dissatisfaction Reason"]
        if len(reason_desc) != 1 or not all(label in reason_desc[0] for label in NEGATIVE):
            raise RuntimeError("Dissatisfaction definition could not be verified.")
        documented_codes = fields[CODE][2]
        if DEP_CODE not in [line.strip() for line in documented_codes.splitlines()]:
            raise RuntimeError("DEP code not found in documented agency list.")
        return allowed
    finally:
        wb.close()


def month_index(year, month):
    # Derived temporal key for coverage only. Raw labels remain untouched.
    if not re.fullmatch(r"[0-9]{4}", year) or not re.fullmatch(r"[0-9]{1,2}", month):
        return None
    y, m = int(year), int(month)
    if not 1 <= y <= 9999 or not 1 <= m <= 12:
        return None
    return y * 12 + m - 1


def month_label(index):
    y, m = divmod(index, 12)
    return f"{y:04d}-{m + 1:02d}"


def longest_run(indices):
    best_start = best_end = start = previous = None
    best = 0
    for i in sorted(set(indices)):
        if previous is None or i != previous + 1:
            start = i
        length = i - start + 1
        if length > best:
            best, best_start, best_end = length, start, i
        previous = i
    return best, month_label(best_start) if best else "", month_label(best_end) if best else ""


def scan_csv(headers):
    all_fields = {field: Counter() for field in REQUIRED}
    agencies, dep_names, dep_target = Counter(), Counter(), Counter()
    years, months, boroughs = Counter(), Counter(), Counter()
    year_month, year_month_borough = Counter(), Counter()
    complaint, complaint_descriptor, descriptors = Counter(), Counter(), Counter()
    coverage_all, coverage_valid, coverage_negative = Counter(), Counter(), Counter()
    invalid_dates = Counter()
    total = 0
    with RAW.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        actual_headers = next(reader)
        if actual_headers != headers:
            raise RuntimeError("CSV headers differ from Step 2.")
        positions = [headers.index(field) for field in REQUIRED]
        for row in reader:
            total += 1
            if len(row) != len(headers):
                raise RuntimeError(f"Wrong field count at record {total}, line {reader.line_num}.")
            vals = tuple(row[i] for i in positions)
            code, name, target, year, month, borough, ctype, desc = vals
            for field, value in zip(REQUIRED, vals):
                all_fields[field][value] += 1
            agencies[(code, name)] += 1
            if code != DEP_CODE:
                continue
            dep_names[name] += 1
            dep_target[target] += 1
            years[year] += 1
            months[month] += 1
            boroughs[borough] += 1
            year_month[(year, month)] += 1
            year_month_borough[(year, month, borough)] += 1
            complaint[ctype] += 1
            complaint_descriptor[(ctype, desc)] += 1
            descriptors[desc] += 1
            index = month_index(year, month)
            if index is None:
                invalid_dates[(year, month)] += 1
                continue
            coverage_all[index] += 1
            if target != "":
                coverage_valid[index] += 1
            if target in NEGATIVE:
                coverage_negative[index] += 1
    return (total, all_fields, agencies, dep_names, dep_target, years, months, boroughs,
            year_month, year_month_borough, complaint, complaint_descriptor, descriptors,
            coverage_all, coverage_valid, coverage_negative, invalid_dates)


def pct(n, d):
    return round(100 * n / d, 6) if d else ""


def write_csv(name, header, rows):
    path = AUDIT / name
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)
    logging.info("Created: %s", path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--supervisor-approved", action="store_true",
                        help="Attest that the supervisor authorized entry to Step 4 after Step 3 review.")
    args = parser.parse_args()
    if not args.supervisor_approved:
        parser.error("Supervisor authorization is required; use the flag only if actually approved.")
    logging.info("STAGE 0 - STEP 4A: AGENCY AUDIT AND FULL DEP")
    logging.info("openpyxl=%s", openpyxl.__version__)
    raw_hash, dictionary_hash, expected_total, headers, schema, expected_target = read_prerequisites()
    allowed = read_documentation()
    (total, all_fields, agencies, dep_names, dep_target, years, months, boroughs,
     year_month, year_month_borough, complaint, complaint_descriptor, descriptors,
     coverage_all, coverage_valid, coverage_negative, invalid_dates) = scan_csv(headers)
    if total != expected_total or total <= 0:
        raise RuntimeError("CSV row count differs from the nonempty snapshot.")
    for field, counts in all_fields.items():
        observed = (sum(counts.values()), counts.get("", 0), sum(v != "" for v in counts))
        expected = tuple(int(schema[field][key]) for key in ("row_count", "missing_count", "unique_nonmissing_count"))
        if observed != expected:
            raise RuntimeError(f"Step 2 count mismatch for {field}: {observed!r} vs {expected!r}")
    if dict(all_fields[TARGET]) != {k: v for k, v in expected_target.items() if v != 0}:
        raise RuntimeError("Step 3 target counts differ from the raw CSV.")
    if any(v != "" and v not in allowed for v in all_fields[TARGET]):
        raise RuntimeError("Undocumented target label found.")
    dep_total = sum(dep_names.values())
    dep_valid = dep_total - dep_target.get("", 0)
    dep_negative = sum(dep_target.get(label, 0) for label in NEGATIVE)
    for counter in (dep_target, years, months, boroughs, year_month, year_month_borough,
                    complaint, complaint_descriptor, descriptors):
        if sum(counter.values()) != dep_total:
            raise RuntimeError("DEP grouping total mismatch.")
    if sum(agencies.values()) != total or all_fields[CODE].get(DEP_CODE, 0) != dep_total:
        raise RuntimeError("Agency grouping total mismatch.")
    if sum(coverage_all.values()) + sum(invalid_dates.values()) != dep_total:
        raise RuntimeError("Temporal coverage total mismatch.")
    verify_sources(raw_hash, dictionary_hash)
    logging.info("Snapshot, Step 2, Step 3 counts, group totals and source hashes: PASS")

    for (code, name), n in sorted(agencies.items(), key=lambda item: (-item[1], item[0])):
        logging.info("Agency | acronym=%r | name=%r | count=%d | percent_all=%s", code, name, n, pct(n, total))
    logging.info("Observed DEP acronym=%r | count=%d", DEP_CODE, dep_total)
    for name, n in sorted(dep_names.items()):
        logging.info("DEP name=%r | count=%d", name, n)
    for label in [*allowed, ""]:
        logging.info("DEP target | raw_value=%r | count=%d", label, dep_target.get(label, 0))

    write_csv("agency_counts.csv", [CODE, NAME, "count", "percent_of_all"],
              [(code, name, n, pct(n, total)) for (code, name), n in sorted(agencies.items(), key=lambda i: (-i[1], i[0]))])
    write_csv("agency_code_counts.csv", [CODE, "count", "percent_of_all"],
              [(code, n, pct(n, total)) for code, n in all_fields[CODE].most_common()])
    write_csv("agency_name_counts.csv", [NAME, "count", "percent_of_all"],
              [(name, n, pct(n, total)) for name, n in all_fields[NAME].most_common()])
    write_csv("dep_target_counts.csv", ["raw_value", "is_missing", "count", "percent_of_dep", "percent_of_nonmissing"],
              [(label, label == "", dep_target.get(label, 0), pct(dep_target.get(label, 0), dep_total),
                pct(dep_target.get(label, 0), dep_valid) if label else "") for label in [*allowed, ""]])

    time_rows = []
    for label, n in sorted(years.items()):
        time_rows.append(("year", label, "", "", n))
    for label, n in sorted(months.items()):
        time_rows.append(("month_of_year", "", label, "", n))
    for label, n in sorted(boroughs.items()):
        time_rows.append(("borough", "", "", label, n))
    for (year, month), n in sorted(year_month.items()):
        time_rows.append(("year_month", year, month, "", n))
    for (year, month, borough), n in sorted(year_month_borough.items()):
        time_rows.append(("year_month_borough", year, month, borough, n))
    write_csv("dep_by_year_month_borough.csv", ["level", YEAR, MONTH, BOROUGH, "count"], time_rows)

    complaint_rows = []
    for label, n in sorted(complaint.items(), key=lambda i: (-i[1], i[0])):
        logging.info("DEP Complaint Type=%r | count=%d", label, n)
        complaint_rows.append(("complaint_type", label, "", n, pct(n, dep_total)))
    for (label, desc), n in sorted(complaint_descriptor.items(), key=lambda i: (i[0][0], -i[1], i[0][1])):
        complaint_rows.append(("complaint_type_descriptor", label, desc, n, pct(n, dep_total)))
    for desc, n in sorted(descriptors.items(), key=lambda i: (-i[1], i[0])):
        complaint_rows.append(("descriptor", "", desc, n, pct(n, dep_total)))
    write_csv("dep_complaint_types.csv", ["level", COMPLAINT, DESCRIPTOR, "count", "percent_of_dep"], complaint_rows)

    all_run, all_start, all_end = longest_run(coverage_all.keys())
    valid_run, valid_start, valid_end = longest_run(coverage_valid.keys())
    # Report full calendar-year coverage as additional evidence, not a new threshold.
    full_years = sorted({i // 12 for i in coverage_valid if all(coverage_valid.get((i // 12) * 12 + m, 0) > 0 for m in range(12))})
    longest_years = 0
    run = 0
    previous = None
    for y in full_years:
        run = run + 1 if previous is not None and y == previous + 1 else 1
        longest_years = max(longest_years, run)
        previous = y
    span = range(min(coverage_all), max(coverage_all) + 1) if coverage_all else []
    write_csv("dep_temporal_coverage.csv", ["calendar_month", "response_count", "nonmissing_target_count", "dissatisfied_count"],
              [(month_label(i), coverage_all.get(i, 0), coverage_valid.get(i, 0), coverage_negative.get(i, 0)) for i in span])
    write_csv("dep_invalid_temporal_values.csv", [YEAR, MONTH, "count"],
              [(y, m, n) for (y, m), n in sorted(invalid_dates.items())])
    checks = [("nonmissing satisfaction responses", MIN_NONMISSING, dep_valid, dep_valid >= MIN_NONMISSING),
              ("dissatisfied responses", MIN_DISSATISFIED, dep_negative, dep_negative >= MIN_DISSATISFIED),
              ("consecutive calendar months with nonmissing target", MIN_CONSECUTIVE_MONTHS, valid_run, valid_run >= MIN_CONSECUTIVE_MONTHS)]
    write_csv("dep_step4_checks.csv", ["scope", "criterion", "threshold", "observed", "result"],
              [("full DEP", k, t, v, "PASS" if passed else "FAIL") for k, t, v, passed in checks])
    for k, threshold, observed, passed in checks:
        logging.info("Full DEP | %s | threshold=%d | observed=%d | %s", k, threshold, observed, "PASS" if passed else "FAIL")
    logging.info("Longest observed month run (any response): %d | %s to %s", all_run, all_start, all_end)
    logging.info("Longest observed month run (nonmissing target): %d | %s to %s", valid_run, valid_start, valid_end)
    logging.info("Consecutive complete calendar years (nonmissing target): %d", longest_years)
    invalid_n = sum(invalid_dates.values())
    if not all(passed for _, _, _, passed in checks):
        decision = "STOP: full DEP does not meet all three thresholds under the stated coverage interpretation. Do not start Step 4B. Refer to supervisor."
        exit_code = 2
    elif invalid_n:
        decision = "REVIEW: full DEP numerical checks pass, but invalid year/month fields require supervisor review before Step 4B."
        exit_code = 2
    else:
        decision = "HOLD: full DEP meets the three numerical thresholds under the stated interpretation. Step 4B awaits supervisor-approved water/wastewater definition; Step 4 is not yet complete."
        exit_code = 0
    checks_table = "\n".join(f"| {k} | {t} | {v} | {'PASS' if p else 'FAIL'} |" for k, t, v, p in checks)
    name_lines = "\n".join(f"- {name!r}: {n}" for name, n in sorted(dep_names.items())) or "- No actual rows with exact acronym DEP."
    # Other codes with the same nonempty exact names are reported, not reclassified.
    other_pairs = [(code, name, n) for (code, name), n in agencies.items() if code != DEP_CODE and name and name in dep_names]
    other_lines = "\n".join(f"- {code!r}, {name!r}: {n}" for code, name, n in sorted(other_pairs)) or "- None observed."
    REPORT.write_text(f"""# Stage 0 - Step 4A: Agency Audit and Full DEP

- Run at: {RUN_TIME.isoformat()}
- Raw CSV SHA-256: {raw_hash}
- Data dictionary SHA-256: {dictionary_hash}
- Records: {total}
- Step 3 authorization: student attested that supervisor authorized entry to Step 4; prior REVIEW report preserved. No retrospective numeric threshold assigned.
- Source and prerequisite checks: PASS

## Full dataset and agency identification

- Distinct exact nonempty agency acronyms: {sum(k != '' for k in all_fields[CODE])}
- Distinct exact nonempty agency names: {sum(k != '' for k in all_fields[NAME])}
- Empty agency acronym fields: {all_fields[CODE].get('', 0)}
- Empty agency name fields: {all_fields[NAME].get('', 0)}
- DEP selection: exact CSV `Agency Acronym == {DEP_CODE!r}`, documented in frozen dictionary. No inferred aliases or name-based recoding.
- Observed full DEP rows: {dep_total}
- Percent of entire dataset: {pct(dep_total, total)}
- Actual full names paired with DEP (exact raw strings):
{name_lines}
- Other codes sharing an exact nonempty DEP name (not added to DEP):
{other_lines}
- DEP distinct complaint types (nonempty): {sum(k != '' for k in complaint)}
- DEP distinct descriptors (nonempty): {sum(k != '' for k in descriptors)}

## Counting conventions

- Exactly empty parsed CSV fields are missing; other strings are unchanged. No deletion, imputation, renaming or recoding.
- Agency counts are shown by exact acronym/name pair, and separately by each field. Percentages use all {total} records.
- Dissatisfaction count uses exact labels {NEGATIVE!r}, as indicated in the frozen dictionary's Dissatisfaction Reason description. Neutral is not included in this count. No binary target is created.
- The temporal fields remain exact strings in descriptive tables. For coverage only, valid year/month pairs are interpreted as calendar months. Invalid pairs are separately reported; they are not silently repaired.
- Operational interpretation (not an explicit definition in the protocol): three years of continuous coverage means at least 36 consecutive calendar months with at least one nonmissing satisfaction response each. This is a proposed interpretation to confirm with the supervisor. Complete calendar-year runs and runs using any response are also provided. This does not evaluate the stricter Step 6 split requirement.
- Tables containing a `level` column have independent aggregation levels. Do not sum across levels. Blank dimension cells at an aggregate level mean the dimension is not grouped; at a level grouping that dimension, an empty cell is the exact missing field.
- Source hashes verified again after scanning. No source was modified.

## Full DEP temporal evidence

- Longest consecutive months with any response: {all_run} ({all_start or 'not available'} to {all_end or 'not available'})
- Longest consecutive months with nonmissing target: {valid_run} ({valid_start or 'not available'} to {valid_end or 'not available'})
- Full calendar years with nonmissing target in all twelve months: {full_years!r}
- Longest consecutive complete calendar years: {longest_years}
- Rows with invalid or missing year/month for temporal coverage: {invalid_n}

## Full DEP feasibility

| Criterion | Threshold | Observed | Result |
|---|---:|---:|---|
{checks_table}

## Water/wastewater subset

- NOT EVALUATED. No subset definition, selection, or subset-specific feasibility thresholds were computed.
- The complete complaint type/descriptor inventory is in `audit/dep_complaint_types.csv`. Propose a definition from this inventory only after the full DEP checks are reviewed; record supervisor approval before any subset calculations.

## Decision

- {decision}

## Outputs

- `audit/agency_counts.csv`
- `audit/agency_code_counts.csv`
- `audit/agency_name_counts.csv`
- `audit/dep_target_counts.csv`
- `audit/dep_by_year_month_borough.csv`
- `audit/dep_complaint_types.csv`
- `audit/dep_temporal_coverage.csv`
- `audit/dep_invalid_temporal_values.csv`
- `audit/dep_step4_checks.csv`
- `audit/{LOG.name}`
""", encoding="utf-8")
    logging.info("Created: %s", REPORT)
    logging.info("STEP 4A: %s", decision)
    return exit_code


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s | %(levelname)s | %(message)s",
                        handlers=[logging.FileHandler(LOG, encoding="utf-8"), logging.StreamHandler()])
    try:
        raise SystemExit(main())
    except Exception:
        logging.exception("STOP: agency audit failed. Do not proceed to Step 4B.")
        raise SystemExit(1)

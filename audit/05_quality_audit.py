"""Stage 0 / Step 5: exact-field quality audit. Never modifies source files."""
import csv
import hashlib
import logging
import re
import stat
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "audit"
RAW = ROOT / "data/raw/311_resolution_satisfaction_survey.csv"
DICT = ROOT / "data/metadata/311_Resolution_Satisfaction_Survey_Data_Dictionary.xlsx"
SCOPE = AUDIT / "water_wastewater_scope.md"
STAMP = datetime.now().astimezone()
LOG = AUDIT / f"quality_audit_{STAMP:%Y%m%d_%H%M%S_%f}.log"
HEADERS = ("Unique Key", "Agency Acronym", "Agency Name", "Complaint Type", "Descriptor",
           "Borough", "Resolution Description", "Survey Year", "Survey Month",
           "Satisfaction Response", "Dissatisfaction Reason")
TYPES = frozenset(("Water Maintenance", "Sewer Maintenance", "Water Conservation", "Water Quality",
                   "Waste Water Treatment Plant", "Lead", "Dry Weather Discharge"))
SCOPES = ("all", "full DEP", "water/wastewater")
NEGATIVE = ("Disagree", "Strongly Disagree")
BASE_HASHES = {
    RAW: "FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F",
    DICT: "519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552",
    SCOPE: "F0EC4B40E7ECAE7AC4BE473FF0E48639C92E85742447814453CDCF11A31B9A24",
}
PRIOR = ("snapshot_info.md", "schema_discrepancies.md", "schema_audit.csv", "target_audit_notes.md",
         "target_audit.csv", "reason_counts.csv", "agency_audit_notes.md", "dep_step4_checks.csv",
         "dep_target_counts.csv", "dep_complaint_types.csv", "water_wastewater_audit_notes.md",
         "step4_checks.csv", "water_wastewater_target_counts.csv", "water_wastewater_complaint_types.csv",
         "water_wastewater_temporal_coverage.csv")
CRITERIA = {"nonmissing satisfaction responses": 5000, "dissatisfied responses": 500,
            "consecutive calendar months with nonmissing target": 36}
# Protocol does not specify which duplicate convention triggers the 20% gate.
# Report both; if they disagree, HOLD rather than silently choose the less strict.
RARE_LIMIT = 30
DUPLICATE_LIMIT = 20
OUTPUTS = ("quality_duplicates.csv", "quality_missingness.csv", "quality_rare_categories.csv",
           "quality_category_checks.csv", "quality_scale_by_year.csv",
           "quality_resolution_descriptions.csv", "quality_resolution_candidates.csv",
           "quality_audit.md")


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def text(path):
    return path.read_text(encoding="utf-8-sig")


def table(name):
    with (AUDIT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, strict=True))


def pct(n, d):
    return round(n * 100 / d, 6) if d else ""


def exact_counts(name):
    rows = table(name)
    result = {r["raw_value"]: int(r["count"]) for r in rows}
    require(len(result) == len(rows), f"Duplicate keys in {name}")
    return result


def same_counts(observed, expected, label):
    require(Counter(observed) == Counter(expected), f"Prior counts differ: {label}")


def verify(hashes):
    for p, expected in hashes.items():
        require(sha(p) == expected, f"Source or prior report hash differs: {p.name}")
    require(not RAW.stat().st_mode & stat.S_IWRITE, "Raw CSV is not read-only.")


def prerequisites():
    hashes = dict(BASE_HASHES)
    for name in PRIOR:
        p = AUDIT / name
        hashes[p] = sha(p)
    verify(hashes)
    snap = text(AUDIT / "snapshot_info.md")
    require("- Snapshot verification: PASS" in snap, "Step 1 not PASS.")
    require("- PASS: exact column-name match and required fields present." in
            text(AUDIT / "schema_discrepancies.md"), "Step 2 not PASS.")
    r4 = text(AUDIT / "water_wastewater_audit_notes.md")
    require("- PASS: Both scopes meet all three Step 4 thresholds." in r4,
            "Step 4 not PASS. Do not proceed.")
    for p in (RAW, DICT, SCOPE):
        require(BASE_HASHES[p] in r4, f"Step 4 source mismatch: {p.name}")
    checks = table("step4_checks.csv")
    expected = {(scope, name): n for scope in SCOPES[1:] for name, n in CRITERIA.items()}
    seen = set()
    for r in checks:
        k = (r["scope"], r["criterion"])
        require(k in expected and k not in seen and r["result"] == "PASS"
                and int(r["threshold"]) == expected[k] and int(r["observed"]) >= expected[k],
                f"Invalid Step 4 check: {r}")
        seen.add(k)
    require(seen == set(expected), "Incomplete Step 4 checks.")
    schema = table("schema_audit.csv")
    require(tuple(r["column_name"] for r in schema) == HEADERS, "Schema header differs.")
    logging.info("Frozen input hashes, read-only status and Step 4 gates: PASS")
    return hashes, schema, checks


def documentation():
    wb = openpyxl.load_workbook(DICT, read_only=True, data_only=True)
    try:
        ws = wb["Column Information"]
        rows = {r[0]: r for r in ws.iter_rows(min_row=4, max_col=5, values_only=True)
                if r[0] in HEADERS}
        require(set(rows) == set(HEADERS), "Dictionary fields missing.")
        allowed = {}
        for name in ("Satisfaction Response", "Borough"):
            allowed[name] = {v.strip() for v in rows[name][2].split(",")}
        # N/A is explicitly described as a valid non-location value.
        require("N/A" in rows["Borough"][4], "Borough N/A exception not found in documentation.")
        allowed["Borough"].add("N/A")
        # Expected values and additional notes may differ in spelling.
        # Extract both literally, and flag disagreement rather than correcting it.
        reason_field = rows["Dissatisfaction Reason"]
        expected_reasons = set(re.findall(r'"([^"\n]+)"', reason_field[2]))
        note_reasons = set(re.findall(r'(?m)^\s*\d+\.\s*"([^"\n]+)"', reason_field[4]))
        require(expected_reasons and note_reasons, "Could not read documented reason values.")
        return allowed, expected_reasons, note_reasons, rows["Resolution Description"][4] or ""
    finally:
        wb.close()


class Stats:
    def __init__(self):
        self.n = 0
        self.full = Counter()
        self.no_id = Counter()
        self.fields = [Counter() for _ in HEADERS]
        self.group_n = Counter()
        self.group_missing = defaultdict(Counter)
        self.year_target = defaultdict(Counter)
        self.month_target = defaultdict(Counter)
        self.complaint = Counter()
        self.pair = Counter()

    def add(self, row, non_id):
        self.n += 1
        self.full[row] += 1
        self.no_id[non_id] += 1
        missing = []
        for i, v in enumerate(row):
            self.fields[i][v] += 1
            if v == "":
                missing.append(HEADERS[i])
        agency, name, year = row[1], row[2], row[7]
        groups = (("overall", "", "", ""), ("year", year, "", ""),
                  ("agency", "", agency, name), ("year_agency", year, agency, name))
        for g in groups:
            self.group_n[g] += 1
            self.group_missing[g].update(missing)
        self.year_target[year][row[9]] += 1
        self.month_target[(year, row[8])][row[9]] += 1
        self.complaint[row[3]] += 1
        self.pair[(row[3], row[4])] += 1


def scan():
    stats = {name: Stats() for name in SCOPES}
    # Intern repeated categorical strings to limit memory use; content is unchanged.
    with RAW.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        require(tuple(next(reader)) == HEADERS, "Raw headers differ.")
        for n, raw in enumerate(reader, 1):
            require(len(raw) == len(HEADERS), f"Wrong field count at record {n}.")
            non_id = tuple(sys.intern(v) for v in raw[1:])
            row = (raw[0],) + non_id
            stats["all"].add(row, non_id)
            if row[1] == "DEP":
                stats["full DEP"].add(row, non_id)
                if row[3] in TYPES:
                    stats["water/wastewater"].add(row, non_id)
    return stats


def crosscheck(stats, schema, checks):
    whole = stats["all"]
    for i, r in enumerate(schema):
        c = whole.fields[i]
        require((whole.n, c[""], sum(v != "" for v in c)) ==
                tuple(int(r[k]) for k in ("row_count", "missing_count", "unique_nonmissing_count")),
                f"Step 2 counts differ for {HEADERS[i]}.")
    for scope, name in zip(SCOPES, ("target_audit.csv", "dep_target_counts.csv",
                                   "water_wastewater_target_counts.csv")):
        s = stats[scope]
        same_counts(s.fields[9], exact_counts(name), name)
        require(sum(s.full.values()) == sum(s.no_id.values()) == s.n,
                f"Duplicate table totals differ: {scope}")
        for level in ("overall", "year", "agency", "year_agency"):
            require(sum(n for g, n in s.group_n.items() if g[0] == level) == s.n,
                    f"Missingness group total differs: {scope}/{level}")
    same_counts(whole.fields[10], exact_counts("reason_counts.csv"), "Step 3 reasons")
    for scope, name in (("full DEP", "dep_complaint_types.csv"),
                        ("water/wastewater", "water_wastewater_complaint_types.csv")):
        rows = table(name)
        same_counts(stats[scope].complaint,
                    {r["Complaint Type"]: int(r["count"]) for r in rows if r["level"] == "complaint_type"}, name)
        same_counts(stats[scope].pair,
                    {(r["Complaint Type"], r["Descriptor"]): int(r["count"])
                     for r in rows if r["level"] == "complaint_type_descriptor"}, name)
    for r in checks:
        s = stats[r["scope"]]
        criterion = r["criterion"]
        if criterion == "nonmissing satisfaction responses":
            observed = s.n - s.fields[9][""]
        elif criterion == "dissatisfied responses":
            observed = sum(s.fields[9][v] for v in NEGATIVE)
        else:
            months = sorted({int(y) * 12 + int(m) - 1 for (y, m), c in s.month_target.items()
                             if sum(c.values()) - c[""] > 0 and valid_year(y) and valid_month(m)})
            observed = longest_run(months)
        require(observed == int(r["observed"]), f"Step 4 observed count differs: {r}")
    monthly = table("water_wastewater_temporal_coverage.csv")
    observed = {}
    for (y, m), c in stats["water/wastewater"].month_target.items():
        require(valid_year(y) and valid_month(m), "Invalid subset year/month; investigate.")
        observed[f"{int(y):04d}-{int(m):02d}"] = (sum(c.values()), sum(c.values()) - c[""],
                                                 sum(c[v] for v in NEGATIVE))
    expected = {r["calendar_month"]: tuple(int(r[k]) for k in
                ("response_count", "nonmissing_target_count", "dissatisfied_count")) for r in monthly}
    require(all(observed.get(k, (0, 0, 0)) == v for k, v in expected.items())
            and set(observed) <= set(expected), "Subset monthly counts differ.")
    logging.info("Step 2/3/4 frequencies, duplicate margins and group totals: PASS")


def valid_year(v):
    return bool(re.fullmatch(r"[0-9]{4}", v)) and 1 <= int(v) <= 9999


def valid_month(v):
    return bool(re.fullmatch(r"[0-9]{1,2}", v)) and 1 <= int(v) <= 12


def longest_run(months):
    best = run = 0
    prev = None
    for m in sorted(set(months)):
        run = run + 1 if prev is not None and m == prev + 1 else 1
        best = max(best, run)
        prev = m
    return best


def duplicate_summary(counts, n):
    groups = sum(v > 1 for v in counts.values())
    excess = sum(v - 1 for v in counts.values() if v > 1)
    members = sum(v for v in counts.values() if v > 1)
    require(excess == n - len(counts) and members == excess + groups, "Duplicate count inconsistency.")
    return (len(counts), groups, excess, pct(excess, n), members, pct(members, n))


def candidate(v):
    if not v:
        return "empty field (listed separately)"
    if v.casefold().strip() in {"n/a", "na", "not available", "unknown", "other", "none", "not applicable"}:
        return "generic literal / placeholder candidate"
    if re.search(r"\b(?:see|refer to|consult)\s+(?:the\s+)?(?:notes?|comments?|attachments?|details?|description)\b",
                 v, re.I):
        return "reference to notes/comments/details"
    return ""


def category_status(field, v, allowed, expected_reasons, note_reasons):
    if v == "":
        return "missing"
    if field in allowed:
        return "documented" if v in allowed[field] else "outside_documented_values"
    if field == "Dissatisfaction Reason":
        if v in expected_reasons and v in note_reasons:
            return "documented_in_both_sections"
        if v in expected_reasons or v in note_reasons:
            return "documented_in_one_section_only"
        return "outside_documented_values"
    if field == "Survey Year":
        return "valid_calendar_format" if valid_year(v) else "invalid_calendar_format"
    if field == "Survey Month":
        return "valid_calendar_format" if valid_month(v) else "invalid_calendar_format"
    return "no_exhaustive_rule_in_dictionary"


def write_csv(name, fields, rows):
    p = AUDIT / name
    # Exclusive creation protects earlier outputs. Use new run folder or move prior
    # Step 5 outputs to an archive before rerunning, never change source files.
    with p.open("x", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(fields)
        w.writerows(rows)
    logging.info("Created: %s", p)


def md(v):
    return str(v).replace("|", r"\|").replace("\r", r"\r").replace("\n", r"\n")


def mdtable(headers, rows):
    return ["| " + " | ".join(headers) + " |",
            "| " + " | ".join("---" for _ in headers) + " |"] + [
            "| " + " | ".join(md(x) for x in row) + " |" for row in rows
    ]


def audit(stats, docs, hashes):
    allowed, expected_reasons, note_reasons, resolution_note = docs
    dups, missing, rare, categories, scale, resolution, candidates = [], [], [], [], [], [], []
    changes = []
    scale_alerts = []
    for scope, s in stats.items():
        for rule, counter in (("all_columns", s.full), ("excluding_Unique_Key", s.no_id)):
            dups.append((scope, rule, s.n) + duplicate_summary(counter, s.n))
        for g, n in sorted(s.group_n.items()):
            for name in HEADERS:
                k = s.group_missing[g][name]
                missing.append((scope,) + g + (name, n, k, pct(k, n)))
        for i, field in enumerate(HEADERS):
            if field == "Unique Key":
                continue  # identifier, not categorical
            for v, count in sorted(s.fields[i].items()):
                status = category_status(field, v, allowed, expected_reasons, note_reasons)
                categories.append((scope, field, v, v == "", count, status))
                if v != "" and count < RARE_LIMIT:
                    rare.append((scope, field, v, count, status))
        years = sorted(s.year_target)
        labels = sorted(set(allowed["Satisfaction Response"]) | set(s.fields[9]) | {""})
        previous = None
        for year in years:
            c = s.year_target[year]
            present = {v for v in c if v != "" and c[v] > 0}
            if previous is not None:
                for v in sorted(present - previous):
                    changes.append((scope, year, v, "appeared"))
                for v in sorted(previous - present):
                    changes.append((scope, year, v, "disappeared"))
            if not valid_year(year) or present != allowed["Satisfaction Response"]:
                scale_alerts.append((scope, year, repr(sorted(allowed["Satisfaction Response"] - present)),
                                     repr(sorted(present - allowed["Satisfaction Response"]))))
            for v in labels:
                scale.append((scope, year, v, v == "", c[v], c[v] > 0,
                              pct(c[v], sum(c.values())), v in allowed["Satisfaction Response"]))
            previous = present
        for v, n in sorted(s.fields[6].items(), key=lambda p: (-p[1], p[0])):
            flag = candidate(v)
            resolution.append((scope, v, v == "", n, pct(n, s.n), flag))
            if flag:
                candidates.append((scope, v, v == "", n, flag))

    # Integer comparison avoids rounding at the strict "greater than 20%" boundary.
    dep = [r for r in dups if r[0] == "full DEP"]
    excess_over = any(r[5] * 100 > DUPLICATE_LIMIT * r[2] for r in dep)
    member_over = any(r[7] * 100 > DUPLICATE_LIMIT * r[2] for r in dep)
    # A missing class in one year may be sampling, not an actual instrument change.
    # Treat evidence of a changed observed label set as a hold pending confirmation.
    if excess_over:
        decision = "STOP: full DEP duplicate excess exceeds 20% under at least one required comparison."
    elif member_over:
        decision = "HOLD: full DEP duplicate-member share exceeds 20%, but duplicate-excess share does not. Supervisor must resolve the counting convention."
    elif scale_alerts or changes:
        decision = "HOLD: observed satisfaction labels differ from the documented set or vary by year; scale change requires supervisor review."
    else:
        decision = "REVIEW: no numerical duplicate stop or observed label-set change; review resolution ambiguity inventory and documentation limitations before Step 6."

    write_csv(OUTPUTS[0], ("scope", "comparison", "records", "distinct_rows", "duplicate_groups",
                          "duplicate_excess", "duplicate_excess_percent", "duplicate_members",
                          "duplicate_members_percent"), dups)
    write_csv(OUTPUTS[1], ("scope", "level", "survey_year", "agency_acronym", "agency_name",
                          "column", "group_records", "missing_count", "missing_percent"), missing)
    write_csv(OUTPUTS[2], ("scope", "column", "raw_value", "count", "documentation_status"), rare)
    write_csv(OUTPUTS[3], ("scope", "column", "raw_value", "is_missing", "count", "documentation_status"), categories)
    write_csv(OUTPUTS[4], ("scope", "survey_year", "raw_value", "is_missing", "count",
                          "present", "percent_of_year", "documented_category"), scale)
    write_csv(OUTPUTS[5], ("scope", "raw_value", "is_missing", "count", "percent_of_scope", "candidate_reason"), resolution)
    write_csv(OUTPUTS[6], ("scope", "raw_value", "is_missing", "count", "candidate_reason"), candidates)
    verify(hashes)
    logging.info("Source and earlier report hashes unchanged: PASS")

    lines = ["# Stage 0 - Step 5: Quality Audit", "",
             f"- Run at: {STAMP.isoformat()}",
             f"- Raw CSV SHA-256: {hashes[RAW]}",
             f"- Data dictionary SHA-256: {hashes[DICT]}",
             f"- Approved scope SHA-256: {hashes[SCOPE]}",
             "- Previous gates and frequency tables rechecked: PASS",
             "- Raw files and prior reports unchanged: PASS", "",
             "## Counting conventions", "",
             "- Exact CSV field strings; only empty fields are missing; no record removed or recoded.",
             "- Full duplicate comparison includes all 11 fields. Second comparison excludes only Unique Key.",
             "- Duplicate excess counts records beyond the first in each exact group. Duplicate members counts all records in those groups. Both use the scope's full record count.",
             "- Protocol does not specify the duplicate denominator convention beyond DEP rows; both definitions are reported. A conflict at 20% is a HOLD, not an automatic PASS. The stop test uses full DEP, not the whole dataset or subset.",
             "- Exact equality without the ID does not establish a repeated customer or service request.",
             "- Rare: observed nonempty category with count <30 within the named scope. Identifier excluded; year/month included as audit categories.",
             "- Missingness levels are independent, not additive. Agency groups use exact acronym/name pairs.",
             "- Only documented closed categories and calendar format are checked for invalid values; fields lacking exhaustive domains are marked accordingly.",
             "- Observed annual label presence is not proof of an unchanged survey instrument. Historical instrument changes cannot be independently ruled out from this snapshot.",
             "- Resolution ambiguity candidates use a transparent text-reference/placeholder heuristic; the complete exact inventory is supplied for human review, not a judgment about individual cases.", "",
             "## Duplicate audit", ""]
    lines += mdtable(["Scope", "Comparison", "Rows", "Distinct", "Groups", "Excess", "Excess %", "Members", "Members %"], dups)
    lines += ["", "## Missingness by column and scope", ""]
    lines += mdtable(["Scope", "Column", "Rows", "Missing", "Missing %"],
                     [(r[0], r[5], r[6], r[7], r[8]) for r in missing if r[1] == "overall"])
    lines += ["", "Full year/agency/year-by-agency counts: `quality_missingness.csv`.",
              "", "## Rare and documented-category checks", ""]
    lines += mdtable(["Scope", "Rare nonempty category entries", "Outside documented or invalid format entries",
                      "Reason entries documented in only one section"],
                     [(scope, sum(r[0] == scope for r in rare),
                       sum(r[0] == scope and r[5] in ("outside_documented_values", "invalid_calendar_format") for r in categories),
                       sum(r[0] == scope and r[5] == "documented_in_one_section_only" for r in categories))
                      for scope in SCOPES])
    lines += ["", f"- Reason labels in Expected/Allowed Values only: {sorted(expected_reasons - note_reasons)!r}",
              f"- Reason labels in Additional Notes only: {sorted(note_reasons - expected_reasons)!r}",
              "- Documentation differences are not repaired.",
              "- All individual categories and frequencies are in the two CSV tables.",
              "", "## Satisfaction labels by year", ""]
    labels = sorted(allowed["Satisfaction Response"])
    rows = [(scope, year, *(c[v] for v in labels), c[""], sum(c.values()))
            for scope, s in stats.items() for year, c in sorted(s.year_target.items())]
    lines += mdtable(["Scope", "Year"] + labels + ["Missing", "Total"], rows)
    lines += ["", "Observed appearances/disappearances: " + (repr(changes) if changes else "None."),
              "Annual documented-label-set differences (scope, year, absent, additional): " +
              (repr(scale_alerts) if scale_alerts else "None."),
              "", "## Resolution Description", ""]
    lines += mdtable(["Scope", "Unique nonempty descriptions", "Missing", "Candidate values"],
                     [(scope, sum(v != "" for v in s.fields[6]), s.fields[6][""],
                       sum(r[0] == scope for r in candidates)) for scope, s in stats.items()])
    for scope, s in stats.items():
        lines += ["", f"### {scope}: top 10 nonempty descriptions", ""]
        top = sorted(((v, n) for v, n in s.fields[6].items() if v), key=lambda x: (-x[1], x[0]))[:10]
        lines += mdtable(["Exact description (repr)", "Count"], [(repr(v), n) for v, n in top])
    lines += ["", "### Candidate descriptions (exact values)", ""]
    lines += mdtable(["Scope", "Description (repr)", "Count", "Candidate rule"],
                     [(r[0], repr(r[1]), r[3], r[4]) for r in candidates])
    lines += ["", "Full exact description inventory: `quality_resolution_descriptions.csv`.",
              "", "## Decision", "", f"- {decision}",
              "- No data modified, deleted, imputed, or recoded.",
              "- Do not proceed to Step 6 until the Step 5 outputs and any stop/hold are reviewed.",
              "", "## Outputs", ""] + [f"- `audit/{name}`" for name in OUTPUTS]
    lines.append(f"- `audit/{LOG.name}`")
    with (AUDIT / OUTPUTS[-1]).open("x", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    logging.info("Created: %s", AUDIT / OUTPUTS[-1])
    for r in dups:
        logging.info("Duplicates | scope=%s | comparison=%s | rows=%s | excess=%s (%s%%) | members=%s (%s%%)",
                     r[0], r[1], r[2], r[5], r[6], r[7], r[8])
    logging.info("Observed annual label-set changes: %s | documentation-set alerts: %s", len(changes), len(scale_alerts))
    logging.info("STEP 5: %s", decision)
    return 2 if decision.startswith(("STOP:", "HOLD:")) else 0


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s",
                        handlers=[logging.FileHandler(LOG, encoding="utf-8"), logging.StreamHandler()])
    logging.info("STAGE 0 - STEP 5: DATA QUALITY AUDIT")
    try:
        require(not any((AUDIT / n).exists() for n in OUTPUTS),
                "Existing Step 5 output(s) found. Preserve them; do not overwrite.")
        hashes, schema, checks = prerequisites()
        docs = documentation()
        stats = scan()
        crosscheck(stats, schema, checks)
        verify(hashes)
        return audit(stats, docs, hashes)
    except Exception:
        logging.exception("STOP: quality audit failed. Do not proceed.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

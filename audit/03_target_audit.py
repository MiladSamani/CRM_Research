"""Stage 0 / Step 3: read-only audit of satisfaction and dissatisfaction reason."""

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
SNAPSHOT = AUDIT / "snapshot_info.md"
SCHEMA = AUDIT / "schema_audit.csv"
SCHEMA_REPORT = AUDIT / "schema_discrepancies.md"
TARGET_FILE = AUDIT / "target_audit.csv"
REASON_FILE = AUDIT / "reason_counts.csv"
CROSSTAB_FILE = AUDIT / "reason_crosstab.csv"
REPORT = AUDIT / "target_audit_notes.md"
RUN_TIME = datetime.now().astimezone()
LOG = AUDIT / f"target_audit_{RUN_TIME.strftime('%Y%m%d_%H%M%S_%f')}.log"
TARGET = "Satisfaction Response"
REASON = "Dissatisfaction Reason"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def snapshot_value(text, section, label):
    match = re.search(
        rf"(?ms)^## {re.escape(section)}\s*\n(.*?)(?=^## |\Z)", text
    )
    if match is None:
        raise RuntimeError(f"Snapshot section not found: {section}")
    field = re.search(rf"(?m)^- {re.escape(label)}: (.+)$", match.group(1))
    if field is None:
        raise RuntimeError(f"Snapshot field not found: {section} / {label}")
    return field.group(1).strip()


def verify_sources(raw_hash, dictionary_hash):
    if sha256(RAW) != raw_hash:
        raise RuntimeError("Raw CSV SHA-256 differs from Step 1.")
    if sha256(DICTIONARY) != dictionary_hash:
        raise RuntimeError("Data dictionary SHA-256 differs from Step 1.")
    if RAW.stat().st_mode & stat.S_IWRITE:
        raise RuntimeError("Raw CSV is no longer read-only.")


def read_prerequisites():
    text = SNAPSHOT.read_text(encoding="utf-8-sig")
    if snapshot_value(text, "Audit decision", "Snapshot verification") != "PASS":
        raise RuntimeError("Step 1 is not recorded as PASS.")
    raw_hash = snapshot_value(text, "Raw file information", "SHA-256").upper()
    dictionary_hash = snapshot_value(text, "Data dictionary", "SHA-256").upper()
    total = int(snapshot_value(text, "Raw file information", "Local row count"))
    verify_sources(raw_hash, dictionary_hash)
    report = SCHEMA_REPORT.read_text(encoding="utf-8-sig")
    if not re.search(r"(?m)^- PASS: exact column-name match and required fields present\.$", report):
        raise RuntimeError("Step 2 is not recorded as PASS.")
    for key, value in (("Raw CSV SHA-256", raw_hash), ("Data dictionary SHA-256", dictionary_hash)):
        if f"- {key}: {value}" not in report:
            raise RuntimeError(f"Step 2 source reference differs: {key}")
    with SCHEMA.open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    headers = [row["column_name"] for row in rows]
    if len(set(headers)) != len(headers) or not {TARGET, REASON}.issubset(headers):
        raise RuntimeError("Required fields absent or duplicate in schema audit.")
    schema = {row["column_name"]: row for row in rows}
    logging.info("Step 1 and Step 2 prerequisites: PASS")
    return raw_hash, dictionary_hash, total, headers, schema


def read_documentation():
    wb = openpyxl.load_workbook(DICTIONARY, read_only=True, data_only=True)
    try:
        ws = wb["Column Information"]
        header = next(ws.iter_rows(min_row=2, max_row=2, max_col=5, values_only=True))
        if header[:3] != ("Column Name", "Column Description", "Expected/Allowed Values"):
            raise RuntimeError(f"Unexpected dictionary header: {header!r}")
        target_rows = []
        for row in ws.iter_rows(min_row=4, max_col=5, values_only=True):
            if row[0] == TARGET:
                target_rows.append(row)
        if len(target_rows) != 1 or not isinstance(target_rows[0][2], str):
            raise RuntimeError("Target categories not uniquely documented in dictionary.")
        # Split the documented list only. Actual CSV labels are never stripped.
        allowed = [label.strip() for label in target_rows[0][2].split(",")]
        if any(not label for label in allowed) or len(allowed) != len(set(allowed)):
            raise RuntimeError(f"Ambiguous documented labels: {allowed!r}")
        return target_rows[0][1], allowed
    finally:
        wb.close()


def scan_csv(expected_headers):
    target_counts, reason_counts, pairs = Counter(), Counter(), Counter()
    with RAW.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        headers = next(reader)
        if headers != expected_headers:
            raise RuntimeError("Raw CSV headers differ from Step 2.")
        target_i, reason_i = headers.index(TARGET), headers.index(REASON)
        total = 0
        for row in reader:
            total += 1
            if len(row) != len(headers):
                raise RuntimeError(f"Wrong field count at record {total}, physical line {reader.line_num}.")
            target, reason = row[target_i], row[reason_i]
            target_counts[target] += 1
            reason_counts[reason] += 1
            pairs[(target, reason)] += 1
    return total, target_counts, reason_counts, pairs


def check_counts(counts, field, total, schema):
    row = schema[field]
    observed = (total, counts[""], sum(value != "" for value in counts))
    expected = tuple(int(row[key]) for key in (
        "row_count", "missing_count", "unique_nonmissing_count"
    ))
    if observed != expected:
        raise RuntimeError(f"Step 2 count mismatch for {field}: {observed!r} vs {expected!r}")
    if sum(counts.values()) != total:
        raise RuntimeError(f"Frequency total mismatch for {field}.")


def labels(counts):
    # Exact observed nonempty labels in lexical order, then an explicit empty row.
    return sorted(value for value in counts if value != "") + [""]


def percent(n, d):
    return round(100 * n / d, 6) if d else ""


def write_counts(path, field, counts, total, allowed=None):
    columns = ["raw_value", "is_missing", "count", "percent_of_all", "percent_of_nonmissing"]
    if allowed is not None:
        columns.append("documented_category")
    nonmissing = total - counts[""]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        for value in labels(counts):
            n = counts[value]
            record = {
                "raw_value": value,
                "is_missing": value == "",
                "count": n,
                "percent_of_all": percent(n, total),
                "percent_of_nonmissing": percent(n, nonmissing) if value != "" else "",
            }
            if allowed is not None:
                record["documented_category"] = (value in allowed) if value != "" else ""
            writer.writerow(record)
            logging.info("%s | raw_value=%r | count=%d | percent_all=%s | percent_nonmissing=%s",
                         field, value, n, record["percent_of_all"], record["percent_of_nonmissing"])


def write_crosstab(target_counts, reason_counts, pairs):
    targets, reasons = labels(target_counts), labels(reason_counts)
    # Reserve distinct names for the empty category and row/column totals.
    # All actual nonempty labels remain exactly as read from the CSV.
    reserved = set(targets) | set(reasons) | {TARGET}
    missing_label = "<EMPTY FIELD>"
    while missing_label in reserved:
        missing_label += "_"
    reserved.add(missing_label)
    total_label = "<TOTAL>"
    while total_label in reserved:
        total_label += "_"

    def display(value):
        return missing_label if value == "" else value

    with CROSSTAB_FILE.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([TARGET, *[display(r) for r in reasons], total_label])
        for target in targets:
            writer.writerow([display(target), *[pairs[(target, r)] for r in reasons], target_counts[target]])
        writer.writerow([total_label, *[reason_counts[r] for r in reasons], sum(target_counts.values())])
    return missing_label, total_label


def main():
    logging.info("STAGE 0 - STEP 3: TARGET AUDIT")
    logging.info("openpyxl=%s", openpyxl.__version__)
    raw_hash, dictionary_hash, expected_total, headers, schema = read_prerequisites()
    description, allowed = read_documentation()
    total, target_counts, reason_counts, pairs = scan_csv(headers)
    if total != expected_total or total == 0:
        raise RuntimeError(f"CSV row count {total} differs from nonempty snapshot {expected_total}.")
    check_counts(target_counts, TARGET, total, schema)
    check_counts(reason_counts, REASON, total, schema)
    for target in labels(target_counts):
        if sum(pairs[(target, r)] for r in labels(reason_counts)) != target_counts[target]:
            raise RuntimeError("Crosstab row margin mismatch.")
    for reason in labels(reason_counts):
        if sum(pairs[(t, reason)] for t in labels(target_counts)) != reason_counts[reason]:
            raise RuntimeError("Crosstab column margin mismatch.")
    logging.info("Row count, Step 2 frequencies and crosstab margins: PASS")
    verify_sources(raw_hash, dictionary_hash)
    logging.info("Source hashes unchanged after scan: PASS")

    unexpected = [value for value in labels(target_counts) if value and value not in allowed]
    absent_documented = [value for value in allowed if target_counts[value] == 0]
    nonmissing_categories = sum(value != "" for value in target_counts)
    missing = target_counts[""]
    if missing * 2 > total:
        decision = "STOP: target missing fraction exceeds 50%."
        exit_code = 2
    elif unexpected:
        decision = "REVIEW: observed target labels outside the dictionary require interpretability review. Do not advance."
        exit_code = 2
    elif nonmissing_categories < 2:
        decision = "REVIEW: fewer than two observed nonmissing target categories. Do not advance."
        exit_code = 2
    else:
        decision = "REVIEW: descriptive audit complete; no observed undocumented target labels or missingness stop. Minimum sufficient class frequency is undefined in the protocol; supervisor approval is required before Step 4."
        exit_code = 0

    write_counts(TARGET_FILE, TARGET, target_counts, total, allowed)
    write_counts(REASON_FILE, REASON, reason_counts, total)
    missing_label, total_label = write_crosstab(target_counts, reason_counts, pairs)
    REPORT.write_text(f"""# Stage 0 - Step 3: Target Audit

- Run at: {RUN_TIME.isoformat()}
- Raw CSV SHA-256: {raw_hash}
- Data dictionary SHA-256: {dictionary_hash}
- Records: {total}
- Target missing count: {missing}
- Target missing percent: {percent(missing, total)}
- Target nonmissing count: {total - missing}
- Distinct observed nonmissing target labels: {nonmissing_categories}
- Distinct observed nonmissing reason labels: {sum(value != '' for value in reason_counts)}
- Reason missing count: {reason_counts['']}
- Source and Step 2 integrity checks: PASS
- Crosstab margins checked against both frequency tables: PASS

## Official documentation and ordering

- Source: frozen data dictionary, `Column Information`, `{TARGET}` row.
- Documented question: {description}
- Documented labels, in the order listed by the dictionary: {allowed!r}
- Interpretation: the document lists these labels but does not assign numeric ranks. The natural ordinal direction from stronger agreement to stronger disagreement is an interpretation based on the wording and documented list order, not an official numeric coding. No numeric scale was assigned.
- Observed labels not listed in the dictionary (exact strings): {unexpected!r}
- Documented labels absent from the observed CSV: {absent_documented!r}

## Counting conventions

- Missing means an exactly empty parsed CSV field, as in Step 2. No case, spelling, or whitespace normalization was used.
- Both frequency files show exact raw strings and an explicit empty category even when its count is zero. `is_missing=True` distinguishes this category.
- `percent_of_all` uses all records as denominator. `percent_of_nonmissing` uses nonempty records for that field and is blank for the empty category (or an undefined denominator). Percentages are rounded to six decimal places.
- Crosstab cells contain counts only; `{missing_label}` represents the empty category, `{total_label}` represents margins. Nonempty labels remain unchanged.
- No inference about the relationship between target and reasons is made here.
- No data were removed, imputed, recoded, or modified. Inputs were reverified after scanning.

## Decision

- At least two observed nonmissing categories: {nonmissing_categories >= 2}
- Target missingness above 50%: {missing * 2 > total}
- All observed nonempty labels documented: {not unexpected}
- Sufficient class frequency: pending; protocol specifies no numeric minimum for Step 3.
- {decision}

## Outputs

- `audit/{TARGET_FILE.name}`
- `audit/{REASON_FILE.name}`
- `audit/{CROSSTAB_FILE.name}`
- `audit/{LOG.name}`
""", encoding="utf-8")
    for path in (TARGET_FILE, REASON_FILE, CROSSTAB_FILE, REPORT):
        logging.info("Created: %s", path)
    logging.info("STEP 3: %s", decision)
    return exit_code


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[logging.FileHandler(LOG, encoding="utf-8"), logging.StreamHandler()],
    )
    try:
        raise SystemExit(main())
    except Exception:
        logging.exception("STOP: target audit failed.")
        raise SystemExit(1)

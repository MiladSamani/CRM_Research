"""Stage 0 / Step 2: read-only schema audit of the frozen survey snapshot."""

import csv
import hashlib
import logging
import re
import stat
from datetime import datetime
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "audit"
RAW = ROOT / "data/raw/311_resolution_satisfaction_survey.csv"
DICTIONARY = ROOT / "data/metadata/311_Resolution_Satisfaction_Survey_Data_Dictionary.xlsx"
SNAPSHOT = AUDIT / "snapshot_info.md"
SCHEMA = AUDIT / "schema_audit.csv"
REPORT = AUDIT / "schema_discrepancies.md"
RUN_TIME = datetime.now().astimezone()
LOG = AUDIT / f"schema_audit_{RUN_TIME.strftime('%Y%m%d_%H%M%S_%f')}.log"

TARGET = "Satisfaction Response"
AGENCY_FIELDS = ("Agency Acronym", "Agency Name")


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def snapshot_value(text, section, label):
    pattern = rf"(?ms)^## {re.escape(section)}\s*\n(.*?)(?=^## |\Z)"
    match = re.search(pattern, text)
    if not match:
        raise ValueError(f"Snapshot section not found: {section}")
    value = re.search(rf"(?m)^- {re.escape(label)}: (.+)$", match.group(1))
    if not value:
        raise ValueError(f"Snapshot field not found: {section} / {label}")
    return value.group(1).strip()


def verify_snapshot():
    text = SNAPSHOT.read_text(encoding="utf-8-sig")
    raw_hash = snapshot_value(text, "Raw file information", "SHA-256").upper()
    dict_hash = snapshot_value(text, "Data dictionary", "SHA-256").upper()
    expected_rows = int(snapshot_value(text, "Raw file information", "Local row count"))
    if snapshot_value(text, "Audit decision", "Snapshot verification") != "PASS":
        raise RuntimeError("Step 1 is not recorded as PASS.")
    if sha256(RAW) != raw_hash:
        raise RuntimeError("Raw CSV SHA-256 differs from Step 1.")
    if sha256(DICTIONARY) != dict_hash:
        raise RuntimeError("Data dictionary SHA-256 differs from Step 1.")
    if RAW.stat().st_mode & stat.S_IWRITE:
        raise RuntimeError("Raw CSV is no longer read-only.")
    logging.info("Snapshot integrity and raw read-only status: PASS")
    return raw_hash, dict_hash, expected_rows


def read_dictionary():
    wb = openpyxl.load_workbook(DICTIONARY, read_only=True, data_only=True)
    try:
        ws = wb["Column Information"]
        header = next(ws.iter_rows(min_row=2, max_row=2, max_col=5, values_only=True))
        if header[:2] != ("Column Name", "Column Description"):
            raise RuntimeError(f"Unexpected dictionary header: {header!r}")
        entries = []
        for row_number, row in enumerate(
            ws.iter_rows(min_row=4, max_col=5, values_only=True), start=4
        ):
            name = row[0]
            if name is None or name == "":
                continue
            if not isinstance(name, str):
                raise RuntimeError(f"Non-text dictionary name at row {row_number}: {name!r}")
            entries.append((name, row[1]))
        if not entries:
            raise RuntimeError("No column entries found in the dictionary.")
        names = [name for name, _ in entries]
        if len(set(names)) != len(names):
            raise RuntimeError("Duplicate column names in the dictionary.")
        return names, dict(entries)
    finally:
        wb.close()


def scan_csv():
    # Count exact field strings; no case-folding, stripping, or numeric coercion.
    # An empty field (including a quoted empty string) is the missing-value rule.
    # Literal N/A and whitespace-only strings are counted separately, not erased.
    with RAW.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        names = next(reader)
        if not names or len(set(names)) != len(names):
            raise RuntimeError(f"Missing or duplicate CSV header names: {names!r}")
        n = len(names)
        missing = [0] * n
        whitespace = [0] * n
        literal_na = [0] * n
        unique = [set() for _ in names]
        total = 0
        for row in reader:
            total += 1
            if len(row) != n:
                raise RuntimeError(
                    f"CSV record {total} (physical line {reader.line_num}) "
                    f"has {len(row)} fields; expected {n}."
                )
            for i, value in enumerate(row):
                if value == "":
                    missing[i] += 1
                else:
                    unique[i].add(value)
                    if value.isspace():
                        whitespace[i] += 1
                    if value == "N/A":
                        literal_na[i] += 1
    counts = []
    for i, name in enumerate(names):
        counts.append({
            "column_name": name,
            "missing_count": missing[i],
            "missing_percent": round(100 * missing[i] / total, 6) if total else None,
            "unique_nonmissing_count": len(unique[i]),
            "unique_including_missing_count": len(unique[i]) + int(missing[i] > 0),
            "whitespace_only_count": whitespace[i],
            "literal_NA_count": literal_na[i],
        })
    return names, total, counts


def infer_types(names, total):
    # Only for reporting pandas' inferred dtype, not for modifying the snapshot.
    # Do not let pandas' default NA tokens classify literal 'N/A' as missing.
    df = pd.read_csv(
        RAW, encoding="utf-8-sig", keep_default_na=False, na_values=[""],
        skip_blank_lines=False, low_memory=False, on_bad_lines="error",
    )
    if df.shape != (total, len(names)) or list(df.columns) != names:
        raise RuntimeError("Pandas and CSV reader disagree on the dataset structure.")
    return {name: str(df[name].dtype) for name in names}


def display_names(names):
    return ", ".join(f"`{name}`" for name in names) if names else "None"


def main():
    logging.info("STAGE 0 - STEP 2: SCHEMA AUDIT")
    logging.info("pandas=%s | openpyxl=%s", pd.__version__, openpyxl.__version__)
    raw_hash, dict_hash, expected_rows = verify_snapshot()
    documented, descriptions = read_dictionary()
    names, total, counts = scan_csv()
    if total != expected_rows:
        raise RuntimeError(f"Row count {total} differs from snapshot {expected_rows}.")
    logging.info("CSV rows: %d | CSV columns: %d | Dictionary columns: %d",
                 total, len(names), len(documented))
    types = infer_types(names, total)
    missing_from_csv = [name for name in documented if name not in names]
    extra_in_csv = [name for name in names if name not in documented]
    name_match = not missing_from_csv and not extra_in_csv
    order_match = names == documented
    target_present = TARGET in names
    agency_present = any(name in names for name in AGENCY_FIELDS)

    records = []
    for item in counts:
        name = item["column_name"]
        records.append({
            "column_name": name,
            "pandas_dtype": types[name],
            "row_count": total,
            **{k: v for k, v in item.items() if k != "column_name"},
            "in_data_dictionary": name in documented,
        })
    audit_table = pd.DataFrame(records)
    notes = []
    if descriptions.get("Survey Month") and descriptions.get("Survey Month") == descriptions.get("Survey Year"):
        notes.append("The dictionary gives Survey Month the same description as Survey Year; the description refers to a year. No correction was made.")
    notes.append("Protocol identifiers `complaint_type`, `descriptor`, and `resolution_description` correspond to the observed headers `Complaint Type`, `Descriptor`, and `Resolution Description` when present. Headers were not renamed.")
    if not target_present or not agency_present:
        decision = "STOP: required satisfaction or agency field absent."
    elif not name_match:
        decision = "REVIEW: column-name acceptance criterion not met. Do not advance before supervisor review."
    else:
        decision = "PASS: exact column-name match and required fields present."

    # Verify both inputs again after the read-only audit, before writing outputs.
    if sha256(RAW) != raw_hash or sha256(DICTIONARY) != dict_hash:
        raise RuntimeError("A source file changed during the audit.")
    if RAW.stat().st_mode & stat.S_IWRITE:
        raise RuntimeError("Raw CSV is no longer read-only.")
    logging.info("Source hashes unchanged after audit: PASS")

    report_text = f"""# Stage 0 - Step 2: Schema Audit

- Run at: {RUN_TIME.isoformat()}
- Raw CSV SHA-256: {raw_hash}
- Data dictionary SHA-256: {dict_hash}
- CSV records (excluding header): {total}
- CSV column count: {len(names)}
- Data dictionary column count: {len(documented)}
- pandas version: {pd.__version__}
- openpyxl version: {openpyxl.__version__}

## Schema discrepancies

- CSV headers (in order): {display_names(names)}
- Dictionary headers (in order): {display_names(documented)}
- In dictionary but absent from CSV: {display_names(missing_from_csv)}
- In CSV but absent from dictionary: {display_names(extra_in_csv)}
- Exact column-name set match: {name_match}
- Exact column order match: {order_match}
- Satisfaction Response present: {target_present}
- Agency Acronym present: {AGENCY_FIELDS[0] in names}
- Agency Name present: {AGENCY_FIELDS[1] in names}

## Documentation observations

""" + "\n".join(f"- {note}" for note in notes) + f"""

## Counting conventions

- Missing: a CSV field with exactly zero characters after CSV parsing (quoted or unquoted empty field).
- Literal `N/A` and whitespace-only nonempty values are not classified as missing; separate counts are reported. This is an operational audit convention, not a judgment that every nonempty value is valid.
- Unique counts use exact nonempty field strings, without case, whitespace, or numeric normalization. The inclusive count adds one if any empty field exists.
- Missing percentages use all {total} CSV records as the denominator (rounded to six decimal places).
- `pandas_dtype` is an inferred read-time type with only empty strings recognized as NA; it is not an official or assigned data type.
- No records were changed, deleted, imputed, or recoded. Both input hashes were reverified.

## Decision

- {decision}
- Detailed counts: `audit/schema_audit.csv`
- Run log: `audit/{LOG.name}`
"""
    audit_table.to_csv(SCHEMA, index=False, encoding="utf-8-sig")
    REPORT.write_text(report_text, encoding="utf-8")
    logging.info("\n%s", audit_table.to_string(index=False))
    logging.info("In dictionary but not CSV: %r", missing_from_csv)
    logging.info("In CSV but not dictionary: %r", extra_in_csv)
    logging.info("Exact column order match: %s", order_match)
    logging.info("Created: %s", SCHEMA)
    logging.info("Created: %s", REPORT)
    logging.info("STEP 2: %s", decision)
    if not target_present or not agency_present:
        return 1
    if not name_match:
        return 2
    return 0


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[logging.FileHandler(LOG, encoding="utf-8"), logging.StreamHandler()],
    )
    try:
        raise SystemExit(main())
    except Exception:
        logging.exception("STOP: schema audit could not be completed.")
        raise SystemExit(1)

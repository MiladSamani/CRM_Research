import csv
import hashlib
import json
import stat
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen


# ==================================================
# 1. Project configuration
# ==================================================

ROOT = Path(__file__).resolve().parents[1]

RAW_FILE = ROOT / "data/raw/311_resolution_satisfaction_survey.csv"

DICTIONARY = (
    ROOT / "data/metadata/"
    "311_Resolution_Satisfaction_Survey_Data_Dictionary.xlsx"
)

AUDIT_DIR = ROOT / "audit"
REPORT = AUDIT_DIR / "snapshot_info.md"

DATASET_ID = "5ijn-vbdv"

SOURCE_PAGE = (
    "https://data.cityofnewyork.us/City-Government/"
    "311-Resolution-Satisfaction-Survey/5ijn-vbdv"
)

COUNT_API = (
    "https://data.cityofnewyork.us/resource/"
    "5ijn-vbdv.json?$select=count%28%2A%29"
)

# Baseline from the initial terminal verification
EXPECTED_SHA256 = (
    "FB88A55F72B182B1A80CC912B47E6B401"
    "1DE03511F2EA4C8036B317F795CB79F"
)

EXPECTED_ROWS = 588662

RUN_TIME = datetime.now().astimezone()

LOG_FILE = AUDIT_DIR / (
    f"snapshot_{RUN_TIME.strftime('%Y%m%d_%H%M%S_%f')}.log"
)


# ==================================================
# 2. Helper functions
# ==================================================

def log(message):
    print(message)

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(
            f"{datetime.now().astimezone().isoformat()} "
            f"| {message}\n"
        )


def calculate_sha256(path):
    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest().upper()


def count_csv_rows(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        next(reader)

        return sum(1 for _ in reader)


def required_input(prompt):
    value = input(prompt).strip()

    if not value:
        raise ValueError("Required metadata is missing.")

    return value


# ==================================================
# 3. Snapshot verification
# ==================================================

def main():

    log("STAGE 0 - STEP 1: DATA SNAPSHOT")

    if not RAW_FILE.is_file():
        raise FileNotFoundError("Raw CSV file not found.")

    if not DICTIONARY.is_file():
        raise FileNotFoundError("Data dictionary not found.")

    log("Required files found.")

    file_size = RAW_FILE.stat().st_size
    file_hash = calculate_sha256(RAW_FILE)
    local_rows = count_csv_rows(RAW_FILE)

    log(f"File size: {file_size} bytes")
    log(f"SHA-256: {file_hash}")
    log(f"Local CSV rows: {local_rows}")

    if file_hash != EXPECTED_SHA256:
        raise RuntimeError("Raw file hash mismatch.")

    if local_rows != EXPECTED_ROWS:
        raise RuntimeError("Baseline row count mismatch.")

    log("Baseline integrity verification: PASS")

    # Preserve the original snapshot report on later runs
    if REPORT.exists():

        if RAW_FILE.stat().st_mode & stat.S_IWRITE:
            raise RuntimeError("Raw file is not read-only.")

        log("Existing snapshot report preserved.")
        log("Snapshot integrity verification: PASS")
        return

    # Verify the exact count against the official API
    with urlopen(COUNT_API, timeout=60) as response:
        official_response = json.load(response)

    official_rows = int(official_response[0]["count"])
    count_checked_at = datetime.now().astimezone().isoformat()

    log(f"Official API rows: {official_rows}")

    if local_rows != official_rows:
        raise RuntimeError(
            "Local and official row counts do not match."
        )

    log("Official row count verification: PASS")

    # Record source metadata
    download_date = required_input(
        "Actual download date (YYYY-MM-DD): "
    )

    download_url = required_input(
        "Actual download URL: "
    )

    last_updated = required_input(
        "Data Last Updated on official page: "
    )

    displayed_rows = required_input(
        "Row count displayed on official page: "
    )

    page_count = displayed_rows.replace(",", "").replace(" ", "")

    if page_count.isdigit():
        if int(page_count) != local_rows:
            raise RuntimeError("Official page row count mismatch.")

    # Make the raw CSV read-only without changing its contents
    RAW_FILE.chmod(stat.S_IREAD)

    if RAW_FILE.stat().st_mode & stat.S_IWRITE:
        raise RuntimeError("Read-only verification failed.")

    if calculate_sha256(RAW_FILE) != file_hash:
        raise RuntimeError("Hash changed after setting read-only.")

    log("Raw CSV is read-only.")
    log("SHA-256 remains unchanged.")

    # Generate the snapshot report
    report_text = f"""# Stage 0 - Step 1: Data Snapshot

## Source information

- Dataset: 311 Resolution Satisfaction Survey
- Dataset ID: {DATASET_ID}
- Source page: {SOURCE_PAGE}
- Download URL: {download_url}
- Download date: {download_date}
- Data last updated: {last_updated}
- Snapshot recorded at: {RUN_TIME.isoformat()}

## Raw file information

- File: {RAW_FILE.relative_to(ROOT).as_posix()}
- File size: {file_size} bytes
- SHA-256: {file_hash}
- Local row count: {local_rows}
- Raw file status: Read-only

## Official row count verification

- Official page displayed count: {displayed_rows}
- Official API: {COUNT_API}
- API checked at: {count_checked_at}
- Official exact row count: {official_rows}
- Row count difference: {local_rows - official_rows}
- Verification: PASS

## Data dictionary

- File: {DICTIONARY.relative_to(ROOT).as_posix()}
- File size: {DICTIONARY.stat().st_size} bytes
- SHA-256: {calculate_sha256(DICTIONARY)}

## Audit decision

- Baseline integrity: PASS
- Official exact row count comparison: PASS
- Raw file protection: PASS
- Snapshot verification: PASS

No data records were modified, removed, or imputed.
"""

    REPORT.write_text(report_text, encoding="utf-8")

    log(f"Report created: {REPORT}")
    log("STEP 1: SNAPSHOT VERIFICATION PASSED")


# ==================================================
# 4. Execute audit
# ==================================================

if __name__ == "__main__":
    try:
        main()

    except Exception as error:
        log(f"STOP: {error}")
        raise SystemExit(1)

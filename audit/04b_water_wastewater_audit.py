"""Stage 0 / Step 4B. Run only after supervisor approval of the frozen scope.

python audit/04b_water_wastewater_audit.py
No source files or previous reports are modified. No subset records are exported.
Uses only the Python standard library.
"""

import csv
import hashlib
import json
import logging
import re
import stat
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'audit'
RAW = ROOT / 'data/raw/311_resolution_satisfaction_survey.csv'
DICTIONARY = ROOT / 'data/metadata/311_Resolution_Satisfaction_Survey_Data_Dictionary.xlsx'
SCOPE = AUDIT / 'water_wastewater_scope.md'
RUN_TIME = datetime.now().astimezone()
STAMP = RUN_TIME.strftime('%Y%m%d_%H%M%S_%f')
LOG = AUDIT / f'water_wastewater_audit_{STAMP}.log'
REPORT = AUDIT / 'water_wastewater_audit_notes.md'

CODE = 'Agency Acronym'
TARGET = 'Satisfaction Response'
YEAR = 'Survey Year'
MONTH = 'Survey Month'
BOROUGH = 'Borough'
TYPE = 'Complaint Type'
DESC = 'Descriptor'
FIELDS = (CODE, TARGET, YEAR, MONTH, BOROUGH, TYPE, DESC)
LABELS = ('Strongly Agree', 'Agree', 'Neutral', 'Disagree', 'Strongly Disagree')
NEGATIVE = ('Disagree', 'Strongly Disagree')
TYPES = (
    'Water Maintenance', 'Sewer Maintenance', 'Water Conservation',
    'Water Quality', 'Waste Water Treatment Plant', 'Lead',
    'Dry Weather Discharge',
)
CRITERIA = (
    ('nonmissing satisfaction responses', 5000),
    ('dissatisfied responses', 500),
    ('consecutive calendar months with nonmissing target', 36),
)
EXPECTED_SCOPE = {
    'scope_version': '1.0',
    'approval_status': 'student_reported_supervisor_approved',
    'approval_reported_on': '2026-11-27',
    'agency_acronym': 'DEP',
    'complaint_types': list(TYPES),
    'descriptor_rule': 'all',
    'missing_rule': 'exact_empty_field',
    'dissatisfaction_labels': list(NEGATIVE),
    'min_nonmissing': CRITERIA[0][1],
    'min_dissatisfied': CRITERIA[1][1],
    'min_consecutive_months': CRITERIA[2][1],
    'monthly_coverage_rule': 'at_least_one_nonmissing_target',
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest().upper()


def read_text(path):
    return path.read_text(encoding='utf-8-sig')


def read_table(name):
    with (AUDIT / name).open('r', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, strict=True))


def snapshot_value(text, section, label):
    match = re.search(rf'(?ms)^## {re.escape(section)}\s*\n(.*?)(?=^## |\Z)', text)
    require(match is not None, f'Snapshot section not found: {section}')
    value = re.search(rf'(?m)^- {re.escape(label)}: (.+)$', match.group(1))
    require(value is not None, f'Snapshot value not found: {section} / {label}')
    return value.group(1).strip()


def verify_inputs(hashes):
    for path, digest in hashes.items():
        require(sha256(path) == digest, f'Input SHA-256 mismatch: {path.name}')
    require(not (RAW.stat().st_mode & stat.S_IWRITE), 'Raw CSV is not read-only.')


def unique_counts(rows, key, label):
    result = {}
    for row in rows:
        k = key(row)
        require(k not in result, f'Duplicate key in {label}: {k!r}')
        n = int(row['count'])
        require(n >= 0, f'Negative count in {label}.')
        result[k] = n
    return result


def prerequisites():
    # Verify and log the approved scope BEFORE any new subset data scan.
    scope_hash = sha256(SCOPE)
    blocks = re.findall(r'(?ms)^```json\s*\n(.*?)^```\s*$', read_text(SCOPE))
    require(len(blocks) == 1, 'Expected exactly one JSON configuration in approved scope.')
    require(json.loads(blocks[0]) == EXPECTED_SCOPE, 'Scope differs from approved v1.0 configuration. Stop for supervisor review.')
    logging.info('Approved scope recorded before scan: %s | SHA-256=%s', SCOPE.name, scope_hash)
    logging.info('Approval basis: student-reported supervisor authorization; not independently verified.')
    for item in TYPES:
        logging.info('Approved exact Complaint Type: %r', item)

    snapshot = read_text(AUDIT / 'snapshot_info.md')
    require(snapshot_value(snapshot, 'Audit decision', 'Snapshot verification') == 'PASS', 'Step 1 not PASS.')
    raw_hash = snapshot_value(snapshot, 'Raw file information', 'SHA-256').upper()
    dict_hash = snapshot_value(snapshot, 'Data dictionary', 'SHA-256').upper()
    total = int(snapshot_value(snapshot, 'Raw file information', 'Local row count'))
    hashes = {RAW: raw_hash, DICTIONARY: dict_hash, SCOPE: scope_hash}
    verify_inputs(hashes)

    prior_files = ('snapshot_info.md', 'schema_discrepancies.md', 'schema_audit.csv',
                   'target_audit_notes.md', 'target_audit.csv', 'agency_audit_notes.md',
                   'dep_step4_checks.csv', 'dep_target_counts.csv', 'dep_complaint_types.csv',
                   'dep_temporal_coverage.csv')
    for name in prior_files:
        p = AUDIT / name
        hashes[p] = sha256(p)
    for name in ('schema_discrepancies.md', 'target_audit_notes.md', 'agency_audit_notes.md'):
        report = read_text(AUDIT / name)
        require(f'- Raw CSV SHA-256: {raw_hash}' in report and f'- Data dictionary SHA-256: {dict_hash}' in report,
                f'Prior report references a different snapshot: {name}')
    require('- PASS: exact column-name match and required fields present.' in read_text(AUDIT / 'schema_discrepancies.md'), 'Step 2 not PASS.')
    target_report = read_text(AUDIT / 'target_audit_notes.md')
    for evidence in ('- At least two observed nonmissing categories: True', '- Target missingness above 50%: False',
                     '- All observed nonempty labels documented: True'):
        require(evidence in target_report, f'Step 3 evidence missing: {evidence}')
    agency_report = read_text(AUDIT / 'agency_audit_notes.md')
    require('- HOLD: full DEP meets the three numerical thresholds under the stated interpretation.' in agency_report,
            'Step 4A has not recorded a passing full DEP decision. Do not scan subset.')
    require('supervisor authorized entry to Step 4' in agency_report, 'Step 3 authorization not documented.')
    require('- Rows with invalid or missing year/month for temporal coverage: 0' in agency_report, 'Step 4A temporal issue unresolved.')
    checks = read_table('dep_step4_checks.csv')
    require(len(checks) == len(CRITERIA), 'Unexpected Step 4A check count.')
    prior_checks = {}
    for row in checks:
        k = row['criterion']
        require(row['scope'] == 'full DEP' and k not in prior_checks and row['result'] == 'PASS', 'Step 4A check not PASS or inconsistent.')
        prior_checks[k] = (int(row['threshold']), int(row['observed']))
    for criterion, threshold in CRITERIA:
        require(criterion in prior_checks and prior_checks[criterion][0] == threshold and prior_checks[criterion][1] >= threshold,
                f'Step 4A threshold not satisfied: {criterion}')
    schema = read_table('schema_audit.csv')
    headers = [r['column_name'] for r in schema]
    require(len(set(headers)) == len(headers) and set(FIELDS).issubset(headers), 'Required schema fields missing or duplicate.')
    require(all(int(r['row_count']) == total for r in schema), 'Step 2 row count differs from snapshot.')
    whole_target = unique_counts(read_table('target_audit.csv'), lambda r: r['raw_value'], 'Step 3 target')
    dep_target = unique_counts(read_table('dep_target_counts.csv'), lambda r: r['raw_value'], 'Step 4A target')
    require(set(whole_target) == set(LABELS) | {''} and set(dep_target) == set(whole_target), 'Prior target categories differ from documented labels.')
    require(sum(whole_target.values()) == total, 'Step 3 total differs from snapshot.')
    inventory = read_table('dep_complaint_types.csv')
    type_counts = unique_counts((r for r in inventory if r['level'] == 'complaint_type'), lambda r: r[TYPE], 'Step 4A complaint types')
    pair_counts = unique_counts((r for r in inventory if r['level'] == 'complaint_type_descriptor'), lambda r: (r[TYPE], r[DESC]), 'Step 4A complaint/descriptor pairs')
    require(set(TYPES).issubset(type_counts), 'An approved complaint type was absent from the Step 4A inventory.')
    monthly = {}
    for r in read_table('dep_temporal_coverage.csv'):
        key = r['calendar_month']
        require(key not in monthly, 'Duplicate Step 4A month.')
        monthly[key] = tuple(int(r[k]) for k in ('response_count', 'nonmissing_target_count', 'dissatisfied_count'))
    logging.info('Snapshot, prior reports and Step 4A passing thresholds: PASS')
    return hashes, total, headers, whole_target, dep_target, type_counts, pair_counts, monthly, prior_checks


def month_index(year, month):
    if not re.fullmatch(r'[0-9]{4}', year) or not re.fullmatch(r'[0-9]{1,2}', month):
        return None
    y, m = int(year), int(month)
    return y * 12 + m - 1 if 1 <= y <= 9999 and 1 <= m <= 12 else None


def month_label(i):
    year, m = divmod(i, 12)
    return f'{year:04d}-{m + 1:02d}'


def longest_run(indices):
    best = length = 0
    start = end = best_start = best_end = previous = None
    for i in sorted(set(indices)):
        if previous is None or i != previous + 1:
            start, length = i, 0
        length += 1
        end = i
        if length > best:
            best, best_start, best_end = length, start, end
        previous = i
    return best, month_label(best_start) if best else '', month_label(best_end) if best else ''


class Counts:
    def __init__(self):
        self.target = Counter()
        self.types = Counter()
        self.pairs = Counter()
        self.ymb = Counter()
        self.monthly = Counter()
        self.nonmissing = Counter()
        self.negative = Counter()
        self.invalid = Counter()

    def add(self, target, year, month, borough, ctype, desc):
        self.target[target] += 1
        self.types[ctype] += 1
        self.pairs[(ctype, desc)] += 1
        self.ymb[(year, month, borough)] += 1
        i = month_index(year, month)
        if i is None:
            self.invalid[(year, month)] += 1
            return
        self.monthly[i] += 1
        if target != '':
            self.nonmissing[i] += 1
        if target in NEGATIVE:
            self.negative[i] += 1

    @property
    def total(self):
        return sum(self.target.values())

    @property
    def valid(self):
        return self.total - self.target['']

    @property
    def dissatisfied(self):
        return sum(self.target[label] for label in NEGATIVE)

    def results(self):
        values = (self.valid, self.dissatisfied, longest_run(self.nonmissing)[0])
        return [(name, threshold, observed, 'PASS' if observed >= threshold else 'FAIL')
                for (name, threshold), observed in zip(CRITERIA, values)]

    def month_rows(self, span):
        return [(month_label(i), self.monthly[i], self.nonmissing[i], self.negative[i]) for i in span]

    def check_totals(self):
        require(sum(self.types.values()) == sum(self.pairs.values()) == sum(self.ymb.values()) == self.total, 'Group totals do not reconcile.')
        require(sum(self.monthly.values()) + sum(self.invalid.values()) == self.total, 'Temporal totals do not reconcile.')
        require(not self.invalid, 'Invalid or missing time values require supervisor review; do not silently repair.')
        require(sum(self.nonmissing.values()) == self.valid and sum(self.negative.values()) == self.dissatisfied, 'Target totals do not reconcile with month counts.')


def scan(headers):
    whole = Counter()
    full, subset = Counts(), Counts()
    total = 0
    with RAW.open('r', encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, strict=True)
        require(next(reader) == headers, 'Raw headers differ from Step 2.')
        positions = [headers.index(k) for k in FIELDS]
        for row in reader:
            total += 1
            require(len(row) == len(headers), f'Wrong field count at record {total}.')
            code, target, year, month, borough, ctype, desc = (row[i] for i in positions)
            whole[target] += 1
            if code != 'DEP':
                continue
            full.add(target, year, month, borough, ctype, desc)
            if ctype in TYPES:
                subset.add(target, year, month, borough, ctype, desc)
    return total, whole, full, subset


def pct(n, d):
    return round(100 * n / d, 6) if d else ''


def write_csv(name, header, rows):
    path = AUDIT / name
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    logging.info('Created: %s', path)


def main():
    logging.info('STAGE 0 - STEP 4B: APPROVED WATER/WASTEWATER AUDIT')
    (hashes, expected_total, headers, expected_whole, expected_dep, expected_types,
     expected_pairs, expected_monthly, prior_checks) = prerequisites()
    total, whole, full, subset = scan(headers)
    require(total == expected_total and whole == Counter(expected_whole), 'Snapshot/Step 3 totals differ.')
    require(full.target == Counter(expected_dep) and full.types == Counter(expected_types) and full.pairs == Counter(expected_pairs), 'Full DEP counts differ from Step 4A.')
    full.check_totals()
    subset.check_totals()
    require(full.monthly, 'No full DEP calendar months.')
    span = range(min(full.monthly), max(full.monthly) + 1)
    require({r[0]: tuple(r[1:]) for r in full.month_rows(span)} == expected_monthly, 'Full DEP monthly counts differ from Step 4A.')
    require(all(prior_checks[name] == (threshold, observed) and result == 'PASS' for name, threshold, observed, result in full.results()), 'Full DEP threshold results differ from Step 4A.')
    require(subset.types == Counter({k: full.types[k] for k in TYPES}), 'Subset category counts do not reconcile with full DEP inventory.')
    require(subset.pairs == Counter({k: v for k, v in full.pairs.items() if k[0] in TYPES}), 'Subset descriptor counts do not reconcile with full DEP inventory.')
    require(set(subset.target).issubset(set(LABELS) | {''}), 'Unexpected satisfaction labels in subset.')
    verify_inputs(hashes)
    logging.info('Input hashes, prior counts, group totals and source integrity: PASS')

    results = [('full DEP', *r) for r in full.results()] + [('water/wastewater', *r) for r in subset.results()]
    decision = 'PASS' if all(r[-1] == 'PASS' for r in results) else 'STOP / NO-GO'
    for scope, name, threshold, observed, result in results:
        logging.info('%s | %s | threshold=%s | observed=%s | %s', scope, name, threshold, observed, result)
    logging.info('Subset responses: %d | missing satisfaction: %d | share of DEP: %s%%', subset.total, subset.target[''], pct(subset.total, full.total))
    for label in (*LABELS, ''):
        logging.info('Subset target | raw_value=%r | count=%d', label, subset.target[label])

    write_csv('step4_checks.csv', ['scope', 'criterion', 'threshold', 'observed', 'result'], results)
    write_csv('water_wastewater_target_counts.csv', ['raw_value', 'is_missing', 'count', 'percent_of_subset', 'percent_of_nonmissing'],
              [(label, label == '', subset.target[label], pct(subset.target[label], subset.total),
                pct(subset.target[label], subset.valid) if label else '') for label in (*LABELS, '')])
    write_csv('water_wastewater_complaint_types.csv', ['level', TYPE, DESC, 'count', 'percent_of_subset'],
              [('complaint_type', ctype, '', n, pct(n, subset.total)) for ctype, n in sorted(subset.types.items())] +
              [('complaint_type_descriptor', ctype, desc, n, pct(n, subset.total)) for (ctype, desc), n in sorted(subset.pairs.items())])
    write_csv('water_wastewater_temporal_coverage.csv', ['calendar_month', 'response_count', 'nonmissing_target_count', 'dissatisfied_count'], subset.month_rows(span))
    write_csv('water_wastewater_by_year_month_borough.csv', [YEAR, MONTH, BOROUGH, 'count'],
              [(y, m, b, n) for (y, m, b), n in sorted(subset.ymb.items())])

    run, start, end = longest_run(subset.nonmissing)
    any_run, any_start, any_end = longest_run(subset.monthly)
    years = sorted({i // 12 for i in subset.nonmissing if all(subset.nonmissing.get((i // 12) * 12 + m, 0) > 0 for m in range(12))})
    table = '\n'.join(f'| {scope} | {name} | {threshold} | {observed} | {result} |' for scope, name, threshold, observed, result in results)
    complaint_lines = '\n'.join(f'- {ctype!r}: {subset.types[ctype]}' for ctype in TYPES)
    target_lines = '\n'.join(f'- {label!r}: {subset.target[label]}' for label in (*LABELS, ''))
    next_action = ('Both scopes meet all three Step 4 thresholds. Review these outputs before Step 5.' if decision == 'PASS'
                   else 'One or more required thresholds failed. Stop; report to supervisor. Do not proceed to Step 5 or redefine the approved subset.')
    REPORT.write_text(f'''# Stage 0 - Step 4B: Water/Wastewater Feasibility

- Run at: {RUN_TIME.isoformat()}
- Raw CSV SHA-256: {hashes[RAW]}
- Data dictionary SHA-256: {hashes[DICTIONARY]}
- Approved scope: `audit/water_wastewater_scope.md` (v1.0)
- Approved scope SHA-256: {hashes[SCOPE]}
- Approval: student reported supervisor authorization on {EXPECTED_SCOPE['approval_reported_on']}; original correspondence not independently inspected.
- Scope configuration validated and logged before the subset scan.
- Frozen snapshot records: {total}
- Full DEP records: {full.total}
- Full DEP Step 4A results and inventory independently rechecked: PASS
- Input and prior report hashes unchanged after scan: PASS

## Selection and counting conventions

- Exact `Agency Acronym == 'DEP'` and exact Complaint Type in the approved seven categories. All descriptors included. No raw fields normalized.
- Empty parsed fields only are missing. Dissatisfaction uses exact `Disagree` and `Strongly Disagree` labels; no binary target created.
- Coverage requires consecutive calendar months with at least one nonmissing target. The monthly output spans the full DEP observed month range (including zero subset months).
- Complaint table levels are independent; do not sum across levels.
- No records modified, deleted, imputed, recoded, or exported as a filtered dataset. Previous reports are preserved.

## Subset descriptive counts

- Total responses: {subset.total}
- Share of full DEP (%): {pct(subset.total, full.total)}
- Share of all survey responses (%): {pct(subset.total, total)}
- Nonmissing satisfaction responses: {subset.valid}
- Missing satisfaction responses: {subset.target['']}
- Dissatisfied responses: {subset.dissatisfied}
- Dissatisfied share of nonmissing satisfaction (%): {pct(subset.dissatisfied, subset.valid)}

### Exact complaint type counts

{complaint_lines}

### Exact satisfaction counts

{target_lines}

## Temporal evidence

- Longest run with any response: {any_run} ({any_start or 'not available'} to {any_end or 'not available'})
- Longest run with nonmissing satisfaction: {run} ({start or 'not available'} to {end or 'not available'})
- Calendar years with responses with nonmissing satisfaction in all twelve months: {years!r}
- Invalid or missing year/month fields: {sum(subset.invalid.values())}
- Month presence does not establish that the boundary months are fully observed; Step 6 temporal split has not been evaluated.

## Step 4 feasibility checks

| Scope | Criterion | Threshold | Observed | Result |
|---|---|---:|---:|---|
{table}

## Decision

- {decision}: {next_action}

## Outputs

- `audit/step4_checks.csv`
- `audit/water_wastewater_target_counts.csv`
- `audit/water_wastewater_complaint_types.csv`
- `audit/water_wastewater_temporal_coverage.csv`
- `audit/water_wastewater_by_year_month_borough.csv`
- `audit/water_wastewater_audit_notes.md`
- `audit/{LOG.name}`
''', encoding='utf-8')
    logging.info('Created: %s', REPORT)
    logging.info('STEP 4: %s: %s', decision, next_action)
    return 0 if decision == 'PASS' else 2


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s',
                        handlers=[logging.FileHandler(LOG, encoding='utf-8'), logging.StreamHandler()])
    try:
        raise SystemExit(main())
    except Exception:
        logging.exception('STOP: Step 4B could not be completed. Do not proceed to Step 5. See this run log; any older output is not evidence of this run.')
        raise SystemExit(1)

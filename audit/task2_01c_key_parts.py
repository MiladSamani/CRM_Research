"""Task 2 / Work 1C: two-part Unique Key, read-only descriptive audit.

The rules below are fixed before scanning the frozen snapshot. No linkage,
record changes, target-by-feature tables, amendment or subsequent work.
Run from the existing repository as audit/task2_01c_key_parts.py.
"""
import csv
import hashlib
import logging
import re
import stat
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'audit'
RAW = ROOT / 'data/raw/311_resolution_satisfaction_survey.csv'
DICTIONARY = ROOT / 'data/metadata/311_Resolution_Satisfaction_Survey_Data_Dictionary.xlsx'
SCOPE = AUDIT / 'water_wastewater_scope.md'
BASE_HASHES = {
    RAW: 'FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F',
    DICTIONARY: '519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552',
    SCOPE: 'F0EC4B40E7ECAE7AC4BE473FF0E48639C92E85742447814453CDCF11A31B9A24',
}
HEADERS = ('Unique Key', 'Agency Acronym', 'Agency Name', 'Complaint Type',
           'Descriptor', 'Borough', 'Resolution Description', 'Survey Year',
           'Survey Month', 'Satisfaction Response', 'Dissatisfaction Reason')
X_FIELDS = ('Agency Acronym', 'Complaint Type', 'Descriptor', 'Borough',
            'Resolution Description', 'Survey Year', 'Survey Month')
X_INDICES = tuple(HEADERS.index(n) for n in X_FIELDS)
DEP, WATER = 'full DEP', 'water/wastewater'
SCOPES = (DEP, WATER)
TYPES = frozenset(('Water Maintenance', 'Sewer Maintenance', 'Water Quality',
                   'Water Conservation', 'Waste Water Treatment Plant', 'Lead',
                   'Dry Weather Discharge'))
PARTS = ('part_1', 'part_2')
BINS = ('1', '2', '3-5', '>5')
MAX_GAP = 1000
STOP_PERCENT = 50
TOP_MIN_EXCLUSIVE = 50
OUTPUTS = ('key_parts_structure.md', 'key_parts_by_year.csv',
           'dup_groups_key_parts.csv', 'top_water_profiles.csv')
RULES = (
    'Use exact raw strings and scope v1.0; no record modification or linkage.',
    'Split on literal hyphen. A key is structurally usable if it has exactly two '
    'nonempty parts. Retain leading zeroes for equality, length and frequency. '
    'Only nonempty ASCII digit strings are numeric (no stripping or coercion). '
    'Malformed keys are counted, not repaired; excluded from part-level counts '
    'and make affected group metrics ineligible.',
    'Part distributions count distinct exact part values by number of source rows '
    'per value (1, 2, 3-5, >5). Also report the rows in each bin. Year ranges '
    'are for the entire snapshot and use parseable numeric parts only.',
    'Repeated groups are exact equality on all 10 non-key fields, size >=2, '
    'within full DEP or water/wastewater v1.0. Denominator = all repeated '
    'groups, each group once, not number of rows. Part equality compares '
    'exact strings. Numeric closeness of part 1 requires all adjacent gaps '
    'after numeric sorting to be <=1000, including zero; it is descriptive only.',
    'STOP if >=50% of all repeated groups have identical part 1 OR identical '
    'part 2 in EITHER scope. Compare integer counts, not rounded percentages. '
    'The existing exact duplicate Unique Key STOP also remains. Ineligible '
    'groups are reported with bounds; uncertainty is not a PASS.',
    'Run items 1-3 before the item 4 top-profile scan. If STOP or an integrity '
    'discrepancy is found, report it and do not create the top-profile table.',
    'X = exactly the seven specified fields; top table contains only those '
    'fields and row count for every v1.0 water/wastewater profile of size >50. '
    'Compare against Work 1B group-size output, never force the expected count.',
    'Original Step 5 STOP remains until supervisor review and recorded amendment. '
    'No satisfaction table by Descriptor or family, no model, no Work 2-5.',
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest().upper()


def verify(hashes):
    for path, expected in hashes.items():
        require(sha(path) == expected, f'Hash mismatch: {path.name}. Preserve sources; investigate.')
    require(not RAW.stat().st_mode & stat.S_IWRITE, 'Raw CSV is not read-only.')


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, strict=True))


def source_rows():
    with RAW.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, strict=True)
        require(tuple(next(reader)) == HEADERS, 'Unexpected source headers.')
        for i, row in enumerate(reader, 2):
            require(len(row) == len(HEADERS), f'Invalid field count at CSV record {i}.')
            yield row


def pct(n, d):
    return round(100 * n / d, 6) if d else ''


def split_key(raw):
    parts = raw.split('-')
    return tuple(parts) if len(parts) == 2 and all(parts) else None


def is_digits(s):
    return re.fullmatch(r'[0-9]+', s) is not None


def size_bin(n):
    return '1' if n == 1 else '2' if n == 2 else '3-5' if n <= 5 else '>5'


def is_water(row):
    return row[1] == 'DEP' and row[3] in TYPES


def prerequisites():
    hashes = dict(BASE_HASHES)
    for name in ('snapshot_info.md', 'quality_audit.md', 'quality_duplicates.csv',
                 'step4_checks.csv', 'water_wastewater_audit_notes.md',
                 'dup_key_structure.md', 'x_profiles.csv', 'x_profile_group_sizes.csv',
                 'task2_01_duplicate_profiles.py'):
        path = AUDIT / name
        hashes[path] = sha(path)
    verify(hashes)
    require('Snapshot verification: PASS' in (AUDIT/'snapshot_info.md').read_text(encoding='utf-8-sig'),
            'Snapshot PASS not documented.')
    require('STOP: full DEP duplicate excess exceeds 20%' in
            (AUDIT/'quality_audit.md').read_text(encoding='utf-8-sig'),
            'Original Step 5 STOP is not documented.')
    work1 = (AUDIT/'dup_key_structure.md').read_text(encoding='utf-8-sig')
    require('HOLD: original Step 5 STOP remains in force' in work1,
            'Expected Work 1 HOLD report not found.')
    checks = read_csv(AUDIT/'step4_checks.csv')
    require(len(checks) == 6 and all(r['result'] == 'PASS' for r in checks),
            'Step 4 gate report incomplete or not PASS.')
    dup = {(r['scope'], r['comparison']): r for r in read_csv(AUDIT/'quality_duplicates.csv')}
    require(set(dup) == {(s, c) for s in ('all', *SCOPES)
                         for c in ('all_columns', 'excluding_Unique_Key')}, 'Prior duplicate audit incomplete.')
    xp = {r['scope']: r for r in read_csv(AUDIT/'x_profiles.csv')}
    bins = {(r['scope'], r['group_size_bin']): r for r in read_csv(AUDIT/'x_profile_group_sizes.csv')}
    require(WATER in xp and (WATER, '>50') in bins, 'Prior water X profile audit incomplete.')
    return hashes, dup, xp[WATER], bins[(WATER, '>50')]


def scan_key_parts(rows):
    """Compute only items 1-3; no top-X scan yet."""
    seen = set()
    records = duplicate_keys = missing_keys = malformed = 0
    part_counts = [Counter(), Counter()]
    year_rows = Counter()
    # Year/part values: numeric count, min, max, structurally usable count.
    years = defaultdict(lambda: [0, None, None, 0])
    dep_groups = defaultdict(list)
    for row in rows:
        records += 1
        raw, year = row[0], row[7]
        duplicate_keys += int(raw in seen)
        seen.add(raw)
        missing_keys += int(raw == '')
        year_rows[year] += 1
        pair = split_key(raw)
        malformed += int(pair is None)
        if pair is not None:
            for i, s in enumerate(pair):
                part_counts[i][s] += 1
                t = years[(year, i)]
                t[3] += 1
                if is_digits(s):
                    v = int(s)
                    t[0] += 1
                    t[1] = v if t[1] is None else min(t[1], v)
                    t[2] = v if t[2] is None else max(t[2], v)
        if row[1] == 'DEP':
            # Exact all-ten-fields grouping; no target values ever exported here.
            profile = tuple(sys.intern(v) for v in row[1:])
            dep_groups[profile].append(pair)
    require(records == len(seen) + duplicate_keys, 'Exact-key count arithmetic mismatch.')
    require(all(sum(c.values()) == records - malformed for c in part_counts),
            'Part count arithmetic mismatch.')
    year_table = []
    for year in sorted(year_rows):
        for i, part in enumerate(PARTS):
            n, low, high, usable = years[(year, i)]
            year_table.append(dict(survey_year=year, key_part=part, total_rows=year_rows[year],
                                   structurally_usable_rows=usable, numeric_rows=n,
                                   nonnumeric_usable_rows=usable-n,
                                   malformed_key_rows=year_rows[year]-usable,
                                   numeric_min=low, numeric_max=high))
    for i, part in enumerate(PARTS):
        require(sum(r['numeric_rows'] for r in year_table if r['key_part'] == part) ==
                sum(n for s, n in part_counts[i].items() if is_digits(s)), 'Year numeric totals differ.')
    water_groups = {p: pairs for p, pairs in dep_groups.items() if p[2] in TYPES}
    group_table = [group_statistics(DEP, dep_groups), group_statistics(WATER, water_groups)]
    key_summary = dict(records=records, distinct_exact_keys=len(seen), duplicate_key_excess=duplicate_keys,
                       empty_keys=missing_keys, malformed_keys=malformed,
                       structurally_usable_keys=records-malformed)
    return key_summary, part_counts, year_table, group_table


def group_statistics(scope, groups):
    repeated = eligible_same = same_1 = same_2 = eligible_numeric = close = members = 0
    rows = sum(len(v) for v in groups.values())
    for pairs in groups.values():
        if len(pairs) < 2:
            continue
        repeated += 1
        members += len(pairs)
        if any(p is None for p in pairs):
            continue
        eligible_same += 1
        first = [p[0] for p in pairs]
        second = [p[1] for p in pairs]
        same_1 += int(len(set(first)) == 1)
        same_2 += int(len(set(second)) == 1)
        if all(is_digits(s) for s in first):
            eligible_numeric += 1
            nums = sorted(int(s) for s in first)
            close += int(all(b-a <= MAX_GAP for a, b in zip(nums, nums[1:])))
    require(0 <= same_1 <= eligible_same <= repeated and 0 <= same_2 <= eligible_same,
            'Part equality count arithmetic mismatch.')
    require(0 <= close <= eligible_numeric <= eligible_same, 'Numeric count arithmetic mismatch.')
    require(rows-len(groups) == members-repeated, 'Repeated group arithmetic mismatch.')
    # Blank percentages when no groups are assessable. With partial eligibility,
    # confirmed % / all is a lower bound, upper bound makes uncertainty explicit.
    def metric(n, eligible):
        return pct(n, repeated) if eligible else ''
    stop1 = repeated > 0 and 100*same_1 >= STOP_PERCENT*repeated
    stop2 = repeated > 0 and 100*same_2 >= STOP_PERCENT*repeated
    return dict(scope=scope, records=rows, distinct_nonkey_profiles=len(groups),
                repeated_groups=repeated, duplicate_excess=rows-len(groups), duplicate_members=members,
                equality_eligible_groups=eligible_same, equality_ineligible_groups=repeated-eligible_same,
                same_part_1_groups=same_1, same_part_1_percent_all_groups=metric(same_1, eligible_same),
                same_part_1_upper_bound_percent=pct(same_1+repeated-eligible_same, repeated),
                same_part_2_groups=same_2, same_part_2_percent_all_groups=metric(same_2, eligible_same),
                same_part_2_upper_bound_percent=pct(same_2+repeated-eligible_same, repeated),
                numeric_part_1_eligible_groups=eligible_numeric,
                numeric_part_1_ineligible_groups=repeated-eligible_numeric,
                close_part_1_groups=close, close_part_1_percent_all_groups=metric(close, eligible_numeric),
                close_part_1_upper_bound_percent=pct(close+repeated-eligible_numeric, repeated),
                stop_same_part_1=stop1, stop_same_part_2=stop2)


def discrepancies(keys, groups, prior):
    errors = []
    all_old = prior[('all', 'all_columns')]
    for a, b in (('records', 'records'), ('distinct_exact_keys', 'distinct_rows'),
                 ('duplicate_key_excess', 'duplicate_excess')):
        if keys[a] != int(all_old[b]):
            errors.append(f'Key audit {a}: observed {keys[a]}, prior {b} {all_old[b]}.')
    for g in groups:
        old = prior[(g['scope'], 'excluding_Unique_Key')]
        for a,b in (('records','records'),('distinct_nonkey_profiles','distinct_rows'),
                    ('repeated_groups','duplicate_groups'),('duplicate_excess','duplicate_excess'),
                    ('duplicate_members','duplicate_members')):
            if g[a] != int(old[b]):
                errors.append(f"{g['scope']} {a}: observed {g[a]}, prior {b} {old[b]}.")
    return errors


def decisions(keys, groups):
    stop, review = [], []
    if keys['duplicate_key_excess']:
        stop.append('At least one exact Unique Key is repeated (existing Work 1 rule).')
    if keys['malformed_keys']:
        review.append('Malformed keys exist; report structural exceptions without repair.')
    for g in groups:
        for i in (1, 2):
            if g[f'stop_same_part_{i}']:
                stop.append(f"{g['scope']}: same part {i} reaches the 50% group threshold.")
        if not g['repeated_groups']:
            review.append(f"{g['scope']}: no repeated groups; percentages undefined.")
        if g['equality_ineligible_groups'] or g['numeric_part_1_ineligible_groups']:
            review.append(f"{g['scope']}: ineligible groups; see bounds, not evidence of no pattern.")
    return stop, review


def top_profiles(rows):
    counts = Counter()
    for row in rows:
        if is_water(row):
            # Read ONLY X for this table. Target and reason are not accessed.
            counts[tuple(sys.intern(row[i]) for i in X_INDICES)] += 1
    top = [(x,n) for x,n in counts.items() if n > TOP_MIN_EXCLUSIVE]
    top.sort(key=lambda t: (-t[1], t[0]))
    result = [dict(zip(X_FIELDS, x), count=n) for x,n in top]
    stats = dict(records=sum(counts.values()), unique_x_profiles=len(counts),
                 profile_count=len(top), row_count=sum(n for x,n in top))
    return result, stats


def part_report(part_counts):
    lines = ['## Part-level structure (all organizations)', '',
             '| Part | Usable rows | Unique exact strings | Digit-only rows | Non-digit rows | All usable values digit-only |',
             '|---|---:|---:|---:|---:|---|']
    details = []
    for part, c in zip(PARTS, part_counts):
        n = sum(c.values())
        digit_rows = sum(k for s,k in c.items() if is_digits(s))
        flag = str(digit_rows==n) if n else 'not assessable'
        lines.append(f'| {part} | {n} | {len(c)} | {digit_rows} | {n-digit_rows} | {flag} |')
        lengths = Counter()
        by_bin = {b: [0,0] for b in BINS}
        for s,k in c.items():
            lengths[len(s)] += k
            b = by_bin[size_bin(k)]
            b[0] += 1
            b[1] += k
        require(sum(v[0] for v in by_bin.values()) == len(c) and
                sum(v[1] for v in by_bin.values()) == n, 'Part frequency bin totals differ.')
        details += ['', f'### {part}', '', '- Length distribution (length: row count): '+
                    ', '.join(f'{a}: {b}' for a,b in sorted(lengths.items())), '',
                    '| Rows per value | Distinct part values | % of distinct values | Source rows | % of usable rows |',
                    '|---|---:|---:|---:|---:|']
        for b,(v,k) in by_bin.items():
            details.append(f'| {b} | {v} | {pct(v,len(c))} | {k} | {pct(k,n)} |')
        logging.info('%s: usable_rows=%s unique_exact_values=%s digit_only_rows=%s lengths=%s bins=%s',
                     part, n, len(c), digit_rows, dict(sorted(lengths.items())), by_bin)
    return lines + details


def write_csv(path, rows, fields=None):
    if fields is None:
        require(bool(rows), f'No rows for {path.name}; field names required.')
        fields = list(rows[0])
    with path.open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    logging.info('Created: %s', path)


def md_table(rows, fields):
    return ['| '+' | '.join(fields)+' |', '| '+' | '.join('---' for _ in fields)+' |'] + [
        '| '+' | '.join('' if r[k] is None else str(r[k]) for k in fields)+' |' for r in rows]


def main():
    stamp = datetime.now().astimezone()
    log_path = AUDIT/f'task2_work1c_{stamp:%Y%m%d_%H%M%S_%f}.log'
    logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s',
                        handlers=[logging.FileHandler(log_path, mode='x', encoding='utf-8'), logging.StreamHandler()])
    try:
        logging.info('TASK 2 - WORK 1C (descriptive audit only)')
        for rule in RULES:
            logging.info('PREDECLARED: %s', rule)
        require(not any((AUDIT/name).exists() for name in OUTPUTS),
                'At least one output already exists. Preserve it; do not overwrite or delete to rerun.')
        hashes, prior, xp, bin50 = prerequisites()
        lines = ['# Task 2 / Work 1C: Two-part Unique Key structure', '',
                 f'- Run started: {stamp.isoformat()}', f'- Log: audit/{log_path.name}',
                 '- Original Step 5 STOP remains in force. Work 1C only.', '',
                 '## Predeclared definitions (before reading snapshot)', '']
        lines += ['- '+rule for rule in RULES]
        lines += ['', '## Source and prior report SHA-256', '']
        lines += [f'- {p.name}: {h}' for p,h in hashes.items()]
        keys, parts, by_year, groups = scan_key_parts(source_rows())
        logging.info('Key summary: %s', keys)
        lines += ['', '## Key structure', ''] + [f'- {k}: {v}' for k,v in keys.items()]
        lines += [''] + part_report(parts)
        lines += ['', '## Numeric min/max by Survey Year (all organizations)', ''] + md_table(
            by_year, ('survey_year','key_part','total_rows','numeric_rows','nonnumeric_usable_rows',
                      'malformed_key_rows','numeric_min','numeric_max'))
        lines += ['', '## Repeated groups excluding full Unique Key', '',
                  '- Percentages use all repeated groups. Incomplete eligibility gives a confirmed lower bound; '
                  'an empty percentage means not assessable. Upper bounds are supplied in the CSV.', '']
        lines += md_table(groups, ('scope','records','distinct_nonkey_profiles','repeated_groups',
                                   'equality_eligible_groups','same_part_1_groups','same_part_1_percent_all_groups',
                                   'same_part_2_groups','same_part_2_percent_all_groups',
                                   'numeric_part_1_eligible_groups','close_part_1_groups','close_part_1_percent_all_groups'))
        for g in groups:
            logging.info('Repeated groups: %s', g)
        errors = discrepancies(keys, groups, prior)
        stop, review = decisions(keys, groups)
        if any(not is_digits(s) for c in parts for s in c):
            review.append('At least one part value is nonnumeric; numeric analyses may be incomplete.')
        lines += ['', '## Cross-checks against previous audits', '']
        lines += ['- Discrepancy: '+e for e in errors] or ['- All record and non-key group counts match Step 5.']
        verify(hashes)
        write_csv(AUDIT/OUTPUTS[1], by_year)
        write_csv(AUDIT/OUTPUTS[2], groups)
        # Honor stopping rule before executing item 4.
        if not stop and not errors:
            top, stats = top_profiles(source_rows())
            logging.info('Top X profiles: %s', stats)
            expected = dict(records=int(xp['records']), unique_x_profiles=int(xp['unique_x_profiles']),
                            profile_count=int(bin50['profile_count']), row_count=int(bin50['row_count']))
            for k,v in stats.items():
                if v != expected[k]:
                    errors.append(f'Top X {k}: observed {v}, prior Work 1B {expected[k]}.')
            if stats['profile_count'] != 11:
                errors.append(f"Observed {stats['profile_count']} profiles >50; supervisor instruction expected 11.")
            verify(hashes)
            # Item 4 already executed: preserve actual descriptive result even if
            # its cross-check fails; flag discrepancy and stop, never force 11.
            write_csv(AUDIT/OUTPUTS[3], top, (*X_FIELDS,'count'))
            lines += ['', '## Water/wastewater v1.0 X profiles >50 rows', '']
            lines += [f'- {k}: {v} (prior Work 1B: {expected[k]})' for k,v in stats.items()]
            lines += ['- See audit/top_water_profiles.csv for seven exact X fields and count only.',
                      '- No satisfaction or dissatisfaction values included.']
        else:
            lines += ['', '## Item 4', '', '- Not executed: STOP or discrepancy at items 1-3. '
                      'No top_water_profiles.csv created.']
        lines += ['', '## Decision', '']
        lines += ['- REVIEW: '+r for r in review]
        lines += ['- STOP: '+s for s in stop]
        lines += ['- DISCREPANCY / STOP: '+e for e in errors]
        if not stop and not errors:
            lines += ['- No confirmed 50% stop threshold exceeded or reached under declared definitions.',
                      '- All four requested outputs generated.',
                      '- HOLD: awaiting supervisor review. Original Step 5 STOP remains in force.']
        else:
            lines += ['- STOP: do not proceed; report to supervisor. Original Step 5 STOP remains in force.']
        lines += ['- Frozen input and prior report hashes unchanged after scans.',
                  '- No record modified, deleted, merged, imputed or linked. No amendment or further work.',
                  '', '## Outputs', '']
        lines += [f'- audit/{name}' for name in OUTPUTS if (AUDIT/name).exists() or name == OUTPUTS[0]]
        lines += [f'- audit/{log_path.name}']
        with (AUDIT/OUTPUTS[0]).open('x', encoding='utf-8') as f:
            f.write('\n'.join(lines)+'\n')
        logging.info('Created: %s', AUDIT/OUTPUTS[0])
        if stop or errors:
            logging.error('WORK 1C STOP: %s', '; '.join(stop+errors))
            return 2
        logging.info('WORK 1C HOLD: outputs generated; supervisor review required before Work 2.')
        return 0
    except Exception as e:
        logging.exception('STOP / execution blocker: %s', e)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

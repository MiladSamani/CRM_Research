"""Task 2 / Work 1: key structure and X profile audit, read-only.

Predeclared operational definitions (before reading the snapshot):
- A close-key group is a group of >=2 rows with exactly identical non-key
  fields, all integer-like keys, and every adjacent gap in sorted numeric
  keys in [1, 1000]. Denominator: ALL repeated groups, not rows.
- 'Sequential key' is operationally taken as all integer-like keys and
  strictly increasing OR strictly decreasing in original CSV order.
  This is a proposed interpretation, not proof of key-generation method.
  If >=50% close groups but no monotone order, or keys are not numeric,
  flag ambiguity for supervisor review; never claim the gate is cleared.
- Exact Unique Key strings are compared for duplicates (no normalization).
- X uses exactly the seven fields specified by the supervisor. Empty
  fields are preserved as values; only exact empty strings are missing.
- A homogeneous X group includes singletons, and uses the binary indicator
  Disagree/Strongly Disagree vs other documented labels, for auditing only.
  No row-level labels, per-descriptor satisfaction tables, or models saved.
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
SCOPES = ('all', 'full DEP', 'water/wastewater')
TYPES = frozenset(('Water Maintenance', 'Sewer Maintenance', 'Water Quality',
                   'Water Conservation', 'Waste Water Treatment Plant', 'Lead',
                   'Dry Weather Discharge'))
NEGATIVE = frozenset(('Disagree', 'Strongly Disagree'))
LABELS = NEGATIVE | {'Agree', 'Strongly Agree', 'Neutral'}
MAX_GAP = 1000
GROUP_LIMIT = 50
BINS = ('1', '2', '3-5', '6-10', '11-50', '>50')
OUTPUTS = ('dup_key_structure.md', 'x_profiles.csv', 'x_profile_group_sizes.csv')
RULES = (
    'Close group: exact non-key group of >=2 rows, all integer-like keys, '
    'every sorted adjacent numeric gap in [1, 1000]. Denominator = all '
    'non-key repeated groups within the scope; each group counts once.',
    'Sequential key (proposed operational interpretation): all keys integer-like '
    'and strictly increasing or strictly decreasing in original CSV row order. '
    'File order is not proof of the key-generation process.',
    'STOP if an exact Unique Key is repeated, or if the sequential-key '
    'condition and >=50% close groups in either DEP or approved v1.0 water/wastewater '
    'hold. Non-numeric keys, missing keys, numeric aliases, or high proximity '
    'without monotonic order require review; no automatic authorization.',
    'X = exactly the seven protocol fields, excluding agency name, ID, '
    'satisfaction and dissatisfaction reason. Empty strings preserved. '
    'Homogeneity uses Disagree/Strongly Disagree versus other documented '
    'labels, includes singletons; multi-member-only statistic also reported.',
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


def pct(n, d):
    return round(100 * n / d, 6) if d else ''


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, strict=True))


def rows():
    with RAW.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, strict=True)
        require(tuple(next(reader)) == HEADERS, 'Unexpected source headers.')
        for i, row in enumerate(reader, 2):
            require(len(row) == len(HEADERS), f'Unexpected field count at CSV record {i}.')
            yield row


def verify(hashes):
    for p, expected in hashes.items():
        require(sha(p) == expected, f'Hash mismatch: {p.name}')
    require(not RAW.stat().st_mode & stat.S_IWRITE, 'Raw CSV is not read-only.')


def prerequisites():
    hashes = dict(BASE_HASHES)
    for name in ('snapshot_info.md', 'quality_audit.md', 'quality_duplicates.csv',
                 'step4_checks.csv', 'water_wastewater_audit_notes.md'):
        path = AUDIT / name
        hashes[path] = sha(path)
    verify(hashes)
    require('Snapshot verification: PASS' in (AUDIT/'snapshot_info.md').read_text(encoding='utf-8-sig'),
            'Snapshot PASS not documented.')
    require('STOP: full DEP duplicate excess exceeds 20%' in
            (AUDIT/'quality_audit.md').read_text(encoding='utf-8-sig'),
            'Original Step 5 STOP not found. Do not silently override it.')
    checks = table(AUDIT/'step4_checks.csv')
    expected_criteria = {'nonmissing satisfaction responses', 'dissatisfied responses',
                         'consecutive calendar months with nonmissing target'}
    require(len(checks) == 6 and all(r['result'] == 'PASS' for r in checks)
            and {(r['scope'],r['criterion']) for r in checks} ==
            {(s,c) for s in SCOPES[1:] for c in expected_criteria}, 'Step 4 checks incomplete or failed.')
    previous = {(r['scope'], r['comparison']):r for r in table(AUDIT/'quality_duplicates.csv')}
    require(len(previous) == 6 and set(previous) == {(s,c) for s in SCOPES for c in
            ('all_columns','excluding_Unique_Key')}, 'Prior duplicate audit incomplete.')
    return hashes, previous


def parse_key(value):
    # Interpret integer-like strings only for the proximity/order diagnostics.
    return int(value) if re.fullmatch(r'[+-]?[0-9]+', value) else None


def scope_for(row):
    if row[1] != 'DEP':
        return None
    return 'water/wastewater' if row[3] in TYPES else 'full DEP'


def proximity(groups):
    repeated = [v for v in groups.values() if len(v) > 1]
    eligible = close = 0
    for keys in repeated:
        if any(k is None for k in keys):
            continue
        eligible += 1
        keys = sorted(keys)
        close += int(all(1 <= b-a <= MAX_GAP for a,b in zip(keys, keys[1:])))
    return dict(records=sum(map(len,groups.values())), distinct=len(groups),
                repeated=len(repeated), excess=sum(len(g)-1 for g in repeated),
                members=sum(map(len,repeated)), eligible=eligible, close=close,
                close_pct=pct(close,len(repeated)),
                upper_pct=pct(close+len(repeated)-eligible,len(repeated)))


def scan_keys(previous):
    keys = set()
    integers = set()
    groups = {s: defaultdict(list) for s in SCOPES[1:]}
    n = missing = nonnumeric = exact_excess = alias_excess = 0
    num_min = num_max = text_min = text_max = None
    prev_text = prev_num = None
    num_up = num_equal = num_down = 0
    text_up = text_equal = text_down = 0
    for row in rows():
        n += 1
        raw = row[0]
        if raw in keys:
            exact_excess += 1
        keys.add(raw)
        missing += int(raw == '')
        k = parse_key(raw)
        nonnumeric += int(k is None)
        if k is not None:
            if k in integers:
                alias_excess += 1
            integers.add(k)
            num_min = k if num_min is None else min(num_min,k)
            num_max = k if num_max is None else max(num_max,k)
        text_min = raw if text_min is None else min(text_min,raw)
        text_max = raw if text_max is None else max(text_max,raw)
        if n > 1:
            text_up += int(raw > prev_text)
            text_equal += int(raw == prev_text)
            text_down += int(raw < prev_text)
            if k is not None and prev_num is not None:
                num_up += int(k > prev_num)
                num_equal += int(k == prev_num)
                num_down += int(k < prev_num)
        prev_text, prev_num = raw, k
        scope = scope_for(row)
        if scope is not None:
            profile = tuple(sys.intern(v) for v in row[1:])
            groups['full DEP'][profile].append(k)
            if scope == 'water/wastewater':
                groups[scope][profile].append(k)
    require(n == int(previous[('all','all_columns')]['records']), 'Row count differs from Step 5.')
    stats = {s:proximity(g) for s,g in groups.items()}
    for s, d in stats.items():
        prior = previous[(s,'excluding_Unique_Key')]
        for now, old in [('records','records'),('distinct','distinct_rows'),
                         ('repeated','duplicate_groups'),('excess','duplicate_excess'),
                         ('members','duplicate_members')]:
            require(d[now] == int(prior[old]), f'Prior {s} {old} differs.')
    numeric = n > 0 and nonnumeric == 0
    strict_up = numeric and num_up == n-1 and n>1
    strict_down = numeric and num_down == n-1 and n>1
    sequential = strict_up or strict_down
    high = [s for s,d in stats.items() if d['repeated'] and 100*d['close'] >= GROUP_LIMIT*d['repeated']]
    stop = []
    review = []
    if exact_excess:
        stop.append('Repeated exact Unique Key strings detected.')
    if sequential and high:
        stop.append('Operational sequential-key condition and >=50% close groups: '+', '.join(high))
    if not numeric or missing:
        review.append('Non-integer-like or empty keys; numeric proximity is not fully assessable.')
    if numeric and alias_excess and not exact_excess:
        review.append('Different exact key strings can share the same integer value.')
    if high and not sequential:
        review.append('High close-group proportion without monotone file order; serial generation cannot be ruled out.')
    if any(not d['repeated'] for d in stats.values()):
        review.append('At least one scope has no repeated groups; percentage undefined there.')
    lines = [f'- CSV records: {n}', '- Stored type: CSV field string (no type assigned to raw data).',
             f'- All keys integer-like: {numeric}', f'- Empty key fields: {missing}',
             f'- Non-integer-like key fields (including empty): {nonnumeric}',
             f'- Distinct exact keys (including empty if present): {len(keys)}',
             f'- Exact duplicate key excess: {exact_excess}',
             f'- Distinct parsed integer values: {len(integers)}',
             f'- Parsed integer excess (includes exact repeated integer-like keys): {alias_excess}',
             f'- Integer min/max among parseable keys: {num_min!r} / {num_max!r}',
             f'- Lexical min/max of original strings: {text_min!r} / {text_max!r}',
             f'- Lexical adjacent comparisons (increase/equal/decrease): {text_up}/{text_equal}/{text_down}',
             f'- Lexically nondecreasing in original order: {text_down==0}',
             f'- Numeric adjacent comparisons (increase/equal/decrease, parseable pairs only): {num_up}/{num_equal}/{num_down}',
             f'- Numerically nondecreasing in original order: {numeric and num_down==0}',
             f'- Numerically strictly increasing: {strict_up}',
             f'- Numerically strictly decreasing: {strict_down}',
             f'- Operational sequential-key flag: {sequential}', '',
             '## Repeated non-key groups', '',
             '| Scope | Rows | Distinct non-key profiles | Repeated groups | Excess | Members | Numeric eligible groups | Close groups | Close % of all groups | Upper bound % if noneligible groups were close |',
             '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for s,d in stats.items():
        lines.append('| '+' | '.join(str(v) for v in (s,d['records'],d['distinct'],d['repeated'],d['excess'],d['members'],d['eligible'],d['close'],d['close_pct'],d['upper_pct']))+' |')
        logging.info('%s: %s',s,d)
    lines += ['', '- Prior Step 5 DEP and approved v1.0 subset non-key group counts: exact match.',
              '- Closeness alone does not establish duplicate submissions; lack of file monotonicity does not establish a non-serial generation process.']
    logging.info('Keys: rows=%s distinct=%s exact_excess=%s numeric=%s sequential=%s',n,len(keys),exact_excess,numeric,sequential)
    return lines, stop, review


def size_bin(n):
    return '1' if n==1 else '2' if n==2 else '3-5' if n<=5 else '6-10' if n<=10 else '11-50' if n<=50 else '>50'


def scan_x(previous):
    counts = {}
    for row in rows():
        label = row[9]
        require(label in LABELS, f'Unexpected or missing target in X audit: {label!r}.')
        x = tuple(sys.intern(row[i]) for i in X_INDICES)
        if x not in counts:
            counts[x] = [0,0]
        counts[x][0] += 1
        counts[x][1] += int(label in NEGATIVE)
    summaries = {s:Counter() for s in SCOPES}
    group_sizes = {s:{b:[0,0] for b in BINS} for s in SCOPES}
    for x,(n,negative) in counts.items():
        applicable = ['all']
        if x[0]=='DEP':
            applicable.append('full DEP')
            if x[1] in TYPES:
                applicable.append('water/wastewater')
        homogeneous = negative in (0,n)
        for s in applicable:
            q = summaries[s]
            q['records'] += n
            q['unique_x_profiles'] += 1
            q['homogeneous_groups'] += int(homogeneous)
            q['homogeneous_rows'] += n*int(homogeneous)
            if n>1:
                q['multi_member_rows'] += n
                q['homogeneous_multi_member_rows'] += n*int(homogeneous)
            g = group_sizes[s][size_bin(n)]
            g[0] += 1
            g[1] += n
    result, sizes = [], []
    for s in SCOPES:
        q = summaries[s]
        require(q['records'] == int(previous[(s,'all_columns')]['records']), f'X row count mismatch: {s}')
        require(sum(g[0] for g in group_sizes[s].values()) == q['unique_x_profiles']
                and sum(g[1] for g in group_sizes[s].values()) == q['records'], 'X bin totals differ.')
        result.append(dict(scope=s, records=q['records'], unique_x_profiles=q['unique_x_profiles'],
                           homogeneous_groups=q['homogeneous_groups'], homogeneous_rows=q['homogeneous_rows'],
                           homogeneous_rows_percent=pct(q['homogeneous_rows'],q['records']),
                           multi_member_rows=q['multi_member_rows'],
                           homogeneous_multi_member_rows=q['homogeneous_multi_member_rows'],
                           homogeneous_multi_member_rows_percent=pct(q['homogeneous_multi_member_rows'],q['multi_member_rows'])))
        for b,(g,n) in group_sizes[s].items():
            sizes.append(dict(scope=s,group_size_bin=b,profile_count=g,profile_percent=pct(g,q['unique_x_profiles']),
                              row_count=n,row_percent=pct(n,q['records'])))
        logging.info('X summary: %s', result[-1])
    return result,sizes


def write_csv(path, records):
    with path.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)


def main():
    stamp = datetime.now().astimezone()
    log_path = AUDIT/f'task2_work1_{stamp:%Y%m%d_%H%M%S_%f}.log'
    logging.basicConfig(level=logging.INFO,format='%(asctime)s | %(levelname)s | %(message)s',
                        handlers=[logging.FileHandler(log_path,mode='x',encoding='utf-8'),logging.StreamHandler()])
    try:
        logging.info('TASK 2 - WORK 1 (no amendment, no further work)')
        for rule in RULES:
            logging.info('PREDECLARED: %s',rule)
        require(not any((AUDIT/name).exists() for name in OUTPUTS),
                'Output already exists. Preserve it; use a separately versioned script/output for a rerun.')
        hashes, previous = prerequisites()
        lines = ['# Task 2 / Work 1: Duplicate key structure and X profiles', '',
                 f'- Run started: {stamp.isoformat()}',
                 f'- Log: audit/{log_path.name}',
                 '- Original Step 5 STOP remains in force. Work 1 only.',
                 '- Scope: unchanged approved water/wastewater v1.0, not v1.1.', '',
                 '## Predeclared definitions (logged before scanning data)', '']
        lines += ['- '+r for r in RULES]
        lines += ['', '## Frozen input and prior report hashes', '']
        lines += [f'- {p.name}: {h}' for p,h in hashes.items()]
        key_lines, stop, review = scan_keys(previous)
        lines += ['', '## Key structure', '']+key_lines
        verify(hashes)
        if stop:
            lines += ['', '## Decision', '', '- STOP: '+'; '.join(stop),
                      '- Work 1B not executed because the stopping rule was triggered.',
                      '- Original Step 5 STOP remains; no amendment or subsequent task authorized.']
            with (AUDIT/OUTPUTS[0]).open('x',encoding='utf-8') as f:
                f.write('\n'.join(lines)+'\n')
            logging.error('STOP: %s', '; '.join(stop))
            return 2
        if review:
            logging.warning('Key interpretation issues: %s', '; '.join(review))
        profiles, bins = scan_x(previous)
        verify(hashes)
        write_csv(AUDIT/OUTPUTS[1], profiles)
        write_csv(AUDIT/OUTPUTS[2], bins)
        lines += ['', '## X profile summaries', '',
                  '| Scope | Rows | Unique X profiles | Homogeneous groups | Homogeneous rows | Homogeneous rows % | Multi-member rows | Homogeneous multi-member rows % |',
                  '|---|---:|---:|---:|---:|---:|---:|---:|']
        for q in profiles:
            fields=('scope','records','unique_x_profiles','homogeneous_groups','homogeneous_rows',
                    'homogeneous_rows_percent','multi_member_rows','homogeneous_multi_member_rows_percent')
            lines.append('| '+' | '.join(str(q[f]) for f in fields)+' |')
        lines += ['', '- Group-size distribution: audit/x_profile_group_sizes.csv.',
                  '- Aggregate audit only; no satisfaction table by Descriptor or service family.',
                  '- All frozen input and prior report hashes unchanged after scans.', '', '## Decision', '']
        lines += ['- REVIEW: '+r for r in review]
        lines += ['- Work 1 outputs generated. No explicit STOP under the operational key definition.',
                  '- HOLD: original Step 5 STOP remains in force until supervisor reviews Work 1.',
                  '- No amendment, scope v1.1, temporal audit, cleaning or modelling performed.']
        with (AUDIT/OUTPUTS[0]).open('x',encoding='utf-8') as f:
            f.write('\n'.join(lines)+'\n')
        logging.info('WORK 1: HOLD - outputs generated; supervisor review required before Work 2.')
        return 0
    except Exception as e:
        logging.exception('STOP / execution blocker: %s',e)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

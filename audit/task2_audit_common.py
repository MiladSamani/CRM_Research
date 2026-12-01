"""Shared helpers for Task 2 Works 2-4. Standard library only."""
import csv
import hashlib
import logging
from datetime import datetime
from pathlib import Path

AUDIT = Path(__file__).resolve().parent
ROOT = AUDIT.parent
RAW = ROOT / 'data/raw/311_resolution_satisfaction_survey.csv'
DICTIONARY = ROOT / 'data/metadata/311_Resolution_Satisfaction_Survey_Data_Dictionary.xlsx'
README = ROOT / 'README.md'
DIRECTIVE = AUDIT / 'student_task2_works2to6.md'
SCOPE1 = AUDIT / 'water_wastewater_scope.md'
QUALITY = AUDIT / 'quality_audit.md'
CORE = ('Water Maintenance', 'Sewer Maintenance', 'Water Quality')
EXTENDED = CORE + ('Water Conservation', 'Lead', 'Waste Water Treatment Plant', 'Dry Weather Discharge')
NEGATIVE = ('Disagree', 'Strongly Disagree')
LABELS = ('Strongly Agree', 'Agree', 'Neutral', 'Disagree', 'Strongly Disagree')
BOUNDARY = ('2022-09', '2026-11')
BASE_HASHES = {
    RAW: 'FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F',
    DICTIONARY: '519403D95F739CE2CE52F0708E943C192088BADFDCFDD2B1A2BAF0662AA95552',
    SCOPE1: 'F0EC4B40E7ECAE7AC4BE473FF0E48639C92E85742447814453CDCF11A31B9A24',
    DIRECTIVE: '3EE82943894C15458128A0114D3872594B8384C2D2AD9FD5807CB81E8014A31C',
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest().upper()


def text(path):
    return path.read_text(encoding='utf-8-sig')


def table(path):
    with path.open('r', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, strict=True))


def hashes(paths):
    return {p: digest(p) for p in paths}


def verify(before):
    for p, h in before.items():
        require(digest(p) == h, f'SHA-256 mismatch: {p.name}')


def base_inputs(extra=()):
    before = hashes(dict.fromkeys([*BASE_HASHES, *extra]))
    for p, expected in BASE_HASHES.items():
        require(before[p] == expected, f'Frozen baseline SHA-256 mismatch: {p.name}')
    return before


def new_only(paths):
    for p in paths:
        require(not p.exists(), f'Output already exists; preserve it: {p.name}')


def write_text(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        f.write(value)


def write_csv(path, columns, rows):
    with path.open('x', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(rows)


def append_note(path, marker, value):
    old = path.read_bytes()
    require(marker not in old.decode('utf-8-sig'), f'Note already present: {path.name}')
    newline = '\r\n' if old.count(b'\r\n') > old.count(b'\n') / 2 else '\n'
    data = (newline * 2 + value.strip().replace('\n', newline) + newline).encode('utf-8')
    with path.open('ab') as f:
        f.write(data)
    require(path.read_bytes() == old + data, f'Append verification failed: {path.name}')
    return hashlib.sha256(old).hexdigest().upper(), digest(path)


def start(work, rules):
    now = datetime.now().astimezone()
    log = AUDIT / f'task2_work{work}_{now:%Y%m%d_%H%M%S_%f}.log'
    logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s',
                        handlers=[logging.FileHandler(log, encoding='utf-8', mode='x'), logging.StreamHandler()], force=True)
    logging.info('TASK 2 WORK %s | %s', work, now.isoformat())
    for rule in rules:
        logging.info('PREDECLARED: %s', rule)
    return now, log


def report(path, status, now, log, before, outputs, details, discrepancies=(), changes=None):
    after = {p: digest(p) if p.is_file() else 'MISSING' for p in before}
    lines = [f'# Task 2 - {path.stem}', '', f'- Status: {status}', f'- Run: {now.isoformat()}',
             f'- Log: audit/{log.name}', '', '## Details', *details,
             '', '## Input SHA-256 (before / after)', '', '| Input | Before | After |', '|---|---|---|']
    lines += [f'| {p.relative_to(ROOT).as_posix()} | {h} | {after[p]} |' for p,h in before.items()]
    if changes:
        lines += ['', '## Authorized append-only documentation changes', *[f'- {p}: {a} -> {b}' for p,(a,b) in changes.items()]]
    lines += ['', '## Discrepancies', *([f'- {x}' for x in discrepancies] or ['- None observed.']),
              '', '## Outputs', *[f'- {p.relative_to(ROOT).as_posix()}' for p in outputs if p.exists()],
              f'- {path.relative_to(ROOT).as_posix()}', f'- {log.relative_to(ROOT).as_posix()}',
              '', '- No source record modified, deleted, merged, imputed or linked. No modelling or satisfaction table by Descriptor/service family.', '']
    write_text(path, '\n'.join(lines))
    logging.info('WORK STATUS: %s | report=%s', status, path)


def fail(work, path, now, log, before, outputs, exc):
    logging.error('STOP: %s', exc)
    if not path.exists():
        report(path, 'STOP', now, log, before, outputs, ['- Execution stopped; do not proceed.'], [str(exc)])
    raise SystemExit(2)


def amendment_quote():
    lines = [line for line in text(DIRECTIVE).splitlines() if line.startswith('> **\u0627\u0635\u0644\u0627\u062d\u06cc\u0647 \u06f1 (')]
    require(len(lines) == 1, 'Expected exactly one supervisor amendment blockquote.')
    return lines[0]


def prior_pass(work):
    p = AUDIT / f'task2_work{work}_report.md'
    require('- Status: PASS\n' in text(p), f'Work {work} is not PASS. Stop.')
    return p


def amendment_gate():
    p = AUDIT / 'amendment_1.md'
    require(amendment_quote() in text(p).splitlines(), 'Amendment text differs from supervisor source.')
    require('2026-12-01' in text(p), 'Amendment date missing.')
    require('STOP \u2190 \u0639\u0628\u0648\u0631 \u0628\u0627 \u0627\u0635\u0644\u0627\u062d\u06cc\u0647\u200c\u06cc \u06f1' in text(QUALITY), 'Authorized Step 5 note missing.')
    return p

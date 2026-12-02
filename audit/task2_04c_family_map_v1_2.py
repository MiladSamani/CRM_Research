"""Task 2 Work 4C: approved, volume-only revision of the family map.
Place this file and the exact supervisor directive in the project's audit/.
Requires explicit --supervisor-approved. Standard library only.
"""
import argparse
import csv
import hashlib
import json
import logging
from collections import Counter
from datetime import datetime
from pathlib import Path

AUDIT = Path(__file__).resolve().parent
ROOT = AUDIT.parent
OLD = AUDIT / 'descriptor_family_map.csv'
V11 = AUDIT / 'descriptor_family_map_v1_1.csv'
V11_VOLUME = AUDIT / 'family_volume_v1_1.csv'
V11_DIFF = AUDIT / 'family_map_diff_v1_0_to_v1_1.csv'
INVENTORY = AUDIT / 'water_wastewater_complaint_types.csv'
PRIOR = AUDIT / 'task2_work4b_report.md'
DIRECTIVE = AUDIT / 'student_task2_work4C.md'
README = ROOT / 'README.md'
MAP = AUDIT / 'descriptor_family_map_v1_2.csv'
DIFF = AUDIT / 'family_map_diff_v1_1_to_v1_2.csv'
VOLUME = AUDIT / 'family_volume_v1_2.csv'
REPORT = AUDIT / 'task2_work4c_report.md'
OUTPUTS = (MAP, DIFF, VOLUME, REPORT)
MARKER = 'Task 2 Work 4C - Family map v1.2'
OLD_FIELDS = ('complaint_type','descriptor','count','proposed_family','rationale','ambiguous')
FIELDS11 = ('complaint_type','descriptor','count','family_v1_0','family_v1_1','changed','ambiguous','ambiguity_note','sensitivity_alt_family','rationale_name_based','official_definition_paraphrase','official_source_url','official_access_date','official_conflict')
FIELDS12 = FIELDS11 + ('family_v1_2','supervisor_decision_note')
VOLUME_FIELDS = ('family','count','percent_of_26700')
KEY = ('Sewer Maintenance','Catch Basin Search')
DRAIN = 'آبرو و زهکشی خیابانی'
SEARCH = 'جست‌وجوی اموال در آبرو'
OTHER = 'سایر'
YES, NO = 'بله', 'خیر'
NOTE = 'تصمیم سرپرست: خانواده‌ی مستقل بر پایه‌ی تعریف رسمی'
# Fixed before execution, from the approved Work 4B output and new directive.
EXPECTED11 = {'شیر آتش‌نشانی':4726, DRAIN:5673, 'فاضلاب: برگشت، بو، سرریز manhole':3914, 'کیفیت و کدری آب':2988, 'نشتی، لوله‌ی اصلی، قطعی، فشار':5955, 'کنتور، مصرف و حفاظت آب':828, 'کیت سرب':2502, OTHER:114}
EXPECTED12 = {**EXPECTED11, DRAIN:5225, SEARCH:448}
# Prior approved data reconstructed from the student's exact Work 4 terminal
# table using the previous Work 4B script. These are canonical content hashes,
# not claimed byte-level hashes of the student's v1.1 file.
OLD_LOGICAL_SHA = 'd55e363695f5031d6444913483cf5b07a7dc47a91b55959563a25a7df46f36c3'
V11_LOGICAL_SHA = '23c0acd2eb2331e52f0e5d422c4abc5315aca4c049a1aa2151dd8c00a7f9647d'
DIRECTIVE_SHA = '9B75FB8CC44382FB0431BFD09E5948C5E0A28332A050A08AED19C0CD7581E5C1'
RULES = (
    'Run only after supervisor approval; --supervisor-approved is the student confirmation. The supplied directive records approval of Work 4B and the new family decision.',
    'Read only name/count aggregate maps and supporting documentation; never open raw survey data, satisfaction, or dissatisfaction reason columns; no linkage or modelling.',
    'Freeze inputs: before/after SHA-256 must match except the authorized README append. Validate previous map logical hashes and exact approved volume counts.',
    'Expected: 46 unique exact complaint_type/descriptor pairs, positive integer counts summing to 26700, exactly one pair changed: Sewer Maintenance / Catch Basin Search (448).',
    'Copy v1.1 columns exactly, add family_v1_2 for every pair and supervisor_decision_note (blank except the selected pair). Only Catch Basin Search changes family, to the new independent family. Its changed flag becomes yes; its official_conflict stays unchanged (yes).',
    'Preserve every other prior field and changed flag. The inherited changed column still records prior changes; it is not a v1.1-to-v1.2 indicator. The new diff uses comparison of family_v1_1 and family_v1_2, not the inherited flag.',
    'Expected v1.2: drainage=5225, item retrieval=448, Other=114, all six remaining previous family counts unchanged; nine families total. Percent denominator 26700; count only.',
    'Stop on any schema/count/content/hash discrepancy or unauthorized change. Never overwrite existing outputs; Work 5 remains separate.'
)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def rel(path):
    return path.relative_to(ROOT).as_posix()


def logical_sha(rows):
    data = json.dumps(sorted(rows, key=key), ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


def key(row):
    return row['complaint_type'], row['descriptor']


def count(s):
    require(isinstance(s, str) and s.isascii() and s.isdigit() and int(s)>0, f'Invalid count: {s!r}')
    return int(s)


def read_csv(path, fields):
    with path.open('r', encoding='utf-8-sig', newline='') as f:
        r = csv.DictReader(f, strict=True)
        require(tuple(r.fieldnames or ()) == tuple(fields), f'Unexpected columns in {path.name}: {r.fieldnames!r}')
        rows = list(r)
    require(all(None not in row and all(v is not None for v in row.values()) for row in rows), f'Malformed CSV in {path.name}')
    return rows


def validate_pairs(rows, label):
    keys = [key(r) for r in rows]
    require(len(keys)==46 and len(set(keys))==46, f'{label}: expected 46 unique pairs, got {len(keys)} rows, {len(set(keys))} unique')
    require(sum(count(r['count']) for r in rows)==26700, f'{label}: total is not 26700')
    return {key(r): r for r in rows}


def totals(rows, family_field):
    c = Counter()
    for r in rows:
        c[r[family_field]] += count(r['count'])
    return dict(c)


def build(old, prior, volume11, diff11, inventory):
    old_by_key = validate_pairs(old, 'v1.0')
    prior_by_key = validate_pairs(prior, 'v1.1')
    require(logical_sha(old)==OLD_LOGICAL_SHA, 'v1.0 logical hash differs from previously reported map')
    require(logical_sha(prior)==V11_LOGICAL_SHA, 'v1.1 logical hash differs from approved reconstructed map; report, do not repair')
    require(old_by_key.keys()==prior_by_key.keys(), 'v1.0 and v1.1 pairs differ')
    for k,r in prior_by_key.items():
        require(r['count']==old_by_key[k]['count'] and r['family_v1_0']==old_by_key[k]['proposed_family'], f'v1.0/v1.1 cross-check failed: {k!r}')
    pairs, type_counts = {}, {}
    for r in inventory:
        k=(r['Complaint Type'],r['Descriptor'])
        n=count(r['count'])
        if r['level']=='complaint_type_descriptor':
            require(k not in pairs, f'Duplicate inventory pair {k!r}')
            pairs[k]=n
        elif r['level']=='complaint_type':
            require(k[0] not in type_counts, f'Duplicate inventory type {k[0]!r}')
            type_counts[k[0]]=n
        else:
            raise ValueError(f'Unexpected inventory level: {r["level"]!r}')
    require(pairs=={k:count(r['count']) for k,r in prior_by_key.items()}, 'Pair counts differ from independent inventory')
    aggregated=Counter()
    for (c,d),n in pairs.items(): aggregated[c]+=n
    require(dict(aggregated)==type_counts, 'Independent inventory type totals do not reconcile')
    require(totals(prior,'family_v1_1')==EXPECTED11, 'v1.1 family totals differ from approved Work 4B')
    require(len(volume11)==8 and len({r['family'] for r in volume11})==8, 'v1.1 volume must have 8 unique families')
    require({r['family']:count(r['count']) for r in volume11}==EXPECTED11, 'v1.1 volume file differs from approved totals')
    for r in volume11:
        require(abs(float(r['percent_of_26700'])-100*count(r['count'])/26700)<=0.00000051, f'v1.1 volume percentage mismatch: {r["family"]}')
    require(diff11==[r for r in prior if r['changed']==YES], 'v1.1 diff file does not match previous change flags')
    require(KEY in prior_by_key, 'Catch Basin Search pair missing')
    target=prior_by_key[KEY]
    require(count(target['count'])==448 and target['family_v1_1']==DRAIN, 'Catch Basin Search count or prior family differs')
    require(target['official_conflict']==YES and bool(target['official_source_url']), 'Catch Basin Search official conflict/source differs from Work 4B')
    out=[]
    for r in prior:
        is_target=key(r)==KEY
        new={**r, 'family_v1_2':SEARCH if is_target else r['family_v1_1'], 'supervisor_decision_note':NOTE if is_target else ''}
        if is_target: new['changed']=YES
        out.append(new)
    validate_pairs(out,'v1.2')
    for r,new in zip(prior,out):
        changed_old_fields={f for f in FIELDS11 if r[f]!=new[f]}
        require(changed_old_fields <= ({'changed'} if key(r)==KEY else set()), f'Unauthorized prior field change {key(r)!r}: {changed_old_fields!r}')
        require(new['official_conflict']==r['official_conflict'], f'Official conflict changed: {key(r)!r}')
        require(new['supervisor_decision_note']==(NOTE if key(r)==KEY else ''), f'Unexpected decision note: {key(r)!r}')
    diff=[r for r in out if r['family_v1_2']!=r['family_v1_1']]
    require(len(diff)==1 and key(diff[0])==KEY and diff[0]['changed']==YES, 'Expected exactly one v1.1-to-v1.2 change')
    t=totals(out,'family_v1_2')
    require(t==EXPECTED12, f'v1.2 totals differ from expected: observed={t!r}')
    family_order=list(EXPECTED11)
    family_order.insert(family_order.index(DRAIN)+1,SEARCH)
    volume=[{'family':f,'count':t[f],'percent_of_26700':f'{100*t[f]/26700:.6f}'} for f in family_order]
    return out,diff,volume


def write_csv(path, fields, rows):
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    # Verify a round trip, without replacing anything.
    require(read_csv(path, fields)==[{k:str(v) for k,v in r.items()} for r in rows],f'Output roundtrip failed: {path.name}')


def append_readme(status, old):
    require(README.read_bytes()==old, 'README changed during run')
    require(MARKER not in old.decode('utf-8-sig'), 'README already has Work 4C marker')
    nl='\r\n' if old.count(b'\r\n')>old.count(b'\n')/2 else '\n'
    lines=[f'### {MARKER}', '', f'- Status: {status}', '- [Supervisor directive](audit/student_task2_work4C.md)', '- [Audit report](audit/task2_work4c_report.md)']
    if status=='PASS':
        lines += ['- Work 4B accepted. Catch Basin Search (448 responses) assigned to its own family before outcome analysis.', '- [Family map v1.2](audit/descriptor_family_map_v1_2.csv)', '- [v1.1 to v1.2 diff](audit/family_map_diff_v1_1_to_v1_2.csv)', '- [Family volumes only](audit/family_volume_v1_2.csv)', '- Prior maps preserved; Work 5 remains separate. No satisfaction tables or models before SAP.']
    else:
        lines += ['- Stop; report discrepancies to the supervisor. Do not start Work 5.']
    data=(nl*2+nl.join(lines)+nl).encode('utf-8')
    with README.open('ab') as f: f.write(data)
    require(README.read_bytes()==old+data,'README append verification failed')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--supervisor-approved', action='store_true', help='Confirm the supervisor has authorized Work 4C.')
    args=parser.parse_args()
    if not args.supervisor_approved:
        parser.error('Supervisor approval must be confirmed before execution; no audit files written.')
    now=datetime.now().astimezone()
    log=AUDIT/f'task2_work4c_{now:%Y%m%d_%H%M%S_%f}.log'
    logging.basicConfig(level=logging.INFO,format='%(asctime)s | %(levelname)s | %(message)s',handlers=[logging.FileHandler(log,encoding='utf-8',mode='x'),logging.StreamHandler()],force=True)
    logging.info('TASK 2 WORK 4C | %s',now.isoformat())
    for rule in RULES: logging.info('PREDECLARED: %s',rule)
    before={}; discrepancies=[]; details=[]; status='STOP'; readme_old=None; new_outputs=[]
    inputs=(OLD,V11,V11_VOLUME,V11_DIFF,INVENTORY,PRIOR,DIRECTIVE,README,Path(__file__).resolve())
    try:
        for p in inputs:
            require(p.is_file(), f'Missing input: {rel(p)}')
            before[p]=sha(p)
        require(not any(p.exists() for p in OUTPUTS),'One or more outputs already exist; preserve them, do not rerun over them')
        require(before[DIRECTIVE]==DIRECTIVE_SHA,'Supervisor directive byte hash differs from supplied file; report, do not alter it')
        require('- Status: PASS' in PRIOR.read_text(encoding='utf-8-sig').splitlines(),'Work 4B is not PASS')
        readme_old=README.read_bytes()
        require(MARKER not in readme_old.decode('utf-8-sig'),'README already has Work 4C marker')
        rows,diff,volume=build(read_csv(OLD,OLD_FIELDS),read_csv(V11,FIELDS11),read_csv(V11_VOLUME,VOLUME_FIELDS),read_csv(V11_DIFF,FIELDS11),read_csv(INVENTORY,('level','Complaint Type','Descriptor','count','percent_of_subset')))
        require(all(sha(p)==h for p,h in before.items()),'Input changed during scan')
        details += [f'- Unique pairs: {len(rows)}.', f'- Rows represented: {sum(count(r["count"]) for r in rows)}.', f'- New family membership changes: {len(diff)}; only {KEY[0]} / {KEY[1]}.', f'- Catch Basin Search: {diff[0]["count"]} responses; official_conflict preserved as {diff[0]["official_conflict"]}.', f'- Decision note: {NOTE}.', '- Other prior fields, including previous ambiguity and sensitivity notes, unchanged. The inherited changed flag is not reset for other pairs; use the one-row diff to identify this revision.', '- Previous v1.0 and v1.1 maps and counts verified against approved logical hashes, prior volume, prior diff, and independent inventory.', '', '## Family volume (counts only)', '| Family | Count | Percent of 26700 |', '|---|---:|---:|']
        details += [f'| {r["family"]} | {r["count"]} | {r["percent_of_26700"]} |' for r in volume]
        for p,fields,data in ((MAP,FIELDS12,rows),(DIFF,FIELDS12,diff),(VOLUME,VOLUME_FIELDS,volume)):
            write_csv(p,fields,data); new_outputs.append(p)
        require(all(sha(p)==h for p,h in before.items()),'Input changed before README append')
        require(all(sha(p)==h for p,h in before.items() if p!=README),'Protected input changed')
        append_readme('PASS',readme_old)
        require(all(sha(p)==h for p,h in before.items() if p!=README),'Input changed after README append')
        status='PASS'
    except Exception as exc:
        discrepancies.append(str(exc)); logging.error('STOP: %s',exc)
        if readme_old is not None and README.is_file() and README.read_bytes()==readme_old and MARKER not in readme_old.decode('utf-8-sig'):
            try: append_readme('STOP',readme_old)
            except Exception as e: discrepancies.append(f'Could not append STOP note: {e}')
    after={p:sha(p) if p.is_file() else 'MISSING' for p in before}
    for p,h in before.items():
        if p!=README and after[p]!=h:
            discrepancies.append(f'Protected input changed: {rel(p)}'); status='STOP'
    report=['# Task 2 Work 4C - Family map v1.2','',f'- Status: {status}',f'- Run: {now.isoformat()}',f'- Log: {rel(log)}','', '## Predeclared definitions', *[f'- {r}' for r in RULES], '', '## Details', *details, '', '## Input SHA-256 (before / after)', '| Input | Before | After |','|---|---|---|', *[f'| {rel(p)} | {h} | {after[p]} |' for p,h in before.items()], '', '- README is the only authorized append-only modification.', '', '## Discrepancies', *([f'- {x}' for x in discrepancies] or ['- None observed.']), '', '## Outputs (this run)', *[f'- {rel(p)}' for p in new_outputs], f'- {rel(REPORT)}', f'- {rel(log)}', '', '- Raw survey not opened. No satisfaction values read or written. No source record modified, deleted, merged, imputed or linked. No modelling. Prior maps preserved. Work 5 is separate.', '']
    if status!='PASS': report += ['- STOP: Do not use partial outputs or proceed to Work 5. Report to the supervisor.', '']
    if not REPORT.exists():
        with REPORT.open('x',encoding='utf-8',newline='\n') as f: f.write('\n'.join(report))
    else:
        logging.error('Existing report preserved; new failure in log %s',log.name)
    logging.info('WORK 4C STATUS: %s | report=%s',status,REPORT)
    return 0 if status=='PASS' else 2


if __name__=='__main__':
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""Task 3 count-only audit helpers. No source writes; outputs use exclusive creation."""
from pathlib import Path
from datetime import datetime
import csv, hashlib, io, logging, re, sys

AUDIT=Path(__file__).resolve().parent
ROOT=AUDIT.parent
README=ROOT/'README.md'
DIRECTIVE=AUDIT/'student_task3_v2_lock_audit_simulation.md'
DIRECTIVE_SHA='961198D9F2294480361851E2A27D29FCA4BFBD4153B3B35C3CEA0D131725AF09'
RAW=ROOT/'data/raw/311_resolution_satisfaction_survey.csv'
RAW_SHA='FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F'
PROPOSAL_SHA='E2A3DF5C7F38E327CC4B6F78F621372795073A8A3D6CE47B6AC14E99851D84EC'
FORBIDDEN={'satisfaction response','dissatisfaction reason','overall_satisfaction','dissatisfaction_reason'}
class StopAudit(Exception): pass
def require(condition,message):
    if not condition: raise StopAudit(message)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest().upper()
def capture(paths): return {p:sha(p) for p in paths}
def verify_hash(p,expected): require(sha(p)==expected,f'SHA-256 mismatch: {p.name}; do not repair.')
def rel(p): return p.relative_to(ROOT).as_posix()
def read_allowed(p,cols):
    import pandas as pd
    require(not FORBIDDEN.intersection(c.casefold() for c in cols),'Forbidden fields requested')
    with p.open('r',encoding='utf-8-sig',newline='') as f: header=next(csv.reader(f),[])
    require(len(header)==len(set(header)),f'Duplicate headers: {p.name}')
    require(set(cols)<=set(header),f'Missing columns: {p.name}: {set(cols)-set(header)}')
    logging.info('READ %s usecols=%s',rel(p),cols)
    d=pd.read_csv(p,encoding='utf-8-sig',usecols=cols,dtype=str,keep_default_na=False,na_filter=False,on_bad_lines='error')
    logging.info('LOADED %s columns=%s rows=%s',rel(p),list(d.columns),len(d))
    assert set(d.columns)==set(cols) and not FORBIDDEN.intersection(c.casefold() for c in d.columns)
    require(set(d.columns)==set(cols) and not FORBIDDEN.intersection(c.casefold() for c in d.columns),'Unexpected or forbidden loaded columns')
    logging.info('ASSERT PASS: no satisfaction or dissatisfaction fields loaded')
    return d.loc[:,cols]
def status_of(p):
    with p.open('r',encoding='utf-8-sig') as f:
        for line in f:
            if line.startswith('- Status:'): return line.split(':',1)[1].strip()
    return None
def uint(s):
    require(isinstance(s,str) and re.fullmatch(r'[0-9]+',s) is not None,f'Invalid count: {s!r}')
    return int(s)
def pct(n,d): return f'{100*n/d:.6f}' if d else ''
def csv_bytes(rows,fields=None):
    s=io.StringIO(newline='')
    if fields is None:
        require(bool(rows),'Empty CSV needs field list'); fields=list(rows[0])
    w=csv.DictWriter(s,fieldnames=fields,lineterminator='\n'); w.writeheader(); w.writerows(rows)
    return s.getvalue().encode('utf-8-sig')
def md_bytes(text): return (text.rstrip()+'\n').encode('utf-8')
def run_audit(section,rules,inputs,outputs,compute,readme_note):
    stamp=datetime.now().astimezone(); tag=stamp.strftime('%Y%m%d_%H%M%S_%f')
    log=AUDIT/f'task3_{section}_{tag}.log'; report=AUDIT/f'task3_{section}_report.md'
    logging.basicConfig(level=logging.INFO,format='%(asctime)s | %(levelname)s | %(message)s',handlers=[logging.FileHandler(log,encoding='utf-8'),logging.StreamHandler(sys.stdout)],force=True)
    logging.info('TASK 3 %s | %s',section,stamp.isoformat())
    for rule in rules: logging.info('PREDECLARED: %s',rule)
    before={}; after={}; created=[]; details=[]; discrepancies=[]; status='STOP'
    inputs=list(dict.fromkeys(inputs+[DIRECTIVE,Path(__file__).resolve(),README]))
    try:
        require(not any(p.exists() for p in [report,*outputs]),'Existing output(s): do not overwrite or rerun.')
        require(all(p.is_file() for p in inputs),'Missing input(s): '+', '.join(rel(p) for p in inputs if not p.is_file()))
        before=capture(inputs); verify_hash(DIRECTIVE,DIRECTIVE_SHA)
        details,files=compute()
        require(set(files)==set(outputs),'Unexpected output inventory')
        require(before==capture(inputs),'Input hash changed before publication; STOP')
        for p,data in files.items():
            with p.open('xb') as f:f.write(data)
            created.append(p)
            require(p.read_bytes()==data,f'Output byte verification failed: {p.name}')
        old=README.read_bytes()
        note='\n\n'+readme_note+'\n'+'\n'.join('- '+rel(p) for p in [*created,report,log])+'\n'
        with README.open('ab') as f:f.write(note.encode('utf-8'))
        require(README.read_bytes().startswith(old),'README not append-only')
        after=capture(inputs)
        require(all(after[p]==before[p] for p in inputs if p!=README),'Input changed after publication; STOP')
        status='PASS'
    except Exception as e:
        discrepancies.append(f'{type(e).__name__}: {e}'); logging.error('%s',discrepancies[-1])
        try: after=capture([p for p in inputs if p.is_file()])
        except Exception as err: discrepancies.append(f'Hash check failed: {err}')
    if report.exists():report=AUDIT/f'task3_{section}_STOP_{tag}.md'
    lines=[f'# Task 3 {section}', '', f'- Status: {status}', f'- Run: {stamp.isoformat()}', f'- Log: {rel(log)}', '', '## Predeclared definitions', *['- '+r for r in rules], '', '## Details', *(['- '+r for r in details] or ['- No completed checks to report.']), '', '## Input SHA-256 (before / after)', '| Input | Before | After |','|---|---|---|']
    for p in inputs:lines.append(f'| {rel(p)} | {before.get(p,"not captured")} | {after.get(p,"not captured")} |')
    lines+=['','## Discrepancies',*(['- '+r for r in discrepancies] or ['- None observed.']),'','## Outputs (this run)',*['- '+rel(p) for p in [*created,report,log]],'', '- No raw record modified, deleted, merged, imputed or linked. No modelling, outcome table, or outcome column requested. README is the only permitted append-only input change.']
    with report.open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(lines)+'\n')
    for r in details:logging.info('%s',r)
    logging.info('TASK 3 %s STATUS: %s | report=%s',section,status,report)
    return 0 if status=='PASS' else 2

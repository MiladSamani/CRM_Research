# -*- coding: utf-8 -*-
from pathlib import Path
from datetime import datetime
import hashlib, logging, csv, re, sys, io
from collections import Counter
import pandas as pd

AUDIT=Path(__file__).resolve().parent
ROOT=AUDIT.parent
README=ROOT/'README.md'
DIRECTIVE=AUDIT/'student_task2_work5_and_4E.md'
DIRECTIVE_SHA='224DB5B706B561E4FBE4F47C6C2AD664D83884B2747BFD73D0A4D446B2021006'
RAW=ROOT/'data/raw/311_resolution_satisfaction_survey.csv'
RAW_SHA='FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F'
FORBIDDEN={'Satisfaction Response','Dissatisfaction Reason','overall_satisfaction','dissatisfaction_reason'}
class StopAudit(Exception): pass
def require(condition,message):
    if not condition: raise StopAudit(message)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest().upper()
def capture(paths):
    return {p:sha(p) for p in paths}
def verify_hash(p,expected):
    require(sha(p)==expected,f'SHA-256 mismatch: {p.name}; do not repair.')
def relative(p):
    return p.relative_to(ROOT).as_posix()
def read_allowed(p,cols):
    require(not FORBIDDEN.intersection(cols),f'Forbidden requested fields: {p.name}')
    # Only the header is inspected; data are projected with usecols.
    with p.open('r',encoding='utf-8-sig',newline='') as f:
        header=next(csv.reader(f),[])
    require(len(header)==len(set(header)),f'Duplicate headers: {p.name}')
    require(set(cols)<=set(header),f'Missing required columns in {p.name}: {set(cols)-set(header)}')
    logging.info('READ %s usecols=%s',relative(p),cols)
    d=pd.read_csv(p,encoding='utf-8-sig',usecols=cols,dtype=str,keep_default_na=False,na_filter=False,on_bad_lines='error')
    logging.info('LOADED %s columns=%s rows=%s',relative(p),list(d.columns),len(d))
    assert set(d.columns)==set(cols) and not FORBIDDEN.intersection(d.columns)
    require(set(d.columns)==set(cols) and not FORBIDDEN.intersection(d.columns),'Forbidden or unexpected columns loaded')
    logging.info('ASSERT PASS: no satisfaction or dissatisfaction fields loaded')
    return d.loc[:,cols]
def uint(x):
    require(isinstance(x,str) and re.fullmatch(r'[0-9]+',x) is not None,f'Invalid count: {x!r}')
    return int(x)
def pct(n,d): return round(100*n/d,6) if d else ''
def csv_bytes(rows,fields=None):
    if isinstance(rows,pd.DataFrame):
        return rows.to_csv(index=False,lineterminator='\n').encode('utf-8-sig')
    s=io.StringIO(newline='')
    if fields is None:
        require(bool(rows),'No columns for empty CSV')
        fields=list(rows[0])
    w=csv.DictWriter(s,fieldnames=fields,lineterminator='\n')
    w.writeheader(); w.writerows(rows)
    return s.getvalue().encode('utf-8-sig')
def status_of(p):
    # Read only status line, not underlying statistics.
    with p.open('r',encoding='utf-8-sig') as f:
        for line in f:
            if line.startswith('- Status:'): return line.split(':',1)[1].strip()
    return None
def append_readme(text):
    old=README.read_bytes()
    with README.open('ab') as f: f.write(('\n\n'+text.rstrip()+'\n').encode('utf-8'))
    require(README.read_bytes().startswith(old),'README not append-only')
def run_audit(work,rules,inputs,outputs,compute,readme_text):
    stamp=datetime.now().astimezone()
    tag=stamp.strftime('%Y%m%d_%H%M%S_%f')
    log=AUDIT/f'task2_work{work}_{tag}.log'
    report=AUDIT/f'task2_work{work}_report.md'
    logging.basicConfig(level=logging.INFO,format='%(asctime)s | %(levelname)s | %(message)s',
        handlers=[logging.FileHandler(log,encoding='utf-8'),logging.StreamHandler(sys.stdout)],force=True)
    logging.info('TASK 2 WORK %s | %s | pandas=%s',work,stamp.isoformat(),pd.__version__)
    for rule in rules: logging.info('PREDECLARED: %s',rule)
    before={}; after={}; created=[]; details=[]; discrepancies=[]; status='STOP'
    try:
        require(not any(p.exists() for p in [report,*outputs]),'Existing output(s): do not overwrite or rerun.')
        require(all(p.is_file() for p in inputs), 'Missing input(s): '+', '.join(relative(p) for p in inputs if not p.is_file()))
        before=capture(inputs)
        verify_hash(DIRECTIVE,DIRECTIVE_SHA)
        status,details,discrepancies,files=compute()
        require(set(files)==set(outputs),'Unexpected output list.')
        after=capture(inputs)
        require(before==after,'Input hash changed during audit. No output published.')
        # STOP at the final temporal gate still publishes the completed descriptive audit.
        for p,data in files.items():
            with p.open('xb') as f: f.write(data)
            created.append(p)
        append_readme(readme_text(status,details,discrepancies,created+[report,log]))
        after=capture(inputs)
        require(all(after[p]==before[p] for p in inputs if p!=README),'Input changed; stop and report.')
    except Exception as e:
        status='STOP'; discrepancies.append(f'{type(e).__name__}: {e}')
        logging.error('%s',discrepancies[-1])
        try: after=capture([p for p in inputs if p.is_file()])
        except Exception as e2: discrepancies.append(f'Could not finish hash check: {e2}')
    if report.exists():
        report=AUDIT/f'task2_work{work}_STOP_{tag}.md'
    lines=[f'# Task 2 Work {work} audit','',f'- Status: {status}',f'- Run: {stamp.isoformat()}',f'- Log: {relative(log)}','','## Predeclared definitions']
    lines += ['- '+x for x in rules]
    lines += ['','## Details']+['- '+x for x in details]
    lines += ['','## Input SHA-256 (before / after)','| Input | Before | After |','|---|---|---|']
    for p in inputs: lines.append(f'| {relative(p)} | {before.get(p,"not checked")} | {after.get(p,"not checked")} |')
    lines += ['','## Discrepancies']+['- '+x for x in (discrepancies or ['None observed.'])]
    lines += ['','## Outputs (this run)']+['- '+relative(p) for p in created+[report,log]]
    lines += ['','- No source record modified, deleted, merged, imputed or linked. No modelling or outcome table. No outcome fields requested by the code. Review log for executed column assertions.']
    with report.open('x',encoding='utf-8',newline='\n') as f: f.write('\n'.join(lines)+'\n')
    for d in details: logging.info('%s',d)
    logging.info('WORK %s STATUS: %s | report=%s',work,status,report)
    return 0 if status=='PASS' else 2

PROPOSAL=AUDIT/'resolution_group_map_proposal.csv'
COUNTS=AUDIT/'resolution_text_counts.csv'
PRIOR=AUDIT/'task2_work4d_report.md'
PROPOSAL_SHA='E2A3DF5C7F38E327CC4B6F78F621372795073A8A3D6CE47B6AC14E99851D84EC'
VERIFIED=AUDIT/'resolution_group_counts_verified.csv'
DISAGREE=AUDIT/'resolution_group_disagreements.csv'
EXPECTED={'R1':(5893,5903),'R2':(8004,8108),'R3':(2150,2152),'R4':(5601,5740),'R5':(985,1022),'R6':(285,295),'R7':(89,874),'R8':(0,1785),'R9':(75,821)}
TOTALS={'Core':23082,'Extended':26700}
PROPOSAL_COLS=['resolution_text','proposed_group_code','proposed_group_name','ambiguous','core_count','extended_count']
COUNT_COLS=['scope','resolution_text','category_kind','count']
RULES=[
 'Use only frozen Work 4D aggregate text counts and the supplied supervisor proposal, no raw survey or outcome fields. Proposal SHA-256 at receipt: '+PROPOSAL_SHA,
 'Exact string lookup, no normalization, no keyword rules, no reassignment. The literal display label (خالی) represents an empty field only when category_kind=empty; any collision with an exact nonempty label stops.',
 'Each of 104 Extended texts must appear once in the proposal, each with a group; Core has 79 observed categories. Absent Core text means zero, not a missing value. Counts must match independently for every text in both scopes.',
 'Expected group totals fixed by directive; ambiguity flag بله means ambiguous, blank means not flagged. Expected Core ambiguous rows=1632. No ambiguity or group changes.',
 'Optional disagreements are fixed exact-text annotations from reading the proposal, not keyword-based classification. Counts use the original proposal only. No disagreement changes PASS unless an actual verification condition fails.',
 'PASS verifies counts only; map remains PROPOSED until supervisor approves and commits the locked version. No overwrite; append README only.'
]
# Exact-string annotations prewritten from the uploaded proposal.
ANNOTATIONS={'The Department of Environmental Protection has investigated this complaint and found that debris was obstructing the catch basin.': ('R4', 'R7', 'متن فقط وجود مانع را تأیید می\u200cکند و انجام پاک\u200cسازی یا اقدام اصلاحی را بیان نمی\u200cکند.'), 'The Department of Environmental Protection has investigated this complaint. Upon investigation, a defect was found done.': ('R4', 'R7', 'عبارت found done نامفهوم است و انجام اقدام اصلاحی را با قطعیت بیان نمی\u200cکند.'), 'The Department of Environmental Protection has investigated this complaint. Surcharge conditions have been confirmed and is attributed to a defective sewer.': ('R4', 'R7', 'خرابی شبکه تأیید شده است اما انجام تعمیر یا اقدام عملیاتی ذکر نشده است.'), 'The Department of Environmental Protection has investigated this complaint. Surcharge conditions have been confirmed, due to either a pump station malfunction, high tides, water main break, or another issue.': ('R4', 'R7', 'علت احتمالی سرریز بیان شده است، نه اقدام اصلاحی انجام\u200cشده.'), 'The Department of Environmental Protection has investigated this complaint. The repair was referred to a contractor for further action.': ('R4', 'R3', 'ارجاع تعمیر به پیمانکار برای اقدام بعدی است و انجام تعمیر را اثبات نمی\u200cکند.'), 'The Department of Environmental Protection closed all wastewater treatment plant doors, windows and hatches to prevent plant odors from escaping.': ('R7', 'R4', 'بستن درها و پنجره\u200cها اقدام عملیاتی مشخص برای کنترل بو است.'), 'The Department of Environmental Protection determined that there was a mechanical equipment failure at the wastewater treatment plant. Repairs have been scheduled or completed.': ('R4', 'R7', 'زمان\u200cبندی یا تکمیل تعمیر دو حالت متفاوت\u200cاند و متن تکمیل اقدام را قطعی نمی\u200cکند.'), 'The Department of Environmental Protection checked all plant processes to ensure all equipment is running normally.': ('R7', 'R2', 'بررسی تجهیزات و عادی بودن عملکرد به بازدید بدون یافتن شرایط قابل رفع نزدیک\u200cتر است.')}

def compute():
    verify_hash(PROPOSAL,PROPOSAL_SHA)
    require(status_of(PRIOR)=='PASS','Work 4D report is not PASS')
    p=read_allowed(PROPOSAL,PROPOSAL_COLS)
    c=read_allowed(COUNTS,COUNT_COLS)
    require(len(p)==104 and p.resolution_text.is_unique,'Proposal does not have 104 unique exact texts')
    require(set(p.proposed_group_code)==set(EXPECTED),'Missing or unexpected group code')
    require(p.proposed_group_name.ne('').all() and p.resolution_text.ne('').all(),'Empty text label or group name')
    require(set(p.ambiguous)<= {'','بله'},'Unexpected ambiguity flag')
    require(set(c.scope)==set(TOTALS),'Unexpected scope in Work 4D counts')
    require(set(c.category_kind)<= {'empty','exact'},'Unexpected category kind')
    require(((c.category_kind=='empty')==(c.resolution_text=='(خالی)')).all(),'Empty-label mismatch or collision with literal nonempty text')
    require(c.resolution_text.ne('').all(),'Unlabelled text')
    require(not c.duplicated(['scope','resolution_text']).any(),'Duplicate exact text in same scope')
    counts={s:{} for s in TOTALS}
    for r in c.itertuples(index=False):
        n=uint(r.count); require(n>0,'Nonpositive Work 4D observed count')
        counts[r.scope][r.resolution_text]=n
    require(len(counts['Extended'])==104 and len(counts['Core'])==79,'Unexpected unique category count in Work 4D')
    require(set(counts['Core'])<=set(counts['Extended']),'Core text missing from Extended')
    for s,n in TOTALS.items(): require(sum(counts[s].values())==n,f'{s} Work 4D count total differs')
    pkeys=set(p.resolution_text)
    require(pkeys==set(counts['Extended']), 'Text set discrepancy. Missing from proposal: '+repr(sorted(set(counts['Extended'])-pkeys))+'; extra in proposal: '+repr(sorted(pkeys-set(counts['Extended']))))
    totals={g:[0,0] for g in EXPECTED}; names={}; ntexts=Counter(); core_texts=Counter()
    amb_n=amb_texts=0; mismatches=[]; notes=[]
    for r in p.itertuples(index=False):
        text=r.resolution_text; g=r.proposed_group_code
        a,b=counts['Core'].get(text,0),counts['Extended'][text]
        if (uint(r.core_count),uint(r.extended_count))!=(a,b):
            mismatches.append(f'{text!r}: proposal {(r.core_count,r.extended_count)} vs Work 4D {(a,b)}')
        if a>b: mismatches.append(f'Core exceeds Extended: {text!r}')
        if g in names and names[g]!=r.proposed_group_name: mismatches.append(f'Inconsistent group name: {g}')
        names[g]=r.proposed_group_name
        if (g=='R9')!=(text=='(خالی)'): mismatches.append(f'Empty-group mismatch: {text!r}')
        totals[g][0]+=a; totals[g][1]+=b; ntexts[g]+=1; core_texts[g]+=a>0
        if r.ambiguous=='بله': amb_n+=a; amb_texts+=1
        if text in ANNOTATIONS:
            expected_group,alt,reason=ANNOTATIONS[text]
            require(expected_group==g,'Annotation current group differs; stop, no remapping')
            notes.append(dict(resolution_text=text,current_group=g,suggested_group=alt,reason=reason))
    require(len(notes)==len(ANNOTATIONS),'An annotated exact text was not found')
    for g,v in totals.items():
        if tuple(v)!=EXPECTED[g]: mismatches.append(f'{g}: observed {tuple(v)}, expected {EXPECTED[g]}')
    if amb_n!=1632: mismatches.append(f'Ambiguous Core rows {amb_n} != 1632')
    require(not mismatches,'Verification mismatches:\n'+'\n'.join(mismatches))
    group_rows=[dict(group_code=g,group_name=names[g],core_count=totals[g][0],extended_count=totals[g][1],
                     core_text_categories=core_texts[g],extended_text_categories=ntexts[g]) for g in EXPECTED]
    details=['All 104 exact Extended texts matched; 79 observed Core categories. Both scope counts matched for every text.',
             f'Core total={sum(v[0] for v in totals.values())}; Extended total={sum(v[1] for v in totals.values())}.',
             f'Ambiguous proposal text categories={amb_texts}; ambiguous Core rows={amb_n}.',
             *[f'{g}: Core={v[0]}, Extended={v[1]}' for g,v in totals.items()],
             f'Exact-text reviewer disagreements={len(notes)}; no assignments changed.',
             'The proposal remains PROPOSED; PASS is numerical verification only. Supervisor alone locks/approves the mapping.']
    return 'PASS',details,[],{VERIFIED:csv_bytes(group_rows),DISAGREE:csv_bytes(notes,['resolution_text','current_group','suggested_group','reason'])}

def readme_text(status,details,discrepancies,paths):
    return '### Task 2 Work 4E - Resolution group proposal verification\n\n- Status: '+status+' (proposal remains unapproved for analysis)\n- No outcome fields loaded; no text reassigned.\n'+'\n'.join('- '+relative(p) for p in paths)

def main():
    return run_audit('4e',RULES,[PROPOSAL,COUNTS,PRIOR,DIRECTIVE,Path(__file__).resolve(),README],
                     [VERIFIED,DISAGREE],compute,readme_text)
if __name__=='__main__': sys.exit(main())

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

from bisect import bisect_right
from itertools import product
from io import BytesIO

PRIOR=AUDIT/'task2_work4d_report.md'
PRIOR_MONTHS=AUDIT/'year_month_by_scope_counts.csv'
SCOPE=AUDIT/'water_wastewater_scope_v1_1.md'
SCOPE_SHA='356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44'
TARGET_REPORT=AUDIT/'target_audit_notes.md'
RAW_COLS=['Unique Key','Agency Acronym','Complaint Type','Descriptor','Borough','Resolution Description','Survey Year','Survey Month']
CORE=('Water Maintenance','Sewer Maintenance','Water Quality')
EXT=CORE+('Water Conservation','Lead','Waste Water Treatment Plant','Dry Weather Discharge')
SCOPES=('all','full DEP','Core','Extended')
EXPECTED={'all':588662,'full DEP':41508,'Core':23082,'Extended':26700}
EXPECTED_SEP={'full DEP':77,'Core':54,'Extended':57}
BOUNDARY={'2022-09','2026-11'}
MONTHS=[f'{y:04d}-{m:02d}' for y in range(2022,2027) for m in range(1,13) if '2022-09'<=f'{y:04d}-{m:02d}'<='2026-11']
ANOMALY=[f'2023-{m:02d}' for m in range(7,12)]
MONTHLY=AUDIT/'monthly_counts.csv'
PLOT=AUDIT/'monthly_plot.png'
ANOM=AUDIT/'anomaly_2023_09.csv'
LOW=AUDIT/'low_months.csv'
SPLIT=AUDIT/'split_options.md'
MISSING=AUDIT/'resolution_missing_by_month.csv'
SERIAL=AUDIT/'key_part2_serial_gaps.csv'
RULES=[
 'Only the eight supervisor-authorized raw columns with pandas usecols, all strings, exact empties retained. No satisfaction or dissatisfaction fields loaded; assert exact projection. Raw bytes may be hashed without decoding.',
 'Frozen raw hash and approved scope v1.1; exact DEP acronym. Core and Extended complaint types per scope. Prior Step 3 has zero target missing; no target read or negative class verification at this stage.',
 'Calendar axis 2022-09 to 2026-11 inclusive, zero-fill aggregate cells only. Boundary months flagged, not counted as valid. Valid month >=30 rows and not a boundary; low month <30 rows, including zero.',
 'Monthly output contains all and full DEP only. Recompute and verify every Core and Extended month against Work 4D year_month_by_scope_counts.csv, then reference that existing file; no duplicate monthly count table for those scopes. Plot all four scopes.',
 'Anomaly counts by exact acronym (including empty), July-November 2023; all observed agencies shown even if zero in window, plus all-agency total. Report observed counts only, no causal or outage attribution.',
 'Resolution missingness in Extended: exact empty text only; type-by-month grid and separate type, month and overall margins. Percent within stratum and share of all missing rows; no threshold for concentration, report top counts and shares.',
 'Part 2 of Unique Key: two exact 8-digit ASCII parts, part 2 positive and unique. Monthly min/max, and missing integers in [1, monthly maximum] relative to all observed keys in the frozen snapshot, not within the month or elapsed time. Global summary for [1, global max]. No feature or precise time ordering.',
 'Full calendar year = all 12 months valid. Strict coverage interpretation: at least three consecutive complete calendar training years before a later full calendar test year. Also list 36+ valid training months with full-calendar test, and rolling 36+12 month alternatives separately, not chosen or accepted as substitutes.',
 'Final coverage gate after requested descriptive outputs: if no strict Core calendar split, STOP; Extended reported as sensitivity. If strict coverage possible, HOLD until negative-class check after SAP. No negative class count or outcome table now. Work 4E is independent.',
 'Official documentation search 2026-12-03: NYC Open Data describes full Unique Key as survey-response identifier; no official definition for the second part located. Sources recorded, no inference of meaning.',
 'Stop on any prohibited field, scope/month/total/hash discrepancy. Never overwrite previous outputs; README append-only.'
]
def month_counts(df):
    return df['calendar_month'].value_counts().reindex(MONTHS,fill_value=0).astype(int).to_dict()
def prior_month_check(q):
    p=read_allowed(PRIOR_MONTHS,['scope','calendar_month','count'])
    require(len(p)==2*len(MONTHS) and not p.duplicated(['scope','calendar_month']).any(),'Work 4D monthly key count or uniqueness mismatch')
    expected_keys={(s,m) for s in ('Core','Extended') for m in MONTHS}
    require(set(zip(p.scope,p.calendar_month))==expected_keys,'Work 4D monthly key set mismatch')
    diffs=[]
    for r in p.itertuples(index=False):
        actual=q[r.scope][r.calendar_month]
        if uint(r.count)!=actual: diffs.append(f'{r.scope}/{r.calendar_month}: 4D={r.count}, recomputed={actual}')
    require(not diffs,'Work 4D monthly mismatch:\n'+'\n'.join(diffs))
def split_options(q):
    lines=['# Temporal split options (coverage only; no selection)','',
           '- Boundary months excluded from validity: 2022-09 and 2026-11.',
           '- A full year has all 12 calendar months present and each has at least 30 responses.',
           '- Negative-class presence: NOT ASSESSED. Verify only after SAP is recorded.',
           '- Strict gate uses complete calendar years for train/test; alternatives below are not authorized substitutions.','']
    strict_n={}
    for s in SCOPES:
        valid={m for m in MONTHS if m not in BOUNDARY and q[s][m]>=30}
        years=[y for y in range(2022,2027) if all(f'{y:04d}-{m:02d}' in valid for m in range(1,13))]
        lines.extend([f'## {s}','- Complete calendar years: '+(', '.join(map(str,years)) or 'none')])
        if s not in ('Core','Extended'):
            lines.append(''); continue
        strict=[]
        for test in years:
            for start in years:
                for end in years:
                    if end-start+1>=3 and end<test and all(y in years for y in range(start,end+1)):
                        strict.append((start,end,test))
        strict_n[s]=len(strict)
        lines.append('- Strict calendar-year options: '+str(len(strict)))
        for start,end,test in strict: lines.append(f'  - Train {start}-01 through {end}-12; test {test}-01 through {test}-12.')
        lines.append('- Contiguous 36+ valid training months followed by a full calendar test year (alternative, not selected):')
        alt=[]
        for test in years:
            i=MONTHS.index(f'{test}-01')
            for j in range(i):
                train=MONTHS[j:i]
                if len(train)>=36 and all(m in valid for m in train):
                    alt.append((train[0],train[-1],MONTHS[i],f'{test}-12'))
        lines.extend(['  - '+f'Train {a} through {b}; test {c} through {d}.' for a,b,c,d in alt] or ['  - None.'])
        roll=[]
        for i in range(len(MONTHS)):
            for j in range(i+36,len(MONTHS)-11):
                tr=MONTHS[i:j]; te=MONTHS[j:j+12]
                if all(m in valid for m in tr+te): roll.append((tr[0],tr[-1],te[0],te[-1]))
        lines.append('- Contiguous 36+ valid training months and 12 valid test months (alternative, not selected):')
        lines.extend(['  - '+f'Train {a} through {b}; test {c} through {d}.' for a,b,c,d in roll] or ['  - None.'])
        lines.append('')
    lines += ['No split selected, no outcome columns loaded. Supervisor decides any change to the full-year condition.']
    return '\n'.join(lines)+'\n',strict_n
def make_plot(q):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(2,1,figsize=(12,7),sharex=True,layout='constrained')
    xs=list(range(len(MONTHS)))
    ax[0].plot(xs,[q['all'][m] for m in MONTHS],label='All organizations')
    for s in ('full DEP','Core','Extended'):
        ax[1].plot(xs,[q[s][m] for m in MONTHS],label=s)
    i=MONTHS.index('2023-09')
    for a in ax:
        a.axvline(i,linestyle='--',linewidth=1,label='Sep 2023')
        a.axvspan(-.5,.5,alpha=.12,color='grey')
        a.axvspan(len(MONTHS)-1.5,len(MONTHS)-.5,alpha=.12,color='grey')
        a.set_ylabel('Response rows'); a.set_ylim(bottom=0); a.legend(loc='best'); a.grid(alpha=.22)
    ticks=list(range(0,len(xs),3))
    if ticks[-1]!=len(xs)-1: ticks.append(len(xs)-1)
    ax[1].set_xticks(ticks,[MONTHS[j] for j in ticks],rotation=45,ha='right')
    ax[1].set_xlabel('Survey year-month (shaded boundary months)')
    fig.suptitle('NYC 311 survey volume | Frozen snapshot | Counts only')
    b=BytesIO(); fig.savefig(b,format='png',dpi=180); plt.close(fig)
    return b.getvalue()
def compute():
    verify_hash(RAW,RAW_SHA); verify_hash(SCOPE,SCOPE_SHA)
    require(status_of(PRIOR)=='PASS','Work 4D status is not PASS')
    # The supervisor explicitly attests zero missing targets in the prior audit;
    # TARGET_REPORT is hashed for provenance only, not parsed for outcomes.
    d=read_allowed(RAW,RAW_COLS)
    require(len(d)==EXPECTED['all'],'Raw record total mismatch')
    require(d['Survey Year'].str.fullmatch(r'[0-9]{4}').all(),'Invalid year')
    require(d['Survey Month'].str.fullmatch(r'(?:0?[1-9]|1[0-2])').all(),'Invalid month')
    d['calendar_month']=d['Survey Year']+'-'+d['Survey Month'].str.zfill(2)
    require(set(d.calendar_month)<=set(MONTHS),'Unexpected month outside frozen axis')
    dep=d[d['Agency Acronym']=='DEP']
    ext=dep[dep['Complaint Type'].isin(EXT)]
    core=ext[ext['Complaint Type'].isin(CORE)]
    frames={'all':d,'full DEP':dep,'Core':core,'Extended':ext}
    for s,df in frames.items(): require(len(df)==EXPECTED[s],f'{s} total mismatch')
    q={s:month_counts(df) for s,df in frames.items()}
    for s,v in q.items(): require(sum(v.values())==EXPECTED[s],f'{s} month sum mismatch')
    for m in MONTHS: require(q['all'][m]>=q['full DEP'][m]>=q['Extended'][m]>=q['Core'][m],f'Scope nesting differs: {m}')
    prior_month_check(q)
    for s,n in EXPECTED_SEP.items(): require(q[s]['2023-09']==n,f'September 2023 {s}: expected {n}, observed {q[s]["2023-09"]}')
    monthly=[dict(scope=s,calendar_month=m,response_count=q[s][m],boundary_month=m in BOUNDARY,valid_month=(m not in BOUNDARY and q[s][m]>=30)) for s in ('all','full DEP') for m in MONTHS]
    # Report zero/low only; an empty table with header is valid.
    low=[dict(scope=s,calendar_month=m,response_count=q[s][m],boundary_month=m in BOUNDARY) for s in SCOPES for m in MONTHS if q[s][m]<30]
    codes=sorted(d['Agency Acronym'].unique())
    a=d[d.calendar_month.isin(ANOMALY)].groupby(['Agency Acronym','calendar_month']).size().to_dict()
    anomaly=[dict(level='agency',agency_acronym=code,calendar_month=m,response_count=int(a.get((code,m),0))) for code in codes for m in ANOMALY]
    for m in ANOMALY:
        n=sum(int(a.get((code,m),0)) for code in codes)
        require(n==q['all'][m] and int(a.get(('DEP',m),0))==q['full DEP'][m],f'Anomaly margins differ: {m}')
        anomaly.append(dict(level='all',agency_acronym='',calendar_month=m,response_count=n))
    miss=ext.assign(empty=ext['Resolution Description'].eq(''))
    total_missing=int(miss["empty"].sum())
    counts=miss.groupby(['Complaint Type','calendar_month'])['empty'].agg(['size','sum'])
    missing_rows=[]
    def add(level,typ,m,n,b):
        missing_rows.append(dict(level=level,complaint_type=typ,calendar_month=m,row_count=int(n),empty_resolution_count=int(b),empty_percent=pct(int(b),int(n)),share_of_all_extended_empty_percent=pct(int(b),total_missing)))
    for typ,m in product(EXT,MONTHS):
        n,b=counts.loc[(typ,m)] if (typ,m) in counts.index else (0,0)
        add('type_month',typ,m,n,b)
    for typ in EXT:
        sub=miss[miss['Complaint Type']==typ]; add('type',typ,'',len(sub),sub["empty"].sum())
    for m in MONTHS:
        sub=miss[miss.calendar_month==m]; add('month','',m,len(sub),sub["empty"].sum())
    add('overall','','',len(miss),total_missing)
    for level in ('type_month','type','month','overall'):
        r=[x for x in missing_rows if x['level']==level]
        require(sum(x['row_count'] for x in r)==EXPECTED['Extended'] and sum(x['empty_resolution_count'] for x in r)==total_missing,f'Missingness margins differ: {level}')
    # .empty is a DataFrame property; use explicit column for all counts.
    require(total_missing==821,'Extended empty-resolution count differs from Work 4D')
    require(d['Unique Key'].str.fullmatch(r'[0-9]{8}-[0-9]{8}').all(),'Unexpected key structure')
    serial=d['Unique Key'].str.slice(9).astype('int64')
    require(serial.gt(0).all() and serial.is_unique,'Nonpositive or repeated part 2; no repair')
    serial_sorted=sorted(serial.tolist())
    require(len(serial_sorted)==EXPECTED['all'],'Part 2 count mismatch')
    serial_rows=[]
    for m in MONTHS:
        v=serial[d.calendar_month==m]
        if len(v):
            lo,hi=int(v.min()),int(v.max())
            present=bisect_right(serial_sorted,hi)
            serial_rows.append(dict(level='month',calendar_month=m,row_count=len(v),numeric_min=lo,numeric_max=hi,interval_start=1,interval_end=hi,observed_in_interval_entire_snapshot=present,missing_in_interval_entire_snapshot=hi-present))
        else:
            serial_rows.append(dict(level='month',calendar_month=m,row_count=0,numeric_min='',numeric_max='',interval_start='',interval_end='',observed_in_interval_entire_snapshot='',missing_in_interval_entire_snapshot=''))
    hi=serial_sorted[-1]
    serial_rows.append(dict(level='all',calendar_month='',row_count=len(serial_sorted),numeric_min=serial_sorted[0],numeric_max=hi,interval_start=1,interval_end=hi,observed_in_interval_entire_snapshot=len(serial_sorted),missing_in_interval_entire_snapshot=hi-len(serial_sorted)))
    split,strict=split_options(q)
    details=[f'{s}: rows={sum(q[s].values())}; low (<30) months={sum(n<30 for n in q[s].values())}; valid nonboundary months={sum(m not in BOUNDARY and n>=30 for m,n in q[s].items())}' for s in SCOPES]
    details+=['Core/Extended: every monthly row count matched Work 4D. Refer to audit/year_month_by_scope_counts.csv; monthly_counts.csv stores all/DEP only.',
              'September 2023 counts (descriptive, no causal attribution): '+', '.join(f'{s}={q[s]["2023-09"]}' for s in SCOPES)+'.',
              f'Extended empty resolution text: {total_missing}/{len(miss)} ({pct(total_missing,len(miss))}%).']
    for level,label in [('type','complaint_type'),('month','calendar_month'),('type_month',None)]:
        rr=sorted([x for x in missing_rows if x['level']==level],key=lambda x:-x['empty_resolution_count'])
        top=rr[0]
        name=top[label] if label else f'{top["complaint_type"]}/{top["calendar_month"]}'
        details.append(f'Highest empty count by {level}: {name}, {top["empty_resolution_count"]} of {total_missing} empty rows ({top["share_of_all_extended_empty_percent"]}%). Within-stratum empty percent={top["empty_percent"]}.')
    lead=next(x for x in missing_rows if x['level']=='type_month' and x['complaint_type']=='Lead' and x['calendar_month']=='2024-11')
    details.append(f'Lead / 2024-11: {lead["empty_resolution_count"]} empty of {lead["row_count"]} rows ({lead["empty_percent"]}%).')
    details+= [f'Part 2 global numeric min/max={serial_sorted[0]}/{hi}; {hi-len(serial_sorted)} integers absent in [1,{hi}] in this frozen snapshot. Not a time sequence or feature.',
               'Official meaning of second part: یافت نشد (not found). Accessed 2026-12-03: https://data.cityofnewyork.us/City-Government/311-Resolution-Satisfaction-Survey/5ijn-vbdv and https://www.nyc.gov/site/311reporting/311-reports/resolution-satisfaction.page . Full key documented only as survey-response ID; no inference for individual parts.',
               f'Strict calendar split options Core={strict["Core"]}, Extended={strict["Extended"]}. Alternatives listed, not selected.',
               'Negative class: not checked; only after supervisor SAP.']
    status='STOP' if strict['Core']==0 else 'HOLD'
    issues=['Temporal coverage: no strict three complete training calendar years plus one later complete test year in Core. Alternatives require supervisor decision/amendment.'] if status=='STOP' else []
    return status,details,issues,{MONTHLY:csv_bytes(monthly),PLOT:make_plot(q),ANOM:csv_bytes(anomaly),
        LOW:csv_bytes(low,['scope','calendar_month','response_count','boundary_month']),
        SPLIT:split.encode('utf-8'),MISSING:csv_bytes(missing_rows),SERIAL:csv_bytes(serial_rows)}

def readme_text(status,details,discrepancies,paths):
    return '### Task 2 Work 5 - Count-only temporal audit (updated directive)\n\n- Status: '+status+'\n- No outcome fields loaded; no split selected. Class presence pending SAP.\n- Core/Extended monthly counts: audit/year_month_by_scope_counts.csv (Work 4D, independently reconciled).\n'+'\n'.join('- '+relative(p) for p in paths)

def main():
    return run_audit('5',RULES,[RAW,SCOPE,TARGET_REPORT,PRIOR,PRIOR_MONTHS,DIRECTIVE,Path(__file__).resolve(),README],
      [MONTHLY,PLOT,ANOM,LOW,SPLIT,MISSING,SERIAL],compute,readme_text)
if __name__=='__main__': sys.exit(main())

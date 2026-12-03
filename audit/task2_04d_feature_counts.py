"""Task 2 Work 4D: feature-only counts, never load outcome values.
Place this script and student_task2_work4D.md in audit/. Requires pandas.
No external linkage, no raw edits, no category pooling decisions.
"""
from collections import Counter
from datetime import datetime
from pathlib import Path
import csv
import hashlib
import logging
import stat
import pandas as pd

AUDIT = Path(__file__).resolve().parent
ROOT = AUDIT.parent
RAW = ROOT / 'data/raw/311_resolution_satisfaction_survey.csv'
README = ROOT / 'README.md'
DIRECTIVE = AUDIT / 'student_task2_work4D.md'
SCOPE = AUDIT / 'water_wastewater_scope_v1_1.md'
MAP0 = AUDIT / 'descriptor_family_map.csv'
MAP11 = AUDIT / 'descriptor_family_map_v1_1.csv'
MAP12 = AUDIT / 'descriptor_family_map_v1_2.csv'
VOL12 = AUDIT / 'family_volume_v1_2.csv'
DIFF12 = AUDIT / 'family_map_diff_v1_1_to_v1_2.csv'
REPORT4C = AUDIT / 'task2_work4c_report.md'
INVENTORY = AUDIT / 'water_wastewater_complaint_types.csv'
PRIOR_MONTHS = AUDIT / 'water_wastewater_core_extended_counts.csv'
WORK5_MONTHS = AUDIT / 'monthly_counts.csv'
REPORT = AUDIT / 'task2_work4d_report.md'
MONTH_OUT = AUDIT / 'year_month_by_scope_counts.csv'
OUTPUTS = [AUDIT / f for f in ('resolution_text_counts.csv','resolution_by_family_counts.csv','borough_by_family_counts.csv','rare_categories_report.csv')]
MARKER = 'Task 2 Work 4D - Feature-only counts'
USECOLS = ['Agency Acronym','Complaint Type','Descriptor','Borough','Resolution Description','Survey Year','Survey Month']
FORBIDDEN = {'Satisfaction Response','Dissatisfaction Reason'}
CORE = ('Water Maintenance','Sewer Maintenance','Water Quality')
EXTENDED = CORE + ('Water Conservation','Lead','Waste Water Treatment Plant','Dry Weather Discharge')
TOTALS = {'Core':23082,'Extended':26700}
FULL_ROWS = 588662
DEP_ROWS = 41508
MONTHS = [f'{i//12:04d}-{i%12+1:02d}' for i in range(2022*12+8,2026*12+11)]
THRESHOLDS = (10,20,30,50,100)
RES = 'Resolution Description'
EMPTY = '(خالی)'
REST = 'بقیه'
SEARCH_KEY = ('Sewer Maintenance','Catch Basin Search')
DRAIN = 'آبرو و زهکشی خیابانی'
SEARCH = 'جست‌وجوی اموال در آبرو'
NOTE = 'تصمیم سرپرست: خانواده‌ی مستقل بر پایه‌ی تعریف رسمی'
FAMILIES = {'شیر آتش‌نشانی':4726,DRAIN:5225,SEARCH:448,'فاضلاب: برگشت، بو، سرریز manhole':3914,'کیفیت و کدری آب':2988,'نشتی، لوله‌ی اصلی، قطعی، فشار':5955,'کنتور، مصرف و حفاظت آب':828,'کیت سرب':2502,'سایر':114}
FIELDS11 = ['complaint_type','descriptor','count','family_v1_0','family_v1_1','changed','ambiguous','ambiguity_note','sensitivity_alt_family','rationale_name_based','official_definition_paraphrase','official_source_url','official_access_date','official_conflict']
FIELDS12 = FIELDS11 + ['family_v1_2','supervisor_decision_note']
# Previously reported byte hashes, not recomputed from reconstructed data.
FIXED_HASHES = {
    RAW: 'FB88A55F72B182B1A80CC912B47E6B4011DE03511F2EA4C8036B317F795CB79F',
    DIRECTIVE: '096F5C1D2963532EF366F7AB09FBF61B8531DBF1088C13B37186ABE7CA2C2926',
    SCOPE: '356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44',
    MAP0: 'F449610A06AFAB27642556509268FEE98CEA078C5F3604568F0F50483A9D0216',
    MAP11: '209BE71E50A98EA8EBF6938EC716F7FAD47D7C854C7BEE249C393BDB07108023',
    INVENTORY: '6090440DE4279FE26C82BA92F32A287FDEB77AD9E924274000E27D5F18802441',
}
RULES = (
    'Raw pandas.read_csv uses only the seven named usecols, dtype=str, keep_default_na=False, na_filter=False. Assert exact loaded columns and absence of forbidden fields; independently require the same even if Python assertions are disabled. Hash raw bytes opaquely for integrity, never decode excluded values.',
    'Exact DEP acronym, three approved Core types and seven Extended types; all descriptors and all 51 snapshot months, including the two incomplete boundary months. No satisfaction availability or validity filter.',
    'Assign family via exact (Complaint Type, Descriptor) lookup in the approved v1.2 aggregate map, in memory only. This is classification, not linkage with another dataset. No row-level output or raw alteration.',
    'Compare all 46 pair counts against the independent v1.0 inventory and verify v1.2 is exactly the approved single-family revision of v1.1. Verify nine family volumes and prior Work 3 monthly row counts using count columns only.',
    'Exact strings, including whitespace and literal N/A, remain separate; exact empty field displayed as (خالی). category_kind distinguishes empty, exact value, and other aggregate. Count distinct year-month pairs, not month numbers alone; count distinct v1.2 families.',
    'Top 40 Core resolution texts ranked by descending count, ties by ascending exact Unicode string. Empty eligible as a category. Remaining exact texts aggregated into one display row بقیه, not merged records. Wide count tables show all nine approved family columns, including zero columns outside Core, and row totals.',
    'Rare categories use strictly less than 10,20,30,50,100. Empty is one category if present. Thresholds nested, not additive. Report total categories and rows, rare and complementary counts, and empty rows; no threshold selected or category merged.',
    'If Work 5 monthly_counts.csv already exists, read only scope/calendar_month/response_count and reconcile Core/Extended, then reference it instead of creating a duplicate. Otherwise create year_month_by_scope_counts.csv for later reconciliation. Never run Work 5 here.',
    'Expected raw=588662, DEP=41508, Core=23082, Extended=26700, 46 exact pairs. Check every table margin, cross-tab family margins, rare+complement totals, and monthly scope margins. Stop on mismatch or forbidden loaded column. Never overwrite prior outputs; README append-only.'
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest().upper()


def rel(path):
    return path.relative_to(ROOT).as_posix()


def number(s, allow_zero=False):
    require(isinstance(s,str) and s.isascii() and s.isdigit(), f'Invalid count: {s!r}')
    n = int(s)
    require(n >= (0 if allow_zero else 1), f'Invalid count: {s!r}')
    return n


def read_table(path, fields):
    with path.open('r',encoding='utf-8-sig',newline='') as f:
        rd = csv.DictReader(f,strict=True)
        require(list(rd.fieldnames or []) == fields, f'Unexpected columns in {rel(path)}: {rd.fieldnames!r}')
        rows = list(rd)
    require(all(None not in r and all(v is not None for v in r.values()) for r in rows), f'Malformed CSV {rel(path)}')
    return rows


def restricted_read(path, cols):
    require(not (set(cols) & FORBIDDEN), 'Forbidden input column requested')
    logging.info('READ %s | usecols=%r',rel(path),cols)
    df = pd.read_csv(path, usecols=cols, dtype=str, keep_default_na=False, na_filter=False, encoding='utf-8-sig', on_bad_lines='error')
    loaded = list(df.columns)
    logging.info('LOADED %s | columns=%r | rows=%d',rel(path),loaded,len(df))
    require(set(loaded)==set(cols) and len(loaded)==len(cols), 'Unexpected loaded columns')
    require(not (set(loaded) & FORBIDDEN), 'Forbidden outcome column loaded')
    assert set(loaded)==set(cols) and not (set(loaded) & FORBIDDEN)
    logging.info('ASSERT PASS: exact allowed columns, no Satisfaction Response or Dissatisfaction Reason loaded')
    require(not df.isna().any().any(),f'Unexpected parsed null in {rel(path)}; no normalization')
    return df


def pair_key(r):
    return r['complaint_type'],r['descriptor']


def validate_map():
    prev=read_table(MAP11,FIELDS11)
    new=read_table(MAP12,FIELDS12)
    require(len(prev)==len(new)==46,'Map must have exactly 46 rows')
    p={pair_key(r):r for r in prev}
    q={pair_key(r):r for r in new}
    require(len(p)==len(q)==46 and p.keys()==q.keys() and SEARCH_KEY in q,'Map pair keys differ or duplicate')
    for k,r in p.items():
        selected=k==SEARCH_KEY
        expected={**r,'family_v1_2':SEARCH if selected else r['family_v1_1'],'supervisor_decision_note':NOTE if selected else ''}
        if selected:
            require(r['family_v1_1']==DRAIN and r['official_conflict']=='بله' and number(r['count'])==448,'Catch Basin Search prior attributes differ')
            expected['changed']='بله'
        require(q[k]==expected,f'Unauthorized v1.2 map difference: {k!r}')
    require(read_table(DIFF12,FIELDS12)==[q[SEARCH_KEY]],'v1.2 diff must contain exactly the approved changed pair')
    counts={k:number(r['count']) for k,r in q.items()}
    require(set(t for t,d in counts)==set(EXTENDED),'Map types differ from scope')
    inv=read_table(INVENTORY,['level','Complaint Type','Descriptor','count','percent_of_subset'])
    ip, it = {},{}
    for r in inv:
        n=number(r['count']); k=(r['Complaint Type'],r['Descriptor'])
        if r['level']=='complaint_type_descriptor':
            require(k not in ip,f'Duplicate inventory pair {k!r}'); ip[k]=n
        elif r['level']=='complaint_type':
            require(k[0] not in it,f'Duplicate inventory type {k[0]!r}'); it[k[0]]=n
        else:
            raise ValueError('Unexpected inventory level')
    require(ip==counts,'Map pair counts differ from independent inventory')
    by_type=Counter(); by_family=Counter()
    lookup={k:r['family_v1_2'] for k,r in q.items()}
    for k,n in counts.items():
        by_type[k[0]]+=n; by_family[lookup[k]]+=n
    require(dict(by_type)==it,'Inventory type totals differ from pair totals')
    require(dict(by_family)==FAMILIES,'Map family counts differ from Work 4C')
    v=read_table(VOL12,['family','count','percent_of_26700'])
    require(len(v)==len(FAMILIES) and {r['family']:number(r['count']) for r in v}==FAMILIES,'Prior v1.2 volume differs')
    for r in v:
        require(abs(float(r['percent_of_26700'])-100*number(r['count'])/TOTALS['Extended'])<=0.00000051,'Prior v1.2 volume percentage differs')
    require(sum(counts.values())==TOTALS['Extended'] and sum(n for (t,d),n in counts.items() if t in CORE)==TOTALS['Core'],'Map scope totals differ')
    return lookup,counts


def scan(lookup,pair_counts):
    df=restricted_read(RAW,USECOLS)
    require(len(df)==FULL_ROWS,'Frozen raw row total differs')
    dep=df['Agency Acronym'].eq('DEP')
    require(int(dep.sum())==DEP_ROWS,'Frozen DEP count differs')
    extended=df.loc[dep & df['Complaint Type'].isin(EXTENDED),USECOLS].copy()
    del df
    require(len(extended)==TOTALS['Extended'],'Extended row count differs')
    counts=extended.groupby(['Complaint Type','Descriptor'],sort=False,dropna=False).size().to_dict()
    require(counts==pair_counts,'Actual raw pair counts differ from approved map/inventory')
    # Auxiliary columns exist only in the working frame, not in source or row-level output.
    extended['_family']=[lookup[k] for k in zip(extended['Complaint Type'],extended['Descriptor'])]
    y=extended['Survey Year']; m=extended['Survey Month']
    require(bool(y.str.fullmatch('[0-9]{4}').all()) and bool(m.str.fullmatch('[0-9]{1,2}').all()),'Invalid calendar fields')
    require(bool(m.astype(int).between(1,12).all()),'Invalid month number')
    extended['_ym']=y+'-'+m.str.zfill(2)
    require(set(extended['_ym'])==set(MONTHS),'Extended observed months differ from frozen snapshot')
    core=extended.loc[extended['Complaint Type'].isin(CORE)].copy()
    require(len(core)==TOTALS['Core'],'Core row count differs')
    require(extended['_family'].value_counts().to_dict()==FAMILIES,'Raw Extended family margins differ')
    return {'Core':core,'Extended':extended}


def category(value):
    return (EMPTY,'empty') if value=='' else (value,'exact')


def percentage(n,d):
    return f'{100*n/d:.6f}'


def text_counts(scopes):
    rows=[]
    for s,df in scopes.items():
        groups=df.groupby(RES,sort=False,dropna=False).agg(count=('_ym','size'),month_count=('_ym','nunique'),family_count=('_family','nunique'))
        values=sorted(groups.index,key=lambda v:(-int(groups.at[v,'count']),v))
        for v in values:
            r=groups.loc[v]; label,kind=category(v)
            n=int(r['count']); mo=int(r['month_count']); fa=int(r['family_count'])
            require(1<=mo<=min(n,len(MONTHS)) and 1<=fa<=min(n,len(FAMILIES)),'Invalid text group distinct counts')
            rows.append(dict(scope=s,resolution_text=label,category_kind=kind,count=n,percent_of_scope=percentage(n,len(df)),distinct_months=mo,distinct_families=fa))
        require(sum(int(groups.at[v,'count']) for v in values)==TOTALS[s],f'Text counts margin differs: {s}')
        require(len(values)==df[RES].nunique(dropna=False),'Text category count differs')
    return rows


def cross_counts(core, column, top40=False):
    totals=core[column].value_counts(dropna=False).to_dict()
    matrix=core.groupby([column,'_family'],sort=False,dropna=False).size().to_dict()
    values=sorted(totals,key=lambda v:(-int(totals[v]),v)) if top40 else sorted(totals)
    if top40:
        require(len(values)>=40,'Fewer than 40 resolution texts; report, do not invent entries')
        selected=values[:40]; remaining=values[40:]
    else:
        selected=values; remaining=[]
    output=[]
    def make_row(value,kind,keys):
        family_counts={f:sum(int(matrix.get((k,f),0)) for k in keys) for f in FAMILIES}
        n=sum(family_counts.values())
        require(n==sum(int(totals[k]) for k in keys),f'Row margin differs: {column}')
        return {('resolution_text' if top40 else 'borough'):value,'category_kind':kind,**family_counts,'total':n}
    for v in selected:
        label,kind=category(v); output.append(make_row(label,kind,[v]))
    if top40:
        output.append(make_row(REST,'other',remaining))
        require(len(output)==41,'Expected exactly 40 top texts plus remainder')
    require(sum(r['total'] for r in output)==TOTALS['Core'],f'{column} cross-table total differs')
    for f in FAMILIES:
        require(sum(r[f] for r in output)==int(core['_family'].eq(f).sum()),f'{column} family margin differs: {f}')
    return output


def rare_counts(core):
    rows=[]
    for column in ('Descriptor',RES,'Borough'):
        counts=core[column].value_counts(dropna=False)
        total=int(counts.sum()); unique=len(counts)
        require(total==TOTALS['Core'],'Rare category source total differs')
        for threshold in THRESHOLDS:
            rare=counts[counts<threshold]; other=counts[counts>=threshold]
            rc,rr=len(rare),int(rare.sum()); oc,orr=len(other),int(other.sum())
            require(rc+oc==unique and rr+orr==total,'Rare category complement mismatch')
            rows.append(dict(scope='Core',column=column,threshold_lt=threshold,total_unique_categories=unique,total_rows=total,empty_rows=int(counts.get('',0)),rare_categories=rc,rare_rows=rr,nonrare_categories=oc,nonrare_rows=orr))
    return rows


def month_counts(scopes):
    rows=[]
    for s,df in scopes.items():
        counts=df['_ym'].value_counts().to_dict()
        for month in MONTHS:
            rows.append(dict(scope=s,calendar_month=month,count=int(counts.get(month,0))))
        require(sum(r['count'] for r in rows if r['scope']==s)==TOTALS[s],f'Month margin differs: {s}')
    observed={(r['scope'],r['calendar_month']):r['count'] for r in rows}
    prior=restricted_read(PRIOR_MONTHS,['level','scope','calendar_month','record_count'])
    prior=prior.loc[prior['level'].eq('month')]
    require(len(prior)==len(observed),'Prior Work 3 monthly row count differs')
    expected={(r.scope,r.calendar_month):number(r.record_count,True) for r in prior.itertuples(index=False)}
    require(len(expected)==len(prior) and expected==observed,'Work 3 monthly count-only margins differ')
    if WORK5_MONTHS.exists():
        work5=restricted_read(WORK5_MONTHS,['scope','calendar_month','response_count'])
        work5=work5.loc[work5['scope'].isin(TOTALS)]
        actual={(r.scope,r.calendar_month):number(r.response_count,True) for r in work5.itertuples(index=False)}
        require(len(actual)==len(work5) and actual==observed,'Existing Work 5 count-only margins differ')
        return rows,True
    return rows,False


def write_csv(path,rows):
    require(bool(rows),f'No rows to write: {rel(path)}')
    fields=list(rows[0])
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)
    require(read_table(path,fields)==[{k:str(v) for k,v in r.items()} for r in rows],f'CSV round-trip failed: {rel(path)}')


def append_readme(old,status,paths,reuse):
    require(README.read_bytes()==old,'README changed during run')
    require(MARKER.encode() not in old,'Work 4D README marker already exists')
    nl='\r\n' if old.count(b'\r\n')>old.count(b'\n')/2 else '\n'
    lines=[f'### {MARKER}','',f'- Status: {status}',f'- [Directive]({rel(DIRECTIVE)})',f'- [Script](audit/{Path(__file__).name})',f'- [Audit report]({rel(REPORT)})']
    lines.extend(f'- [{p.name}]({rel(p)})' for p in paths)
    if reuse: lines.append(f'- Existing count-only monthly margins: [{WORK5_MONTHS.name}]({rel(WORK5_MONTHS)}) (no duplicate file).')
    lines.append('- Work 5 remains separate. No threshold selected, no outcome analysis or record changes.' if status=='PASS' else '- Stop and report discrepancies; do not use partial outputs or proceed.')
    data=(nl*2+nl.join(lines)+nl).encode('utf-8')
    with README.open('ab') as f: f.write(data)
    require(README.read_bytes()==old+data,'README append verification failed')


def main():
    now=datetime.now().astimezone()
    log=AUDIT/f'task2_work4d_{now:%Y%m%d_%H%M%S_%f}.log'
    logging.basicConfig(level=logging.INFO,format='%(asctime)s | %(levelname)s | %(message)s',handlers=[logging.FileHandler(log,encoding='utf-8',mode='x'),logging.StreamHandler()],force=True)
    logging.info('TASK 2 WORK 4D | %s | pandas=%s',now.isoformat(),pd.__version__)
    for rule in RULES: logging.info('PREDECLARED: %s',rule)
    logging.info('PREDECLARED raw usecols: %r',USECOLS)
    inputs=[RAW,DIRECTIVE,SCOPE,MAP0,MAP11,MAP12,VOL12,DIFF12,REPORT4C,INVENTORY,PRIOR_MONTHS,README,Path(__file__).resolve()]
    if WORK5_MONTHS.exists(): inputs.append(WORK5_MONTHS)
    before={}; after={}; created=[]; details=[]; discrepancies=[]; status='STOP'; old=None; reuse=False
    try:
        require(not any(p.exists() for p in [*OUTPUTS,MONTH_OUT,REPORT]),'Existing Work 4D outputs found; do not overwrite or rerun')
        for p in inputs:
            require(p.is_file(),f'Missing input: {rel(p)}'); before[p]=sha(p)
        old=README.read_bytes()
        require(MARKER.encode() not in old,'README already has Work 4D entry')
        for p,h in FIXED_HASHES.items(): require(before[p]==h,f'Frozen input hash mismatch: {rel(p)}; report, do not repair')
        require(not (RAW.stat().st_mode & stat.S_IWRITE),'Raw CSV is not read-only')
        require('- Status: PASS' in REPORT4C.read_text(encoding='utf-8-sig').splitlines(),'Work 4C is not PASS')
        lookup,pairs=validate_map()
        scopes=scan(lookup,pairs)
        rc=text_counts(scopes)
        fc=cross_counts(scopes['Core'],RES,True)
        bc=cross_counts(scopes['Core'],'Borough')
        rare=rare_counts(scopes['Core'])
        monthly,reuse=month_counts(scopes)
        require(reuse==(WORK5_MONTHS in before),'Work 5 monthly input appeared/disappeared during run')
        for p,h in before.items(): require(sha(p)==h,f'Input changed during scan: {rel(p)}')
        require(not (RAW.stat().st_mode & stat.S_IWRITE),'Raw read-only attribute changed')
        for s,df in scopes.items():
            n=sum(r['count'] for r in rc if r['scope']==s)
            require(n==TOTALS[s],f'Resolution text count differs: {s}')
            details.append(f'- {s}: rows={len(df)}; resolution text categories={df[RES].nunique(dropna=False)} (empty rows={int(df[RES].eq("").sum())}); observed family categories={df["_family"].nunique()}; monthly rows sum={sum(r["count"] for r in monthly if r["scope"]==s)}.')
        details.extend([f'- Core resolution x family: {len(fc)} display rows, total={sum(r["total"] for r in fc)}, remainder rows={fc[-1]["total"]}.',f'- Core borough x family: {len(bc)} categories, total={sum(r["total"] for r in bc)}.',f'- Rare category report: {len(rare)} rows; each threshold row reconciles separately to {TOTALS["Core"]}; rows must not be summed across thresholds.',f'- 46 raw pair counts reconcile to v1.2 and independent inventory; all family and month margins verified.', '- Existing Work 5 count-only month margins matched; no duplicate monthly file created.' if reuse else '- Work 5 monthly output absent; separate count-only monthly file generated for subsequent reconciliation.','- No outcomes loaded: raw usecols and loaded column assertion recorded in log. Prior monthly tables restricted to row-count columns only.'])
        for d in details: logging.info('%s',d)
        for p,rows in zip(OUTPUTS,[rc,fc,bc,rare]):
            write_csv(p,rows); created.append(p)
        if not reuse: write_csv(MONTH_OUT,monthly); created.append(MONTH_OUT)
        for p,h in before.items(): require(sha(p)==h,f'Input changed before README append: {rel(p)}')
        append_readme(old,'PASS',created,reuse)
        status='PASS'
    except Exception as exc:
        discrepancies.append(str(exc)); logging.error('STOP: %s',exc)
        # Preserve existing evidence and append a stop note only to an untouched README.
        if old is not None and README.read_bytes()==old and MARKER.encode() not in old:
            try: append_readme(old,'STOP',created,reuse)
            except Exception as e: discrepancies.append(f'Could not append STOP note: {e}')
    for p,h in before.items():
        try: after[p]=sha(p) if p.is_file() else 'MISSING'
        except Exception as e: after[p]='UNAVAILABLE'; discrepancies.append(f'Unable to verify {rel(p)}: {e}'); status='STOP'
        if p!=README and after[p]!=h:
            discrepancies.append(f'Protected input changed: {rel(p)}'); status='STOP'
    if status=='STOP' and not discrepancies: discrepancies.append('STOP; see log')
    report_path=REPORT if not REPORT.exists() else AUDIT/f'task2_work4d_STOP_{now:%Y%m%d_%H%M%S_%f}.md'
    lines=['# '+MARKER,'',f'- Status: {status}',f'- Run: {now.isoformat()}',f'- Log: {rel(log)}','','## Predeclared definitions',*[f'- {r}' for r in RULES],'','## Details',*details,'','## Input SHA-256 (before / after)','| Input | Before | After |','|---|---|---|',*[f'| {rel(p)} | {h} | {after[p]} |' for p,h in before.items()],'','- README is the only permitted append-only modification.','','## Discrepancies',*([f'- {d}' for d in discrepancies] or ['- None observed.']),'','## Outputs (this run)',*[f'- {rel(p)}' for p in created],f'- {rel(report_path)}',f'- {rel(log)}','','- No source record modified, deleted, merged, imputed or linked. No model or outcome table. No pooling threshold selected.']
    if status=='PASS': lines += ['- No satisfaction or dissatisfaction values loaded; see exact usecols assertion in log.']
    else: lines += ['- STOP: Do not use partial outputs; do not proceed. Check the log for actual loaded columns and discrepancies.']
    with report_path.open('x',encoding='utf-8',newline='\n') as f: f.write('\n'.join(lines)+'\n')
    logging.info('WORK 4D STATUS: %s | report=%s',status,report_path)
    return 0 if status=='PASS' else 2


if __name__=='__main__':
    raise SystemExit(main())

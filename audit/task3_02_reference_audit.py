# -*- coding: utf-8 -*-
from task3_audit_common import *
import pandas as pd
from collections import defaultdict

LOCKED=AUDIT/'resolution_group_map_locked_v1_0.csv'
PROPOSAL=AUDIT/'resolution_group_map_proposal.csv'
AMEND=AUDIT/'amendment_2.md'
SECTION1=AUDIT/'task3_section1_lock_report.md'
SCOPE=AUDIT/'water_wastewater_scope_v1_1.md'
WORK5=AUDIT/'task2_work5_report.md'
WORK4D=AUDIT/'task2_work4d_report.md'
PREV_MONTH=AUDIT/'monthly_counts.csv'
PREV_FOCAL=AUDIT/'year_month_by_scope_counts.csv'
PREV_ANOM=AUDIT/'anomaly_2023_09.csv'
AGENCY=AUDIT/'agency_audit_v2.csv'
NAMES=AUDIT/'agency_name_map.csv'
TYPES=AUDIT/'complaint_types_by_agency.csv'
SUMMARY=AUDIT/'reference_domain_summary.md'
COLS=['Agency Acronym','Agency Name','Complaint Type','Descriptor','Borough','Survey Year','Survey Month']
CODE,NAME,TYPE,DESC,BOROUGH,YEAR,MONTH=COLS
CORE={'Water Maintenance','Sewer Maintenance','Water Quality'}
EXTENDED=CORE|{'Water Conservation','Lead','Waste Water Treatment Plant','Dry Weather Discharge'}
EXPECTED_TOTALS={'all':588662,'full DEP':41508,'Core':23082,'Extended':26700}
MONTHS=[f'{y}-{m:02d}' for y in range(2022,2027) for m in range(1,13) if '2022-09'<=f'{y}-{m:02d}'<='2026-11']
VALID_WINDOW=MONTHS[1:-1]
BOUNDARY={MONTHS[0],MONTHS[-1]}
ANOMALY=[f'2023-{m:02d}' for m in range(7,12)]
EXPECTED_HASHES={SCOPE:'356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44',PREV_FOCAL:'6DF7B4388C17C3986A992145182F34B5492189563D7AB3E56D6290001303A0B2'}
RULES=[
 'Section 1 PASS, locked and original proposal both match approved hash; amendment and original Work 5 STOP preserved. No SAP or simulation execution.',
 'Raw SHA-256 fixed; use only seven allowed raw columns: '+repr(COLS)+'. All exact strings, exact empties kept. Assert loaded columns and absence of outcomes. Raw bytes hashed only for integrity.',
 'Scope rules fixed: exact DEP acronym; Core three approved complaint types and Extended seven. Check raw=588662, DEP=41508, Core=23082, Extended=26700. No missing-target filter.',
 'Each exact Agency Acronym including blank is a category. Eligibility: >=5000 responses and >=36 distinct valid months in 2022-10..2026-10, each >=30 rows. Primary volume uses all snapshot rows; also compute window volume and test both interpretations. STOP if eligibility differs. No manual inclusion/exclusion.',
 'Counts by acronym, exact complaint type and exact Borough include empty as a distinct category. Valid months need not be consecutive. All observed months retained in descriptive totals, boundary months separately counted. No source filtering export.',
 'Reference cell count = observed distinct (Agency Acronym, Complaint Type, Borough, calendar month) for eligible agencies over full snapshot; additionally report nonboundary and agency-valid-month cell counts to make scope explicit. No simulation cell file at this stage.',
 'Agency-name discrepancies: count exact nonempty names per code and exact nonempty codes per name; blank values flagged separately; report all observed pairs. Do not repair or infer organization identity.',
 'Reconcile all/DEP monthly rows and validity/boundary flags with Work 5; Core/Extended counts with Work 4D; July-Nov 2023 agency counts with Work 5. All aggregate counts checked; any discrepancy STOP.',
 'No target, model, or satisfaction table. No overwrite; append README only.'
]

def display(x):return x if x!='' else '(گمشده)'
def bool_token(x):
    require(x in {'True','False','true','false'},f'Unexpected boolean token {x!r}')
    return x.lower()=='true'
def qmonths(d):return d.calendar_month.value_counts().reindex(MONTHS,fill_value=0).astype(int).to_dict()
def compare_months(path,scopes,countcol,q,flags=False):
    cols=['scope','calendar_month',countcol]+(['boundary_month','valid_month'] if flags else [])
    p=read_allowed(path,cols)
    expected={(s,m) for s in scopes for m in MONTHS}
    require(len(p)==len(expected) and not p.duplicated(['scope','calendar_month']).any() and set(zip(p.scope,p.calendar_month))==expected,f'Monthly key set mismatch: {path.name}')
    diffs=[]
    for r in p.to_dict('records'):
        s,m=r['scope'],r['calendar_month']; n=q[s][m]
        if uint(r[countcol])!=n:diffs.append(f'{s}/{m}: prior {r[countcol]} vs recomputed {n}')
        if flags and (bool_token(r['boundary_month'])!=(m in BOUNDARY) or bool_token(r['valid_month'])!=(m not in BOUNDARY and n>=30)):diffs.append(f'{s}/{m}: boundary/valid flag mismatch')
    require(not diffs, f'{path.name} discrepancies: '+'; '.join(diffs))

def compare_anomaly(d):
    p=read_allowed(PREV_ANOM,['level','agency_acronym','calendar_month','response_count'])
    codes=set(d[CODE]); expected={('agency',c,m) for c in codes for m in ANOMALY}|{('all','',m) for m in ANOMALY}
    require(len(p)==len(expected) and set(zip(p.level,p.agency_acronym,p.calendar_month))==expected,'Work 5 anomaly grid mismatch')
    a=d[d.calendar_month.isin(ANOMALY)].groupby([CODE,'calendar_month']).size().to_dict(); t=d[d.calendar_month.isin(ANOMALY)].calendar_month.value_counts().to_dict()
    diffs=[]
    for r in p.itertuples(index=False):
        n=a.get((r.agency_acronym,r.calendar_month),0) if r.level=='agency' else t.get(r.calendar_month,0)
        if uint(r.response_count)!=n:diffs.append(f'{r.level}/{r.agency_acronym}/{r.calendar_month}: {r.response_count} vs {n}')
    require(not diffs,'Work 5 anomaly discrepancies: '+'; '.join(diffs))

def compute():
    require(status_of(SECTION1)=='PASS','Section 1 not PASS')
    verify_hash(LOCKED,PROPOSAL_SHA);verify_hash(PROPOSAL,PROPOSAL_SHA)
    require(status_of(WORK4D)=='PASS' and status_of(WORK5)=='STOP','Prior Work 4D/5 status mismatch')
    for p,h in EXPECTED_HASHES.items():verify_hash(p,h)
    verify_hash(RAW,RAW_SHA)
    logging.info('pandas=%s',pd.__version__)
    d=read_allowed(RAW,COLS)
    require(d[YEAR].str.fullmatch(r'[0-9]{4}').all() and d[MONTH].str.fullmatch(r'(?:0?[1-9]|1[0-2])').all(),'Invalid year/month strings')
    d['calendar_month']=d[YEAR]+'-'+d[MONTH].str.zfill(2)
    require(set(d.calendar_month)<=set(MONTHS),'Month outside frozen axis')
    dep=d[d[CODE]=='DEP']; core=dep[dep[TYPE].isin(CORE)]; ext=dep[dep[TYPE].isin(EXTENDED)]
    scopes={'all':d,'full DEP':dep,'Core':core,'Extended':ext}
    observed={s:len(z) for s,z in scopes.items()}
    require(observed==EXPECTED_TOTALS,f'Scope totals differ: {observed}')
    q={s:qmonths(z) for s,z in scopes.items()}
    compare_months(PREV_MONTH,['all','full DEP'],'response_count',q,True)
    compare_months(PREV_FOCAL,['Core','Extended'],'count',q)
    compare_anomaly(d)
    agency_rows=[]; type_rows=[]; name_rows=[]; eligible=[]; eligible_months={}
    codes=sorted(set(d[CODE])); names_by=defaultdict(set); codes_by=defaultdict(set)
    pairs=d.groupby([CODE,NAME],sort=True).size().to_dict()
    for (c,n),v in pairs.items():
        if c and n:names_by[c].add(n);codes_by[n].add(c)
    for (c,n),v in pairs.items():
        name_rows.append(dict(agency_acronym=c,agency_display=display(c),agency_name=n,agency_name_display=display(n),count=int(v),code_has_multiple_nonempty_names=len(names_by[c])>1 if c else False,name_has_multiple_nonempty_codes=len(codes_by[n])>1 if n else False,name_missing_code_present=bool(c and not n),code_missing_name_present=bool(n and not c),both_missing=not c and not n))
    for c,z in d.groupby(CODE,sort=True):
        n=len(z); months=qmonths(z); valid=[m for m in VALID_WINDOW if months[m]>=30]; win=sum(months[m] for m in VALID_WINDOW)
        choose=n>=5000 and len(valid)>=36; choose_window=win>=5000 and len(valid)>=36
        require(choose==choose_window,f'Eligibility depends on volume-window interpretation: {c!r}, total={n}, window={win}, valid={len(valid)}; supervisor decision required')
        if choose:eligible.append(c);eligible_months[c]=set(valid)
        types=z.groupby(TYPE,sort=True).size(); ct_b=len(z[[TYPE,BOROUGH]].drop_duplicates())
        require(int(types.sum())==n and sum(months.values())==n,f'Agency count reconciliation failed: {c!r}')
        for t,k in types.items():type_rows.append(dict(agency_acronym=c,agency_display=display(c),complaint_type=t,count=int(k)))
        agency_rows.append(dict(agency_acronym=c,agency_display=display(c),row_count=n,percent_of_all=pct(n,len(d)),distinct_complaint_types=len(types),distinct_complaint_type_borough_pairs=ct_b,valid_month_count=len(valid),first_valid_month=valid[0] if valid else '',last_valid_month=valid[-1] if valid else '',rows_2022_09=months['2022-09'],rows_2026_11=months['2026-11'],incomplete_month_rows=months['2022-09']+months['2026-11'],rows_in_2022_10_to_2026_10=win,reference_include='بله' if choose else 'خیر'))
    require(sum(r['row_count'] for r in agency_rows)==sum(r['count'] for r in name_rows)==sum(r['count'] for r in type_rows)==len(d),'Table margin mismatch')
    for r in agency_rows:
        c=r['agency_acronym']; require(sum(x['count'] for x in name_rows if x['agency_acronym']==c)==r['row_count']==sum(x['count'] for x in type_rows if x['agency_acronym']==c),f'Agency margin mismatch: {c!r}')
    require('DEP' in codes,'DEP absent')
    ref=d[d[CODE].isin(eligible)]; winref=ref[ref.calendar_month.isin(VALID_WINDOW)]
    # Distinct cells are descriptive counts, never row-level exports or model data.
    fields=[CODE,TYPE,BOROUGH,'calendar_month']; cells=len(ref[fields].drop_duplicates()); wincells=len(winref[fields].drop_duplicates())
    validref=winref[[(m in eligible_months[c]) for c,m in zip(winref[CODE],winref.calendar_month)]] if len(winref) else winref
    validcells=len(validref[fields].drop_duplicates())
    require(len(ref)==sum(r['row_count'] for r in agency_rows if r['reference_include']=='بله'),'Reference total mismatch')
    multi_names={c:sorted(v) for c,v in names_by.items() if len(v)>1}; multi_codes={n:sorted(v) for n,v in codes_by.items() if len(v)>1}
    missname=[(c,n,int(v)) for (c,n),v in pairs.items() if c and not n]; misscode=[(c,n,int(v)) for (c,n),v in pairs.items() if n and not c]; both=sum(int(v) for (c,n),v in pairs.items() if not c and not n)
    details=[f'All four scope totals: {observed}.', 'Monthly counts, validity/boundary flags and July-November 2023 agency counts matched Work 4D/5 exactly.',f'Exact acronym categories: {len(codes)} (nonempty={sum(bool(x) for x in codes)}, empty rows={int((d[CODE]=="").sum())}).',f'Reference eligible agencies={len(eligible)}; acronyms={eligible}; all-snapshot rows={len(ref)} ({pct(len(ref),len(d))}% of all); observed cells={cells}.',f'Nonboundary reference rows={len(winref)}, cells={wincells}; agency-valid-month rows={len(validref)}, cells={validcells}.',f'Codes with multiple nonempty names={len(multi_names)}; names with multiple nonempty codes={len(multi_codes)}; missing-name with code rows={sum(v for c,n,v in missname)}; missing-code with name rows={sum(v for c,n,v in misscode)}; both missing rows={both}.','Both interpretations of the 5000-row threshold gave the same membership; no manual agency changes.']
    lines=['# Reference domain summary (count only)','', '- Eligibility: >=5000 rows; >=36 distinct months with >=30 rows in 2022-10..2026-10. No manual changes.','- All-snapshot totals include incomplete boundary months, valid-month counts do not.','- Both all-snapshot and nonboundary row-volume interpretations give identical eligibility.','', *['- '+v for v in details], '', '## Agency inclusion', '| Exact acronym | Rows | Valid months | Included |','|---|---:|---:|---|']
    lines += [f'| {r["agency_display"]} | {r["row_count"]} | {r["valid_month_count"]} | {r["reference_include"]} |' for r in agency_rows]
    lines+=['','## Agency code/name discrepancies','- Multiple nonempty names per code: '+(repr(multi_names) if multi_names else 'None.'),'- Multiple nonempty codes per name: '+(repr(multi_codes) if multi_codes else 'None.'),'- Missing name with code (exact code, name, count): '+(repr(missname) if missname else 'None.'),'- Missing code with name (exact code, name, count): '+(repr(misscode) if misscode else 'None.'),f'- Both missing: {both}.','- These are observed inconsistencies, not repaired identities.','', '- No satisfaction or dissatisfaction fields loaded; no row modified; no model or new outcome analysis.']
    return details,{AGENCY:csv_bytes(agency_rows),NAMES:csv_bytes(name_rows),TYPES:csv_bytes(type_rows),SUMMARY:md_bytes('\n'.join(lines))}

def main():
    return run_audit('section2_4f',RULES,[RAW,LOCKED,PROPOSAL,AMEND,SECTION1,SCOPE,WORK5,WORK4D,PREV_MONTH,PREV_FOCAL,PREV_ANOM,Path(__file__).resolve()],[AGENCY,NAMES,TYPES,SUMMARY],compute,'### Task 3 Section 2 — Work 4F reference domain count audit\n\n- Status: PASS\n- Eligibility applied by count rule only. No real outcome fields loaded. SAP registration remains a separate step.')
if __name__=='__main__':sys.exit(main())

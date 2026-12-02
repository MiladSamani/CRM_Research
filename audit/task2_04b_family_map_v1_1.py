"""Task 2 Work 4B. Run from audit/ with the supervisor directive.
Standard library only. Never opens raw survey data or reads target columns.
"""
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
INVENTORY = AUDIT / 'water_wastewater_complaint_types.csv'
DIRECTIVE = AUDIT / 'student_task2_work4B_work5.md'
PRIOR = AUDIT / 'task2_work4_report.md'
SCOPE = AUDIT / 'water_wastewater_scope_v1_1.md'
AMEND = AUDIT / 'amendment_1.md'
README = ROOT / 'README.md'
MAP = AUDIT / 'descriptor_family_map_v1_1.csv'
DIFF = AUDIT / 'family_map_diff_v1_0_to_v1_1.csv'
VOLUME = AUDIT / 'family_volume_v1_1.csv'
REPORT = AUDIT / 'task2_work4b_report.md'
OUTPUTS = (MAP, DIFF, VOLUME, REPORT)
MARKER = 'Task 2 Work 4B - Family map v1.1'
OLD_FIELDS = ('complaint_type','descriptor','count','proposed_family','rationale','ambiguous')
FIELDS = ('complaint_type','descriptor','count','family_v1_0','family_v1_1','changed','ambiguous','ambiguity_note','sensitivity_alt_family','rationale_name_based','official_definition_paraphrase','official_source_url','official_access_date','official_conflict')
FAMILIES = ('شیر آتش‌نشانی','آبرو و زهکشی خیابانی','فاضلاب: برگشت، بو، سرریز manhole','کیفیت و کدری آب','نشتی، لوله‌ی اصلی، قطعی، فشار','کنتور، مصرف و حفاظت آب','کیت سرب','سایر')
OLD_METER = 'کنتور و مصرف'
YES, NO = 'بله', 'خیر'
WM, WQ, WC, SM = 'Water Maintenance','Water Quality','Water Conservation','Sewer Maintenance'
# These decisions come from the supervisor's table (b), not from satisfaction.
MOVE = {(WQ,'Defective Sampling Station'):8, (WQ,'Drinking Water Information'):25}
NOTES = {(WQ,'Drinking Water Information'):'درخواست اطلاعات است، نه مشکل خدمت.',
         (WC,'Fire Hydrant'):'نوع مشکل مشخص نیست؛ استفاده از شیر در زمینه حفاظت آب.',
         (WM,'Leak'):'محل نامشخص', (WM,'Water in Basement'):'منشأ نامشخص'}
ALT = {(WC,'Fire Hydrant'):FAMILIES[5], (WM,'Leak'):'خانواده‌ی جدا برای Leak (فقط حساسیت)', (WM,'Water in Basement'):FAMILIES[2]}
EXPECTED_COUNTS = {**MOVE, (WC,'Fire Hydrant'):207, (WM,'Leak'):2812, (WM,'Water in Basement'):235}
METER_KEYS = {(WC,d) for d in ('Hose','Roof Tank','Water Meter Broken/Leaking','Water Meter Missing/Stolen','Water Waste')}
SUBSTANTIVE = set(MOVE) | set(NOTES) | set(ALT)
ACCESS = '2026-12-02'
# Official service pages were retrieved on ACCESS. These are service-level
# descriptions, not an independently verified historical code crosswalk.
OFFICIAL = {
    (WM,'Leak'): ('صفحه خدمات گزارش نشتی در خیابان یا پیاده‌رو را پوشش می‌دهد؛ تطابق دقیق برچسب تاریخی Leak با فرم فعلی مستقلاً احراز نشده است.', 'https://portal.311.nyc.gov/article/?kanumber=KA-01234', NO),
    (WM,'Water in Basement'): ('مالک می‌تواند ورود آب از منبع بیرونی به زیرزمین را گزارش کند، به‌جز آب ناشی از بارندگی طوفانی؛ رفع نشتی لوله داخلی بر عهده مالک است.', 'https://portal.311.nyc.gov/article/?kanumber=KA-01509', NO),
    (SM,'Catch Basin Search'): ('این خدمت برای درخواست جست‌وجو و بازیابی اموال شخصی افتاده در آبرو است، نه الزاماً رفع خرابی یا گرفتگی آبرو.', 'https://portal.311.nyc.gov/article/?kanumber=KA-01084', YES),
    (WQ,'Drinking Water Information'): ('این خدمت اطلاعات عمومی درباره کیفیت آب شرب شهر، از جمله سختی آب، تصفیه و فیلتراسیون در محله را ارائه می‌کند.', 'https://portal.311.nyc.gov/article/?kanumber=KA-01402', NO),
    (WC,'Fire Hydrant'): ('در صفحه شکایت شیر آتش‌نشانی، استفاده بدون مجوز از شیر قابل گزارش است؛ این خدمت با حفاظت آب ارتباط دارد، اما تطابق دقیق برچسب تاریخی با فرم فعلی احراز نشده است.', 'https://portal.311.nyc.gov/article/?kanumber=KA-01034', NO),
}
# Byte-level hashes previously reported on the student's actual run.
EXPECTED_HASH = {INVENTORY:'6090440DE4279FE26C82BA92F32A287FDEB77AD9E924274000E27D5F18802441',
                 SCOPE:'356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44',
                 AMEND:'B210B03010ED8074AFE825905E30F8B9E59F8AB520A03E503D596E0FCF871691',
                 DIRECTIVE:'AD75DDEE10D053365ABE71D9C84A680858DEACCB1379C1AA30BAEE5CB4928835'}
# Logical digest of all 46 v1.0 rows in the student's prior terminal output.
# Canonical JSON ignores file line-ending/BOM differences, not field values.
OLD_LOGICAL_SHA = 'd55e363695f5031d6444913483cf5b07a7dc47a91b55959563a25a7df46f36c3'
RULES = (
 'Use only frozen aggregate inventory and v1.0 map; no raw survey, target columns, joins, or modelling.',
 'Expected 46 exact unique pairs, 26700 responses, Other (سایر) 114 after authorized changes; verify independent type and pair totals.',
 'Only two pairs change membership. Rename the meter family globally, including three members not individually enumerated in table (b); this is a label change, not reassignment. Preserve all prior rationale text and ambiguity flags except Drinking Water Information becomes ambiguous. Keep Defective Sampling Station flagged as previously.',
 'Changed=yes means membership, family label, or supervisor-directed ambiguity/sensitivity decision changed. Source enrichment alone is not a classification change. Existing ambiguity notes are carried forward from old rationale. Official metadata only for the five requested pairs; blank = not requested.',
 'Official conflict=yes means the current service definition suggests a substantive mismatch with the intended service-family interpretation; flag for supervisor only. Catch Basin Search is item retrieval, not necessarily a drainage defect. A no flag means no confirmed family conflict, not a verified historical crosswalk.',
 'All thresholds and source notes fixed before scan. Source date 2026-12-02. Stop on any count/schema/hash/unauthorized membership or decision change. No overwrite of existing outputs; append README only.',
)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def rel(path):
    return path.relative_to(ROOT).as_posix()


def read_csv(path, expected):
    with path.open('r',encoding='utf-8-sig',newline='') as f:
        r = csv.DictReader(f,strict=True)
        require(tuple(r.fieldnames or ()) == tuple(expected), f'Unexpected columns in {path.name}: {r.fieldnames!r}')
        rows = list(r)
    require(all(None not in x and all(v is not None for v in x.values()) for x in rows),f'Malformed CSV in {path.name}')
    return rows


def count(s):
    require(s.isascii() and s.isdigit() and int(s)>0, f'Invalid positive integer count: {s!r}')
    return int(s)


def logical_sha(rows):
    data=json.dumps(sorted(rows,key=lambda x:(x['complaint_type'],x['descriptor'])),ensure_ascii=False,sort_keys=True,separators=(',',':'))
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


def build(old, inventory):
    require(len(old)==46, f'v1.0 pair count: {len(old)} (expected 46)')
    keys=[(r['complaint_type'],r['descriptor']) for r in old]
    require(len(set(keys))==len(keys),'Duplicate pair in v1.0 map')
    require(logical_sha(old)==OLD_LOGICAL_SHA,'v1.0 logical content differs from previously reported 46 rows; report, do not repair')
    prior={(r['complaint_type'],r['descriptor']):count(r['count']) for r in old}
    require(sum(prior.values())==26700,'v1.0 total differs from 26700')
    pairs,types={},{}
    for r in inventory:
        c,d,n=r['Complaint Type'],r['Descriptor'],count(r['count'])
        if r['level']=='complaint_type_descriptor':
            require((c,d) not in pairs,f'Duplicate inventory pair {(c,d)!r}')
            pairs[c,d]=n
        elif r['level']=='complaint_type':
            require(c not in types,f'Duplicate type total {c!r}')
            types[c]=n
        else:
            raise ValueError(f'Unexpected inventory level {r["level"]!r}')
    require(pairs==prior,'v1.0 map does not match independent source inventory pair counts')
    aggregated=Counter()
    for (c,d),n in pairs.items(): aggregated[c]+=n
    require(dict(aggregated)==types,'Inventory independent type totals do not reconcile')
    require(all(prior.get(k)==n for k,n in EXPECTED_COUNTS.items()),'A supervisor-listed count differs')
    require(sum(prior[k] for k in ((WC,'Hose'),(WC,'Roof Tank')))==31,'Hose + Roof Tank count differs from 31')
    require({k for k,r in zip(keys,old) if r['proposed_family']==OLD_METER}==METER_KEYS,'Meter-family members differ from prior map')
    require(set(OFFICIAL)<=set(keys),'Official source pair missing')
    require(sum(count(r['count']) for r in old if r['proposed_family']==FAMILIES[7])==81,'Prior Other volume differs from 81')
    out=[]
    for r,k in zip(old,keys):
        f0=r['proposed_family']; f1=f0
        require(f0 in (set(FAMILIES)-{FAMILIES[5]})|{OLD_METER},f'Unexpected family {f0!r}')
        require(r['ambiguous'] in (YES,NO),f'Unexpected ambiguity flag {k!r}')
        if f0==OLD_METER: f1=FAMILIES[5]
        if k in MOVE: f1=FAMILIES[7]
        flag=YES if k==(WQ,'Drinking Water Information') else r['ambiguous']
        note=NOTES.get(k,r['rationale'] if flag==YES else '')
        alt=ALT.get(k,'')
        changed=(f1!=f0 or flag!=r['ambiguous'] or k in NOTES or bool(alt))
        definition,url,conflict=OFFICIAL.get(k,('','',''))
        out.append(dict(complaint_type=k[0],descriptor=k[1],count=prior[k],family_v1_0=f0,family_v1_1=f1,changed=YES if changed else NO,ambiguous=flag,ambiguity_note=note,sensitivity_alt_family=alt,rationale_name_based=r['rationale'],official_definition_paraphrase=definition,official_source_url=url,official_access_date=ACCESS if url else '',official_conflict=conflict))
    by_key={(r['complaint_type'],r['descriptor']):r for r in out}
    changed={k for k,r in by_key.items() if r['changed']==YES}
    require(changed==SUBSTANTIVE|METER_KEYS,f'Unauthorized/missing classification changes: {changed^(SUBSTANTIVE|METER_KEYS)!r}')
    memberships={k for k,r in by_key.items() if r['family_v1_1']!=(FAMILIES[5] if r['family_v1_0']==OLD_METER else r['family_v1_0'])}
    require(memberships==set(MOVE),f'Unauthorized/missing family membership changes: {memberships!r}')
    totals=Counter()
    for r in out: totals[r['family_v1_1']]+=r['count']
    require(len(out)==46 and sum(totals.values())==26700,'Output does not contain 46 pairs and 26700 responses')
    require(set(totals)==set(FAMILIES),'Final family labels differ from the eight prescribed families')
    require(totals[FAMILIES[7]]==114,f'Other count {totals[FAMILIES[7]]}, expected 114; STOP')
    diff=[r for r in out if r['changed']==YES]
    volume=[dict(family=f,count=totals[f],percent_of_26700=round(100*totals[f]/26700,6)) for f in FAMILIES]
    return out,diff,volume


def write_csv(path,fields,rows):
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)


def append_readme(status):
    old=README.read_bytes()
    require(MARKER not in old.decode('utf-8-sig'),'README Work 4B entry already exists; preserve it')
    nl='\r\n' if old.count(b'\r\n')>old.count(b'\n')/2 else '\n'
    body=[f'### {MARKER}', '', f'- Status: {status}', '- Supervisor directive: [Work 4B / Work 5](audit/student_task2_work4B_work5.md)', '- [Audit report](audit/task2_work4b_report.md)']
    if status=='PASS':
        body += ['- [Family map v1.1](audit/descriptor_family_map_v1_1.csv)', '- [Changes](audit/family_map_diff_v1_0_to_v1_1.csv)', '- [Volumes only](audit/family_volume_v1_1.csv)', '- Official-definition flag(s) await supervisor decision. No family satisfaction tables or models before SAP. Work 5 is separate.']
    else: body += ['- Stop; report discrepancies to supervisor. Do not start Work 5.']
    data=(nl*2+nl.join(body)+nl).encode('utf-8')
    with README.open('ab') as f: f.write(data)
    require(README.read_bytes()==old+data,'README append verification failed')


def main():
    now=datetime.now().astimezone()
    log=AUDIT/f'task2_work4b_{now:%Y%m%d_%H%M%S_%f}.log'
    logging.basicConfig(level=logging.INFO,format='%(asctime)s | %(levelname)s | %(message)s',handlers=[logging.FileHandler(log,encoding='utf-8',mode='x'),logging.StreamHandler()],force=True)
    logging.info('TASK 2 WORK 4B | %s',now.isoformat())
    for r in RULES: logging.info('PREDECLARED: %s',r)
    before={}; discrepancies=[]; details=[]; status='STOP'; may_append=False
    inputs=(OLD,INVENTORY,DIRECTIVE,PRIOR,SCOPE,AMEND,README,Path(__file__).resolve())
    try:
        require(not any(p.exists() for p in OUTPUTS),'One or more outputs already exist; do not overwrite or rerun over them')
        for p in inputs:
            require(p.is_file(),f'Missing input: {rel(p)}')
            before[p]=sha(p)
        may_append=True
        for p,h in EXPECTED_HASH.items(): require(before[p]==h,f'Frozen input SHA-256 mismatch: {rel(p)}')
        require('- Status: PASS' in PRIOR.read_text(encoding='utf-8-sig').splitlines(),'Work 4 is not PASS')
        require(MARKER not in README.read_text(encoding='utf-8-sig'),'README Work 4B entry already exists')
        old=read_csv(OLD,OLD_FIELDS)
        inventory=read_csv(INVENTORY,('level','Complaint Type','Descriptor','count','percent_of_subset'))
        rows,diff,volume=build(old,inventory)
        require(all(sha(p)==h for p,h in before.items()),'Input changed during scan')
        details += [f'- Exact pairs: {len(rows)}.', f'- Rows represented: {sum(r["count"] for r in rows)}.', f'- Other volume: {next(r["count"] for r in volume if r["family"]==FAMILIES[7])}.', f'- Classification/label/decision diff rows: {len(diff)}; family membership changes: {len(MOVE)}.',f'- Ambiguous pairs: {sum(r["ambiguous"]==YES for r in rows)}.', '- Global meter-family rename is the expressly requested label change, not a reassignment. It also affects Water Meter Broken/Leaking, Water Meter Missing/Stolen and Water Waste; this interpretation is disclosed for supervisor verification.', '- Preserved v1.0 rationale for every row and all prior ambiguity flags; added ambiguity for Drinking Water Information. Defective Sampling Station retains its earlier ambiguity flag; no removal was instructed.', '- Official metadata alone is not a classification change; Catch Basin Search therefore is not in the classification diff, but is flagged in the full map and this report.', '- No source record or satisfaction column opened. No linkage or modelling. Only aggregate name/volume inputs were parsed.']
        details += ['', '## Family volumes (counts only)', '', '| Family | Count | Percent |','|---|---:|---:|']
        details += [f'| {r["family"]} | {r["count"]} | {r["percent_of_26700"]:.6f} |' for r in volume]
        details += ['', '## Official service definitions (retrieved 2026-12-02)', '- Current public service descriptions, not a verified historical descriptor-to-form crosswalk. No assignment changed because of external sources. No flag of conflict does not establish historical equivalence.']
        for r in rows:
            if r['official_source_url']:
                details.append(f'- {r["complaint_type"]} / {r["descriptor"]}: {r["official_definition_paraphrase"]} [NYC311]({r["official_source_url"]}); official_conflict={r["official_conflict"]}.')
        details += ['- Catch Basin Search: potential mismatch with a drainage-fault interpretation; supervisor decision required. Current physical-asset family retained.', '- Water in Basement: the official current form has a narrower scope than the original name-based uncertainty (excludes storm-related rainfall and assigns internal-pipe repair to the owner). Retain the mandated ambiguity and sensitivity; no confirmed conflict with the current leak family.', '- Drinking Water Information: current official description supports the supervisor-directed move to Other (not the former quality-fault grouping).', '- Fire Hydrant: unpermitted use supports the requested conservation sensitivity; physical hydrant family retained.']
        write_csv(MAP,FIELDS,rows); write_csv(DIFF,FIELDS,diff); write_csv(VOLUME,('family','count','percent_of_26700'),volume)
        require(all(sha(p)==h for p,h in before.items()),'Input changed before README append')
        append_readme('PASS')
        require(all(sha(p)==h for p,h in before.items() if p!=README),'Input changed after output generation')
        status='PASS'
    except Exception as exc:
        discrepancies.append(str(exc)); logging.error('STOP: %s',exc)
        if may_append and README.is_file() and sha(README)==before.get(README) and MARKER not in README.read_text(encoding='utf-8-sig'):
            try: append_readme('STOP')
            except Exception as e: discrepancies.append(f'Could not append STOP note: {e}')
    after={p:sha(p) if p.is_file() else 'MISSING' for p in before}
    for p,h in before.items():
        if p!=README and after[p]!=h:
            discrepancies.append(f'Input changed: {rel(p)}'); status='STOP'
    lines=['# Task 2 Work 4B - Family map v1.1','',f'- Status: {status}',f'- Run: {now.isoformat()}',f'- Log: {rel(log)}','', '## Predeclared definitions', *[f'- {r}' for r in RULES], '', '## Details', *details, '', '## Input SHA-256 (before / after)', '| Input | Before | After |','|---|---|---|', *[f'| {rel(p)} | {h} | {after[p]} |' for p,h in before.items()], '', '- README is the only authorized append-only modification.', '', '## Discrepancies', *([f'- {x}' for x in discrepancies] or ['- No mechanical/threshold discrepancies observed. Official source caveats and the conflict flag are documented above.']), '', '## Outputs', *[f'- {rel(p)}' for p in (MAP,DIFF,VOLUME) if p.exists()], f'- {rel(REPORT)}', f'- {rel(log)}','', '- No record modified, deleted, merged, imputed or linked. Raw survey not read. No satisfaction table, model or sensitivity analysis performed. Prior map preserved.','']
    if not REPORT.exists():
        with REPORT.open('x',encoding='utf-8',newline='\n') as f: f.write('\n'.join(lines))
    else:
        logging.error('Existing report preserved; new failure is in %s',log.name)
    logging.info('WORK 4B STATUS: %s | report=%s',status,REPORT)
    return 0 if status=='PASS' else 2


if __name__=='__main__':
    raise SystemExit(main())

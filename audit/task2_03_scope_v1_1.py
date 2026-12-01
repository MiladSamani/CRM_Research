"""Work 3: approved two-tier scope; aggregate feasibility only."""
import json
from collections import Counter, defaultdict
from task2_audit_common import *

SCOPE2 = AUDIT / 'water_wastewater_scope_v1_1.md'
CHECKS = AUDIT / 'step4_checks_v1_1.csv'
COUNTS = AUDIT / 'water_wastewater_core_extended_counts.csv'
REPORT = AUDIT / 'task2_work3_report.md'
MARKER = 'Task 2 Work 3 — Scope v1.1'
AGENCY_NAME = 'Department of Environmental Protection'
RULES = ('Exact Agency Acronym == DEP. Core: ' + ', '.join(CORE) + '.',
         'Extended: ' + ', '.join(EXTENDED) + '. All descriptors; Lead is a separate kit layer, not a complaint. Other water is a reporting layer only.',
         'Nonmissing = exact nonempty target; negative = Disagree or Strongly Disagree. Sensitivities registered, not executed.',
         'Thresholds per scope: 5000 nonmissing, 500 dissatisfied, 36 consecutive valid calendar months. A valid month has >=30 nonmissing; exclude 2022-09 and 2026-11 from coverage only.',
         'No satisfaction by Descriptor, complaint type, layer or family. Layer counts are total rows only. No raw changes, recoding, filtering export or linkage.')
CONFIG = dict(scope_version='1.1', approval_date='2026-12-01', agency_acronym='DEP', core=list(CORE), extended=list(EXTENDED),
              descriptor_rule='all', missing_rule='exact_empty_field', dissatisfaction_labels=list(NEGATIVE),
              sensitivities=['Strongly Disagree only', 'five-level ordinal', 'Neutral plus Disagree and Strongly Disagree'],
              min_nonmissing=5000, min_dissatisfied=500, min_consecutive_valid_months=36, min_month_nonmissing=30,
              excluded_boundary_months=list(BOUNDARY), lead_layer=['Lead'], other_water_layer=['Waste Water Treatment Plant','Dry Weather Discharge'])
SCOPE_TEXT = '''# Article A - Water and Wastewater Scope v1.1

- وضعیت تأیید: «تأیید سرپرست، ۲۰۲۶-۱۲-۰۱، در گفتگوی پژوهش».
- Evidence: [supervisor directive](student_task2_works2to6.md); approval date 2026-12-01. Retain the original correspondence separately.
- [Amendment 1](amendment_1.md); [previous scope v1.0, unchanged](water_wastewater_scope.md).

## Exact inclusion rules

- Core: `Agency Acronym == 'DEP'` and `Complaint Type` in Water Maintenance, Sewer Maintenance, Water Quality.
- Extended: Core plus Water Conservation, Lead (separate lead-test-kit layer, reported separately from complaints), Waste Water Treatment Plant and Dry Weather Discharge (combined as an "Other water" analytical reporting layer only; original rows and strings unchanged).
- All descriptors included. Exclude Noise, Air Quality, Hazardous Material, Industrial Waste, Green Infrastructure, DEP Literature Request and all other DEP types outside the lists. No name-based selection or code imputation.
- Main dissatisfaction: `Disagree` or `Strongly Disagree`. Planned sensitivities: Strongly Disagree only; five-level ordinal model; Neutral included with dissatisfaction. Not executed here.
- Exact empty parsed fields are missing; no other string normalized. Apply all three thresholds separately to Core and Extended: >=5000 nonmissing satisfaction responses, >=500 dissatisfied responses, >=36 consecutive valid months.
- Valid month: >=30 nonmissing satisfaction responses within the respective scope. Mark 2022-09 and 2026-11 as incomplete boundary months and exclude them from continuity only, not from overall response counts. No record is removed.
- No model or satisfaction table by Descriptor/service family before the supervisor records and commits the SAP.

## تغییرات نسبت به v1.0

- Two nested scopes replace the former single scope; Extended retains the exact seven v1.0 complaint types. Core contains three types.
- Lead is a distinct test-kit layer and not counted as a complaint in the descriptive layer split; other water is an analytical grouping only.
- Valid-month threshold changes from >=1 to >=30 nonmissing responses and excludes two designated boundary months from continuity. Overall counts retain all months.
- Main dissatisfaction definition unchanged; three sensitivity definitions registered prospectively for future analysis, not evaluated.
- Approval date is 2026-12-01, replacing the date stated in the previous Task 2 directive, not retroactively changing v1.0.

## Machine-readable configuration

```json
''' + json.dumps(CONFIG, indent=2, ensure_ascii=False) + '\n```\n'


def month_axis(first, last):
    start = int(first[:4])*12 + int(first[5:])-1
    end = int(last[:4])*12 + int(last[5:])-1
    return [f'{i//12:04d}-{i%12+1:02d}' for i in range(start, end+1)]


def longest_valid(months, valid):
    best = run = 0
    start = end = run_start = ''
    for m in months:
        if m in valid:
            if run == 0:
                run_start = m
            run += 1
            if run > best:
                best, start, end = run, run_start, m
        else:
            run = 0
    return best, start, end


def scan():
    totals = Counter()
    monthly = {s: defaultdict(Counter) for s in ('Core','Extended')}
    type_counts = Counter()
    agency = Counter()
    layers = Counter()
    all_months = set()
    with RAW.open('r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, strict=True)
        require(reader.fieldnames and set(('Agency Acronym','Agency Name','Complaint Type','Satisfaction Response','Survey Year','Survey Month')) <= set(reader.fieldnames), 'Required schema missing.')
        for r in reader:
            require(None not in r and all(v is not None for v in r.values()), 'Malformed raw row; no repair.')
            totals['all'] += 1
            code, name = r['Agency Acronym'], r['Agency Name']
            agency['all_missing_agency_name'] += name == ''
            agency['dep_name_missing_code'] += name == AGENCY_NAME and code == ''
            agency['dep_name_other_nonempty_code'] += name == AGENCY_NAME and code not in ('','DEP')
            agency['dep_code_missing_name'] += code == 'DEP' and name == ''
            agency['dep_code_other_nonempty_name'] += code == 'DEP' and name not in ('', AGENCY_NAME)
            if code != 'DEP':
                continue
            totals['DEP'] += 1
            c = r['Complaint Type']
            if c not in EXTENDED:
                continue
            y, m = r['Survey Year'], r['Survey Month']
            require(y.isascii() and y.isdigit() and len(y)==4 and m.isascii() and m.isdigit() and 1 <= int(m) <= 12, f'Invalid calendar pair in Extended: {y!r}, {m!r}')
            ym = f'{int(y):04d}-{int(m):02d}'
            all_months.add(ym)
            t = r['Satisfaction Response']
            require(t == '' or t in LABELS, f'Unexpected target category: {t!r}')
            type_counts[c] += 1
            layer = 'Core services' if c in CORE else ('Lead test kit (separate)' if c == 'Lead' else ('Water Conservation' if c == 'Water Conservation' else 'Other water'))
            layers[layer] += 1
            for scope in (('Core','Extended') if c in CORE else ('Extended',)):
                q = monthly[scope][ym]
                q['rows'] += 1
                q['nonmissing'] += t != ''
                q['dissatisfied'] += t in NEGATIVE
    return totals, monthly, type_counts, agency, layers, all_months


def main():
    now, log = start(3, RULES)
    before = {}
    outputs = [SCOPE2,CHECKS,COUNTS]
    try:
        new_only([*outputs,REPORT])
        work2 = prior_pass(2)
        amend = amendment_gate()
        inventory = AUDIT / 'water_wastewater_complaint_types.csv'
        prior_months = AUDIT / 'water_wastewater_temporal_coverage.csv'
        previous_checks = AUDIT / 'step4_checks.csv'
        before = base_inputs([work2,amend,QUALITY,README,inventory,prior_months,previous_checks])
        require(MARKER not in text(README), 'Work 3 README entry already exists.')
        require(len(table(previous_checks))==6 and all(r['result']=='PASS' for r in table(previous_checks)), 'Original Step 4 check not PASS.')
        write_text(SCOPE2,SCOPE_TEXT)
        scope_hash=digest(SCOPE2)
        logging.info('Approved scope recorded before scan: %s | SHA-256=%s', SCOPE2.name, scope_hash)
        totals, monthly, types, agency, layers, observed_months = scan()
        require(totals['all']==588662 and totals['DEP']==41508, 'Prior full/DEP row counts differ.')
        require(agency['all_missing_agency_name']==101, 'Agency-name missing count differs from Step 2.')
        prior_types = {r['Complaint Type']:int(r['count']) for r in table(inventory) if r['level']=='complaint_type'}
        require(types == prior_types and set(types)==set(EXTENDED), 'v1.0 inventory mismatch; no correction.')
        require(observed_months and min(observed_months)==BOUNDARY[0] and max(observed_months)==BOUNDARY[1], 'Observed v1.0 month boundaries differ.')
        months=month_axis(*BOUNDARY)
        prior = table(prior_months)
        require(len(prior)==len(months) and {r['calendar_month'] for r in prior}==set(months), 'Prior monthly axes differ.')
        for r in prior:
            q = monthly['Extended'][r['calendar_month']]
            require((q['rows'],q['nonmissing'],q['dissatisfied']) == tuple(int(r[c]) for c in ('response_count','nonmissing_target_count','dissatisfied_count')), 'Extended v1.0 monthly counts differ.')
        require(sum(types.values())==sum(layers.values())==26700, 'v1.0 total differs.')
        criteria=[]
        count_rows=[]
        details=[]
        for s in ('Core','Extended'):
            q=monthly[s]
            total=sum(x['rows'] for x in q.values())
            valid_total=sum(x['nonmissing'] for x in q.values())
            neg=sum(x['dissatisfied'] for x in q.values())
            valid_months={m for m in months if m not in BOUNDARY and q[m]['nonmissing']>=30}
            run, first,last=longest_valid(months,valid_months)
            details.append(f'- {s}: rows={total}; nonmissing={valid_total}; dissatisfied={neg}; valid months total={len(valid_months)}; longest consecutive={run} ({first} to {last}).')
            count_rows.append(dict(level='scope_summary',scope=s,record_count=total,nonmissing_satisfaction=valid_total,dissatisfied=neg,valid_month_count=len(valid_months),longest_consecutive_valid_months=run,run_start=first,run_end=last))
            for m in months:
                z=q[m]
                count_rows.append(dict(level='month',scope=s,calendar_month=m,record_count=z['rows'],nonmissing_satisfaction=z['nonmissing'],dissatisfied=z['dissatisfied'],boundary_month=m in BOUNDARY,valid_month=m in valid_months))
            for name,threshold,actual in [('nonmissing satisfaction responses',5000,valid_total),('dissatisfied responses',500,neg),('consecutive valid calendar months',36,run)]:
                result='PASS' if actual>=threshold else 'STOP'
                criteria.append(dict(scope=s,criterion=name,threshold=threshold,observed=actual,result=result))
                logging.info('%s | %s | threshold=%s | observed=%s | %s',s,name,threshold,actual,result)
        for layer,n in sorted(layers.items()):
            count_rows.append(dict(level='service_layer',scope='Extended',service_layer=layer,record_count=n))
            details.append(f'- Extended descriptive layer {layer}: {n} rows (no satisfaction breakdown).')
        count_rows.append(dict(level='complaints_vs_kit',scope='Extended',service_layer='Non-Lead services/complaints',record_count=sum(n for k,n in layers.items() if k!='Lead test kit (separate)')))
        count_rows.append(dict(level='complaints_vs_kit',scope='Extended',service_layer='Lead test kit (separate)',record_count=layers['Lead test kit (separate)']))
        for k in ('all_missing_agency_name','dep_name_missing_code','dep_name_other_nonempty_code','dep_code_missing_name','dep_code_other_nonempty_name'):
            details.append(f'- Agency identification: {k} = {agency[k]}.')
            logging.info('Agency identification: %s=%s',k,agency[k])
        details+=['- Only exact DEP acronym selects records; agency-name anomalies are reported, not repaired.', '- Monthly threshold uses nonmissing target; boundary months flagged and excluded from continuity only.', '- Layer counts are descriptive record counts, not satisfaction by complaint type. Levels are independent; do not sum across levels.', '- Extended counts and monthly margins match v1.0. No sensitivity analysis performed.']
        verify(before)
        require(digest(SCOPE2)==scope_hash,'New scope changed during scan.')
        write_csv(CHECKS,['scope','criterion','threshold','observed','result'],criteria)
        write_csv(COUNTS,['level','scope','calendar_month','service_layer','record_count','nonmissing_satisfaction','dissatisfied','boundary_month','valid_month','valid_month_count','longest_consecutive_valid_months','run_start','run_end'],count_rows)
        failures=[f"{r['scope']} / {r['criterion']}: {r['observed']} < {r['threshold']}" for r in criteria if r['result']!='PASS']
        status='STOP' if failures else 'PASS'
        changes={README:append_note(README,MARKER,f'### {MARKER}\n\n- Work 3: {status}\n- [Scope v1.1](audit/{SCOPE2.name})\n- [Checks](audit/{CHECKS.name})\n- [Counts](audit/{COUNTS.name})\n- [Report](audit/{REPORT.name})\n- Scope v1.0 preserved; no raw records changed.')}
        verify({p:h for p,h in before.items() if p != README})
        report(REPORT,status,now,log,before,outputs,details,failures,changes)
        if failures:
            raise SystemExit(2)
    except Exception as exc:
        fail(3,REPORT,now,log,before,outputs,exc)


if __name__=='__main__':
    main()

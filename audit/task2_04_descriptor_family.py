"""Work 4: proposed service families from exact category names only."""
from collections import Counter
from task2_audit_common import *

OUT = AUDIT / 'descriptor_family_map.csv'
REPORT = AUDIT / 'task2_work4_report.md'
MARKER = 'Task 2 Work 4 — Proposed descriptor families'
FAMILIES = {
    1:'شیر آتش‌نشانی',
    2:'آبرو و زهکشی خیابانی',
    3:'فاضلاب: برگشت، بو، سرریز manhole',
    4:'کیفیت و کدری آب',
    5:'نشتی، لوله‌ی اصلی، قطعی، فشار',
    6:'کنتور و مصرف',
    7:'کیت سرب',
    8:'سایر',
}
# Exact pair -> (family number, rationale based only on names, ambiguity).
# Fixed before reading the inventory; counts and satisfaction are not criteria.
MAP = {}

def add(ctype, desc, family, why, ambiguous=False):
    key=(ctype,desc)
    require(key not in MAP, f'Duplicate mapping definition: {key!r}')
    MAP[key]=(FAMILIES[family],why,'بله' if ambiguous else 'خیر')

wm='Water Maintenance'
for desc in ('Fire Hydrant Running','Fire Hydrant Leaking','Fire Hydrant Running Full','Fire Hydrant Defective','Fire Hydrant Leaning/Missing','Fire Hydrant Valve Box','Fire Hydrant Lock Installation','Fire Hydrant Fender Request','Fire Hydrant Lock Removal','Fire Hydrant Open Request'):
    add(wm,desc,1,'نام Descriptor مستقیماً به شیر آتش‌نشانی یا متعلقات آن اشاره می‌کند.')
add(wm,'Leak',5,'نام به نشتی اشاره دارد، اما محل نشتی خیابانی یا ملکی مشخص نیست.',True)
add(wm,'Dirty Water',4,'نام به آلودگی ظاهری یا کثیفی آب اشاره دارد.')
add(wm,'Water Main Break',5,'نام به شکستگی لوله اصلی آب اشاره دارد.')
add(wm,'No Water',5,'نام به قطعی یا نبود آب اشاره دارد.')
add(wm,'Low Pressure',5,'نام به فشار پایین آب اشاره دارد.')
add(wm,'High Water Pressure',5,'نام به فشار بالای آب اشاره دارد.')
add(wm,'Water in Basement',5,'وجود آب در زیرزمین در دسته نگهداری آب قرار دارد، اما منشأ آب می‌تواند نشتی یا فاضلاب یا زهکشی باشد.',True)
sm='Sewer Maintenance'
for desc in ('Catch Basin Clogged','Catch Basin Sunken','Catch Basin Search','Catch Basin Grate Missing'):
    add(sm,desc,2,'نام مستقیماً به آبرو یا اجزای آن اشاره دارد.')
for desc in ('Flooding on Street','Flooding on Highway','Culvert','Curb Piece','Manhole Cover Missing'):
    add(sm,desc,2,'نام به آب‌گرفتگی معبر یا اجزای زهکشی خیابانی اشاره دارد؛ مطابق تعریف پیشنهادی استاد.')
add(sm,'Backup',3,'نام Backup در دسته نگهداری فاضلاب به برگشت فاضلاب اشاره دارد.')
add(sm,'Odor',3,'نام Odor در دسته نگهداری فاضلاب به بوی فاضلاب اشاره دارد، اما محل منشأ بو مشخص نیست.',True)
add(sm,'Manhole Overflow',3,'نام به سرریز دریچه شبکه فاضلاب اشاره دارد.')
wc='Water Conservation'
for desc in ('Water Meter Broken/Leaking','Water Meter Missing/Stolen'):
    add(wc,desc,6,'نام به وضعیت کنتور آب اشاره دارد.')
add(wc,'Fire Hydrant',1,'نام مستقیماً به شیر آتش‌نشانی اشاره دارد، گرچه نوع مشکل مشخص نشده است.',True)
add(wc,'Water Waste',6,'نام به هدررفت یا مصرف آب اشاره دارد.')
add(wc,'Hose',6,'نام شیلنگ در دسته حفاظت آب به مصرف آب مربوط است، اما نوع مشکل روشن نیست.',True)
add(wc,'Roof Tank',6,'نام مخزن پشت‌بام در دسته حفاظت آب آمده، اما مشکل می‌تواند مربوط به مصرف، کیفیت یا نگهداری باشد.',True)
wq='Water Quality'
for desc in ('Odor/Taste','Clear With Particles','Cloudy/Milky','Grease/Oil','Clear With Insects/Worms'):
    add(wq,desc,4,'نام به یکی از ویژگی‌ها یا آلودگی‌های آب در دسته کیفیت آب اشاره دارد.')
add(wq,'Drinking Water Information',4,'نام به اطلاعات آب آشامیدنی در دسته کیفیت آب اشاره دارد، نه لزوماً خرابی یا شکایت.')
add(wq,'Defective Sampling Station',4,'نام به خرابی ایستگاه نمونه‌برداری در دسته کیفیت آب اشاره دارد؛ این مورد پایش یا تجهیزات است.',True)
add('Lead','Lead Kit',7,'نام مستقیماً به کیت آزمایش سرب اشاره دارد؛ لایه‌ای مستقل از شکایت‌ها.')
add('Waste Water Treatment Plant','Odor',8,'نام به بوی تصفیه‌خانه اشاره دارد؛ می‌تواند در خانواده فاضلاب هم قرار گیرد، اما فعلاً سایر پیشنهاد شده است.',True)
add('Waste Water Treatment Plant','Noise',8,'نام به صدای تصفیه‌خانه اشاره دارد که در خانواده‌های ۱ تا ۷ صراحتاً تعریف نشده است.')
add('Dry Weather Discharge','From Outfall',8,'نام به تخلیه از خروجی اشاره دارد، اما منشأ دقیق فاضلاب یا زهکشی از نام روشن نیست.',True)

RULES=('Use exact complaint_type_descriptor pairs from water_wastewater_complaint_types.csv only; ignore other independent aggregation levels for mapping.',
       'Families and ambiguity flags predeclared from names, not from counts, target, or dissatisfaction reason. No outcome table or modelling.',
       'Every pair must have exactly one approved-list proposed family and rationale; unknown or absent pairs are discrepancies, not silently mapped.',
       'Work 3 must be PASS. Mapping remains proposed until supervisor approval and SAP registration. No raw changes or linkage.')


def build_map(inventory):
    type_counts={}
    pairs={}
    for r in inventory:
        c,d,n=r['Complaint Type'],r['Descriptor'],int(r['count'])
        require(n>0,f'Nonpositive count: {c!r}, {d!r}')
        if r['level']=='complaint_type':
            require(c not in type_counts,f'Duplicate type total: {c!r}')
            type_counts[c]=n
        elif r['level']=='complaint_type_descriptor':
            require((c,d) not in pairs,f'Duplicate pair: {(c,d)!r}')
            pairs[c,d]=n
        else:
            raise RuntimeError(f"Unexpected inventory level: {r['level']!r}")
    require(set(type_counts)==set(EXTENDED),'Inventory type set differs from approved Extended/v1.0.')
    aggregated=Counter()
    for (c,d),n in pairs.items():
        aggregated[c]+=n
    require(aggregated==type_counts,'Complaint type totals do not reconcile with descriptor rows.')
    require(set(pairs)==set(MAP),f'Unmapped pairs: {sorted(set(pairs)-set(MAP))!r}; configured pairs absent from inventory: {sorted(set(MAP)-set(pairs))!r}')
    result=[]
    for c,d in sorted(pairs):
        family,why,ambiguous=MAP[c,d]
        result.append(dict(complaint_type=c,descriptor=d,count=pairs[c,d],proposed_family=family,rationale=why,ambiguous=ambiguous))
    return result


def main():
    now,log=start(4,RULES)
    before={}
    try:
        new_only([OUT,REPORT])
        previous=prior_pass(3)
        amend=amendment_gate()
        checks=AUDIT/'step4_checks_v1_1.csv'
        scope=AUDIT/'water_wastewater_scope_v1_1.md'
        inventory=AUDIT/'water_wastewater_complaint_types.csv'
        before=base_inputs([previous,amend,checks,scope,inventory,QUALITY,README])
        require(MARKER not in text(README),'Work 4 README entry already exists.')
        r=table(checks)
        require(len(r)==6 and {x['scope'] for x in r}=={'Core','Extended'} and all(x['result']=='PASS' for x in r),'Work 3 checks not all PASS.')
        # Only category names and source counts are used by build_map.
        rows=build_map(table(inventory))
        require(sum(x['count'] for x in rows)==26700,'Inventory row total differs from prior v1.0 audit.')
        ambiguous=[x for x in rows if x['ambiguous']=='بله']
        details=[f'- Mapped exact pairs: {len(rows)}.',f'- Source rows represented: {sum(x["count"] for x in rows)}.',f'- Ambiguous pairs for supervisor review: {len(ambiguous)}.', '- Map is proposed, not approved for analysis. No satisfaction columns read into the mapping or written.']
        for x in ambiguous:
            details.append(f'- Ambiguous: {x["complaint_type"]} / {x["descriptor"]} — {x["rationale"]}')
        verify(before)
        write_csv(OUT,['complaint_type','descriptor','count','proposed_family','rationale','ambiguous'],rows)
        changes={README:append_note(README,MARKER,f'### {MARKER}\n\n- Work 4: PASS (mapping completeness only); family assignment awaits supervisor approval and SAP.\n- [Proposed descriptor map](audit/{OUT.name})\n- [Report](audit/{REPORT.name})\n- No satisfaction breakdown or raw record changes.')}
        verify({p:h for p,h in before.items() if p != README})
        report(REPORT,'PASS',now,log,before,[OUT],details,changes=changes)
    except Exception as exc:
        fail(4,REPORT,now,log,before,[OUT],exc)


if __name__=='__main__':
    main()

# -*- coding: utf-8 -*-
from task3_audit_common import *
import pandas as pd

PROPOSAL=AUDIT/'resolution_group_map_proposal.csv'
LOCKED=AUDIT/'resolution_group_map_locked_v1_0.csv'
DISAGREE=AUDIT/'resolution_group_disagreements.csv'
SENS=AUDIT/'resolution_group_disagreements_for_sensitivity.md'
AMEND=AUDIT/'amendment_2.md'
WORK4E=AUDIT/'task2_work4e_report.md'
WORK5=AUDIT/'task2_work5_report.md'
SPLITS=AUDIT/'split_options.md'
OLD_AMEND=AUDIT/'amendment_1.md'
PCOLS=['resolution_text','proposed_group_code','proposed_group_name','ambiguous','core_count','extended_count']
DCOLS=['resolution_text','current_group','suggested_group','reason']
EXPECTED={'R1':(5893,5903),'R2':(8004,8108),'R3':(2150,2152),'R4':(5601,5740),'R5':(985,1022),'R6':(285,295),'R7':(89,874),'R8':(0,1785),'R9':(75,821)}
RULES=[
 'Supervisor Task 3 v2 authorizes exact byte copy of the original proposal; expected SHA-256 '+PROPOSAL_SHA+'. No normalization, remapping, or output overwrite.',
 'Require Work 4E original PASS and Work 5 original temporal STOP; preserve both reports. Do not treat protective rerun STOP as numerical failure.',
 'Copy the single exact Amendment 2 blockquote from the hash-verified directive; registration date 2026-12-04, amendment date 2026-12-03. No alteration of existing protocol documents.',
 'Verify 104 unique exact texts, all nine original group totals, 1632 ambiguous Core rows; preserve eight exact-text Work 4E disagreements for future sensitivity only (672 Core rows per SAP v0.4).',
 'Read only allowed aggregate columns with usecols and assert projection. Raw survey is not opened, no outcome fields loaded, no new model or outcome table.',
 'Record Work 5 STOP passage via Amendment 2 in README only. This authorizes coverage rule, not negative-class verification or real analysis. SAP registration and simulation remain separate.'
]

EXPECTED_NOTES={'The Department of Environmental Protection has investigated this complaint and found that debris was obstructing the catch basin.': ('R4', 'R7', 'متن فقط وجود مانع را تأیید می\u200cکند و انجام پاک\u200cسازی یا اقدام اصلاحی را بیان نمی\u200cکند.'), 'The Department of Environmental Protection has investigated this complaint. Upon investigation, a defect was found done.': ('R4', 'R7', 'عبارت found done نامفهوم است و انجام اقدام اصلاحی را با قطعیت بیان نمی\u200cکند.'), 'The Department of Environmental Protection has investigated this complaint. Surcharge conditions have been confirmed and is attributed to a defective sewer.': ('R4', 'R7', 'خرابی شبکه تأیید شده است اما انجام تعمیر یا اقدام عملیاتی ذکر نشده است.'), 'The Department of Environmental Protection has investigated this complaint. Surcharge conditions have been confirmed, due to either a pump station malfunction, high tides, water main break, or another issue.': ('R4', 'R7', 'علت احتمالی سرریز بیان شده است، نه اقدام اصلاحی انجام\u200cشده.'), 'The Department of Environmental Protection has investigated this complaint. The repair was referred to a contractor for further action.': ('R4', 'R3', 'ارجاع تعمیر به پیمانکار برای اقدام بعدی است و انجام تعمیر را اثبات نمی\u200cکند.'), 'The Department of Environmental Protection closed all wastewater treatment plant doors, windows and hatches to prevent plant odors from escaping.': ('R7', 'R4', 'بستن درها و پنجره\u200cها اقدام عملیاتی مشخص برای کنترل بو است.'), 'The Department of Environmental Protection determined that there was a mechanical equipment failure at the wastewater treatment plant. Repairs have been scheduled or completed.': ('R4', 'R7', 'زمان\u200cبندی یا تکمیل تعمیر دو حالت متفاوت\u200cاند و متن تکمیل اقدام را قطعی نمی\u200cکند.'), 'The Department of Environmental Protection checked all plant processes to ensure all equipment is running normally.': ('R7', 'R2', 'بررسی تجهیزات و عادی بودن عملکرد به بازدید بدون یافتن شرایط قابل رفع نزدیک\u200cتر است.')}

def compute():
    verify_hash(PROPOSAL,PROPOSAL_SHA)
    require(status_of(WORK4E)=='PASS','Original Work 4E report must be PASS')
    require(status_of(WORK5)=='STOP','Original Work 5 report must be STOP')
    text=WORK5.read_text(encoding='utf-8-sig')
    require('no strict three complete training calendar years plus one later complete test year in Core' in text,'Work 5 STOP reason not verified')
    require('Train 2022-10 through 2025-09; test 2025-10 through 2026-09.' in SPLITS.read_text(encoding='utf-8-sig'),'Approved split not found in Work 5 options')
    lines=[l for l in DIRECTIVE.read_text(encoding='utf-8-sig').splitlines() if l.startswith('> **اصلاحیه 2 (2026-12-03،')]
    require(len(lines)==1,'Exact amendment blockquote not found uniquely')
    p=read_allowed(PROPOSAL,PCOLS); d=read_allowed(DISAGREE,DCOLS)
    require(len(p)==104 and p.resolution_text.is_unique and p.resolution_text.ne('').all(),'Proposal text mismatch')
    require(set(p.proposed_group_code)==set(EXPECTED) and p.proposed_group_name.ne('').all(),'Group mismatch')
    require(set(p.ambiguous)<={'','بله'},'Unexpected ambiguity flag')
    bytext={}; totals={g:[0,0] for g in EXPECTED}; amb=0
    for r in p.itertuples(index=False):
        a,b=uint(r.core_count),uint(r.extended_count)
        require(0<=a<=b and b>0,'Invalid scope count')
        bytext[r.resolution_text]=(r.proposed_group_code,a,b)
        totals[r.proposed_group_code][0]+=a; totals[r.proposed_group_code][1]+=b
        if r.ambiguous=='بله':amb+=a
    require({g:tuple(v) for g,v in totals.items()}==EXPECTED and amb==1632,'Group totals or ambiguity mismatch')
    require(len(d)==8 and d.resolution_text.is_unique and set(d.resolution_text)==set(EXPECTED_NOTES),'Disagreement inventory mismatch')
    ncore=nextended=0
    sens=['# Work 4E disagreements for sensitivity only','', '- Source: `resolution_group_disagreements.csv` (original eight exact-text annotations).','- Locked primary mapping unchanged. No alternative assignment executed.','- All counts from the numerically verified original proposal.','']
    for r in d.itertuples(index=False):
        require((r.current_group,r.suggested_group,r.reason)==EXPECTED_NOTES[r.resolution_text],'Disagreement text or annotation changed')
        g,a,b=bytext[r.resolution_text]; require(g==r.current_group,'Disagreement current group differs from proposal')
        ncore+=a; nextended+=b
        sens += [f'## {len([x for x in sens if x.startswith("## ")])+1}', '', r.resolution_text,'',f'- Current group: {g}',f'- Suggested group: {r.suggested_group}',f'- Reason: {r.reason}',f'- Core rows: {a}; Extended rows: {b}','']
    require(ncore==672,'Core disagreement count differs from SAP v0.4 (672)')
    sens[4:4]=[f'- Total: 8 exact texts; Core={ncore}; Extended={nextended}.']
    amendment=['# Amendment 2 — protocol supplement','', '- Registration date specified by supervisor: 2026-12-04','- Original amendment date: 2026-12-03','- Source: `student_task3_v2_lock_audit_simulation.md`, Section 1. Verbatim blockquote below.','',lines[0],'','## Evidence','- [Original temporal STOP](task2_work5_report.md)','- [Original split options](split_options.md)','- [Previous Amendment 1](amendment_1.md)','','## Work 5 status','STOP ← عبور با اصلاحیه‌ی 2','','The original STOP and prior reports are preserved. Coverage amendment only; negative-class presence and all real analyses remain deferred.']
    payload=PROPOSAL.read_bytes(); require(hashlib.sha256(payload).hexdigest().upper()==PROPOSAL_SHA,'Copy payload hash mismatch')
    details=[f'Locked byte copy SHA-256: {PROPOSAL_SHA}', '104 exact texts; nine original group counts and 1632 ambiguous Core rows verified; no assignments changed.',f'Eight exact disagreements preserved; Core={ncore}; Extended={nextended}.', 'Amendment 2 copied verbatim; original Work 5 STOP retained; approved main split recorded.', 'No raw survey opened. No satisfaction or dissatisfaction fields loaded. Negative class not checked.']
    return details,{LOCKED:payload,AMEND:md_bytes('\n'.join(amendment)),SENS:md_bytes('\n'.join(sens))}

def main():
    return run_audit('section1_lock',RULES,[PROPOSAL,DISAGREE,WORK4E,WORK5,SPLITS,OLD_AMEND,Path(__file__).resolve()],[LOCKED,AMEND,SENS],compute,'### Task 3 Section 1 — Lock mapping and record Amendment 2\n\n- Status: PASS\n- Work 5: STOP ← عبور با اصلاحیه‌ی 2\n- Locked mapping byte-identical to original proposal. No real outcome read. SAP registration and simulation pending.')
if __name__=='__main__':sys.exit(main())

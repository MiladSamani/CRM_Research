"""Work 2: verbatim retrospective amendment; no data analysis."""
from task2_audit_common import *

OUT = AUDIT / 'amendment_1.md'
REPORT = AUDIT / 'task2_work2_report.md'
STATUS_NOTE = 'STOP ← عبور با اصلاحیه‌ی ۱'
MARKER = 'Task 2 Work 2 — Amendment 1 (retrospective)'
RULES = ('Copy the exact supervisor blockquote, without rewording, dated 2026-12-01 (retrospective).',
         'Verify all original STOP evidence and Work 1C results before appending. Only README and quality_audit.md receive authorized append-only notes.',
         'No raw record analysis, change or linkage. Stop on any discrepancy; do not overwrite outputs.')


def main():
    now, log = start(2, RULES)
    before = {}
    try:
        new_only([OUT, REPORT])
        k = AUDIT / 'key_parts_structure.md'
        d = AUDIT / 'dup_key_structure.md'
        groups = AUDIT / 'dup_groups_key_parts.csv'
        x = AUDIT / 'x_profiles.csv'
        top = AUDIT / 'top_water_profiles.csv'
        q = AUDIT / 'quality_duplicates.csv'
        checks = AUDIT / 'step4_checks.csv'
        before = base_inputs([k, d, groups, x, top, q, checks, QUALITY, README])
        require(before[QUALITY] == '694442CED067BFBC84A0BA8EC7F73D8FD0EEB67C9FFFFEF617AEA50038694635', 'Original quality report hash differs from Work 1C.')
        require(before[d] == 'F45D3FA446AE684B0706DD325E07112E967A6E6F6E66C5FCC90D81D634607905', 'Work 1 key report hash differs from Work 1C.')
        require(before[x] == '00E48CEDB9FDB1D425BDF408873CFD44B36F3FE230FBD349D6031569B4CC8F03', 'Work 1 X table hash differs.')
        require(before[q] == '9F9F897FC952A6871969ECDA3B10B318513ECA228243FCC7A5962C5831D9DDE5', 'Prior duplicate audit hash differs.')
        kt = text(k)
        for item in ('- records: 588662', '- distinct_exact_keys: 588662', '- duplicate_key_excess: 0', '- empty_keys: 0', '- malformed_keys: 0', '- All four requested outputs generated.', '- Frozen input and prior report hashes unchanged after scans.'):
            require(item in kt.splitlines(), f'Work 1C evidence not found: {item}')
        require('STOP: full DEP duplicate excess exceeds 20%' in text(QUALITY), 'Original STOP not found.')
        rows = table(groups)
        require(len(rows) == 2, 'Expected exactly two Work 1C group summary rows.')
        expected = {'full DEP': 6180, 'water/wastewater': 3890}
        require({r['scope'] for r in rows} == set(expected), 'Unexpected Work 1C scopes.')
        for r in rows:
            n = expected[r['scope']]
            require(int(r['repeated_groups']) == int(r['equality_eligible_groups']) == n, 'Repeated group or eligibility count differs.')
            require(all(int(r[c]) == 0 for c in ('same_part_1_groups', 'same_part_2_groups', 'equality_ineligible_groups')), 'Shared part or ineligible group found.')
        t = table(top)
        require(len(t) == 11 and sum(int(r['count']) for r in t) == 785 and all(int(r['count']) > 50 for r in t), 'Top X profile evidence differs.')
        require(MARKER not in text(README) and MARKER not in text(QUALITY), 'Amendment note already exists.')
        quote = amendment_quote()
        content = '# Amendment 1 — protocol supplement\n\n- Date: 2026-12-01\n- برچسب: پس‌نگر\n- Approval: supervisor directive, `student_task2_works2to6.md`, opening status and Work 2.\n\n' + quote + '\n\n## Evidence\n\n- [Work 1 — key structure](dup_key_structure.md)\n- [Work 1C — two-part key structure](key_parts_structure.md)\n- [Supervisor directive](student_task2_works2to6.md)\n\n## Step 5 status\n\n' + STATUS_NOTE + '\n\nThe original STOP and its underlying counts are retained. The sensitivity analysis is planned, not executed.\n'
        verify(before)
        write_text(OUT, content)
        require(quote in text(OUT).splitlines(), 'Amendment text verification failed.')
        note = f'## {MARKER}\n\n- Date: 2026-12-01\n- Status: {STATUS_NOTE}\n- Original STOP and all numeric results preserved; see [Amendment 1](amendment_1.md).\n- No records removed; no sensitivity analysis executed.'
        changes = {QUALITY: append_note(QUALITY, MARKER, note)}
        changes[README] = append_note(README, MARKER, f'### {MARKER}\n\n- Date: 2026-12-01\n- Work 2: PASS\n- Step 5: {STATUS_NOTE}\n- [Amendment 1](audit/amendment_1.md)\n- [Work 2 report](audit/task2_work2_report.md)\n- [Supervisor directive](audit/student_task2_works2to6.md)\n- [Work 1](audit/dup_key_structure.md), [Work 1C](audit/key_parts_structure.md)\n- Original audit preserved; no raw records changed.')
        verify({p:h for p,h in before.items() if p not in changes})
        report(REPORT, 'PASS', now, log, before, [OUT, QUALITY, README], ['- Supervisor amendment copied verbatim and verified against the supplied directive.', '- Original STOP retained; append-only notes record authorized passage with Amendment 1.', '- No numeric threshold or source record changed; no sensitivity analysis performed.'], changes=changes)
    except Exception as exc:
        fail(2, REPORT, now, log, before, [OUT], exc)


if __name__ == '__main__':
    main()

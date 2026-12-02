# Task 2 Work 4B - Family map v1.1

- Status: PASS
- Run: 2026-12-02T19:42:19.014994+01:00
- Log: audit/task2_work4b_20261202_194219_014994.log

## Predeclared definitions
- Use only frozen aggregate inventory and v1.0 map; no raw survey, target columns, joins, or modelling.
- Expected 46 exact unique pairs, 26700 responses, Other (سایر) 114 after authorized changes; verify independent type and pair totals.
- Only two pairs change membership. Rename the meter family globally, including three members not individually enumerated in table (b); this is a label change, not reassignment. Preserve all prior rationale text and ambiguity flags except Drinking Water Information becomes ambiguous. Keep Defective Sampling Station flagged as previously.
- Changed=yes means membership, family label, or supervisor-directed ambiguity/sensitivity decision changed. Source enrichment alone is not a classification change. Existing ambiguity notes are carried forward from old rationale. Official metadata only for the five requested pairs; blank = not requested.
- Official conflict=yes means the current service definition suggests a substantive mismatch with the intended service-family interpretation; flag for supervisor only. Catch Basin Search is item retrieval, not necessarily a drainage defect. A no flag means no confirmed family conflict, not a verified historical crosswalk.
- All thresholds and source notes fixed before scan. Source date 2026-12-02. Stop on any count/schema/hash/unauthorized membership or decision change. No overwrite of existing outputs; append README only.

## Details
- Exact pairs: 46.
- Rows represented: 26700.
- Other volume: 114.
- Classification/label/decision diff rows: 10; family membership changes: 2.
- Ambiguous pairs: 10.
- Global meter-family rename is the expressly requested label change, not a reassignment. It also affects Water Meter Broken/Leaking, Water Meter Missing/Stolen and Water Waste; this interpretation is disclosed for supervisor verification.
- Preserved v1.0 rationale for every row and all prior ambiguity flags; added ambiguity for Drinking Water Information. Defective Sampling Station retains its earlier ambiguity flag; no removal was instructed.
- Official metadata alone is not a classification change; Catch Basin Search therefore is not in the classification diff, but is flagged in the full map and this report.
- No source record or satisfaction column opened. No linkage or modelling. Only aggregate name/volume inputs were parsed.

## Family volumes (counts only)

| Family | Count | Percent |
|---|---:|---:|
| شیر آتش‌نشانی | 4726 | 17.700375 |
| آبرو و زهکشی خیابانی | 5673 | 21.247191 |
| فاضلاب: برگشت، بو، سرریز manhole | 3914 | 14.659176 |
| کیفیت و کدری آب | 2988 | 11.191011 |
| نشتی، لوله‌ی اصلی، قطعی، فشار | 5955 | 22.303371 |
| کنتور، مصرف و حفاظت آب | 828 | 3.101124 |
| کیت سرب | 2502 | 9.370787 |
| سایر | 114 | 0.426966 |

## Official service definitions (retrieved 2026-12-02)
- Current public service descriptions, not a verified historical descriptor-to-form crosswalk. No assignment changed because of external sources. No flag of conflict does not establish historical equivalence.
- Sewer Maintenance / Catch Basin Search: این خدمت برای درخواست جست‌وجو و بازیابی اموال شخصی افتاده در آبرو است، نه الزاماً رفع خرابی یا گرفتگی آبرو. [NYC311](https://portal.311.nyc.gov/article/?kanumber=KA-01084); official_conflict=بله.
- Water Conservation / Fire Hydrant: در صفحه شکایت شیر آتش‌نشانی، استفاده بدون مجوز از شیر قابل گزارش است؛ این خدمت با حفاظت آب ارتباط دارد، اما تطابق دقیق برچسب تاریخی با فرم فعلی احراز نشده است. [NYC311](https://portal.311.nyc.gov/article/?kanumber=KA-01034); official_conflict=خیر.
- Water Maintenance / Leak: صفحه خدمات گزارش نشتی در خیابان یا پیاده‌رو را پوشش می‌دهد؛ تطابق دقیق برچسب تاریخی Leak با فرم فعلی مستقلاً احراز نشده است. [NYC311](https://portal.311.nyc.gov/article/?kanumber=KA-01234); official_conflict=خیر.
- Water Maintenance / Water in Basement: مالک می‌تواند ورود آب از منبع بیرونی به زیرزمین را گزارش کند، به‌جز آب ناشی از بارندگی طوفانی؛ رفع نشتی لوله داخلی بر عهده مالک است. [NYC311](https://portal.311.nyc.gov/article/?kanumber=KA-01509); official_conflict=خیر.
- Water Quality / Drinking Water Information: این خدمت اطلاعات عمومی درباره کیفیت آب شرب شهر، از جمله سختی آب، تصفیه و فیلتراسیون در محله را ارائه می‌کند. [NYC311](https://portal.311.nyc.gov/article/?kanumber=KA-01402); official_conflict=خیر.
- Catch Basin Search: potential mismatch with a drainage-fault interpretation; supervisor decision required. Current physical-asset family retained.
- Water in Basement: the official current form has a narrower scope than the original name-based uncertainty (excludes storm-related rainfall and assigns internal-pipe repair to the owner). Retain the mandated ambiguity and sensitivity; no confirmed conflict with the current leak family.
- Drinking Water Information: current official description supports the supervisor-directed move to Other (not the former quality-fault grouping).
- Fire Hydrant: unpermitted use supports the requested conservation sensitivity; physical hydrant family retained.

## Input SHA-256 (before / after)
| Input | Before | After |
|---|---|---|
| audit/descriptor_family_map.csv | F449610A06AFAB27642556509268FEE98CEA078C5F3604568F0F50483A9D0216 | F449610A06AFAB27642556509268FEE98CEA078C5F3604568F0F50483A9D0216 |
| audit/water_wastewater_complaint_types.csv | 6090440DE4279FE26C82BA92F32A287FDEB77AD9E924274000E27D5F18802441 | 6090440DE4279FE26C82BA92F32A287FDEB77AD9E924274000E27D5F18802441 |
| audit/student_task2_work4B_work5.md | AD75DDEE10D053365ABE71D9C84A680858DEACCB1379C1AA30BAEE5CB4928835 | AD75DDEE10D053365ABE71D9C84A680858DEACCB1379C1AA30BAEE5CB4928835 |
| audit/task2_work4_report.md | 447023B273833CCE00FC2FE62BDC7542D7E3D5B704A7CF049D0A5E5310473C30 | 447023B273833CCE00FC2FE62BDC7542D7E3D5B704A7CF049D0A5E5310473C30 |
| audit/water_wastewater_scope_v1_1.md | 356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44 | 356FE400593EFC638DD41A451A45C2AE099831881987ABD12833D9A95DE7DC44 |
| audit/amendment_1.md | B210B03010ED8074AFE825905E30F8B9E59F8AB520A03E503D596E0FCF871691 | B210B03010ED8074AFE825905E30F8B9E59F8AB520A03E503D596E0FCF871691 |
| README.md | EA9827DC63973C03587CEC0449E960A015D54D3D6B790F7B5C02A63C415285AA | 98D2B53ED0B144ABEFC52F4EB32CA072E1CB34B023353D293EDF898FAEC6C7A8 |
| audit/task2_04b_family_map_v1_1.py | D86E3905E584FEBFE163007747DEE1BB665AD4DA9B7CDCC5435A9E52BB5F56ED | D86E3905E584FEBFE163007747DEE1BB665AD4DA9B7CDCC5435A9E52BB5F56ED |

- README is the only authorized append-only modification.

## Discrepancies
- No mechanical/threshold discrepancies observed. Official source caveats and the conflict flag are documented above.

## Outputs
- audit/descriptor_family_map_v1_1.csv
- audit/family_map_diff_v1_0_to_v1_1.csv
- audit/family_volume_v1_1.csv
- audit/task2_work4b_report.md
- audit/task2_work4b_20261202_194219_014994.log

- No record modified, deleted, merged, imputed or linked. Raw survey not read. No satisfaction table, model or sensitivity analysis performed. Prior map preserved.

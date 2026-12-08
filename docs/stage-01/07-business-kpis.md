# 07. Business indicators (KPIs) of the assembly workshop

> English translation of the Russian original, which is kept locally (D-76). The KPI catalogue in §2 is the English version of spec §5.1; IDs, formulas and values are unchanged.

| Field | Value |
|---|---|
| Version | 0.3-draft (2026-12-05, TASK 06 FINAL-01: durations are calculated only from a confirmed event time; incomplete and estimated times are shown separately). 0.2-draft (TASK 05: period by event time — BR-24, D-49; late records; AIM-11 in the reference row). v0.1 — in commit `a34c26d` |
| Status | **Draft for HG-01b.** All KPIs are PRELIMINARY; the direction of TASK 04 was accepted by the student for further work (2026-12-05), the corrected version was not approved by the student and not reviewed by the teacher |
| Canonical source | [`specs/001-stage-one/spec.md`](../../specs/001-stage-one/spec.md) §5.1. Section §2 of this document is a **copy**; if they differ, the specification is right. Copying — `python3 validation/scripts/sync_requirements.py`, comparison — the validator (W1) |
| Definition | "Key performance indicators (KPI) are quantitatively measurable parameters that reflect the degree to which a goal is achieved" (SRC-05 p. 13) |
| Executable check | `python3 validation/scripts/reference_model.py` — group Q12 calculates the KPIs on the synthetic set of §4 and compares the result with the manual calculation of this document |

**Main limitation.** The workshop has not been measured; there are no operating data. Therefore every KPI has "no baseline measurements" instead of an AS-IS value, and the target is set by a **method** (a baseline over the first three months of operation and a decision of the management, OQ-11). Any number without a source is marked "engineering target, requires validation". The numbers in §4 are **SYNTHETIC DATA** for checking the formulas, not measurements.

**Labels.** The set of KPIs, the formulas and the calculation rules are DESIGN_DECISION (D-37); the report counting rules on which the KPIs rely are DESIGN_DECISION (D-36) based on assumptions A-11, A-12, A-18, A-24, A-25.

## 1. KPIs and related concepts

A KPI shows how well a process achieves a business goal (BG). Therefore quantities that measure something else are not included in the catalogue:

| Category (TASK 04 §3) | What it measures | Where in the project | KPI? |
|---|---|---|---|
| Process indicators | Volume and duration of a product's passage through the process | KPI-01, KPI-02, KPI-07, KPI-08, KPI-09 | Yes |
| Quality indicators | Share of defects and failures: of products, components, assembly | KPI-03, KPI-04, KPI-05, KPI-06 | Yes |
| System quality | Response time, availability, recovery, audit | NFR-01 … NFR-17 (spec §17, [`06`](06-nonfunctional-requirements.md)) | No — non-functional requirements |
| Quality of the AI component | Accuracy of recommendations, refusals, invalid responses, response time | AIM-01 … AIM-11 (spec §18.1, [`10`](10-ai-requirements.md)) | No — metrics of the component |
| Reports | Mandatory output documents of the case | RPT-01 … RPT-03 (spec §14) | No — a data source for KPIs |
| Project success criteria | Readiness of the project for the defence | SC-01 … SC-06 (spec §19) | No |

### 1.1 Report and KPI

A report of the case is a document that the system must produce (C-15 … C-17). A KPI is a number that is compared with a target. A report can be a source of a KPI but does not replace it:

| Report (verbatim) | What the report gives | Related KPI | How the KPI differs |
|---|---|---|---|
| RPT-01 "Number of computers assembled per period" | A count and breakdowns by production type | KPI-01 | The same number, but compared with the planned output (the target) |
| RPT-02 "Number of defective computers per period, by assembler" | Number of products with a negative attempt, by assembler (preliminary, A-11) | KPI-03, KPI-06 | KPI-03 — share of first attempts without a failure over all products; KPI-06 — share of assembly errors among the established causes. Both are shares, not counts; neither assesses a particular assembler |
| RPT-03 "List of the components that fail most often, per period" | Number of distinct items with a confirmed defect, by item type | KPI-04, KPI-05 | Shares with a clear denominator: inspected items (KPI-04) or installed items (KPI-05) |

### 1.2 Frequency and share

RPT-03 ranks the item types **by frequency** (number of defective items). Frequency depends on how many items of a type passed through the workshop: a type that is installed in every computer collects more defects than a rare one, even with better quality. A **share** (KPI-05) divides the number of failures by the number of installed items of the same type and is therefore comparable between types. Both quantities are needed: frequency shows where there is most work, the share shows where quality is worse. With a small denominator the share is unstable, so a threshold n_min and the mark "insufficient data" are used.

## 2. KPI catalogue (copy of spec §5.1)

<!-- SYNC:KPI:BEGIN -->
**Definition.** "Key performance indicators (KPI) are quantitatively measurable parameters that reflect the degree to which a goal is achieved" (SRC-05 p. 13). A KPI links a goal (BG), a process (BP), a formula and a target value.

**What is not a business-process KPI** (DESIGN_DECISION):
- a mandatory report of the case (RPT-01 … RPT-03, §14) is an output document; a report can be a data source of a KPI, but is not a KPI itself;
- a quality attribute of the system (response time, availability) is an NFR (§17);
- the quality of the AI component is measured by the AIM metrics (§18.1);
- a project success criterion is an SC (§19).

**General calculation rules** (DESIGN_DECISION):
1. A period is an inclusive interval of calendar dates in Moscow time (MSK), that is, the half-open interval [start of the period 00:00 MSK; the day after the end of the period 00:00 MSK). An event is assigned to a period by its **event time** (when the assembly was completed, the attempt performed, the defect confirmed), not by the time it was registered in the system (BR-24); an import row by the event date from the spreadsheet (FR-45). A late-registered event is counted in the period in which it happened.
2. Durations are calculated in calendar hours between **event times** (BR-24): the workshop's working calendar is not known (OQ-11). An event with an incomplete or estimated time (an import row with a date only or with an estimated date, BR-24) is excluded from durations; the number of such events is shown separately.
3. Cancelled records (NFR-17) and import rows excluded as duplicates (BR-22) are not counted.
4. A zero denominator gives the value "no data", not 0 %. If the denominator is below the threshold n_min, the value is shown with the mark "few data" and is not used for comparison.
5. There are no AS-IS values: "no baseline measurements". The target is set by a method (a baseline over the first three months of operation and a management decision, OQ-11). Any numeric value without a source is an "engineering target, requires validation".
6. A synthetic calculation example of all KPIs is in `docs/stage-01/07-business-kpis.md` §4 (SYNTHETIC DATA, not measurements).

#### KPI-01. Output of assembled computers per period
- **Class.** Process effectiveness.
- **Goal and process.** BG-01; BP-03 (within BP-00).
- **Formula.** KPI-01 = |{product p : completion date of the primary assembly of p ∈ period}|.
- **Numerator and denominator.** A counter; no denominator.
- **Unit and period.** Computers, pcs; a month or any period on request.
- **Data source.** ENT-09, ENT-02, ENT-01; reconciled import rows (ENT-19, FR-45). The value equals the main counter of RPT-01.
- **Responsible role.** Workshop foreman (ACT-03); consumer — management (ACT-11).
- **Interpretation.** Output volume for both production types. RPT-01 gives the value and its breakdowns; the KPI compares it with the target.
- **Target or method.** No baseline measurements. The target is the planned output for the period, approved by management (OQ-11); until it is approved — the baseline.
- **FR / NFR.** FR-07, FR-23, FR-45; NFR-03, NFR-16.
- **Data-quality conditions.** One primary-assembly record per product (BR-05); import duplicates are excluded (BR-22).
- **Gaps and zero denominator.** No denominator; 0 is a valid value. If there is a rejected import file in the period (FR-26) without a later successful load, the value is marked "data incomplete".

#### KPI-02. Mean lead time of a product from assembly to handover
- **Class.** Process efficiency (time).
- **Goal and process.** BG-01; BP-03 … BP-07.
- **Formula.** KPI-02 = Σ_{p ∈ H} (t_handover(p) − t_assembly(p)) / |H|, where H is the set of products whose handover (ENT-14) took place in the period (event time, BR-24).
- **Numerator and denominator.** Sum of durations, h; |H|.
- **Unit and period.** Hours (calendar); month. The median is shown as well.
- **Data source.** ENT-09 (completion date of the primary assembly), ENT-14 (handover date).
- **Responsible role.** ACT-03.
- **Interpretation.** The time between assembly and transfer to the sales department. Growth points to delays in testing, diagnosis, waiting for a replacement or assigning a number; the components are KPI-07 and KPI-09.
- **Target or method.** No baseline measurements. A baseline; the target is a reduction relative to it, its size approved by management (engineering target, requires validation).
- **FR / NFR.** FR-07, FR-16; NFR-16.
- **Data-quality conditions.** Both timestamps are event times (BR-24); a product has exactly one assembly record and one handover record.
- **Gaps and zero denominator.** A product without one of the timestamps (for example, an imported one) is excluded and shown separately: "excluded: no timestamp". |H| = 0 → "no data".

#### KPI-03. Share of products that passed the final test at the first attempt (FPY)
- **Class.** Quality of the product and the assembly process.
- **Goal and process.** BG-02; BP-04.
- **Formula.** FPY = |{p : attempt No. 1 of product p was performed in the period and passed}| / |{p : attempt No. 1 of product p was performed in the period}| × 100 %.
- **Numerator and denominator.** Products with a positive first attempt; products with a first attempt in the period. Attempts No. 2 and later enter neither the numerator nor the denominator; a negative attempt No. 1 stays in the denominator even when a repeat test is allowed with a justification under FR-46 (OQ-28).
- **Unit and period.** %; month.
- **Data source.** ENT-10.
- **Responsible role.** Data — inspector-tester (ACT-02); owner of the indicator — ACT-03.
- **Interpretation.** The share of products without defects detected by the final test. A decrease signals problems with assembly or components; the causes are shown by KPI-06 and RPT-03. FPY is a share; RPT-02 is the number of products with a negative attempt by assembler, without a denominator.
- **Target or method.** No baseline measurements. The target is not below the baseline; its size is approved by management (engineering target, requires validation).
- **FR / NFR.** FR-09, FR-10; NFR-16, NFR-17.
- **Data-quality conditions.** The attempt number is assigned by the system (FR-09); a product has exactly one attempt No. 1.
- **Gaps and zero denominator.** No first attempts in the period → "no data". An import row without an attempt number is a template error, and the file is rejected (FR-26).

#### KPI-04. Defect rate at incoming inspection
- **Class.** Quality of incoming components.
- **Goal and process.** BG-02; BP-02.
- **Formula.** KPI-04 = |{items with a negative incoming-inspection result in the period}| / |{items with an incoming-inspection result in the period}| × 100 %; breakdown by item type.
- **Numerator and denominator.** Items with a negative result; all inspected items. Each item counts once (internal identifier, FR-44).
- **Unit and period.** %; month.
- **Data source.** ENT-07, ENT-06, ENT-03.
- **Responsible role.** Data — ACT-02; owner — ACT-03.
- **Interpretation.** Quality of the components coming from the warehouse; growth for an item type is a reason to contact the warehouse (outside the system boundary, C-06).
- **Target or method.** No baseline measurements. A baseline.
- **FR / NFR.** FR-05, FR-06, FR-44.
- **Data-quality conditions.** Incoming inspection of every item (A-06); with sample inspection (OQ-03) the meaning of the indicator changes.
- **Gaps and zero denominator.** No results in the period → "no data"; for an item type with a denominator below n_min → "few data".

#### KPI-05. Failure rate of an item type at final inspection
- **Class.** Quality of components in products.
- **Goal and process.** BG-02; BP-05.
- **Formula.** For item type X: KPI-05(X) = |{items of X installed in products in the period for which a defect of the "final inspection" stage is confirmed at the calculation date}| / |{items of X installed in products in the period (primary assembly or replacement)}| × 100 %.
- **Numerator and denominator.** The cohort of items of X installed in the period; the numerator is a subset of it, so the value lies in the range 0 … 100 %. The calculation date is shown: the value for a recent period can grow while products are still being tested.
- **Unit and period.** %; month or quarter.
- **Data source.** ENT-09 (original configuration), ENT-12 (installation of a replacement), ENT-11, ENT-06, ENT-03.
- **Responsible role.** ACT-03.
- **Interpretation.** The failure frequency of an item type, taking its usage volume into account. RPT-03 ranks item types by the number of confirmed defects, and a frequently used item type can lead only because of its volume; KPI-05 compares rates.
- **Target or method.** No baseline measurements. Threshold n_min = 20 installed items of the type per period (engineering target, requires validation).
- **FR / NFR.** FR-07, FR-11, FR-25, FR-34, FR-44.
- **Data-quality conditions.** A defect is assigned to an item by its internal identifier; an item counts once.
- **Gaps and zero denominator.** No installations of X → "no data"; denominator below n_min → "few data".

#### KPI-06. Share of assembly errors among the established causes of failures
- **Class.** Assembly quality.
- **Goal and process.** BG-02; BP-05.
- **Formula.** KPI-06 = |{findings with the outcome "assembly error confirmed" in the period}| / |{findings with the outcome "assembly error confirmed" or "component defect confirmed" in the period}| × 100 %.
- **Numerator and denominator.** Findings "suspicion not confirmed" and "cause not established" enter neither the numerator nor the denominator: no cause was established for them.
- **Unit and period.** %; month. The breakdown by assembler is available only to ACT-03 and ACT-11 (NFR-15).
- **Data source.** ENT-20, ENT-09.
- **Responsible role.** ACT-03.
- **Interpretation.** Helps to read RPT-02: if an assembler has many products with a negative attempt but the share of assembly errors is small, the failures are mainly related to the components. The indicator does not assess the assembler's fault.
- **Target or method.** No baseline measurements. A baseline.
- **FR / NFR.** FR-24, FR-32, FR-35.
- **Data-quality conditions.** Every finding has evidence (BR-17).
- **Gaps and zero denominator.** No findings with an established cause → "no data".

#### KPI-07. Mean diagnosis time
- **Class.** Process efficiency (time); related to BG-05.
- **Goal and process.** BG-05; BP-05.
- **Formula.** A diagnosis episode starts with a negative final-test attempt and ends with the first finding with an established cause. KPI-07 = Σ of the durations of the episodes completed in the period / number of such episodes.
- **Numerator and denominator.** Sum of durations, h; number of completed episodes. Suspension time (FR-42) is included in the duration and shown separately.
- **Unit and period.** Hours (calendar); month.
- **Data source.** ENT-10, ENT-20, ENT-22.
- **Responsible role.** Data — ACT-02; owner — ACT-03.
- **Interpretation.** The speed of establishing the cause of a failure. A difference of this indicator "with AI" and "without AI" does not by itself prove an effect of the AI: a controlled evaluation is needed (AI-16).
- **Target or method.** No baseline measurements. A baseline; the target of BG-05 is a reduction, its size an engineering target that requires validation.
- **FR / NFR.** FR-09, FR-32, FR-42, FR-43.
- **Data-quality conditions.** The timestamps of the attempt and the finding are event times (BR-24); a finding has evidence (BR-17).
- **Gaps and zero denominator.** Open episodes (cause not established at the end of the period) are excluded from the mean and shown separately: number and age (FR-43). No completed episodes → "no data".

#### KPI-08. Mean time from handover to issuing the warranty card
- **Class.** Process efficiency (completeness of documents).
- **Goal and process.** BG-03; BP-07, BP-08.
- **Formula.** KPI-08 = Σ_{p ∈ W} (t_card(p) − t_handover(p)) / |W|, where W is the set of products whose warranty card was issued in the period.
- **Numerator and denominator.** Sum of durations, h; |W|.
- **Unit and period.** Hours (calendar); month.
- **Data source.** ENT-14, ENT-15.
- **Responsible role.** ACT-03.
- **Interpretation.** The delay in issuing the warranty after the product is handed over; a long wait is a risk of incomplete warranty data.
- **Target or method.** No baseline measurements. A baseline.
- **FR / NFR.** FR-16, FR-17, FR-36, FR-41.
- **Data-quality conditions.** The card is issued only after handover (BR-11), so the duration is non-negative.
- **Gaps and zero denominator.** Products without a card at the end of the period are excluded from the mean and shown separately (FR-41). |W| = 0 → "no data".

#### KPI-09. Mean waiting time for a replacement item
- **Class.** Process efficiency (interaction with the warehouse).
- **Goal and process.** BG-01, BG-03; BP-05.
- **Formula.** KPI-09 = Σ_{r ∈ Q} (t_receipt(r) − t_request(r)) / |Q|, where Q is the set of replacement requests for which the receipt of an item that passed the BR-08 check was registered in the period (FR-33).
- **Numerator and denominator.** Sum of durations, h; |Q|. A rejected item (BR-08) does not end the wait.
- **Unit and period.** Hours (calendar); month.
- **Data source.** ENT-12.
- **Responsible role.** ACT-03.
- **Interpretation.** How long products wait for components; with replacements it is the main component of KPI-02.
- **Target or method.** No baseline measurements. The target is agreed with the warehouse (outside the system boundary).
- **FR / NFR.** FR-12, FR-33, FR-38, FR-43.
- **Data-quality conditions.** The timestamps of the request and the receipt are event times (BR-24).
- **Gaps and zero denominator.** Open requests at the end of the period are excluded from the mean and shown separately (FR-43). |Q| = 0 → "no data".

**Considered and not included** (DESIGN_DECISION): assembler productivity (no data on working time, OQ-11); share of products with a negative attempt (duplicates FPY and RPT-02); share of orders completed on time (the case has no order deadlines); completeness of traceability (success criterion SC-02, not a process indicator).
<!-- SYNC:KPI:END -->

## 3. Summary

| KPI | Category | Kind of quantity | BG | AS-IS | Target |
|---|---|---|---|---|---|
| KPI-01 | Process | Count | BG-01 | no baseline measurements | Output plan (OQ-11) |
| KPI-02 | Process | Mean duration, h | BG-01 | no baseline measurements | Baseline → reduction |
| KPI-03 | Quality | Share, % | BG-02 | no baseline measurements | Not below the baseline |
| KPI-04 | Quality | Share, % | BG-02 | no baseline measurements | Baseline |
| KPI-05 | Quality | Share, % (by item type) | BG-02 | no baseline measurements | Baseline; n_min — engineering target, requires validation |
| KPI-06 | Quality | Share, % | BG-02 | no baseline measurements | Baseline |
| KPI-07 | Process | Mean duration, h | BG-05 | no baseline measurements | Baseline → reduction |
| KPI-08 | Process | Mean duration, h | BG-03 | no baseline measurements | Baseline |
| KPI-09 | Process | Mean duration, h | BG-01, BG-03 | no baseline measurements | Agreed with the warehouse |

Nine KPIs cover goals BG-01 … BG-05 and processes BP-02 … BP-09. No separate KPI was introduced for BG-04 (reports without manual consolidation): its achievement is checked by the acceptance criteria of the reports (AC-41 … AC-45, AC-68 … AC-71), not by a process indicator.

## 4. Synthetic calculation example

<!-- SYNTHETIC:BEGIN -->
**SYNTHETIC DATA.** The set was invented to check the formulas and the counting rules. It does not describe a real workshop and is not a measurement. The same set is built in `validation/scripts/reference_model.py` (function `kpi_dataset`, group Q12); the values below were calculated by hand, the model calculates them independently, and the validator compares the results (KP3).

### 4.1 Content of the set

Calculation period — November 2026 (2026-11-01 … 2026-11-30). Item types: RAM, SSD, PSU — one item of each type per product.

| Work order | Type | N | Products (in the model) | Assembler |
|---|---|---|---|---|
| O0 | PT-01 | 1 | P0 (O0/P1) — assembled in October | S1 |
| O1 | PT-01 | 2 | P1 (O1/P1), P2 (O1/P2) | S1 |
| O2 | PT-02 | 4 | P3 (O2/P1), P4 (O2/P2) — S2; P5 (O2/P3) — S1; P6 (O2/P4) — S2 | S1, S2 |

Incoming inspection on 2026-11-01: 18 items of work orders O1 and O2 — passed; an additional RAM item of work order O1 — **failed** (a defect without a product). The items of P0 were inspected on 2026-10-29. The replacement items R-RAM-1 and R-SSD-1 passed incoming inspection on 2026-11-05 and 2026-11-13.

### 4.2 Timeline of the products

| Product | Events (date 2026, time MSK) |
|---|---|
| P0 | assembly 10-30 10:00; test No. 1 passed 11-02 09:00; number 11-02 12:00; handover 11-03 10:00; warranty card 11-03 11:00 |
| P1 | assembly 11-02 10:00; test No. 1 passed 11-02 14:00; number 11-02 15:00; handover 11-03 12:00; warranty card 11-04 12:00 |
| P2 | assembly 11-03 10:00; test No. 1 failed 11-03 14:00; finding "RAM defect" 11-04 09:00; replacement request 11-04 10:00; receipt of R-RAM-1 11-06 10:00; installation 11-06 12:00; transfer to the rejects department 11-06 13:00; test No. 2 passed 11-06 15:00; number 11-06 16:00; handover 11-07 10:00; warranty card 11-07 16:00 |
| P3 | assembly 11-05 10:00; test No. 1 passed 11-05 14:00; number 11-05 15:00; handover 11-06 10:00; warranty card 11-06 11:00 |
| P4 | assembly 11-06 10:00; test No. 1 failed 11-06 14:00; "PSU suspicion not confirmed" 11-06 16:00; "assembly error confirmed" 11-07 10:00; correction 11-07 12:00; test No. 2 failed 11-07 14:00; "cause not established" 11-08 10:00; suspension "a storage-device specialist is needed" 11-08 11:00; resumption 11-10 09:00; finding "SSD defect" 11-10 12:00; request 11-10 13:00; receipt of R-SSD-1 11-13 13:00; installation 11-13 15:00; test No. 3 passed 11-13 16:00; number 11-13 17:00; handover 11-14 10:00; **no warranty card issued** |
| P5 | assembly 11-10 10:00; test No. 1 failed 11-10 14:00; finding "RAM defect" 11-11 10:00; replacement request 11-11 11:00; **replacement not received** |
| P6 | assembly 11-28 10:00; test No. 1 passed 11-28 14:00; number 11-29 10:00; **not handed over** |

### 4.3 Manual calculation

<!-- KPIEXAMPLE:BEGIN -->
| Indicator | Calculation | Value |
|---|---|---|
| KPI-01 | Primary assembly in November: P1 … P6 (P0 was assembled in October) | 6 |
| KPI-02 | Handover in November: P0 96 h, P1 26 h, P2 96 h, P3 24 h, P4 192 h; 434 / 5 (median 96 h) | 86.8 h |
| KPI-03 | First attempts in November: P0, P1, P3, P6 passed; P2, P4, P5 did not; 4 / 7 | 57.14 % |
| KPI-04 | Incoming inspection in November: 18 + 1 + 2 replacement = 21 items, 1 negative; 1 / 21 | 4.76 % |
| KPI-05 RAM | 7 RAM items installed in November (6 original + R-RAM-1); final-inspection defects — 2; 2 / 7, "insufficient data" (7 < n_min = 20) | 28.57 % |
| KPI-05 SSD | 7 SSD items (6 + R-SSD-1); 1 defect; 1 / 7, "insufficient data" | 14.29 % |
| KPI-05 PSU | 6 PSU items; 0 defects; 0 / 6, "insufficient data" | 0 % |
| KPI-06 | Findings with an established cause: P2 defect, P4 assembly error, P4 defect, P5 defect; 1 / 4 (“not confirmed” and “not established” are not included) | 25 % |
| KPI-07 | Episodes: P2 No. 1 — 19 h; P4 No. 1 — 20 h; P4 No. 2 — 70 h (including a 46 h suspension); P5 No. 1 — 20 h; 129 / 4; no open episodes | 32.25 h |
| KPI-08 | Warranty cards in November: P0 1 h, P1 24 h, P2 6 h, P3 1 h; 32 / 4; without a card: P4 (list FR-41) | 8 h |
| KPI-09 | Receipt of a replacement in November: P2 48 h, P4 72 h; 120 / 2; open request P5 (list FR-43) | 60 h |
<!-- KPIEXAMPLE:END -->

**Empty period.** For a period without events KPI-01 = 0, and KPI-02 … KPI-09 are "no data" (the denominator is zero). The model checks this separately (Q12, "Zero denominator"): a zero denominator does not turn into 0 %.

### 4.4 Reports on the same data

| Report | Value | Why |
|---|---|---|
| RPT-01 | 6 (PT-01 — 2, PT-02 — 4) | Matches KPI-01; the repeat tests of P2 and P4 do not add assemblies (BR-19) |
| RPT-02 (preliminary, A-11) | S1 — 2 computers (P2, P5; 2 negative attempts); S2 — 1 computer (P4; 2 attempts) | P4 is counted once, although it failed the test twice |
| RPT-03 | RAM — 3 (incoming inspection 1, final 2); SSD — 1 | The rejected PSU suspicion is not counted; every item is counted once |

At the end of the period the list of unfinished diagnoses (FR-43) contains one product — P5 ("Awaiting component replacement").
<!-- SYNTHETIC:END -->

### 4.5 Comparison with the executable model

The command `python3 validation/scripts/reference_model.py` prints, for group Q12, the model value and the manual value of every row of §4.3. The match shows that the formulas of spec §5.1 are unambiguous and that the manual calculation has no arithmetic errors. This is **not** a check of the system implementation and not a measurement of the workshop. The mutation check (`reference_model_mutations.py`) confirms that Q12 detects two typical errors: an FPY that counts all attempts, and 0 % instead of "no data".

## 5. How the targets will be set

1. Stage 2: KPI-01 … KPI-09 are implemented as calculations on the system data; the rules of spec §5.1 become acceptance tests of the calculation.
2. The first three months of operation: the values are accumulated as a baseline; KPI-05 and breakdowns with a small denominator are shown with the mark "insufficient data".
3. The workshop management approves the target values (OQ-11). Until then any proposed number is an "engineering target, requires validation".
4. The KPIs are not used to assess individual assemblers: the breakdown of KPI-06 by assembler is available only to the foreman and the management (NFR-15), and RPT-02 shows the attribution of a product, not guilt (A-11).

## 6. Assumptions and open questions

| ID | Effect on the KPIs |
|---|---|
| A-11, OQ-01 | Definition of a "defective computer" in RPT-02; KPI-03 and KPI-06 do not depend on it |
| A-18, OQ-26 | The event that includes an assembly in a period (KPI-01, RPT-01) |
| A-24, OQ-06 | Identity of items without a manufacturer's serial number (KPI-04, KPI-05, RPT-03) |
| A-25, OQ-08 | Keys for deduplication of the import (KPI-01, RPT-01 … RPT-03) |
| OQ-11 | Owner of the target values and the working calendar (the durations of KPI-02, KPI-07 … KPI-09 are calculated in calendar hours) |

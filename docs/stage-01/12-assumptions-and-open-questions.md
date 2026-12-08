# 12. Assumptions and open questions

> English translation of the Russian original, which is kept locally (D-76). Quotations from the case are given in English translation; IDs and meaning are unchanged.

| Field | Value |
|---|---|
| Version | 0.7 (2026-12-08, final correction: wording of A-01, D-72). 0.6 (2026-12-05, TASK 06). v0.5 — in commit `237ad52`; v0.4 — in commit `a34c26d`. v0.3 — in commit `5aa076b`; v0.2 — in the base commit `d6f63df`; v0.1 — in `archive/hg00-v0.1/` |
| Status | Draft. HG-00 v0.2 was approved by the student on 2026-12-04 as the internal base; HG-01a was approved conditionally. The P0 assumptions were **accepted provisionally** as engineering decisions and are **not confirmed by a source**. The teacher has not answered any question |
| Sources | Codes SRC-xx — `../sources/source-register.md` |

**Addition v0.3 (TASK 03, NFR check):** OQ-27 was added (applicability of Federal Law 152-FZ to data about assemblers, NFR-15); in A-03 the reference to the retired DOC-09 was removed.

**Status after HG-01b (2026-12-05):** the student accepted A-26 and A-27 as proposed engineering assumptions (quotation — `logs/human-gates.md`). The case does not establish them; questions OQ-28, OQ-29 and the other questions to the teacher remain open.

**Changes v0.6 (TASK 06, FINAL-01):** A-27 was refined — the event time is entered or explicitly confirmed by the user, the registration time is not substituted silently; for historical import confirmed, incomplete and estimated times are distinguished; a data-quality limitation is recorded. No new assumptions or questions.

**Changes v0.5 (TASK 05):** A-26 (justifications for a repeat test — a proposed rule), A-27 (the event time is entered by the user) were added; OQ-28 (admissible justifications for a repeat test and counting of an attempt spoiled by a test-bench error), OQ-29 (assignment of events to a period by event time); a reference to the gate order D-51 was added to OQ-21.

**Changes v0.4 (TASK 04):** A-01 was split into four categories (confirmed by the case / not known / assumption / designed system); A-11 was refined (RPT-02 is preliminary, attribution ≠ guilt); the status of A-23 per the student's decision; A-24, A-25 were added; OQ-06, OQ-08, OQ-11 were refined.

**Changes v0.3 (TASK 03 §2, D-21):** A-03, A-05, A-06, A-07, A-08, A-10, A-11, A-18, A-19, A-20, A-21 were revised (new RPT-01 rule; separation of a test attempt, a finding and a confirmed defect; an incoming-inspection defect without a product; an intermediate status after the handover; a work order for N products; replacement "request → receipt and check → installation"; documents replaced by electronic records, D-22); A-22 — internal deadline 2026-12-10 (D-20); A-23 and OQ-26 were added.

**Changes v0.2:** the document was translated into Russian; priorities P0–P3 were introduced; for each assumption the source, effect, risk, way of resolution and affected artefacts are given; **A-10 was corrected** (order "handover → warranty card", E-10); A-18 … A-22 and OQ-24, OQ-25 were added; OQ-18 was closed per SRC-23; OQ-19 was closed per the sources; examples of spreadsheet contents not confirmed by the case were removed from A-13.

## 1. Priority scale

| Priority | Meaning | What is required |
|---|---|---|
| **P0** | Blocks a Stage 1 decision: without it the process models and the preliminary FRs cannot be fixed | A decision of the student at HG-01 (accept the assumption or change it). In parallel — a question to the teacher, if there is one |
| **P1** | Resolved by a documented assumption; work continues | The student reviews the list; the assumption keeps the label ASSUMPTION |
| **P2** | A question to the teacher | Send as part of the question package (§5); until the answer the default assumption applies |
| **P3** | Can wait until Stage 2/3 | Does not affect the Stage 1 artefacts |

Priorities P0/P1 apply to assumptions (A), P0/P2/P3 to open questions (OQ). An assumption with priority P0 is usually linked to a P2 question: the student takes a working decision now, and the teacher can correct it.

## 2. Summary

| ID | P | In short | OQ | Status |
|---|---|---|---|---|
| A-03 | P0 | Differences between assembly to order and serial production | OQ-02, OQ-12 | ASSUMPTION — accepted provisionally |
| A-06 | P0 | Place of incoming inspection in the flow | OQ-03 | ASSUMPTION — accepted provisionally |
| A-07 | P0 | Source of a working part for a replacement | OQ-04 | ASSUMPTION — accepted provisionally |
| A-11 | P0 | Definition of a "defective computer" for RPT-02 | OQ-01 | ASSUMPTION — accepted provisionally |
| A-18 | P0 | Counting rules for RPT-01 … RPT-03 (primary assembly, repeat tests, double counting) | OQ-01, OQ-05, OQ-26 | ASSUMPTION — accepted provisionally (revised in v0.3) |
| A-19 | P0 | Rule of an admissible component replacement (4 conditions, D-24) | OQ-04 | ASSUMPTION — accepted provisionally |
| A-01 | P1 | AS-IS: the existing information systems of the company and the workshop are not known and are not represented in the AS-IS models; their absence is not assumed | OQ-10 | ASSUMPTION |
| A-02 | P1 | Workshop roles beyond the assembler | OQ-23 | ASSUMPTION |
| A-04 | P1 | Order form = the form of the order | OQ-16 | ASSUMPTION |
| A-05 | P1 | A work order (an order or a job) is for N ≥ 1 computers; each is a separate product | OQ-16 | ASSUMPTION |
| A-08 | P1 | The transfer to the rejects department is recorded by an electronic record; there is no feedback | OQ-05 | ASSUMPTION |
| A-09 | P1 | Generation and uniqueness of the serial number | OQ-06 | ASSUMPTION |
| A-10 | P1 | The warranty card is issued after the handover; an intermediate status after the handover | OQ-07 | ASSUMPTION |
| A-12 | P1 | Scope of RPT-03 (incoming + final inspection, without warranty returns) | OQ-05 | ASSUMPTION |
| A-13 | P1 | Spreadsheet data — only through the import template | OQ-08 | ASSUMPTION |
| A-14 | P1 | Volumes are unknown; target values are engineering targets | OQ-11 | ASSUMPTION |
| A-15 | P1 | Physical tests are outside the system | — | ASSUMPTION |
| A-16 | P1 | Consumer of the reports and the period | OQ-13 | ASSUMPTION |
| A-20 | P1 | A discrepancy at reconciliation blocks the order | OQ-09 | ASSUMPTION |
| A-21 | P1 | A component rejected at incoming inspection goes to the rejects department | OQ-14 | ASSUMPTION |
| A-22 | P1 | Internal deadline 2026-12-10 23:59 MSK (D-20); external — 2026-12-11 | OQ-24 | Decision of the student (D-20) |
| A-23 | P1 | The physical replacement and the correction of an assembly error are performed by the assembler; the foreman records them | OQ-23 | ASSUMPTION — accepted by the student as an engineering assumption (TASK 04 §1) |
| A-24 | P1 | An item without a manufacturer's serial number is identified by an internal identifier of the ICS | OQ-06 | ASSUMPTION |
| A-25 | P1 | When an import row matches a system record, the system record has priority | OQ-08 | ASSUMPTION |
| A-26 | P1 | A repeat final test is admissible not only after a replacement or a correction of an assembly error, but also after the correction of an error of the test bench or of the method, and as a repeat allowed by the foreman after an unstable or inconclusive result (at most one such repeat in a row); the negative attempt is kept and counted in RPT-02 and KPI-03 | OQ-28 | ASSUMPTION — a proposed engineering rule (TASK 05 REV-05), not established by the case; **accepted by the student as a proposed engineering assumption (HG-01b, 2026-12-05)** |
| A-27 | P1 | The event time is entered or explicitly confirmed by the user (the registration time is not substituted silently); historical import rows may have an incomplete or estimated time, which is marked; the clocks of the system and the workstations are synchronised, business reporting is in MSK | OQ-29 | ASSUMPTION (TASK 05 REV-04, refined in TASK 06 FINAL-01); **accepted by the student as a proposed engineering assumption (HG-01b, 2026-12-05)** |
| A-17 | P3 | One production site | — | ASSUMPTION |

## 3. Assumptions

### 3.1 Priority P0 — block Stage 1 decisions

**A-03. Differences between the production types (PT-01 / PT-02)**
- **Description.** Both production types go through the same steps BP-01 … BP-08. They differ only in: (1) the work order — for assembly to order it is an order received from the retail sales department or the wholesale and dealer department; for serial production it is a production job for N units of a standard model; (2) the configuration — the individual configuration of the order (PT-01) or the bill of materials of the standard model (PT-02, DOC-09); (3) the recipient of the finished product, which is given in the work order. A work order of either type covers N ≥ 1 computers; a work order and a computer are different units of record (A-05, D-21). The source of a PT-02 production job is the workshop / company management (OQ-02).
- **Source / basis.** The case names two types (SRC-02 p. 5) but does not describe differences in the flow. A single process is the smallest assumption that does not change the subject area (CC-04).
- **Effect.** Branching in DGM-03; the structure of DOC-01 and of the bill of materials of a model (ENT-04; document DOC-09 retired, D-22); FRs for the registration of work orders.
- **Risk if wrong.** If serial production runs, for example, without reconciliation against an order or with different testing, the models and FRs will need an additional branch.
- **Resolution.** The student accepts it at HG-01; questions to the teacher OQ-02, OQ-12.
- **Artefacts.** spec §10, §11; DGM-01, DGM-03, DGM-06; FR-01, FR-02, FR-31.
- **Status (v0.3).** Accepted provisionally at HG-01a (2026-12-04) as an engineering decision; **not confirmed by a source**; awaits the teacher's answer.

**A-06. Place of incoming inspection**
- **Description.** Incoming inspection is performed after reconciliation (BP-01) and before assembly (BP-03) for every component subject to inspection. Only components with a positive result are admitted to assembly.
- **Source / basis.** "Testing of incoming components" is a function of the workshop (SRC-02 p. 5), but not a step of the process. Logically, checking the input comes before using it.
- **Effect.** The sequence in DGM-03; BR-03; FRs for incoming inspection.
- **Risk if wrong.** If the inspection is selective or performed by the warehouse, BR-03 and the system boundary change.
- **Resolution.** The student accepts it at HG-01; OQ-03 to the teacher.
- **Artefacts.** spec §11 (BP-02), §13 (BR-03); DGM-02 (A2), DGM-03; FR-05, FR-06.
- **Status (v0.3).** Accepted provisionally at HG-01a (2026-12-04) as an engineering decision; **not confirmed by a source**; awaits the teacher's answer.

**A-07. Source of a working part for a replacement**
- **Description.** A working part for a replacement is requested from the warehouse by an electronic replacement request (ENT-12, notification FR-38; document DOC-11 retired, D-22) and arrives at the workshop under a transfer note (DOC-02). The receipt is registered separately from the request and from the physical installation (FR-12, FR-33, FR-34).
- **Source / basis.** The case speaks of "replacement with a working part" (SRC-02 p. 5) but does not state its source. The warehouse is the only named supplier of components to the workshop.
- **Effect.** The flow of BP-05; the interface with the warehouse; ENT-12.
- **Risk if wrong.** If the workshop has a buffer stock, a request to the warehouse is not needed; DGM-04 and the warehouse interface change.
- **Resolution.** The student accepts it at HG-01; OQ-04 to the teacher.
- **Artefacts.** spec §11 (BP-05), §12; DGM-04, DGM-06; FR-12, FR-33, FR-38.
- **Status (v0.3).** Accepted provisionally at HG-01a (2026-12-04) as an engineering decision; **not confirmed by a source**; awaits the teacher's answer.

**A-11. Definition of a "defective computer" (RPT-02)**
- **Description.** A computer is considered defective in a period if at least one **negative attempt** of its final test is registered in that period. A negative attempt is not an established cause: the cause is established only by a human diagnostic finding with evidence (ENT-20). The computer is attributed to the assembler of the primary-assembly record (ENT-09); a replacement or a correction of an assembly error does not change the assembler. The established cause (component defect / assembly error / not established) is shown as an additional breakdown and does not change the main counter. Incoming-inspection defects are not included in RPT-02: they have no computer.
- **Source / basis.** The name of the report (SRC-02 p. 6) — without a definition. A definition through the fact of a negative test is verifiable; the breakdown by causes reduces the risk of unfairly attributing a component defect to the assembler.
- **Effect.** RPT-02; test and assembly data; KPI-03, KPI-06 (`07-business-kpis.md`).
- **Risk if wrong.** If a defect counts only when caused by the assembly or includes warranty returns, the data and the rule of the report change.
- **Resolution.** The student accepts it at HG-01; OQ-01 to the teacher.
- **Artefacts.** spec §14 (RPT-02), §13 (BR-14, BR-16); FR-24; ACS-14, ACS-26.
- **Status (v0.3).** Accepted provisionally at HG-01a (2026-12-04) as an engineering decision; **not confirmed by a source**; awaits the teacher's answer.
- **Refinement (v0.4, TASK 04 §2.3).** The definition of RPT-02 is **preliminary** until OQ-01 is answered. Attributing a computer to an assembler is attribution of the product to the person responsible for its assembly, not a conclusion about guilt: the cause of the failure is visible only in the breakdown by findings; the share of assembly errors among the established causes is shown by KPI-06.

**A-18. Counting rules for the reports (revised in v0.3)**
- **Description.** Five events are distinguished: (1) completion of the primary physical assembly; (2) successful final testing; (3) assignment of the serial number; (4) handover; (5) issue of the warranty card.
  - **RPT-01:** the main counter is the number of **distinct products whose primary assembly was completed in the period** (date of the assembly record ENT-09). Every product is counted once. Repeat tests, replacements and corrections of assembly errors do not create a new assembly record and do not increase the counter (BR-19). Additional indicators **not included in the main counter** (FR-37): products that passed the final test successfully for the first time in the period; products that were assigned a serial number in the period. Breakdown — production type and model.
  - **RPT-02:** a computer is counted **at most once per period**, even if there were several negative attempts in the period. The number of negative attempts is shown in a separate column. If the negative attempts fell into different periods, the computer is counted in each such period.
  - **RPT-03:** the unit of counting is a **confirmed component defect** (ENT-11) with a confirmation date in the period, of both inspection stages. One item is counted once. AI recommendations, unconfirmed suspicions and assembly errors are not counted; the transfer to the rejects department does not change the counter. Grouping — by item type; sorting — in descending order.
- **Correction (v0.3).** In v0.2 RPT-01 counted the products that received a serial number. The student pointed out that this mixes assembly with testing and numbering (TASK 03 §2.1). The chosen rule is an **engineering assumption that requires confirmation by the teacher** (OQ-26).
- **Source / basis.** The names of the reports (SRC-02 p. 6) do not set counting rules; without them the same computer or item can get into a report several times. The word "assembled" in the name of RPT-01 is closest to event (1).
- **Effect.** All three reports; BR-14, BR-19; acceptance scenarios ACS-14, ACS-15, ACS-20, ACS-26, ACS-28, ACS-36.
- **Risk if wrong.** If the teacher considers only a tested or numbered computer "assembled", the main counter of RPT-01 is replaced by one of the additional indicators — the data for this are already collected (FR-37).
- **Resolution.** Accepted provisionally; questions OQ-01, OQ-05, OQ-26.
- **Artefacts.** spec §13, §14; FR-23 … FR-25, FR-37; executable model of the rules `validation/scripts/reference_model.py`.
- **Status (v0.3).** Accepted provisionally at HG-01a (2026-12-04) as an engineering decision; **not confirmed by a source**; awaits the teacher's answer.

**A-19. Rule of an admissible component replacement**
- **Description.** A replacement item is admissible only if four conditions are met (BR-08): (1) it arrived at the workshop under a transfer note; (2) it belongs to **the same item type** or to a substitute **explicitly allowed** by the bill of materials; (3) it has a positive incoming-inspection result; (4) it is not assigned to or installed in another product. Any other item is rejected by the system. The conditions are a **proposed design decision** (D-24), not established by the case.
- **Source / basis.** The case requires a replacement "with a working part" (SRC-02 p. 5). The compatibility requirement is a design constraint for a deterministic check (CP-04).
- **Effect.** BR-08; validation in BP-05; a constraint for the AI component (it does not propose a replacement).
- **Risk if wrong.** If arbitrary substitutes are allowed in practice, the rule will be too strict.
- **Resolution.** The student accepts it at HG-01; OQ-04.
- **Artefacts.** spec §13 (BR-08), §16 (FR-33); DGM-04; ACS-08, ACS-31, ACS-32.
- **Status (v0.3).** Accepted provisionally at HG-01a (2026-12-04) as an engineering decision; **not confirmed by a source**; awaits the teacher's answer.

### 3.2 Priority P1 — resolved by a documented assumption

**A-01. AS-IS: the existing information systems of the company and the workshop are not known and are not represented in the AS-IS models; their absence is not assumed** (refined in TASK 04 §2.1, v0.4; wording corrected on 2026-12-08, v0.7, D-72)
- **Description.** The statements about AS-IS are divided into four categories:
  1. *Confirmed by the case (SOURCE_CONFIRMED).* The activities of the workshop (C-01 … C-13) and the fact that operational information is kept in spreadsheets (C-14).
  2. *Not known (OPEN_QUESTION OQ-10).* Whether the company has an ERP, warehouse, accounting or other system used by the workshop; which tool is used now to record tests, serial numbers and warranty cards.
  3. *Assumption (ASSUMPTION).* The existing information systems of the company and the workshop are **not represented** in the AS-IS models because they are not known; their absence is **not assumed**. Operations for which the case names no tool are shown as performed with paper documents and/or spreadsheets. The presence of other software (e-mail, ERP, a warehouse or general accounting system of the company) **is not excluded** and is not modelled until OQ-10 is answered.
  4. *Designed system (DESIGN_DECISION).* AW ICS exists only in TO-BE (DGM-03 … DGM-06); it is not in the AS-IS models DGM-01, DGM-02.
- **Source / basis.** The case speaks of "the designed system" and of "operational information from spreadsheets" (SRC-02 p. 6, C-14). No other information systems are named (C-19).
- **Effect.** The mechanisms of the AS-IS IDEF0 models (DGM-01, DGM-02) show only confirmed (C-14, C-18) and assumed (A-02, A-15) resources; interface NFRs (NFR-09, NFR-10).
- **Risk if wrong.** If the workshop already uses an ERP or a warehouse system, integration requirements and a different boundary of automation will be needed.
- **Resolution.** The label ASSUMPTION on the AS-IS models; OQ-10 (question to the teacher).
- **Artefacts.** spec §3, §6; DGM-01, DGM-02; NFR-09, NFR-10.

**A-02. Workshop roles beyond the assembler**
- **Description.** Besides the assembler (confirmed), the following are assumed: the inspector-tester (incoming and final inspection); the foreman (head) of the assembly workshop (accepts the transfer, assigns assemblers, approves a replacement, assigns the serial number, processes the handover and the warranty card, uses the reports). External roles: the warehouse storekeeper, a specialist of the rejects department, the managers of the sales departments.
- **Source / basis.** The case names only the assembler and the managers (SRC-02 pp. 5–6).
- **Effect.** Actors, responsibility matrix, access rights.
- **Risk if wrong.** A change in the distribution of rights (CP-06) and in the use cases (DGM-05).
- **Resolution.** Roles are parameterised in the rights model; OQ-23.
- **Artefacts.** spec §9; DGM-05; FR-27; NFR-06.

**A-04. Order form**
- **Description.** The "order form" (DOC-03) is the printed or electronic form of the order (DOC-01) into which the serial numbers of the assembled computers are entered.
- **Source / basis.** The case uses both terms: "order" and "order form".
- **Effect.** The document catalogue; FR-15.
- **Risk if wrong.** If the form is a separate document, a document is added without changing the processes.
- **Resolution.** OQ-16.
- **Artefacts.** spec §12; FR-15.

**A-05. Structure of the order**
- **Description.** An order (PT-01) or a production job (PT-02) covers N ≥ 1 computers. Every computer is a separate product (ENT-02) with an internal identifier before the serial number is assigned, a reference to the work order, an assembly record, a composition, an assembler, test attempts, confirmed defects and replacements, a unique serial number, its own handover records and a warranty card. A work order and a computer are not mixed (D-21).
- **Source / basis.** Not stated; needed for RPT-01 and RPT-02.
- **Effect.** Information objects ENT-02, ENT-09; RPT-01, RPT-02.
- **Risk if wrong.** If one computer is assembled by several assemblers, RPT-02 will need an allocation rule.
- **Resolution.** OQ-16.
- **Artefacts.** spec §10, §12.2; FR-07, FR-31; ACS-27, ACS-38.

**A-08. Transfer to the rejects department**
- **Description.** A faulty component is physically handed over to the rejects department; the ICS records the transfer by an electronic record (ENT-13); no separate certificate is introduced (D-22). Feedback from the rejects department to the workshop is outside the scope of Stage 1.
- **Source / basis.** The movement is confirmed by the case; the document is not (SRC-02 p. 5).
- **Effect.** ENT-13; the interface with the rejects department.
- **Risk if wrong.** If the rejects department returns the results of an examination, an incoming flow appears in DGM-06.
- **Resolution.** OQ-05.
- **Artefacts.** spec §12; DGM-04, DGM-06; FR-13; ACS-42.

**A-09. Serial number**
- **Description.** The serial number is generated by the system using a configurable template. The number is unique among all products ever produced; reuse is not allowed. Serial numbers of components are recorded only if an item has one (an optional field).
- **Source / basis.** The format and the generator are not given (SRC-02 p. 5). Uniqueness is a condition of traceability (TG-11) and of the duplicate check.
- **Effect.** BR-07; FR-14; NFR-08.
- **Risk if wrong.** If the number is assigned by an external scheme, the system must accept and check the external number instead of generating one.
- **Resolution.** The uniqueness check is kept whatever the answer; OQ-06.
- **Artefacts.** spec §13, §16; ACS-09.

**A-10. Warranty card (corrected in v0.2)**
- **Description.** The warranty card is issued **after** the product is handed over to the sales manager — in the order of the steps of the case (BP-07 → BP-08). It is issued in the ICS from the product data (serial number, model/configuration, dates). Until OQ-07 is answered, the issue is assigned to the workshop foreman; the printed form is passed to the sales manager who received the product. Between the handover and the issue of the card the product is in the status "Handed over — awaiting warranty card"; the process for the product is closed ("Completed") only when the card exists (BR-18). The statement "the card must exist before the handover" **is not made**.
- **Source / basis.** The order in which the case lists the steps (SRC-02 p. 6): "handover …; issue of the warranty card". Reading the list as a time sequence is an assumption. The performer is not stated.
- **Correction.** In v0.1 A-10 assumed that the card was issued before or together with the handover, i.e. it changed the order of the case (risk of violating CC-04, E-10).
- **Effect.** The sequence in DGM-03; BR-11; FR-17.
- **Risk if wrong.** If the card is issued by the sales department, BP-08 becomes an external function, and the workshop only passes the data.
- **Resolution.** OQ-07.
- **Artefacts.** spec §11 (BP-08), §12.3, §13 (BR-11, BR-18); DGM-02 (A5), DGM-03; FR-17, FR-36; ACS-12, ACS-21, ACS-33, ACS-37.

**A-12. Scope of RPT-03**
- **Description.** RPT-03 counts the faulty components found at incoming and final inspection. Warranty returns are not counted until OQ-05 confirms a data flow from the rejects department.
- **Source / basis.** The name of the report (SRC-02 p. 6) does not specify the source of the failures.
- **Effect.** RPT-03; the interface with the rejects department.
- **Risk if wrong.** The report may not reflect failures in operation.
- **Resolution.** OQ-05.
- **Artefacts.** spec §14; FR-25.

**A-13. Spreadsheet data**
- **Description.** The content of the spreadsheets is **unknown**. Design assumption: the ICS accepts spreadsheet data only through an approved import template with a format check; a file with errors is not loaded partially. The set of fields is defined after OQ-08 is answered.
- **Source / basis.** The case mentions the spreadsheets as a source of reporting (SRC-02 p. 6), but not their content. In v0.1 examples of the content were given (schedule, list of assemblers) — they were removed as unconfirmed.
- **Effect.** BP-09; FR-26; NFR-09.
- **Risk if wrong.** If the spreadsheets are the main recording tool that must be replaced rather than imported, the scope of the migration changes.
- **Resolution.** OQ-08.
- **Artefacts.** spec §11 (BP-09), §16; ACS-19.

**A-14. Volumes and target values**
- **Description.** Production volumes, headcount and the defect rate are unknown. Every numeric value of an NFR or a KPI is marked "engineering target, requires validation".
- **Source / basis.** The case gives no numbers (C-19).
- **Effect.** NFRs (spec §17), the future KPI catalogue.
- **Risk if wrong.** The target values may turn out to be too high or too low.
- **Resolution.** OQ-11 (P3).
- **Artefacts.** spec §17, §19.

**A-15. Physical tests outside the system**
- **Description.** The test equipment and the diagnostic software are outside the ICS. The ICS records the test results (entry or import).
- **Source / basis.** The case does not describe the testing tools.
- **Effect.** The system boundary; FR-05, FR-09.
- **Risk if wrong.** If integration with test benches is required, an interface is added.
- **Resolution.** A label in spec §8.
- **Artefacts.** spec §6, §8.

**A-16. Consumers of the reports**
- **Description.** The reports are used by the workshop foreman and the management; the period is chosen freely (day, week, month, any interval); the reports are produced on request.
- **Source / basis.** Not stated.
- **Effect.** The report specification; access rights to RPT-02 (personal data of assemblers).
- **Risk if wrong.** A different frequency or distribution.
- **Resolution.** OQ-13.
- **Artefacts.** spec §14; NFR-15.

**A-20. Discrepancy at reconciliation**
- **Description.** When the order, the transfer note and the actual components differ, the work order is blocked for assembly, the discrepancy is recorded by an electronic record (ENT-08; certificate DOC-10 retired, D-22), and the warehouse receives an electronic notification (FR-38). Assembly is possible after the discrepancy is resolved and the reconciliation repeated.
- **Source / basis.** The case requires reconciliation but does not describe the action on a discrepancy (SRC-02 p. 5).
- **Effect.** An exception in BP-01; BR-02; ENT-08.
- **Risk if wrong.** If partial assembly is allowed, BR-02 changes.
- **Resolution.** OQ-09.
- **Artefacts.** spec §13; DGM-03; FR-04; ACS-02.

**A-21. Rejection at incoming inspection**
- **Description.** A component that failed incoming inspection is registered as a confirmed defect of the "incoming inspection" stage **without a reference to a product** — with references to the item, the transfer note and the work order (BR-20); it is transferred to the rejects department (ENT-13), counted in RPT-03 with the stage "incoming inspection" and not counted in RPT-02; a replacement is requested from the warehouse (A-07). A negative result of incoming inspection refers to the item itself, so no separate diagnosis is needed.
- **Source / basis.** Not stated; the rejects department is the only named department for faulty parts.
- **Effect.** BR-04; RPT-03.
- **Risk if wrong.** If rejected components are returned to the warehouse, the recipient of the flow changes.
- **Resolution.** OQ-14.
- **Artefacts.** spec §13 (BR-04, BR-20); DGM-03, DGM-06; FR-06; ACS-03, ACS-26.

**A-22. Internal deadline (changed by decision D-20)**
- **Description.** The internal project deadline is **2026-12-10 23:59 MSK** (the student's decision D-20). The Smart LMS deadline 2026-12-11 23:59 MSK stays the conservative external submission deadline. Dates from the course chat (DER-01) are not used for planning.
- **Source / basis.** SRC-23 (Smart LMS deadlines, reported by the student on 2026-12-04); the student's instruction in TASK 03 §1.
- **Effect.** The work plan; the scope of Stage 1.
- **Risk if wrong.** If not the whole project is due on 11 December, there is more time in reserve.
- **Resolution.** OQ-24.
- **Artefacts.** HG-00 §9; `teacher-requirements.md` §F; spec §20.

**A-23. Performer of the physical replacement and of the correction of an assembly error (added in v0.3)**
- **Description.** The physical installation of a replacement item, the removal of the faulty one and the correction of an assembly error are performed by the assembler (ACT-01) on the foreman's instruction; the foreman (ACT-03) records the operations in the ICS. The responsible assembler of the assembly record does not change (BR-19).
- **Source / basis.** The case speaks of "replacement with a working part" (SRC-02 p. 5) but does not name the performer. The assembler is the only named role that does physical work on a product.
- **Effect.** DGM-04 (partitions "Assembler", "Workshop foreman"); FR-34, FR-35; access rights.
- **Risk if wrong.** If the replacement is performed by the inspector or the rejects department, the performer in DGM-04 and the rights change, but not the FRs.
- **Resolution.** OQ-23.
- **Artefacts.** spec §9, §11 (BP-05); DGM-04; FR-34, FR-35.
- **Status (v0.4).** Accepted by the student as a proposed engineering assumption (TASK 04 §1: "A-23 is accepted as a proposed engineering assumption, not an official case fact"). It is not a fact of the case; OQ-23 remains open.

**A-24. Identity of an item without a manufacturer's serial number (added in v0.4)**
- **Description.** Every component item receives an internal identifier of the ICS when it is received (FR-44). An item without a manufacturer's serial number (a cable, fasteners, etc.) is identified only by it; the way of physical marking (label, storage place) is chosen at Stage 2.
- **Source / basis.** The case requires a report on the components that fail (SRC-02 p. 6, C-17) and does not say whether all components have serial numbers (OQ-06).
- **Effect.** RPT-03, KPI-04, KPI-05; ENT-06; import reconciliation (FR-45).
- **Risk if wrong.** If in practice items without a serial number are not distinguished, RPT-03 for them is possible only by quantity, without a link to the item.
- **Resolution.** OQ-06.
- **Artefacts.** spec §12.2 (ENT-06), §14.1, §16 (FR-44); ACS-54; AC-70.

**A-25. Priority of system records over import rows (added in v0.4)**
- **Description.** If a spreadsheet row describes the same event that is already registered in the system (the same event key, §14.1 of the specification), the system record is used in the calculation, and the row is excluded and goes to the import protocol.
- **Source / basis.** The reports are produced "from the data of the designed system and operational information from spreadsheets" (SRC-02 p. 6, C-14); the rule for combining them is not given (OQ-08). A system record has passed the business-rule checks, a spreadsheet row only the template check.
- **Effect.** RPT-01 … RPT-03, all KPIs; ENT-19; BR-22.
- **Risk if wrong.** If the spreadsheets are considered the primary source for part of the data, the priority must be set by event type.
- **Resolution.** OQ-08.
- **Artefacts.** spec §13 (BR-22), §14.1, §16 (FR-45); ACS-53; AC-44, AC-70.

**A-26. Justifications for a repeat final test (added in v0.5)**
- **Description.** A new final-test attempt is allowed only after a registered justification (ENT-23) of one of four kinds: (1) installation of a working part (FR-34); (2) correction of an assembly error (FR-35); (3) a corrected error of the test bench or of the method; (4) a repeat allowed by the foreman after an unstable or inconclusive result. Kinds 3–4 need a diagnostic record of the current attempt with the result "not confirmed" or "inconclusive" and evidence; two repeats of kind 4 in a row are not allowed. The negative attempt is not deleted and is counted in RPT-02 and KPI-03.
- **Source / basis.** The case describes only the path "replacement → repeat testing" (SRC-02 p. 6, C-11). Kinds 3–4 are a **proposed engineering rule** (TASK 05 REV-05): without them a product that failed the test because of a bench error cannot move on without a fictitious part replacement. The limit "at most one repeat in a row" protects against the practice "test until it passes".
- **Effect.** BR-21, FR-46, ENT-23; DGM-04 (actions 4.25–4.26); ACS-55; AC-73, AC-74; RPT-02, KPI-03.
- **Risk if wrong.** If the teacher allows only the path of the case, FR-46 is moved to "Won't" without changing the other requirements; if other justifications are allowed, the list of kinds of ENT-23 is extended.
- **Resolution.** OQ-28.
- **Artefacts.** spec §13 (BR-21), §14 (ENT-23), §16 (FR-46); DGM-04 v0.4; D-50.

**A-27. The event time is entered or confirmed by the user (added in v0.5, refined in v0.6)**
- **Description.** When registering an event, the user enters the actual time of the event or explicitly confirms the value proposed by the form (usually the current time); without such a confirmation the registration time is not used as the event time. The system checks that the event time is given and is not later than the registration time, and stores a quality mark: "confirmed", "incomplete" (an import row with a date only), "estimated" (an import row marked "estimate" with a reason). An import row without an event date is not loaded (the file is rejected, FR-26). The clocks of the server and the workstations are synchronised; the boundaries of report periods are in Moscow time (MSK).
- **Data-quality limitation.** Historical data from spreadsheets may not contain an exact time. An incomplete or estimated time allows a record to be counted in a period but is not confirmed: such records are not included in KPI durations, and their number is shown in the reports. With a large share of such records a comparison of periods is unreliable.
- **Source / basis.** The case requires reports "per period" (SRC-02 p. 6, C-14) but does not say by which time an event belongs to a period. Example (AC-43): a computer assembled on 30.11 at 23:59 and registered on 01.12 at 08:10 belongs to November by event time (TASK 05 REV-04).
- **Effect.** BR-24; FR-26; spec §5.1, §12.2, §14.1; RPT-01 … RPT-03; KPI-01 … KPI-09; AC-43.
- **Risk if wrong.** If the company counts output by registration time, the period rule changes in one place (BR-24), and the event time stays for the audit.
- **Resolution.** OQ-29.
- **Artefacts.** spec §13 (BR-24), §14.1; reference_model Q15; D-49.

### 3.3 Priority P3 — until Stage 2/3

**A-17. One site**
- **Description.** One production site; the users work at the workstations of the workshop.
- **Source / basis.** Not stated.
- **Effect.** Deployment and reliability NFRs (Stage 2).
- **Risk if wrong.** A distributed deployment.
- **Resolution.** Clarify when designing the architecture (Stage 2).
- **Artefacts.** The future `plan.md`.

## 4. Open questions

Statuses: OPEN / RESOLVED (with the source). Owner: Teacher / Student.

| ID | P | Question | Why it matters | Owner | Default | Status |
|---|---|---|---|---|---|---|
| OQ-01 | P2 | What counts as a "defective computer" in RPT-02: (a) any computer that failed the final test at least once; (b) only defects caused by the assembly; (c) also warranty returns? | RPT-02, fairness of the assessment of assemblers | Teacher | A-11, A-18 | OPEN |
| OQ-02 | P2 | Which "order" is reconciled in serial production? Who issues the work order for assembly for each type? | Difference between PT-01/PT-02; DOC-01 | Teacher | A-03 | OPEN |
| OQ-03 | P2 | Where is incoming inspection performed: at receipt before assembly, item by item or by sampling? | Incoming inspection is a function, but not a step | Teacher | A-06 | OPEN |
| OQ-04 | P2 | Where does a working replacement part come from; are substitutes allowed? | BP-05; warehouse interface | Teacher | A-07, A-19 | OPEN |
| OQ-05 | P2 | Does the rejects department pass data to the workshop (examination results, warranty returns)? Are returns counted in RPT-03? | Scope of RPT-03 | Teacher | A-08, A-12 | OPEN |
| OQ-06 | P2 | Format and generation of the serial number; are the serial numbers of components recorded? | BP-06; duplicate control; identity of items | Teacher | A-09, A-24 | OPEN |
| OQ-07 | P2 | Who issues the warranty card and which content is mandatory? | BP-08; completeness check | Teacher | A-10 | OPEN |
| OQ-08 | P2 | Which data are kept in the spreadsheets; import, replace or only read them? What if a spreadsheet row and a system record describe the same event? | Sources of the reports; deduplication | Teacher | A-13, A-25 | OPEN |
| OQ-09 | P2 | What happens when the order, the transfer note and the actual components differ? | Exception of BP-01 | Teacher | A-20 | OPEN |
| OQ-10 | P2 | How is the process performed now (AS-IS); is there an ERP/WMS/CRM to integrate with? | AS-IS; integration | Teacher | A-01 | OPEN |
| OQ-11 | P3 | Are there volumes and target values (computers per day, headcount, defect rate)? Who approves the target values of the KPIs? | NFRs, KPI-01 … KPI-09, feasibility study | Teacher | A-14 | OPEN |
| OQ-12 | P2 | How do the production types in the workshop differ; can any product go to any sales department? | Branching of TO-BE | Teacher | A-03 | OPEN |
| OQ-13 | P2 | Who is the consumer of the three reports and how often? | Report specification | Teacher | A-16 | OPEN |
| OQ-14 | P2 | Where does a component that failed incoming inspection go? | Exception of BP-02; RPT-03 | Teacher | A-21 | OPEN |
| OQ-15 | P3 | At Stage 2, "implement a fragment of the system by an agent" — is it an AI agent inside the ICS, a developer agent or both? | Scope of the AI requirements | Teacher | An AI assistant inside the ICS + a developer agent under SDD; the TR-08 requirements are written for the ICS component | OPEN |
| OQ-16 | P2 | One order — one computer or several (lines, quantity)? | Serial numbers, RPT-01 | Teacher | A-04, A-05 | OPEN |
| OQ-17 | P2 | How are human gates submitted and recorded: Smart LMS, a link to the repository, a review in class? | Evidence for CC-02; logistics of TG-S1 | Teacher | A PDF package in Smart LMS; the repository is private | OPEN |
| OQ-18 | — | Submission deadlines | Planning | Student | — | **RESOLVED** per SRC-23 (Smart LMS deadlines, reported by the student on 2026-12-04) |
| OQ-19 | P3 | The homework assignments mention a "team", while the assignment is individual | Whether the homework results are needed in the report | Teacher | — | **RESOLVED per the sources**: the homework assignments are not submitted (T06@57 900; T08@95 300) |
| OQ-20 | **P0** | Is the set PlantUML + diagrams.net acceptable as the "CASE tool" instead of ARIS Express / Enterprise Architect? | Acceptance of TR-01/TR-02; ARIS Express is officially supported only on Windows (EXT-01) | Student (decision D-13 now) → Teacher | D-13: PlantUML + diagrams.net; with access to ARIS Express — an additional eEPC diagram | OPEN |
| OQ-21 | P2 | Who approves the internal SDD gates (Specify→Plan, Plan→Tasks): the student or the teacher? | Recording of the gates (CC-02) | Teacher | The student; the teacher reviews the specification at TG-S1 (gate order — D-51, `logs/human-gates.md`) | OPEN |
| OQ-22 | P2 | How detailed should `plan.md` and `tasks.md` be at Stage 1? | Not starting Stage 2 too early | Teacher | `plan.md` — conceptual approach; `tasks.md` — breakdown without execution | OPEN |
| OQ-23 | P2 | Who in the workshop performs the reconciliation, the testing, the number assignment, the issue of the warranty card? | Actors, rights | Teacher | A-02 | OPEN |
| OQ-24 | P2 | What is due by 2026-12-11 23:59 (the "overall practical assignment") compared with the stage deadlines (15.12, 17.12)? Are the defences on 14.12 and 21.12 confirmed? | Order of submission; planning | Teacher | Internal deadline — 2026-12-10 (A-22, D-20); external — 2026-12-11 | OPEN |
| OQ-25 | P2 (urgent) | The transition to Stage 2 is possible only after the review of Stage 1 (G-04). How does this fit with the deadline 2026-12-11: may Stage 2 start before the review? | Risk of blocking the schedule | Teacher | Submit Stage 1 for review as early as possible; do not start Stage 2 without an answer | OPEN |
| OQ-26 | P2 | What counts as an "assembled computer" in the report "Number of computers assembled per period": completion of the physical assembly, successful final testing, assignment of the serial number, handover or issue of the warranty card? | Main counter of RPT-01; risk of double counting with repeat tests | Teacher | Completion of the primary physical assembly; the other events are additional indicators (A-18) | OPEN |
| OQ-27 | P3 | Does Federal Law No. 152-FZ "On Personal Data" apply to the data about assemblers in RPT-02 (the assembler and the number of defective computers), and which protection measures are needed? | Access restriction NFR-15; content of the data passed to the AI (AI-02) | Student (check of the regulations); if needed — the teacher | Treat as personal data: access only for ACT-03, ACT-11; data about the assembler are not passed to the AI | OPEN |
| OQ-28 | P2 | Is a repeat final test without a part replacement admissible — after the correction of an error of the test bench or as an allowed repeat after an unstable result? Is an attempt spoiled by a bench error counted in RPT-02 and FPY (KPI-03)? | BR-21, FR-46; RPT-02, KPI-03 | Teacher | A-26: admissible with an FR-46 justification; the negative attempt is kept and counted | OPEN |
| OQ-29 | P2 | Should events be assigned to a report period by event time (a computer assembled on 30.11 and registered on 01.12 — in November), and should the period be counted in Moscow time? | BR-24; RPT-01 … RPT-03, KPIs | Teacher | A-27, D-49: by event time, MSK, late records are marked | OPEN |

## 5. Questions to the teacher (ready to send, by priority)

English translation of the message; it is sent to the teacher in Russian.

> Dear Aleksandr Vladimirovich, good afternoon! Regarding Variant 5 "Assembly workshop" (Nabil Mouhamech, MPMII251), could you please clarify:
> 1. **Deadlines and order.** What is due by 11.12 23:59 (the "overall practical assignment") and what by the stage deadlines (15.12, 17.12)? May I start Stage 2 before your review of Stage 1? Are the defences on 14.12 and 21.12 confirmed?
> 2. **CASE tool.** ARIS Express is officially supported only on Windows, and I work on macOS. Is it acceptable to use PlantUML (UML) and diagrams.net (IDEF0/DFD) with a justification?
> 3. **Defects.** What counts as a "defective computer" for the report "by assembler": any computer that failed the final testing at least once, only defects caused by the assembly, or also warranty returns?
> 3a. **Assembled computer.** What counts as an "assembled computer" for the report "Number of computers assembled per period": completion of the physical assembly, successful testing or assignment of the serial number? At the moment I count the completion of the primary assembly and show the other events additionally.
> 4. **Serial production.** Which "order" is reconciled in serial production, and how else does the process differ from assembly to order?
> 5. **Incoming inspection.** Where in the process is incoming inspection performed, and where does a rejected component go?
> 6. **Replacement.** Where does a working replacement part come from; are substitutes allowed?
> 7. **Warranty card.** Who issues it and which data in it are mandatory?
> 8. **Spreadsheets.** Which data are kept in them, and do they need to be imported into the system?
> 9. **Roles and AS-IS.** Who, besides the assemblers, works in the workshop? Does the company have an ERP/WMS that needs integration?
> 10. **SDD.** Are the internal human gates (Specify→Plan→Tasks) approved by the student or by you? In what form should Stage 1 be submitted (Smart LMS, a link to a private repository)?
> 11. **Repeat test.** Is a repeat final test without a part replacement admissible — after the correction of an error of the test bench, or as a single allowed repeat after an unstable result? Should such a negative attempt be counted in the defect report and in the share of products that passed at the first attempt?
> 12. **Report period.** Should an event be assigned to a period by the actual event time (assembled on 30.11, registered on 01.12 — November), and should the period boundaries be counted in Moscow time?

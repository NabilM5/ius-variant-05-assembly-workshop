# 05. Functional requirements: check against the models and refinement

> English translation of the Russian original, which is kept locally (D-76). The requirement texts are the English versions of the specification rows; IDs and meaning are unchanged.

| Field | Value |
|---|---|
| Version | 0.3.3-draft (2026-12-08, final correction): model element DGM-03 3.26 was added to FR-31 (check of work-order completion, BR-25); the text of the FR did not change. 0.3.2-draft (2026-12-05, TASK 06 FINAL-01): FR-26 was refined — a row without an event date is a template error, an estimated date is accepted only with a mark and a reason. 0.3.1-draft (TASK 05): FR-46 (justification for a repeat test), event time and registration time in FR-09 and FR-23. Version 0.3-draft (2026-12-04, TASK 04): FR-42 … FR-45, BR-21 in FR-09; EARS and AC moved to documents 08, 09 |
| Status | **Draft for HG-01b.** All FRs are PRELIMINARY; not approved by the student and not reviewed by the teacher |
| Canonical source | [`specs/001-stage-one/spec.md`](../../specs/001-stage-one/spec.md) §16. The table in §2 of this document is a **copy**; if they differ, the specification is right. The validator checks that they match (Y1) |
| Models | [`03-business-processes.md`](03-business-processes.md) — DGM-01 … DGM-06 |
| Method | FR model FR = CR ∪ OR (SRC-04 pp. 27–29); operation kinds — recording, administrative, informational (SRC-04 pp. 19–20) |

**What this document does.**
1. Every FR is mapped to model elements: IDEF0 functions, UML Activity actions, use cases, DFD processes, data stores and flows (§3). The validator checks that every FR has at least one model element (Y3) and that every listed element exists in the diagram source (Y4).
2. Every FR is checked against the CR/OR model of lecture 3 and for atomicity; the violations found were corrected in the specification (§4, §5).
3. For every FR the acceptance evidence is given: positive scenarios for critical operations, negative or boundary ones for critical failures, and executable checks of the rules (§6).
4. Supporting functions are assigned to the supporting process BP-10 (§7).

The EARS wording (15 requirements) is in [`08-ears-specification.md`](08-ears-specification.md); the acceptance criteria AC-01 … AC-74 are in [`09-acceptance-criteria.md`](09-acceptance-criteria.md); the canonical text of both is spec §16.1 and §15.1 (TASK 04).

## 1. Attributes of the FR model (SRC-04 pp. 28–29)

| Attribute | CR — information requirement | OR — operational requirement | How it is filled in the specification |
|---|---|---|---|
| Id | unique identifier | the same | FR-01 … FR-41; identifiers are not reused (CP-02.R5) |
| text | text description | the same | "The system shall …" |
| u | performer | the same | ACT-xx; "System" — for automatic operations (FR-20, FR-29, FR-38, FR-39) — an interpretation of the project |
| type | **one** of SELECT, INSERT, UPDATE, DELETE, ALTER | — | column "type / BP" |
| BP | — | reference to a business-process diagram, business function or operation | BP-xx in the specification; diagram elements — §3 of this document |
| e | information object | object of record | ENT-xx; the main object is listed first |
| t, c | implementation time and cost | the same | deferred to Stage 3 (effort estimate) |
| p | priority | the same | MoSCoW |
| s | status | the same | PRELIMINARY (until HG-01b) |

## 2. FR table (copy of spec §16)

<!-- SYNC:FR:BEGIN -->
| ID | Requirement (text) | Kind | type / BP | e | u | Operation | p | Source | Scenarios |
|---|---|---|---|---|---|---|---|---|---|
| FR-01 | The system shall register an order for assembly (PT-01): the configuration of each computer, the number of computers N ≥ 1 and the recipient department (retail sales or wholesale and dealer) | CR | INSERT | ENT-01 | ACT-03 | Recording | Must | C-02, C-07; A-03, A-05 | ACS-38, ACS-01 |
| FR-02 | The system shall register a production job (PT-02) for N ≥ 1 computers of a standard model with the current version of the specification and the recipient department | CR | INSERT | ENT-01, ENT-04 | ACT-03 | Recording | Must | C-02; A-03 | ACS-27, ACS-25 |
| FR-03 | The system shall register a note on the transfer of components to the assembly workshop with its lines (item type, quantity) and the received items | CR | INSERT | ENT-05, ENT-06 | ACT-03 | Recording | Must | C-07 | ACS-01, ACS-02 |
| FR-04 | The system shall check the work order, the transfer note and the components actually received by item type and quantity and, if there is a discrepancy, block the work order and register a discrepancy record | OR | BP-01 | ENT-01, ENT-08 | ACT-03 | Recording | Must | C-07; A-20; BR-01, BR-02 | ACS-01, ACS-02 |
| FR-05 | The system shall register the incoming inspection result of each component item (result, inspector, time, description) | CR | INSERT | ENT-07 | ACT-02 | Recording | Must | C-05; A-06 | ACS-39, ACS-03 |
| FR-06 | The system shall, on a negative incoming inspection result, put the item into the status “Defective — incoming inspection” and register a confirmed defect of the “incoming inspection” stage with references to the item, the transfer note and the work order, without a reference to a product | OR | BP-02 | ENT-06, ENT-11 | ACT-02 | Recording | Must | C-05; A-21; BR-04, BR-20 | ACS-03, ACS-26 |
| FR-07 | The system shall register the completion of the primary assembly of a product (assembler, completion date, items used), creating exactly one assembly record for the product | CR | INSERT | ENT-09, ENT-02 | ACT-01 | Recording | Must | C-08, C-16; A-05; BR-05, BR-19 | ACS-04, ACS-36 |
| FR-08 | The system shall admit to the assembly of a product only items with a positive incoming inspection, received under a checked work order and not assigned to another product | OR | BP-03 | ENT-06, ENT-01 | ACT-01 | Recording | Must | BR-01, BR-03, BR-15 | ACS-04, ACS-05 |
| FR-09 | The system shall register each final test attempt of a product as a separate record: attempt number, result (passed / failed), test step, result code, symptom, note, inspector, time of execution and time of recording, and for attempt No. ≥ 2 a reference to the justification for the repeat test (ENT-23) | CR | INSERT | ENT-10 | ACT-02 | Recording | Must | C-09; BR-21 | ACS-43, ACS-06, ACS-36, ACS-49 |
| FR-10 | The system shall, on a negative final test attempt, put the product into the status “Under diagnosis” and block the assignment of a serial number, without creating a confirmed component defect | OR | BP-04 | ENT-02, ENT-10 | ACT-02 | Recording | Must | C-09, C-10; BR-06, BR-16 | ACS-06, ACS-10 |
| FR-11 | The system shall register a confirmed component defect of the “final inspection” stage only on the basis of a diagnostic finding with the outcome “component defect confirmed” and evidence, linking the defect to the product, the test attempt, the finding and the item | CR | INSERT | ENT-11 | ACT-02, ACT-03 | Recording | Must | C-10; BR-17; D-21 | ACS-16, ACS-30 |
| FR-12 | The system shall register a replacement request for a confirmed defect (item type or an allowed analogue, reference to the defect) and, for a final inspection defect, put the product into the status “Awaiting component replacement” | CR | INSERT | ENT-12 | ACT-03 | Recording | Must | C-10; A-07 | ACS-07 |
| FR-13 | The system shall register the transfer of a faulty item (rejected at incoming inspection or removed from a product) to the rejects department and reject a repeated transfer of the same item | CR | INSERT | ENT-13 | ACT-03 | Recording | Must | C-10; A-08; BR-09 | ACS-42, ACS-46 |
| FR-14 | The system shall assign a unique serial number to a product only when the last final test attempt is positive | OR | BP-06 | ENT-02 | ACT-03 | Recording | Must | C-11; A-09; BR-06, BR-07 | ACS-24, ACS-09, ACS-10 |
| FR-15 | The system shall enter the assigned serial number in the order form of the work order in the same operation as the assignment | CR | UPDATE | ENT-01, ENT-02 | ACT-03 | Recording | Must | C-11; A-04 | ACS-24 |
| FR-16 | The system shall register the handover of a product with a serial number to a manager of the department named in the work order and put the product into the status “Handed over — awaiting warranty card” | OR | BP-07 | ENT-14, ENT-02 | ACT-03 | Recording | Must | C-12; BR-10, BR-18 | ACS-13, ACS-44 |
| FR-17 | The system shall issue a warranty card only for a product that has been handed over and only with the full set of mandatory data | OR | BP-08 | ENT-15 | ACT-03 | Recording | Must | C-13; A-10; BR-11 | ACS-37, ACS-12, ACS-21 |
| FR-18 | The system shall show, by the serial number or the internal identifier of a product, its work order, assembler, test attempts, findings, confirmed defects, replacements, transfers to the rejects department, handover and warranty card in chronological order | CR | SELECT | ENT-02, ENT-09 … ENT-15, ENT-20 | ACT-03 | Information | Should | TG-11 | ACS-22 |
| FR-19 | The system shall, at the inspector's request and with the AI component enabled, obtain a draft recommendation for a product in the status “Under diagnosis” | OR | BP-05 | ENT-17 | ACT-02, ACT-09 | Information | Should | D-14; §18 | ACS-16 |
| FR-20 | The system shall deterministically check an AI recommendation (response schema, the candidates belong to the product's composition, the references to data exist) and reject an invalid one with a log entry | OR | BP-05 | ENT-17 | System | Information | Should | CP-04, CP-05 | ACS-16, ACS-17, ACS-23 |
| FR-21 | The system shall register the human decision on a recommendation (accept a candidate for checking / reject the recommendation) without changing recorded data; a decision on a recommendation is not evidence of a defect | CR | UPDATE | ENT-17 | ACT-02 | Administrative | Should | CP-05; BR-13, BR-17; D-21 | ACS-16, ACS-29 |
| FR-22 | The system shall produce a deterministic fallback ranking of candidates: the frequency of confirmed defects of the item types in the product's composition for the given test result code | CR | SELECT | ENT-11, ENT-02 | ACT-02 | Information | Must | CP-04; TR-08 | ACS-18, ACS-35 |
| FR-23 | The system shall produce the report “Number of computers assembled per period” as the number of distinct products whose primary assembly was completed in the period (by event time, BR-24); repeat tests, replacements and corrections of assembly errors do not increase the counter | CR | SELECT | ENT-09, ENT-02, ENT-01 | ACT-03, ACT-11 | Information | Must | C-15; A-18; BR-14, BR-19 | ACS-20, ACS-28 |
| FR-24 | The system shall produce the report “Number of defective computers per period, by assembler” by the rules A-11, A-18 | CR | SELECT | ENT-09, ENT-10, ENT-20 | ACT-03, ACT-11 | Information | Must | C-16; A-11, A-18 | ACS-14, ACS-26 |
| FR-25 | The system shall produce the report “List of the components that fail most often, per period” from the confirmed component defects of both inspection stages, without counting recommendations and unconfirmed suspicions | CR | SELECT | ENT-11, ENT-03 | ACT-03, ACT-11 | Information | Must | C-17; A-12, A-18 | ACS-15, ACS-26, ACS-29 |
| FR-26 | The system shall import spreadsheet data only by an approved template and reject a file with errors as a whole, with an error report; a row without an event date is a template error, and an estimated date is accepted only with the mark “estimate” and a reason (BR-24) | CR | INSERT | ENT-19 | ACT-03 | Recording | Must | C-14; A-13 | ACS-40, ACS-19 |
| FR-27 | The system shall register a user account with an assigned role | CR | INSERT | ENT-16 | ACT-10 | Administrative | Must | CP-06 | ACS-45 |
| FR-28 | The system shall register master data records (item types, test result codes and new versions of the specifications of standard models with explicitly allowed analogues) with one owner; a specification is changed only by entering a new version, and previously registered work orders keep their version | CR | INSERT | ENT-03, ENT-04 | ACT-10 | Administrative | Must | SRC-11 pp. 5–6; CP-06 | ACS-25 |
| FR-29 | The system shall record in the audit log every change of a status and of an account and every refusal to perform an operation | CR | INSERT | ENT-18 | System | Administrative | Must | CP-07; BR-12 | ACS-11, ACS-22, ACS-41 |
| FR-30 | The system shall produce printable forms of the case documents: the order form with serial numbers (DOC-03) and the warranty card (DOC-04) | CR | SELECT | ENT-01, ENT-02, ENT-15 | ACT-03 | Information | Must | C-11, C-13; BG-03; D-22 | ACS-24, ACS-37 |
| FR-31 | The system shall, when a work order for N computers is registered, create N product records with unique internal identifiers, a reference to the work order and the status “Created — awaiting assembly” | CR | INSERT | ENT-02 | ACT-03 | Recording | Must | C-02; A-03, A-05; D-21 | ACS-27, ACS-38 |
| FR-32 | The system shall register a diagnostic finding for a product in the status “Under diagnosis”: the item or unit checked, the outcome, mandatory evidence (a description of the check performed), the author, the time, references to the test attempt and to the recommendation (if there was one) | CR | INSERT | ENT-20 | ACT-02 | Recording | Must | C-10; BR-17; D-21 | ACS-16, ACS-29, ACS-30, ACS-34 |
| FR-33 | The system shall register the receipt of a replacement item under a request and reject an item that fails any of the four conditions of BR-08 | OR | BP-05 | ENT-12, ENT-06, ENT-07, ENT-04 | ACT-03 | Recording | Must | C-10; A-19; BR-08; D-24 | ACS-07, ACS-08, ACS-31, ACS-32, ACS-47 |
| FR-34 | The system shall register the installation of a checked replacement item: assign it to the product, put the removed item into the status “Removed — faulty”, and put the product into the status “Awaiting repeat test”, without changing the assembly record | OR | BP-05 | ENT-12, ENT-06, ENT-02 | ACT-03 | Recording | Must | C-10; A-23; BR-09, BR-19 | ACS-07, ACS-36 |
| FR-35 | The system shall register the correction of a confirmed assembly error (performer, date, reference to the finding) and put the product into the status “Awaiting repeat test” without creating a new assembly record | OR | BP-05 | ENT-21, ENT-02 | ACT-03 | Recording | Must | C-10; A-23; BR-19 | ACS-34 |
| FR-36 | The system shall put a product into the status “Completed” only when an issued warranty card exists and reject closing a product without a card | OR | BP-08 | ENT-02, ENT-15 | ACT-03 | Recording | Must | C-13; BR-18; D-21 | ACS-37, ACS-33 |
| FR-37 | The system shall show with report RPT-01 additional indicators that are not part of the main counter: the number of products that passed the final test for the first time in the period, and the number of products assigned a serial number in the period | CR | SELECT | ENT-10, ENT-02 | ACT-03, ACT-11 | Information | Should | A-18; D-21 | ACS-28 |
| FR-38 | The system shall produce electronic notifications for the warehouse about a registered discrepancy and about a replacement request | OR | BP-01, BP-05 | ENT-08, ENT-12 | System | Information | Must | C-06; A-07, A-20; D-22 | ACS-02, ACS-07 |
| FR-39 | The system shall check the right of the user's role to every status change operation and reject an operation without the right | OR | BP-10 (cross-cutting for BP-01 … BP-09) | ENT-16 | System | Administrative | Must | CP-06; BR-12 | ACS-41, ACS-11 |
| FR-40 | The system shall change the role of a user account and block an account | CR | UPDATE | ENT-16 | ACT-10 | Administrative | Must | CP-06 | ACS-41 |
| FR-41 | The system shall show the list of products in the status “Handed over — awaiting warranty card” | CR | SELECT | ENT-02, ENT-14 | ACT-03 | Information | Must | C-13; BR-18; D-21 | ACS-13, ACS-33 |
| FR-42 | The system shall suspend the diagnosis of a product in the status “Under diagnosis” with a mandatory reason (status “Diagnosis suspended”) and resume it (status “Under diagnosis”) by rule BR-23 | OR | BP-05 | ENT-02, ENT-22 | ACT-02, ACT-03 | Recording | Must | C-10; BR-23; D-35 | ACS-48, ACS-50, ACS-52 |
| FR-43 | The system shall show the list of products in the statuses “Under diagnosis”, “Diagnosis suspended” and “Awaiting component replacement” with the reason for the suspension or the open replacement request and the time spent in the status | CR | SELECT | ENT-02, ENT-12, ENT-22 | ACT-02, ACT-03 | Information | Must | C-10; D-35 | ACS-51, ACS-48 |
| FR-44 | The system shall assign to each component item received under a note a unique internal identifier, whether or not it has a manufacturer's serial number, and keep the manufacturer's serial number if there is one | CR | INSERT | ENT-06 | ACT-03 | Recording | Must | C-07, C-17; A-24; D-36 | ACS-54 |
| FR-45 | The system shall, when importing spreadsheet data, match each row with the system records and with previously loaded rows by the event key (§14.1), exclude duplicates from the calculation of reports and KPIs with priority for the system records, and record the excluded rows in the import log | OR | BP-09 | ENT-19, ENT-09, ENT-10, ENT-11 | ACT-03 | Recording | Must | C-14; A-25; BR-22; D-36 | ACS-53 |
| FR-46 | The system shall register a justification for a repeat final test that is not linked to the installation of a replacement or the correction of an assembly error (the correction of a fault of the test set-up or method, or a repeat allowed by the foreman after an unstable or inconclusive result) with a mandatory reference to a finding on the current attempt with the outcome “suspicion not confirmed” or “cause not established”, a description of the action, the author and the time, and put the product into the status “Awaiting repeat test” | OR | BP-05 | ENT-23, ENT-02, ENT-20 | ACT-03 | Recording | Should | C-09, C-10; A-26; BR-21; D-50 | ACS-55, ACS-49 |
<!-- SYNC:FR:END -->

## 3. FR → model elements

Notation of the elements: DGM-01 — ICOM codes (I, C, O, M); DGM-02 — boxes A1 … A6; DGM-03 and DGM-04 — action numbers; DGM-05 — use cases UC-xx; DGM-06 — processes P1 … P6, data stores D1 … D5, entities E1 … E7, flows F01 … F46. The column "Result" is the outcome of checking the FR against the models.

<!-- FRMODEL:BEGIN -->
| FR | Model elements | BP | Result of the check against the models |
|---|---|---|---|
| FR-01 | DGM-01: C1; DGM-02: A1; DGM-03: 3.1, 3.2, 3.4; DGM-05: UC-01; DGM-06: P1, F01, F02, F07 | BP-01 | Consistent. The recipient department is needed for the decision in 3.19/3.20 |
| FR-02 | DGM-01: C1, C2; DGM-02: A1; DGM-03: 3.3, 3.4; DGM-05: UC-01; DGM-06: P1, F03, F07 | BP-01 | Consistent |
| FR-03 | DGM-01: I2; DGM-02: A1; DGM-03: 3.5, 3.12; DGM-05: UC-02; DGM-06: P1, F04, F08 | BP-01 | Consistent |
| FR-04 | DGM-02: A1; DGM-03: 3.6, 3.7, 3.8; DGM-05: UC-02; DGM-06: P1, F05, F06 | BP-01 | Consistent. Notifying the warehouse is a separate FR, FR-38 |
| FR-05 | DGM-02: A2; DGM-03: 3.9; DGM-05: UC-03; DGM-06: P2, F09, F10 | BP-02 | Consistent |
| FR-06 | DGM-03: 3.10; DGM-05: UC-03; DGM-06: P2, F11, F12 | BP-02 | Consistent: a defect without a product (3.10, F12) |
| FR-07 | DGM-02: A3; DGM-03: 3.14; DGM-05: UC-04; DGM-06: P3, F16, F17, F18, F19 | BP-03 | Consistent: one assembly record; a repeat test in DGM-04 does not create a new record |
| FR-08 | DGM-03: 3.13, 3.14; DGM-05: UC-04; DGM-06: P3, F15 | BP-03 | Consistent |
| FR-09 | DGM-02: A4; DGM-03: 3.15; DGM-04: 4.20; DGM-05: UC-05; DGM-06: P4, F20, F22, F27 | BP-04 | Consistent: every attempt (first and repeat) is a separate record; a new attempt only after 4.16 or 4.19 (BR-21) |
| FR-10 | DGM-03: 3.16; DGM-05: UC-05; DGM-06: P4, F23 | BP-04 | Consistent: transition to DGM-04 without creating a defect |
| FR-11 | DGM-04: 4.8; DGM-05: UC-06; DGM-06: P4, F27 | BP-05 | Consistent: 4.8 follows only the finding 4.7 |
| FR-12 | DGM-03: 3.11; DGM-04: 4.9, 4.11; DGM-05: UC-08; DGM-06: P2, P4, F14, F27, F28 | BP-05, BP-02 | Consistent: the request is a separate stage of the replacement |
| FR-13 | DGM-01: O4; DGM-02: A2, A4; DGM-03: 3.11; DGM-04: 4.17; DGM-05: UC-09; DGM-06: F12, F13, F27, F30 | BP-02, BP-05 | **Discrepancy found:** the transfer record did not reach a DGM-06 data store. Corrected (labels F12, F27) |
| FR-14 | DGM-02: A5; DGM-03: 3.17, 3.18; DGM-05: UC-10; DGM-06: P5, F32, F33 | BP-06 | Consistent |
| FR-15 | DGM-01: O2; DGM-03: 3.18; DGM-05: UC-10; DGM-06: P5, F33, F36, F37 | BP-06 | Consistent |
| FR-16 | DGM-03: 3.19, 3.20, 3.21; DGM-05: UC-11; DGM-06: P5, F31, F34 | BP-07 | Consistent: after the handover — "Handed over — awaiting warranty card" |
| FR-17 | DGM-01: O3; DGM-03: 3.22, 3.23; DGM-05: UC-12; DGM-06: P5, F34, F35 | BP-08 | Consistent |
| FR-18 | DGM-05: UC-18; DGM-06: D1, D3, D4 | BP-04, BP-05 | Partly consistent: the level-1 DFD has no separate viewing process; the history data are in D1, D3, D4 |
| FR-19 | DGM-04: 4.1; DGM-05: UC-07; DGM-06: P4, F21 | BP-05 | Consistent: a draft only |
| FR-20 | DGM-04: 4.2, 4.3; DGM-05: UC-07; DGM-06: P4 | BP-05 | Consistent |
| FR-21 | DGM-04: 4.5; DGM-05: UC-06; DGM-06: F20 | BP-05 | Consistent: the decision chooses what to check and does not change the records |
| FR-22 | DGM-04: 4.3, 4.4; DGM-05: UC-06; DGM-06: P4, F21, F26 | BP-05 | Consistent: the path without AI |
| FR-23 | DGM-01: O5; DGM-02: A6; DGM-05: UC-14; DGM-06: P6, F40, F41, F43, F44 | BP-09 | Consistent |
| FR-24 | DGM-05: UC-15; DGM-06: P6, F41, F42, F45 | BP-09 | Consistent |
| FR-25 | DGM-05: UC-16; DGM-06: P6, F42, F46 | BP-09 | Consistent |
| FR-26 | DGM-01: M4; DGM-02: A6; DGM-05: UC-17; DGM-06: P6, E7, F38, F39 | BP-09 | Consistent |
| FR-27 | DGM-05: UC-19 | BP-10 | **Atomicity violation found** (double type) — corrected by a split, §4 |
| FR-28 | DGM-01: C2; DGM-05: UC-19; DGM-06: D2 | BP-10 | **Atomicity violation found** (double type) — corrected, §4 |
| FR-29 | DGM-05: UC-19 | BP-10 | Operation kind corrected, §4. Cross-cutting requirement: not shown on DGM-06 (BP-10) |
| FR-30 | DGM-01: O2, O3; DGM-03: 3.18, 3.22; DGM-05: UC-10, UC-12; DGM-06: F36, F37 | BP-06, BP-08 | Consistent |
| FR-31 | DGM-03: 3.4, 3.25, 3.26; DGM-05: UC-01; DGM-06: P1, F07 | BP-01 | Consistent: loop over the N products in DGM-03; work order "Fulfilled" only after all N products are checked (3.26 → 3.25, BR-25) |
| FR-32 | DGM-04: 4.6, 4.7; DGM-05: UC-06; DGM-06: P4, F20, F27 | BP-05 | Consistent |
| FR-33 | DGM-04: 4.12, 4.13, 4.14; DGM-05: UC-08; DGM-06: P4, F24, F29 | BP-05 | Consistent: the four conditions of BR-08 in 4.13 |
| FR-34 | DGM-04: 4.15, 4.16; DGM-05: UC-08; DGM-06: P4, F23, F25 | BP-05 | Consistent |
| FR-35 | DGM-04: 4.18, 4.19; DGM-05: UC-08; DGM-06: P4, F20, F23 | BP-05 | Consistent |
| FR-36 | DGM-03: 3.24; DGM-05: UC-12; DGM-06: P5, F33, F35 | BP-08 | **Atomicity violation found** (rule + list) — the list was moved to FR-41, §4 |
| FR-37 | DGM-05: UC-14; DGM-06: P6, F41, F44 | BP-09 | Consistent |
| FR-38 | DGM-03: 3.7, 3.11; DGM-04: 4.10; DGM-05: UC-02, UC-08; DGM-06: E1, F06, F14, F28 | BP-01, BP-05 | Consistent: a new TO-BE flow |
| FR-39 | DGM-05: UC-19 | BP-10 | Cross-cutting requirement for all status-change actions of DGM-03, DGM-04 |
| FR-40 | DGM-05: UC-19 | BP-10 | New (separated from FR-27) |
| FR-41 | DGM-03: 3.21; DGM-05: UC-12; DGM-06: P5, F35 | BP-08 | New (separated from FR-36) |
| FR-42 | DGM-02: A4; DGM-04: 4.22, 4.23, 4.24; DGM-05: UC-06; DGM-06: P4, F20, F23 | BP-05 | New (TASK 04 §2.2, D-35): suspension with a reason and resumption; in the suspended state an attempt, a finding and a recommendation are rejected (BR-23) |
| FR-43 | DGM-03: 3.16; DGM-04: 4.11, 4.22; DGM-05: UC-06, UC-08; DGM-06: P4, F21, F22, F26 | BP-05 | New (D-35): the list of unfinished diagnoses — the states in which a product waits are visible and manageable |
| FR-44 | DGM-01: I2; DGM-02: A1; DGM-03: 3.5, 3.12; DGM-05: UC-02; DGM-06: P1, F08 | BP-01 | New (TASK 04 §2.3, D-36): an internal identifier of an item is needed to count RPT-03 without a manufacturer's serial number (A-24) |
| FR-45 | DGM-01: M4; DGM-02: A6; DGM-05: UC-17; DGM-06: P6, F38, F39 | BP-09 | New (D-36): reconciliation and deduplication of the import (BR-22, A-25) |
| FR-46 | DGM-04: 4.25, 4.26; DGM-05: UC-06; DGM-06: P4, F20, F23 | BP-05 | New (TASK 05 REV-05, D-50): justification for a repeat test other than a replacement or a correction of an assembly error; a proposed rule (A-26, OQ-28) |
<!-- FRMODEL:END -->

**Reverse check: model elements without an FR.**
- DGM-04 4.23 ("The resumption condition is met") is an external event, not a function of the system; its registration is the resumption under FR-42 (4.24).
- DGM-04 4.6 (physical check), 4.15 (installation) and 4.18 (correction of an assembly error) are physical actions of people. The system does not perform them; it records their result (FR-32, FR-34, FR-35). Separate FRs are not needed (A-15, A-23).
- The DGM-01 arrows I1, O1, O4 are physical flows; they are not shown on the DFD; their information side is covered by FR-03, FR-16, FR-13.
- C3 and M3 (methods and test equipment) stay outside the ICS (A-15).
- All 46 flows of DGM-06 have an FR (the flow table in `03-business-processes.md` §8.4).

## 4. Log of FR changes (splits, narrowings, new identifiers)

Rule D-27: an existing identifier keeps its meaning as far as possible; separated content gets a new identifier; identifiers are not reused or renumbered. **No FR was retired** — all identifiers FR-01 … FR-30 are kept.

### 4.1 Changes of version 0.2.0 (corrections of TASK 03 §2, decision D-21)

| FR | Before (0.1.0, commit `d6f63df`) | After (0.2.0) | Reason |
|---|---|---|---|
| FR-01 | Order with a configuration and a recipient | + number of computers N ≥ 1, recipient department explicit | §2.6: a work order ≠ a computer |
| FR-02 | Job for N units | + recipient department | §2.6 |
| FR-04 | Reconciliation; on a discrepancy — blocking, a "discrepancy certificate", notification of the warehouse | Blocking and a **record** of the discrepancy; the notification is FR-38 | D-22 (the document is not from the case); atomicity |
| FR-06 | Rejection at incoming inspection; "transfer certificate" and "replacement application" | Defect of the "incoming inspection" stage **without a product**; the transfer is FR-13, the request is FR-12 | §2.4; D-22; atomicity |
| FR-07 | Register the assembly | Exactly one primary-assembly record | §2.1; BR-19 |
| FR-08 | Only items with a positive incoming inspection | + not assigned to another product | BR-15 |
| FR-09 | Result of the final testing | Every attempt is a separate record with a number | §2.2 |
| FR-10 | "Under diagnosis", failure event, number blocking | "Under diagnosis", number blocking, **no defect is created** | §2.2; BR-16 |
| FR-11 | A faulty component confirmed by a human and the cause of the failure | **Narrowed:** a defect of the "final inspection" stage only on a finding with evidence; the classification of the cause moved to the finding (FR-32) | §2.2, §2.3 |
| FR-12 | Replacement with a BR-08 check and an application | **Narrowed:** only the replacement request; receipt with the check is FR-33; installation is FR-34 | §2.7 |
| FR-13 | "Transfer certificate" and a repeat-test requirement | **Narrowed:** a transfer record (no duplicates); the repeat test goes through the status "Awaiting repeat test" (FR-34, FR-35) | D-22; §2.7 |
| FR-16 | "Process the handover" | Register the handover of a product with a serial number; status "Handed over — awaiting warranty card" | §2.5 |
| FR-18 | History of tests, failures, replacements by serial number | + by internal identifier; + findings, defects, transfers, handover, warranty card | §2.2 |
| FR-19 | A draft recommendation on request | + only when the AI component is enabled | AI-01 |
| FR-20 | Check of the recommendation | + recording of the rejection in the log | AI-05, AI-12 |
| FR-21 | A human decision and "recording actions only after confirmation" | The decision chooses what to check; it **does not change the records and is not evidence** | §2.3; BR-13, BR-17 |
| FR-22 | Frequency of "confirmed failures" by test step | Frequency of confirmed **defects** for the given result code | terminology §2.2 |
| FR-23 | By rule A-18 | The rule is written explicitly: distinct products with a primary assembly in the period | §2.1 |
| FR-25 | By rule A-18 | Only confirmed defects of both stages; without recommendations and suspicions | §2.2, §2.3 |
| FR-27 | Users and roles **and** the check of a role's right | The rights check moved to FR-39 | atomicity (CR ≠ OR) |
| FR-29 | Log of changes of a status and of a **document** | … of a status and of a **record** | D-22 |
| FR-30 | Printed forms DOC-03, DOC-04, DOC-05, DOC-07, DOC-10, DOC-11 | Only documents of the case: DOC-03, DOC-04 | D-22 |
| FR-03, FR-05, FR-14, FR-15, FR-26 | Previous wording | Refined wording: FR-03 — the lines of the transfer note (item type, quantity) and the received items; FR-05 — the attributes of the result (inspector, time, description); FR-14 — "the last final-test attempt"; FR-15 — the number is entered in the order form of the work order **in the same operation** as the assignment; FR-26 — "error protocol". The meaning of the requirements, except FR-15, did not change | terminology §2.2; FR-15 — atomicity of the assignment and the entry in the form (BR-10). The row was added while preparing the review package (E-26) |
| FR-31 … FR-39 | — | New: N products (FR-31); finding (FR-32); receipt of a replacement (FR-33); installation (FR-34); correction of an assembly error (FR-35); closing of a product (FR-36); additional indicators of RPT-01 (FR-37); notifications to the warehouse (FR-38); check of a role's right (FR-39) | §2.1 … §2.7; D-22 |

### 4.2 Refinements after the check against the models and SRC-04 (TASK 03, this version of the document)

| FR | Found | Correction in the specification | Basis |
|---|---|---|---|
| FR-27 | type = "INSERT / UPDATE": a CR must have one operation type | FR-27 narrowed to the registration of an account with a role (INSERT); changing the role and blocking — **new FR-40** (UPDATE); ACS-45 added | SRC-04 p. 28; atomicity |
| FR-28 | type = "INSERT / UPDATE" | Registration of master-data records (INSERT); a bill of materials of a model changes **only by entering a new version** — no UPDATE is needed; work orders registered earlier keep their version (consistent with ACS-25) | SRC-04 p. 28 |
| FR-29 | Operation kind "Recording", although writing to the audit log does not change the quantity of resources | Operation kind — "Administrative" | SRC-04 p. 20 |
| FR-36 | One FR contained the closing rule (OR) and showing a list (SELECT) | FR-36 — the closing rule and the rejection of closing without a warranty card; the list of products awaiting a warranty card — **new FR-41** (CR, SELECT) | atomicity |
| FR-13 | The behaviour "reject a repeated transfer" had no acceptance scenario | ACS-46 added | completeness of the evidence (§6) |
| FR-33 | Condition 1 of BR-08 ("received under a transfer note") had no negative scenario (conditions 2–4 — ACS-08, ACS-32, ACS-31) | ACS-47 added | completeness of the evidence (§6) |
| FR-08, FR-20, FR-39 | A suitable positive scenario existed but was not listed in the FR row | ACS-04, ACS-16, ACS-41 listed | completeness of the evidence (§6) |

### 4.3 Changes of version 0.3.0 (TASK 04)

| FR | Change | Reason |
|---|---|---|
| FR-09 | Source extended with BR-21; ACS-49 added (a repeat test without a corrective action is rejected) | TASK 04 §2.2: the model must not force a repeat test without the cause being eliminated (D-35) |
| FR-42 | **New** (OR, BP-05): suspension of diagnosis with a mandatory reason and resumption; ACS-48, ACS-50, ACS-52 | §2.2: "a managed suspended state" (D-35) |
| FR-43 | **New** (CR, SELECT): list of products under diagnosis, suspended and awaiting replacement, with the reason and the time in the status; ACS-51 | §2.2: waiting for a part and suspension must be visible (D-35) |
| FR-44 | **New** (CR, INSERT): an internal identifier for every received item, the manufacturer's serial number if there is one; ACS-54 | §2.3: identity of items without a serial number (A-24, D-36) |
| FR-45 | **New** (OR, BP-09): reconciliation of import rows with the system records and deduplication with priority to the system records; ACS-53 | §2.3: reconciliation of the import, no double counting (BR-22, A-25, D-36) |

No functions beyond those listed were introduced; identifiers FR-01 … FR-41 did not change (D-27).

### 4.4 Changes of version 0.3.1 (TASK 05)

| FR | Change | Reason |
|---|---|---|
| FR-09 | Execution time, registration time and the reference of attempt No. ≥ 2 to the justification for a repeat test (ENT-23) were added to the text; ACS-49 refined ("the justification for a repeat test is not registered") | REV-04 (BR-24, D-49); REV-05 (BR-21, D-50) |
| FR-23 | The report period is by event time ("by event time, BR-24") | REV-04: a computer assembled on 30 November and registered on 1 December counts in November (AC-43) |
| FR-46 | **New** (OR, BP-05, priority Should): a justification for a repeat test other than a replacement or a correction of an assembly error — correction of an error of the test bench or of the method, a repeat allowed by the foreman after an unstable or inconclusive result; a finding of the current attempt is mandatory; ACS-55, AC-73, AC-74; DGM-04 4.25, 4.26 | REV-05: a repeat test must not require a part replacement if the failure is caused by the bench or cannot be reproduced; a proposed rule (A-26, OQ-28) |

The text of the other FRs did not change; identifiers FR-01 … FR-45 did not change (D-27).

## 5. Conformance to the CR/OR model (SRC-04 pp. 27–29)

Checked by a script on every row of spec §16; the check is part of the validator (Y6):

| Check | Result before the corrections | After |
|---|---|---|
| Every CR has exactly one type from {SELECT, INSERT, UPDATE, DELETE, ALTER} | 2 violations (FR-27, FR-28) | 0 |
| Every OR has a BP reference | 0 violations | 0 |
| Every FR has e (ENT-xx) and u (ACT-xx or "System") | 0 violations | 0 |
| A CR with type SELECT has the operation kind "Informational"; write operations are not "Informational" | 0 violations | 0 |
| The operation kind matches the definitions of SRC-04 p. 20 | 1 remark (FR-29) | 0 |
| Attributes t and c | not filled | deferred to Stage 3 (effort and cost estimate) — stated in spec §16 |

**Interpretations of the project** (DESIGN_DECISION, submitted for review): a "recording operation" is understood as an operation that changes the state or the quantity of objects of record — products, component items (registering tests and findings changes the state of a product); the performer u = "System" is allowed for automatic operations; attribute e may list several objects — the main one is listed first.

## 6. Acceptance evidence for every FR

Classification (DESIGN_DECISION): a **critical operation** is one where an error distorts the records of products, defects, serial numbers or reports; it needs a positive scenario. A **critical failure** is an FR that describes the reaction to an error, a rule violation or unavailability of the AI; it needs a negative or boundary scenario. The column "Executable model" lists the validator groups Q that reproduce the given scenarios on the executable model of the rules (`validation/scripts/reference_model.py`, D-26).

<!-- EVIDENCE:BEGIN -->
| FR | Criticality | Positive scenarios | Negative scenarios | Boundary and counting rules | Executable model (Q) |
|---|---|---|---|---|---|
| FR-01 | ordinary | ACS-38, ACS-01 | — | — | Q2 |
| FR-02 | ordinary | ACS-27, ACS-25 | — | — | Q2 |
| FR-03 | ordinary | ACS-01 | ACS-02 | — | — |
| FR-04 | operation, failure | ACS-01 | ACS-02 | — | — |
| FR-05 | operation | ACS-39 | ACS-03 | — | Q1 |
| FR-06 | failure | — | ACS-03 | ACS-26 | Q1 |
| FR-07 | operation | ACS-04 | ACS-36 | — | Q3 |
| FR-08 | operation, failure | ACS-04 | ACS-05 | — | — |
| FR-09 | operation, failure | ACS-43 | ACS-06, ACS-36, ACS-49 | — | Q3, Q10, Q14 |
| FR-10 | failure | — | ACS-06, ACS-10 | — | Q9, Q14 |
| FR-11 | operation, failure | ACS-16 | ACS-30 | — | Q4 |
| FR-12 | ordinary | ACS-07 | — | — | Q8 |
| FR-13 | operation, failure | ACS-42 | ACS-46 | — | Q1, Q8 |
| FR-14 | operation, failure | ACS-24 | ACS-09, ACS-10 | — | Q9 |
| FR-15 | ordinary | ACS-24 | — | — | Q9 |
| FR-16 | operation, failure | ACS-13 | ACS-44 | — | Q6 |
| FR-17 | operation, failure | ACS-37 | ACS-12, ACS-21 | — | Q6 |
| FR-18 | ordinary | ACS-22 | — | — | — |
| FR-19 | ordinary | ACS-16 | — | — | Q4 |
| FR-20 | failure | ACS-16 | ACS-17, ACS-23 | — | Q4 |
| FR-21 | operation, failure | ACS-16 | ACS-29 | — | Q4 |
| FR-22 | failure | — | — | ACS-18, ACS-35 | Q5 |
| FR-23 | operation, failure | — | — | ACS-20, ACS-28 | Q3 |
| FR-24 | operation, failure | — | — | ACS-14, ACS-26 | Q1, Q7 |
| FR-25 | operation, failure | — | ACS-29 | ACS-15, ACS-26 | Q1, Q4, Q7 |
| FR-26 | operation, failure | ACS-40 | ACS-19 | — | Q11 |
| FR-27 | ordinary | ACS-45 | — | — | — |
| FR-28 | ordinary | ACS-25 | — | — | — |
| FR-29 | ordinary | ACS-22, ACS-41 | ACS-11 | — | — |
| FR-30 | ordinary | ACS-24, ACS-37 | — | — | Q6, Q9 |
| FR-31 | operation | ACS-27, ACS-38 | — | Q2 (N = 0 is rejected) | Q2 |
| FR-32 | operation | ACS-16 | ACS-29, ACS-30 | ACS-34 | Q4 |
| FR-33 | operation, failure | ACS-07 | ACS-08, ACS-31, ACS-32, ACS-47 | — | Q8 |
| FR-34 | operation, failure | ACS-07 | ACS-36 | — | Q3, Q8 |
| FR-35 | ordinary | — | — | ACS-34 | — |
| FR-36 | operation, failure | ACS-37 | ACS-33 | — | Q6 |
| FR-37 | ordinary | — | — | ACS-28 | Q3 |
| FR-38 | ordinary | ACS-07 | ACS-02 | — | Q8 |
| FR-39 | failure | ACS-41 | ACS-11 | — | — |
| FR-40 | ordinary | ACS-41 | — | — | — |
| FR-41 | ordinary | ACS-13 | ACS-33 | — | Q6 |
| FR-42 | operation, failure | ACS-48, ACS-50 | ACS-52 | — | Q10 |
| FR-43 | ordinary | ACS-51, ACS-48 | — | — | Q10 |
| FR-44 | operation | — | — | ACS-54 | Q11 |
| FR-45 | failure | — | ACS-53 | — | Q11 |
| FR-46 | operation, failure | ACS-55 | ACS-49 | — | Q10 |
<!-- EVIDENCE:END -->

**Result.** Every critical operation has a positive scenario; every critical failure has a negative or boundary one (for FR-31 the boundary case N = 0 is checked only by the executable model, Q2). Ordinary FRs (FR-01, FR-02, FR-03, FR-12, FR-15, FR-18, FR-19, FR-27 … FR-30, FR-35, FR-37, FR-38, FR-40, FR-41) have at least one scenario. The executable model was checked by a mutation test: 10 deliberately broken rules — all detected (`validation/scripts/reference_model_mutations.py`).

## 7. Supporting functions and the supporting process

| FR | Function | Process | Why |
|---|---|---|---|
| FR-27, FR-40 | Accounts and roles | BP-10 | Administrative operations (SRC-04 p. 20); not described in the case — DESIGN_DECISION (D-27) |
| FR-28 | Master data | BP-10 | The same |
| FR-29 | Audit log | BP-10 (cross-cutting for BP-01 … BP-09) | CP-07 |
| FR-39 | Check of a role's right | BP-10 (cross-cutting) | CP-06; BR-12 |
| FR-18 | Product history | BP-04, BP-05 | Needed to trace the cause of a defect "backwards" (UR-14) |
| FR-30 | Printed forms | BP-06, BP-08 | Documents of the case DOC-03, DOC-04 |
| FR-38 | Notifications to the warehouse | BP-01, BP-05 | D-22 |

Coverage of the processes: every process BP-01 … BP-10 has at least one FR (column BP of §3; validator check T2 — by the traceability matrix).

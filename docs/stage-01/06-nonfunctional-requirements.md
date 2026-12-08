# 06. Non-functional requirements: verification methods and tracing

> English translation of the Russian original, which is kept locally (D-76). The requirement texts are the English versions of the specification rows; IDs and meaning are unchanged.

| Field | Value |
|---|---|
| Version | 0.2-draft (2026-12-04, TASK 04). 0.1-draft — TASK 03 (commit `5aa076b`) |
| Status | **Draft for HG-01b.** All NFRs are PRELIMINARY; not approved by the student and not reviewed by the teacher |
| Canonical source | [`specs/001-stage-one/spec.md`](../../specs/001-stage-one/spec.md) §17. The table in §2 is a **copy**; if they differ, the specification is right (validator check Y2; copying — `python3 validation/scripts/sync_requirements.py`) |
| Method | NFR types per SRC-04 pp. 10, 22: usability, performance, implementation, reliability, interface. Every NFR is a "stimulus → response" quality scenario with a measure (SRC-06 p. 12). Criticality classes per SRC-08 p. 26 |

**Main limitation.** The case gives no volumes, number of users or infrastructure of the workshop (C-19). Therefore **all numeric values are an "engineering target, requires validation"** (A-14). **There are no measurement results for any NFR**: checks that need a working system are planned for Stages 2–3. Exceptions are marked explicitly (NFR-12, NFR-13, NFR-16 — partial verification already at Stage 1).

## 1. How to read the NFRs

| Element | Meaning |
|---|---|
| Type | One of the five types of SRC-04; a refinement in brackets (for example, "Reliability (audit)") |
| Scenario | The stimulus and the conditions under which the quality is measured |
| Measure | A verifiable value; without a source — marked "engineering target, requires validation" |
| Criticality class | Business operational / Office productivity (SRC-08 p. 26); "design constraint" — for NFR-13 |
| Verification method | How exactly fulfilment will be shown (§3) |

## 2. NFR table (copy of spec §17)

<!-- SYNC:NFR:BEGIN -->
| ID | Type | Attribute | Scenario (stimulus → response) | Measure | Criticality class | Verification method | Tracing |
|---|---|---|---|---|---|---|---|
| NFR-01 | Usability | Ease of input | A trained inspector records a final test attempt | ≤ 60 s per registration (engineering target, requires validation) | Business operational | Timing on an interface prototype (Stage 2) | BP-04; FR-09 |
| NFR-02 | Performance | Response time | A user saves a recording operation with 20 concurrent users | p95 ≤ 2 s (engineering target, requires validation) | Business operational | Load test | BP-01 … BP-08 |
| NFR-03 | Performance | Report generation time | A request for any of RPT-01 … RPT-03 for a period of up to 12 months | ≤ 10 s (engineering target, requires validation) | Office productivity (reporting: the example in SRC-06 p. 12) | Performance test on synthetic data | BP-09; FR-23 … FR-25 |
| NFR-04 | Reliability | Availability | Work during the workshop's working hours | ≥ 99.5 % in working hours; planned windows outside the shift (engineering target, requires validation) | Business operational (“hours + planned windows”, SRC-08 p. 26) | Monitoring in pilot operation | BG-01 |
| NFR-05 | Reliability | Recovery | Server failure / data loss | RPO ≤ 24 h, RTO ≤ 4 h (engineering target, requires validation) | Business operational | Practise restore from a backup | CP-06 |
| NFR-06 | Implementation (security) | Least privilege | A user performs an operation outside their role | 100 % of attempts to perform an operation not permitted for the user's role are rejected and logged | Business operational | Negative tests by the “role — operation” matrix | BR-12; FR-39; ACS-11 |
| NFR-07 | Reliability (audit) | Auditability | Any change of a status or an account | 100 % of changes have a record: author, time, old/new value; append-only log | Business operational | Test and inspection of the log | CP-07; FR-29 |
| NFR-08 | Reliability (data integrity) | Uniqueness | Concurrent requests to assign the same number | 0 duplicate serial numbers; uniqueness constraint at the storage level | Business operational | Concurrent test; check of the data schema | BR-07; FR-14; ACS-09 |
| NFR-09 | Interface | Spreadsheet import | Uploading a spreadsheet file | XLSX/CSV formats by template; a file with an error is rejected as a whole; an error report in 100 % of cases | Office productivity | Import test with a set of incorrect files | FR-26; ACS-19, ACS-40 |
| NFR-10 | Interface | Exchange with departments | Producing documents and information for the warehouse, the rejects department and the sales departments | Printable forms (PDF) DOC-03 and DOC-04; notifications to the warehouse and information on transfers to the rejects department as electronic records; the electronic exchange method after the answer to OQ-10 | Business operational | Inspection of the forms and records | BG-03; FR-30, FR-38 |
| NFR-11 | Performance (AI) | AI response time | A recommendation request | Response ≤ 15 s, otherwise the fallback ranking (engineering target, requires validation) | Business operational | Test with an AI stub, delay above the threshold | FR-19, FR-22; ACS-18 |
| NFR-12 | Reliability (AI) | Degradation | The AI component is unavailable or switched off | 100 % of BP-05 steps can be performed without AI | Business operational | Scenarios ACS-18, ACS-35; check of model DGM-04 | CP-04; SC-05 |
| NFR-13 | Implementation | Reproducibility of models | A change of the specification or a model | 100 % of models have a source in Git and a reproducible rendering (CP-07) | — (design constraint) | Rendering script and check that the sources exist | CP-07; TR-02 |
| NFR-14 | Usability | Language | Work of the workshop users | 100 % of the interface and printable forms in Russian | Business operational | Inspection of the interface and forms | BG-03 |
| NFR-15 | Implementation (constraint) | Protection of personal data | Access to RPT-02 and the data about assemblers | Access only for ACT-03, ACT-11; personal data are not passed to the AI model; applicability of Federal Law 152-FZ requires checking | Business operational | Access rights test; check of the content of the AI request (AI-02) | RPT-02; CP-06 |
| NFR-16 | Reliability (correctness) | Reproducibility of reports | Recalculation of RPT-01 … RPT-03 on unchanged data | A repeated calculation of RPT-01 … RPT-03 for the same period on unchanged data gives the same result as the first one in 100 % of cases | Business operational | Automated test on a reference set (executable model of the counting rules) | CP-04; FR-23 … FR-25 |
| NFR-17 | Reliability (integrity) | Immutability of evidence | An attempt to change or delete a test attempt, a finding or a confirmed defect | 100 % of attempts to change or delete a recorded test attempt, finding or confirmed defect are rejected; correction only by a cancellation record with a reason and an author | Business operational | Negative test; inspection of the log | CP-06, CP-07; FR-09, FR-11, FR-32 |
<!-- SYNC:NFR:END -->

## 3. NFR verification plan

<!-- NFRVALID:BEGIN -->
| NFR | Verification method | When | Pass criterion | Data and tools | Current state |
|---|---|---|---|---|---|
| NFR-01 | Timing of the registration of a test attempt by a trained user on an interface prototype; at least 10 registrations | Stage 2 (prototype) | Median ≤ 60 s (engineering target) | Screen-form prototype; test products | No measurements |
| NFR-02 | Load test of the recording operations of BP-01 … BP-08 with 20 concurrent sessions | Stage 3 | p95 ≤ 2 s (engineering target) | Synthetic data; the load-testing tool is chosen at Stage 2 | No measurements |
| NFR-03 | Performance test of RPT-01 … RPT-03 for 12 months on a synthetic set | Stage 3 | ≤ 10 s per report (engineering target) | Synthetic set; volume — after the answer to OQ-11 | No measurements |
| NFR-04 | Availability monitoring in pilot operation | Pilot operation | ≥ 99.5 % during the workshop's working hours (engineering target) | Monitoring log | No measurements; the working hours of the workshop are not known (C-19) |
| NFR-05 | Training restore from a backup | Stage 3 | Data loss ≤ 24 h, restore ≤ 4 h (engineering target) | Backup of the test database | No measurements |
| NFR-06 | Negative tests on the "role — operation" matrix: every status-change operation from every role without the right | Stage 3 | 100 % rejected and recorded in the log | Rights matrix (FR-39); ACS-11 | The role matrix — after the answer to OQ-23 |
| NFR-07 | Test: every change of a status and of a record creates an audit entry; inspection: the log is append-only | Stage 3 | 100 % of the changes have an entry with the author, time, old and new value | Log ENT-18 | No measurements |
| NFR-08 | Concurrent test of assigning the same number; inspection of the uniqueness constraint in the data schema | Stage 2 (schema), Stage 3 (test) | 0 duplicates; the uniqueness constraint is in the schema | Data schema; ACS-09 | Scenario ACS-09 is reproduced sequentially by the executable model (Q9 — PASS); the model does not reproduce concurrent access |
| NFR-09 | Import test with a set of correct and incorrect XLSX/CSV files | Stage 3 | A correct file is loaded; an incorrect one is rejected as a whole with a protocol in 100 % of cases | Set of test files; template — after the answer to OQ-08 | No measurements |
| NFR-10 | Inspection of the printed forms DOC-03, DOC-04 and of the electronic records for the warehouse and the rejects department | Stage 2 (mock-ups), Stage 3 | All mandatory fields are present; the exchange format — after the answer to OQ-10 | Form mock-ups | Fields of the warranty card — OQ-07 |
| NFR-11 | Test with an AI stub that answers with a delay above the threshold | Stage 3 | When 15 s is exceeded, the fallback ranking is shown (engineering target) | AI stub; ACS-18 | The degradation logic is checked by the executable model (Q5, ACS-18) without measuring time |
| NFR-12 | Scenarios ACS-18, ACS-35; structural check of model DGM-04 | **Stage 1** (model and rules); Stage 3 (system) | 100 % of the steps of BP-05 can be performed without AI | DGM-04; `reference_model.py` | **Partly verified at Stage 1:** DGM-04 has a path without AI (M4g — PASS); the executable model takes BP-05 to a positive repeat test with the AI switched off and unavailable (Q5 — PASS). There is no working system |
| NFR-13 | A source of every model and a reproducible render exist; stored in Git | **Stage 1** | 100 % of the models: source + render with one command + source in Git | `diagrams/stage-01/render.sh`; validator M0a, M0b | **Partly fulfilled:** the sources and renders exist, the render is reproducible (M0a, M0b — PASS). The sources **are not yet committed** — a second commit with the student's permission is needed |
| NFR-14 | Inspection of the interface and the printed forms | Stage 2 (mock-ups) | 100 % of the texts are in Russian | Mock-ups | No measurements |
| NFR-15 | Test of the access rights to RPT-02; check of the content of the request to the AI (AI-02) | Stage 3 | Access only for ACT-03, ACT-11; the request to the AI contains no data about the assembler | Rights matrix; log of AI requests | The applicability of Federal Law 152-FZ is not established (OQ-27) |
| NFR-16 | Automatic test: recalculating the reports on the reference set gives the same result | **Stage 1** (rules); Stage 3 (system) | 100 % match | `validation/scripts/reference_model.py` (reference scenarios ACS-14, ACS-15, ACS-20, ACS-26, ACS-28) | **Partly verified at Stage 1:** the counting rules are executed and deterministic (Q3, Q7, Q11 — PASS; mutation test — 18 of 18 broken rules detected, including import deduplication BR-22 and the period boundaries). The system is not built yet |
| NFR-17 | Negative test of changing and deleting a test attempt, a finding, a defect; inspection of the log | Stage 3 | 100 % of the attempts are rejected; a correction is made only by a cancellation record | Log ENT-18 | No measurements |
<!-- NFRVALID:END -->

## 4. NFR tracing

| NFR | Type | Processes | FR | Model elements | Goal / principle |
|---|---|---|---|---|---|
| NFR-01 | Usability | BP-04 | FR-09 | DGM-03 3.15; DGM-04 4.20; DGM-05 UC-05 | BG-02 |
| NFR-02 | Performance | BP-01 … BP-08 | recording FRs | DGM-06 P1 … P5 | BG-01 |
| NFR-03 | Performance | BP-09 | FR-23 … FR-25 | DGM-06 P6, F44 … F46; DGM-05 UC-14 … UC-16 | BG-04 |
| NFR-04 | Reliability | all | — | — | BG-01 |
| NFR-05 | Reliability | all | — | DGM-06 D1 … D5 | CP-06 |
| NFR-06 | Implementation | BP-10 | FR-39 | DGM-05 UC-19 | CP-06; BR-12 |
| NFR-07 | Reliability | BP-10 | FR-29 | DGM-05 UC-19 | CP-07 |
| NFR-08 | Reliability | BP-06 | FR-14 | DGM-03 3.17; DGM-06 P5, D1 | BR-07; SC-03 |
| NFR-09 | Interface | BP-09 | FR-26 | DGM-06 E7, F38; DGM-05 UC-17 | BG-04 |
| NFR-10 | Interface | BP-01, BP-05 … BP-08 | FR-30, FR-38 | DGM-06 F06, F13, F14, F28, F30, F36, F37 | BG-03 |
| NFR-11 | Performance | BP-05 | FR-19, FR-22 | DGM-04 4.1, 4.3 | BG-05; AI-07 |
| NFR-12 | Reliability | BP-05 | FR-22 | DGM-04 4.4; DGM-05 UC-06 (without UC-07) | CP-04; SC-05 |
| NFR-13 | Implementation (design constraint) | — | — | DGM-01 … DGM-06 | CP-07 |
| NFR-14 | Usability | all | FR-30 | — | BG-03 |
| NFR-15 | Implementation | BP-09 | FR-24 | DGM-06 F45; DGM-04 4.1 (content of the AI input) | CP-06; AI-02 |
| NFR-16 | Reliability | BP-09 | FR-23 … FR-25, FR-37 | DGM-06 P6 | CP-04; SC-01 |
| NFR-17 | Reliability | BP-04, BP-05 | FR-09, FR-11, FR-32 | DGM-04 4.7, 4.8 | CP-06, CP-07; SC-06 |

## 5. Results of the NFR review in TASK 03

| Check | Result |
|---|---|
| The type of every NFR is one of the five types of SRC-04 | Yes, 17 of 17 (refinements in brackets do not change the type) |
| Numeric measures without a source are marked "engineering target, requires validation" | Yes (validator check N1) |
| Every NFR has a verification method and a row in the plan of §3 | Yes (validator check Y5) |
| Every NFR is traced to a process, an FR or a principle | Yes (§4) |
| Remark | NFR-13 is a requirement for the project (reproducibility of the models), not for the quality of the ICS. It is kept in the list because CP-07 requires it; it is marked with the class "design constraint" |
| Remark | NFR-15: the applicability of Federal Law 152-FZ to data about assemblers is not established — OQ-27 is registered; the agent makes no decision |
| Changes of the NFR text | **In version 0.2.0** (corrections of TASK 03 §2, D-21, D-22): NFR-16 (reproducibility of reports) and NFR-17 (immutability of evidence) were added; NFR-01 ("final-test attempt" instead of "test result"), NFR-07 ("record" instead of "document"), NFR-10 (only the documents of the case DOC-03, DOC-04; notifications and transfer data are electronic records), NFR-12 ("unavailable or switched off"), NFR-13 (title "Reproducibility of models") were refined; the columns "Verification method" and "Tracing" were added to the table. **In the review after the models were built** the text of spec §17 did not change; the verification plan (§3) and the tracing (§4) were added. Comparison — with the base commit `d6f63df` |

## 6. Changes in TASK 04

| Item | Content |
|---|---|
| NFR text | **Did not change** in spec 0.3.0-draft (NFR-01 … NFR-17 are the same as in 0.2.0). The new rules of TASK 04 (BR-21 … BR-23, FR-42 … FR-45) are functional; they did not require a new NFR |
| Link between NFRs and KPIs | Built in [`11-traceability-matrix.md`](11-traceability-matrix.md) §3 (a generated view): NFR-03 and NFR-16 support the reporting KPIs (KPI-01 … KPI-03). NFR-11 and NFR-12 are linked not to KPIs but to the requirements for the AI component (AI-01, AI-07 — document 11 §6; document [`10`](10-ai-requirements.md)). An NFR is a requirement for the quality of the system, a KPI is a measure of the result of a process; one does not replace the other (document [`07`](07-business-kpis.md) §1) |
| Link between NFRs and the architecture | Column "ARCH (prelim.)" in document 11 §3. Areas ARCH-01 … ARCH-10 are **preliminary** (spec §22.1), without technologies; they are refined at Stage 2 |
| Link between NFRs and EARS | NFRs were not converted to EARS: the 15 EARS requirements were selected from the FRs (document [`08`](08-ears-specification.md) §2). The EARS patterns of SRC-06 p. 11 also apply to NFRs, but the assignment does not require it |
| Measurements | Still **none** for any NFR. The repeated check of NFR-16 at Stage 1 is a check of the rules by the reference model, not a measurement of the system |

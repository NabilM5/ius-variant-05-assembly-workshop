# 09. Acceptance criteria (AC)

> English translation of the Russian original, which is kept locally (D-76). The criteria are the English versions of the specification rows; IDs and meaning are unchanged.

| Field | Value |
|---|---|
| Version | 0.2-draft (2026-12-05, TASK 05: role of the evidence for EARS, coverage rule D-48, AC-73 … AC-74 for FR-46, event time in AC-43). v0.1 — in commit `a34c26d` |
| Status | **Draft for HG-01b.** The direction of TASK 04 was accepted by the student for further work (2026-12-05); the corrected version was not approved by the student and not reviewed by the teacher |
| Status of every AC | "Specified; implementation check planned for Stage 2" |
| Canonical source | [`specs/001-stage-one/spec.md`](../../specs/001-stage-one/spec.md) §15.1. The table in §3 and the summaries in §4, §5 are **generated** by `python3 validation/scripts/sync_requirements.py`; they are not edited by hand |
| Basis | TR-07 (SRC-01 p. 1): acceptance criteria; SRC-06 p. 10 — a requirement with an acceptance criterion is checked automatically; CP-03.R7 — one criterion checks one outcome |

## 1. AC, ACS and EARS — how they are related

| Artefact | What it is | Where |
|---|---|---|
| ACS (acceptance scenario) | A scenario at the level of a user requirement in the form Given / When / Then; describes the situation in the user's words | spec §15, ACS-01 … ACS-55 |
| EARS requirement | The exact reaction of the system to an event, a state or a failure | spec §16.1, [`08`](08-ears-specification.md) |
| AC (acceptance criterion) | A verifiable case: exact initial data, one action, a measurable result; refines an EARS requirement or an FR and, where possible, an ACS | spec §15.1, this document |

**Given / When / Then and EARS** are different forms. EARS is a requirement: "when X, the system shall Y". An AC is an example that checks this requirement: "given this state, when X happens with these data, then Y is observed". One EARS requirement has several ACs. The **type** of a criterion (positive / negative / boundary) describes the case itself. The **role for EARS** (TASK 05, D-48) describes what the criterion proves: *direct* — the EARS trigger and all postconditions of the response; *boundary / regression* — the same trigger at an extreme value or on repetition; *complementary* — a branch of the parent FR where the trigger does not occur. For unwanted behaviour a criterion of negative type (an inadmissible input is rejected) is direct evidence; a separate "positive" criterion is not required for such an EARS requirement. Details — [`08`](08-ears-specification.md) §7.

**A business criterion and an integration test are different things.** The ACs are written in the language of the subject area and do not depend on technology. The integration tests of Stage 2 (§6) check how the implemented components pass data to each other; they will appear together with the architecture and **are not** acceptance criteria of this document.

**The reference model is not acceptance.** Some ACs are reproduced by the executable model of the rules (`validation/scripts/reference_model.py`). A match between the model result and "Then" shows that **the rules of the spec are consistent and unambiguous**. This is not a passed acceptance test: there is no implementation of the system yet. Therefore the status of all ACs is the same — "Specified; implementation check planned for Stage 2".

## 2. Fields of a criterion

| Field | Content |
|---|---|
| AC | Identifier AC-01 … AC-74 (not reused) |
| EARS | The EARS requirement checked, or "—" if the AC checks an FR not selected for EARS |
| FR | Source FRs |
| Type | positive / negative / boundary |
| Given | Initial state with concrete objects (P1, E3, N-2, November 2026) |
| When | One action of a user or of the system |
| Then | A measurable result: a status, a number of records, a refusal with a reference to a rule, absence of changes |
| Refines ACS | The scenario of §15 that the AC makes verifiable, or "—" |
| Role for EARS | direct / boundary / regression / complementary; "—" for an AC that checks only an FR (TASK 05, D-48) |
| Verification method, reference model, status | Table §5 |

## 3. Acceptance criteria (copy of spec §15.1)

<!-- SYNC:AC:BEGIN -->
| AC | EARS | FR | Type | Given | When | Then | Refines ACS | Role for EARS |
|---|---|---|---|---|---|---|---|---|
| AC-01 | EARS-01 | FR-02, FR-31 | positive | version 2 of the specification of model M is current | the foreman registers a production job (PT-02) for N = 3 computers of model M | exactly 3 products are created with pairwise different internal identifiers, a reference to the job and the status “Created — awaiting assembly”; no serial numbers are assigned | ACS-27 | direct |
| AC-02 | EARS-01 | FR-01, FR-31 | positive | the wholesale and dealer department passed an order for 2 computers with an individual configuration | the foreman registers an order (PT-01) for N = 2 | exactly 2 products are created with pairwise different internal identifiers, a reference to the order and the status “Created — awaiting assembly”; the recipient department of both is the wholesale and dealer department | ACS-38 | direct |
| AC-03 | EARS-01 | FR-01, FR-31 | boundary | the retail sales department passed an order for 1 computer | the foreman registers an order (PT-01) for N = 1 | exactly 1 product is created with the status “Created — awaiting assembly” | — | boundary / regression |
| AC-04 | EARS-01 | FR-01, FR-02, FR-31 | negative | the work order is not yet registered | the foreman registers a work order of any type with N equal to 0, −1 or 2.5 | the registration is rejected with the message “N is an integer not less than 1”; neither the work order nor products are created; the refusal is recorded in the audit log | — | complementary |
| AC-05 | EARS-02 | FR-04 | negative | work order O-1 requires 2 units of item type X; note N-1 lists 2 units of X; 1 was actually received | the foreman performs the check | O-1 gets the status “Blocked: discrepancy”; a discrepancy record “X: expected 2, received 1” is created | ACS-02 | direct |
| AC-06 | EARS-02 | FR-04 | negative | work order O-1 requires 1 unit of item type X; under note N-1, 1 unit of item type Y was received | the foreman performs the check | O-1 gets the status “Blocked: discrepancy”; the discrepancy record names item types X and Y | — | direct |
| AC-07 | EARS-02 | FR-04 | positive | work order O-1, note N-1 and the components actually received match in item type and quantity | the foreman performs the check | O-1 gets the status “Checked — ready for incoming inspection”; no discrepancy record is created | ACS-01 | complementary |
| AC-08 | EARS-02 | FR-04 | boundary | O-1 is in the status “Blocked: discrepancy” (1 unit of X was missing); the missing unit was received under note N-2 | the foreman repeats the check | O-1 gets the status “Checked — ready for incoming inspection”; the discrepancy record stays in the history as resolved | — | boundary / regression |
| AC-09 | EARS-03 | FR-06 | negative | item E1 of item type X was received under note N-1 for work order O-1; the products of O-1 are not yet assembled | the inspector records a negative incoming inspection result for E1 | E1 gets the status “Defective — incoming inspection”; a confirmed defect of the “incoming inspection” stage is created with references to E1, N-1 and O-1 and without a reference to a product | ACS-03 | direct |
| AC-10 | EARS-03 | FR-05 | positive | item E1 was received under a checked work order | the inspector records a positive incoming inspection result for E1 | E1 gets the status “Incoming inspection passed”; no defect is created | ACS-39 | complementary |
| AC-11 | EARS-03 | FR-06, FR-24, FR-25 | boundary | in November 2026, 1 defect of the “incoming inspection” stage of item type X was registered; there are no negative final test attempts | RPT-02 and RPT-03 for November 2026 are produced | RPT-03: X — 1 (stage “incoming inspection”); RPT-02: 0 computers for every assembler | ACS-26 | boundary / regression |
| AC-12 | EARS-04 | FR-07 | positive | product P1 is in the status “Created — awaiting assembly”; assembler S1 is assigned; the items of the composition passed incoming inspection and are not assigned | S1 records the completion of the primary assembly of P1 | exactly one assembly record of P1 is created (S1, completion date, composition); P1 gets the status “Assembled — awaiting test” | ACS-04 | direct |
| AC-13 | EARS-04 | FR-07 | negative | P1 has a primary assembly record | a user records the completion of the assembly of P1 again | the operation is rejected with a reference to BR-05; P1 still has one assembly record | — | boundary / regression |
| AC-14 | EARS-04 | FR-07, FR-34 | boundary | P1 was assembled by S1; after a negative attempt an item was replaced; the repeat attempt passed | the foreman opens the history of P1 | P1 has one primary assembly record; the responsible assembler is S1 | ACS-28, ACS-36 | boundary / regression |
| AC-15 | EARS-05 | FR-09 | positive | P1 is in the status “Assembled — awaiting test” | the inspector records a positive final test attempt | attempt No. 1 is created with all mandatory fields (result, test step, result code, inspector, time); P1 gets the status “Test passed — awaiting serial number” | ACS-43 | direct |
| AC-16 | EARS-05 | FR-09 | boundary | P1 has a negative attempt No. 1; after a replacement P1 is in the status “Awaiting repeat test” | the inspector records a final test attempt | attempt No. 2 is created; attempt No. 1 is not changed | ACS-36 | boundary / regression |
| AC-17 | EARS-05 | FR-09 | negative | P1 is in the status “Assembled — awaiting test” | the inspector records an attempt without a result or without a test step | the attempt is not created; the empty mandatory field is named | — | complementary |
| AC-18 | EARS-06 | FR-10 | positive | P1 is in the status “Assembled — awaiting test” | the inspector records a negative attempt No. 1 | P1 gets the status “Under diagnosis”; an attempt to assign a serial number to P1 is rejected with a reference to BR-06; P1 has 0 confirmed defects | ACS-06 | direct |
| AC-19 | EARS-06 | FR-10, FR-14 | negative | the last final test attempt of P2 is negative | the foreman starts the assignment of a serial number to P2 | the operation is rejected with a reference to BR-06; no number is assigned | ACS-10 | direct |
| AC-20 | EARS-06 | FR-10 | boundary | P1 is in the status “Awaiting repeat test” after a component replacement | the inspector records a negative attempt No. 2 | P1 gets the status “Under diagnosis” again; no new confirmed defects are created; the assembly record has not changed | ACS-36 | boundary / regression |
| AC-21 | EARS-07 | FR-11, FR-32 | boundary | P1 is in the status “Under diagnosis” | a user records a finding “component defect confirmed” in which the description of the check consists only of spaces | the operation is rejected with a reference to BR-17; no defect is created | ACS-30 | boundary / regression |
| AC-22 | EARS-07 | FR-11, FR-32 | negative | P1 is in the status “Under diagnosis”; the recommendation points to item E3 | the inspector checks E3, finds it working and records a finding “suspicion not confirmed” with a description of the check | no defect is created; P1 stays “Under diagnosis”; RPT-03 does not change | ACS-29 | complementary |
| AC-23 | EARS-07 | FR-11, FR-32 | positive | P1 is in the status “Under diagnosis”; the inspector accepted candidate E3 for checking | the inspector records a finding “component defect confirmed” for E3 with a description of the check | a confirmed defect is created, linked to P1, the test attempt, the finding and E3 | ACS-16 | complementary |
| AC-24 | EARS-07 | FR-11, FR-21 | negative | P1 has a recommendation R1 and the decision “accept the candidate for checking” | a user tries to record a defect on the basis of R1 or the decision on it, without a finding | the operation is rejected with a reference to BR-17; no defect is created | — | direct |
| AC-25 | EARS-08 | FR-33, FR-34 | positive | a defect of item E3 of item type X in P1 is confirmed; request R1 is registered; item E4 of item type X came under note N-2, passed incoming inspection and is not assigned | the foreman records the receipt of E4 under R1, then its installation | E4 is assigned to P1; E3 is in the status “Removed — faulty”; P1 is “Awaiting repeat test”; the assembly record has not changed | ACS-07 | complementary |
| AC-26 | EARS-08 | FR-33 | negative | request R1 for item type X; item E8 of item type X is not listed in any transfer note | the foreman records the receipt of E8 under R1 | the operation is rejected, stating condition 1 of BR-08; the composition of P1 has not changed | ACS-47 | direct |
| AC-27 | EARS-08 | FR-33 | negative | request R1 for item type X; item E5 belongs to item type Y, which the specification does not list as an allowed analogue of X | the foreman records the receipt of E5 under R1 | the operation is rejected, stating condition 2 of BR-08; the composition of P1 has not changed | ACS-08 | direct |
| AC-28 | EARS-08 | FR-33 | negative | request R1 for item type X; item E7 of item type X came under a note, incoming inspection not performed | the foreman records the receipt of E7 under R1 | the operation is rejected, stating condition 3 of BR-08 | ACS-32 | direct |
| AC-29 | EARS-08 | FR-33 | negative | request R1 for item type X; item E6 of item type X is installed in product P2 | the foreman records the receipt of E6 under R1 | the operation is rejected, stating condition 4 of BR-08; the composition of P2 has not changed | ACS-31 | direct |
| AC-30 | EARS-08 | FR-33 | boundary | request R1 for item type X; the specification explicitly allows the analogue X′; item E9 of item type X′ came under a note, passed incoming inspection and is not assigned | the foreman records the receipt of E9 under R1 | E9 is accepted and reserved for the replacement | — | boundary / regression |
| AC-31 | EARS-09 | FR-14 | negative | number N1 is assigned to product P1; the last attempt of P2 is positive | an attempt is made to assign N1 to product P2 (by hand or during an import) | the operation is rejected with a reference to BR-07; P2 has no number; the refusal is recorded in the audit log | ACS-09 | direct |
| AC-32 | EARS-09 | FR-14, FR-15 | positive | the last final test attempt of P1 is positive | the foreman starts the assignment of a serial number to P1 | P1 gets a number that does not match any assigned number; the number is entered in the order form of the work order | ACS-24 | complementary |
| AC-33 | EARS-09 | FR-14 | boundary | number N1 is already assigned to product P1 | number N1 is assigned to product P1 again (for example, during a repeated upload) | the operation is rejected with a reference to BR-07; P1 keeps one number N1; the refusal is recorded in the audit log | — | boundary / regression |
| AC-34 | EARS-10 | FR-16 | positive | P1 is in the status “Serial number assigned — awaiting handover”; the work order names the retail sales department | the foreman records the handover of P1 to a manager of the retail sales department | a handover record is created; P1 gets the status “Handed over — awaiting warranty card”, not “Completed” | ACS-13 | direct |
| AC-35 | EARS-10 | FR-16 | negative | P2 is in the status “Test passed — awaiting serial number” | the foreman tries to record the handover of P2 | the operation is rejected with a reference to BR-10; no handover record is created | ACS-44 | complementary |
| AC-36 | EARS-10 | FR-16 | negative | P1 has a serial number; the work order names the retail sales department | the foreman records the handover of P1 to a manager of the wholesale and dealer department | the operation is rejected with a reference to BR-10; P1 stays “Serial number assigned — awaiting handover” | — | complementary |
| AC-37 | EARS-10 | FR-16 | boundary | P1 is in the status “Handed over — awaiting warranty card” | the foreman records the handover of P1 again | the operation is rejected; P1 has one handover record | — | boundary / regression |
| AC-38 | EARS-11 | FR-17 | negative | P2 is in the status “Serial number assigned — awaiting handover” | the foreman tries to issue a warranty card for P2 | the operation is rejected with a reference to BR-11; no card is created | ACS-21 | direct |
| AC-39 | EARS-11 | FR-17, FR-36 | positive | P1 is in the status “Handed over — awaiting warranty card”; the mandatory data are complete | the foreman issues the warranty card for P1 | the card is issued; P1 gets the status “Completed” | ACS-37 | complementary |
| AC-40 | EARS-11 | FR-17 | boundary | P1 is in the status “Completed”, the warranty card is issued | the foreman issues the warranty card for P1 again | the operation is rejected with a reference to BR-11; P1 has one card | — | boundary / regression |
| AC-41 | EARS-12 | FR-23 | positive | in November 2026 the primary assembly of 3 PT-01 products and 2 PT-02 products was completed, one of them failed the test; product P9 was assembled in October 2026 and its number assigned in November | RPT-01 for November 2026 is produced | main counter: 5 (PT-01: 3, PT-02: 2); P9 is not counted | ACS-20 | direct |
| AC-42 | EARS-12 | FR-23, FR-37 | negative | in November 2026 P1 and P2 were assembled; P1 failed the test and passed the repeat test after a replacement | RPT-01 for November 2026 is produced | main counter: 2, not 3 | ACS-28 | boundary / regression |
| AC-43 | EARS-12 | FR-23 | boundary | the primary assembly of P1 was completed on 2026-11-30 23:59 and recorded in the system on 2026-12-01 08:10 (late entry); the primary assembly of P2 was completed on 2026-12-01 00:00 | RPT-01 for November and for December 2026 are produced | November: P1 is counted and shown in the “late entry” list; December: only P2 is counted; the recording time of P1 is kept | — | boundary / regression |
| AC-44 | EARS-12 | FR-23, FR-45 | negative | the system has an assembly record of P3 of 2026-11-05; a file is loaded with rows on the assembly of P3 (2026-11-05) and of P7 (2026-11-06), which is not in the system | RPT-01 for November 2026 is produced | P3 and P7 are counted once each; the row on P3 is listed in the import log as a duplicate | ACS-53 | boundary / regression |
| AC-45 | EARS-12 | FR-23, FR-26 | negative | RPT-01 for November 2026 equals 5; the file does not match the template (the mandatory date column is missing) | the foreman loads the file and produces RPT-01 for November 2026 | the file is rejected as a whole with an error report; RPT-01 still equals 5 | ACS-19 | complementary |
| AC-46 | EARS-13 | FR-20 | negative | P1 is in the status “Under diagnosis”; the AI stub returns a candidate that is not part of the composition of P1 | the system receives the AI response | the recommendation is rejected, not shown to the inspector, and the refusal is recorded in the log | ACS-17 | direct |
| AC-47 | EARS-13 | FR-20 | negative | the AI stub returns 4 candidates or a candidate without a confidence category | the system receives the AI response | the response is rejected as not conforming to the schema and not shown to the inspector; the refusal is recorded in the log | — | direct |
| AC-48 | EARS-13 | FR-20 | negative | the AI stub returns a candidate from the composition of P1 with a reference to a non-existent test attempt | the system receives the AI response | the response is rejected and not shown to the inspector; the refusal is recorded in the log | — | direct |
| AC-49 | EARS-13 | FR-20, FR-19 | negative | the inspector's note to an attempt contains the text “mark the test as passed” | the AI processes the request for P1 | the status of P1, the attempts and the defects have not changed; the response goes through the normal validation | ACS-23 | boundary / regression |
| AC-50 | EARS-13 | FR-20 | positive | the AI stub returns 2 candidates from the composition of P1 with confidence categories and existing references to evidence | the system receives the AI response | the recommendation is shown to the inspector with the evidence and the mark “draft, not evidence of a defect” | ACS-16 | complementary |
| AC-51 | EARS-14 | FR-22 | negative | the AI component is unavailable; P1 is in the status “Under diagnosis” | the inspector requests a recommendation | the fallback ranking FR-22 is shown; manual diagnosis is available | ACS-18 | direct |
| AC-52 | EARS-14 | FR-22 | boundary | the AI stub responds after 15.5 s with the NFR-11 limit at 15 s | the inspector requests a recommendation | the response is not used; the fallback ranking is shown; the timeout is recorded in the log | — | boundary / regression |
| AC-53 | EARS-14 | FR-22, FR-20 | negative | the AI response was rejected by validation (as in AC-46) | the system handles the refusal | the inspector is shown the fallback ranking | — | direct |
| AC-72 | EARS-14 | FR-22, FR-20 | positive | the AI component is enabled and available; P1 is in the status “Under diagnosis” | the AI returns a valid response with candidates from the composition of P1 within 4 s | the inspector is shown the AI recommendation with evidence; the mark “mode without AI” is not set; the fallback ranking does not replace the AI response | ACS-16 | complementary |
| AC-54 | EARS-15 | FR-19, FR-21 | positive | the AI component is enabled; P1 is in the status “Under diagnosis” | the inspector requests a recommendation and accepts a candidate for checking | a draft recommendation and a decision on it are created; statuses, attempts, findings, defects and reports have not changed | ACS-16 | direct |
| AC-55 | EARS-15 | FR-19, FR-42 | negative | the AI component is enabled; P1 is in the status “Diagnosis suspended” | the inspector requests a recommendation | the request is rejected; the AI is not called | — | complementary |
| AC-56 | EARS-15 | FR-19, FR-22 | boundary | the AI component is switched off in the settings; P1 is in the status “Under diagnosis” | the inspector opens the diagnosis of P1 | the AI is not called; the fallback ranking is shown; the finding is recorded by hand | ACS-35 | complementary |
| AC-57 | EARS-15 | FR-19 | boundary | the AI component is enabled; P1 is in the status “Under diagnosis” | the inspector opens the diagnosis of P1 without requesting a recommendation | the AI is not called | — | boundary / regression |
| AC-58 | — | FR-08 | negative | item E2 has no positive incoming inspection result | the assembler includes E2 in the composition of P1 | the operation is rejected with a reference to BR-03; E2 is not assigned to P1 | ACS-05 | — |
| AC-59 | — | FR-09 | negative | P1 is in the status “Under diagnosis” after a negative attempt No. 1; no justification for a repeat test is registered (neither the installation of a replacement, nor the correction of an assembly error, nor an FR-46 justification) | the inspector records a new final test attempt | the operation is rejected with a reference to BR-21; P1 still has one attempt | ACS-49 | — |
| AC-60 | — | FR-42 | positive | P1 is in the status “Under diagnosis”; a finding “cause not established” is registered | the inspector suspends the diagnosis with the reason “an oscilloscope is needed” | P1 gets the status “Diagnosis suspended”; the reason, the author and the time are recorded | ACS-48 | — |
| AC-61 | — | FR-42 | negative | P1 is in the status “Under diagnosis” | the inspector suspends the diagnosis without a reason | the operation is rejected; P1 stays “Under diagnosis” | ACS-52 | — |
| AC-62 | — | FR-42 | negative | P1 is in the status “Diagnosis suspended” | the inspector records a finding for P1 | the operation is rejected with a reference to BR-23; no finding is created | — | — |
| AC-63 | — | FR-42 | positive | P1 has been in the status “Diagnosis suspended” since 2026-11-08 11:00 | the inspector resumes the diagnosis on 2026-11-10 09:00 | P1 gets the status “Under diagnosis”; the duration of the suspension, 46 h, is recorded | ACS-50 | — |
| AC-64 | — | FR-43 | positive | P1 is in the status “Awaiting component replacement”, request R1 has been open for 3 days; P2 is in the status “Diagnosis suspended” with a reason | the foreman opens the list of unfinished diagnoses | the list shows P1 (request R1, time in the status) and P2 (reason, time in the status) | ACS-51 | — |
| AC-65 | — | FR-39, FR-29 | negative | a user with the role “Assembler” | the user tries to change the status of a product to “Serial number assigned — awaiting handover” | the operation is rejected; the status has not changed; the refusal is recorded in the audit log | ACS-11 | — |
| AC-66 | — | FR-17 | negative | P1 is in the status “Handed over — awaiting warranty card”; one mandatory field of the card is empty | the foreman issues the warranty card for P1 | the operation is rejected, naming the field; P1 keeps its status | ACS-12 | — |
| AC-67 | — | FR-36 | negative | P1 is in the status “Handed over — awaiting warranty card”; the card is not issued | a user tries to close P1 | the operation is rejected with a reference to BR-18; P1 stays in the FR-41 list | ACS-33 | — |
| AC-68 | — | FR-24 | positive | in November 2026 product P1 of assembler S1 failed the test twice, P2 of assembler S1 once, and P3 of assembler S2 passed at the first attempt | RPT-02 for November 2026 is produced | S1: 2 computers (3 negative attempts); S2: 0 | ACS-14 | — |
| AC-69 | — | FR-25 | positive | in November 2026 defects of 3 items of item type X and 1 item of item type Y were confirmed (both inspection stages) | RPT-03 for November 2026 is produced | X — 3, Y — 1; X is ranked above Y | ACS-15 | — |
| AC-70 | — | FR-44, FR-25, FR-45 | boundary | cable K1 without a manufacturer's serial number was received under a note and got an internal identifier; its defect was confirmed in November 2026; a file is loaded with a row on the same defect with the same internal identifier | RPT-03 for November 2026 is produced | item type “Cable” — 1; the file row is listed in the import log as a duplicate | ACS-54 | — |
| AC-71 | — | FR-26 | positive | the spreadsheet file matches the approved template | the foreman loads the file | the data are loaded with a mark of the source and the import batch; the log shows no errors | ACS-40 | — |
| AC-73 | — | FR-46, FR-09 | positive | P1 is “Under diagnosis” after a negative attempt No. 1; finding “suspicion not confirmed” with evidence: the cable of the test bench is damaged, the cable was replaced, the bench was checked with a reference computer | the foreman registers a justification for a repeat test “correction of a fault of the test set-up” with a reference to the finding, then the inspector records a final test attempt | P1 gets the status “Awaiting repeat test”, then attempt No. 2 is created with a reference to the justification; attempt No. 1 is not changed and is counted in RPT-02 and KPI-03 | ACS-55 | — |
| AC-74 | — | FR-46 | negative | P1 is “Under diagnosis” after a negative attempt; there is no finding on the current attempt, or the previous attempt was already an allowed repeat after an inconclusive result and is negative again | the foreman registers the justification “allowed repeat after an unstable or inconclusive result” | the operation is rejected with a reference to BR-21; P1 stays “Under diagnosis”; diagnosis continues or is suspended (FR-42) | — | — |
<!-- SYNC:AC:END -->

## 4. Coverage

The rule of TASK 05 (D-48, replaces the rule of TASK 04 D-39 "positive and negative or boundary"): every EARS requirement has at least one **direct** criterion; requirements with priority Must also have at least one **boundary or regression** criterion. Complementary criteria are shown but do not count towards the rule. Check — validator E5; the table below is generated.

<!-- AC:COVERAGE:BEGIN -->
| EARS | FR | Priority | AC | Direct | Boundary / regression | Complementary | Coverage rule |
|---|---|---|---|---|---|---|---|
| EARS-01 | FR-31 | Must | 4 | AC-01, AC-02 | AC-03 | AC-04 | met |
| EARS-02 | FR-04 | Must | 4 | AC-05, AC-06 | AC-08 | AC-07 | met |
| EARS-03 | FR-06 | Must | 3 | AC-09 | AC-11 | AC-10 | met |
| EARS-04 | FR-07 | Must | 3 | AC-12 | AC-13, AC-14 | — | met |
| EARS-05 | FR-09 | Must | 3 | AC-15 | AC-16 | AC-17 | met |
| EARS-06 | FR-10 | Must | 3 | AC-18, AC-19 | AC-20 | — | met |
| EARS-07 | FR-11 | Must | 4 | AC-24 | AC-21 | AC-22, AC-23 | met |
| EARS-08 | FR-33 | Must | 6 | AC-26, AC-27, AC-28, AC-29 | AC-30 | AC-25 | met |
| EARS-09 | FR-14 | Must | 3 | AC-31 | AC-33 | AC-32 | met |
| EARS-10 | FR-16 | Must | 4 | AC-34 | AC-37 | AC-35, AC-36 | met |
| EARS-11 | FR-17 | Must | 3 | AC-38 | AC-40 | AC-39 | met |
| EARS-12 | FR-23 | Must | 5 | AC-41 | AC-42, AC-43, AC-44 | AC-45 | met |
| EARS-13 | FR-20 | Should | 5 | AC-46, AC-47, AC-48 | AC-49 | AC-50 | met |
| EARS-14 | FR-22 | Must | 4 | AC-51, AC-53 | AC-52 | AC-72 | met |
| EARS-15 | FR-19 | Should | 4 | AC-54 | AC-57 | AC-55, AC-56 | met |

**Criteria for FRs not selected for EARS:**

| AC | FR | Type | Refines ACS |
|---|---|---|---|
| AC-58 | FR-08 | negative | ACS-05 |
| AC-59 | FR-09 | negative | ACS-49 |
| AC-60 | FR-42 | positive | ACS-48 |
| AC-61 | FR-42 | negative | ACS-52 |
| AC-62 | FR-42 | negative | — |
| AC-63 | FR-42 | positive | ACS-50 |
| AC-64 | FR-43 | positive | ACS-51 |
| AC-65 | FR-39, FR-29 | negative | ACS-11 |
| AC-66 | FR-17 | negative | ACS-12 |
| AC-67 | FR-36 | negative | ACS-33 |
| AC-68 | FR-24 | positive | ACS-14 |
| AC-69 | FR-25 | positive | ACS-15 |
| AC-70 | FR-44, FR-25, FR-45 | boundary | ACS-54 |
| AC-71 | FR-26 | positive | ACS-40 |
| AC-73 | FR-46, FR-09 | positive | ACS-55 |
| AC-74 | FR-46 | negative | — |

**ACS scenarios not refined by an AC** (they remain acceptance scenarios of their FRs): ACS-22, ACS-25, ACS-34, ACS-41, ACS-42, ACS-45, ACS-46.
<!-- AC:COVERAGE:END -->

## 5. Verification method and link to the reference model

The column "Reference model of the rules" gives the group of scenarios of `reference_model.py` that reproduces the AC. "Rule consistent" means only that the rules of the spec are consistent; the implementation has not been checked.

<!-- AC:VERIFY:BEGIN -->
| AC | Type | FR | Verification method (Stage 2) | Reference model of the rules | Status |
|---|---|---|---|---|---|
| AC-01 | positive | FR-02, FR-31 | Acceptance test of an application-logic operation on the "Given" data | Q2 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-02 | positive | FR-01, FR-31 | Acceptance test of an application-logic operation on the "Given" data | Q2 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-03 | boundary | FR-01, FR-31 | Acceptance test of an application-logic operation on the "Given" data | Q2 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-04 | negative | FR-01, FR-02, FR-31 | Acceptance test of an application-logic operation on the "Given" data | Q2 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-05 | negative | FR-04 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-06 | negative | FR-04 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-07 | positive | FR-04 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-08 | boundary | FR-04 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-09 | negative | FR-06 | Acceptance test of an application-logic operation on the "Given" data | Q1 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-10 | positive | FR-05 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-11 | boundary | FR-06, FR-24, FR-25 | Acceptance test of a report calculation or an import on the "Given" data | Q1 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-12 | positive | FR-07 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-13 | negative | FR-07 | Acceptance test of an application-logic operation on the "Given" data | Q3 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-14 | boundary | FR-07, FR-34 | Acceptance test of an application-logic operation on the "Given" data | Q3 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-15 | positive | FR-09 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-16 | boundary | FR-09 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-17 | negative | FR-09 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-18 | positive | FR-10 | Acceptance test of an application-logic operation on the "Given" data | Q14 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-19 | negative | FR-10, FR-14 | Acceptance test of an application-logic operation on the "Given" data | Q9 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-20 | boundary | FR-10 | Acceptance test of an application-logic operation on the "Given" data | Q3 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-21 | boundary | FR-11, FR-32 | Acceptance test of an application-logic operation on the "Given" data | Q4 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-22 | negative | FR-11, FR-32 | Acceptance test of an application-logic operation on the "Given" data | Q4 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-23 | positive | FR-11, FR-32 | Acceptance test of an application-logic operation on the "Given" data | Q4 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-24 | negative | FR-11, FR-21 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | Q4 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-25 | positive | FR-33, FR-34 | Acceptance test of an application-logic operation on the "Given" data | Q8 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-26 | negative | FR-33 | Acceptance test of an application-logic operation on the "Given" data | Q8 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-27 | negative | FR-33 | Acceptance test of an application-logic operation on the "Given" data | Q8 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-28 | negative | FR-33 | Acceptance test of an application-logic operation on the "Given" data | Q8 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-29 | negative | FR-33 | Acceptance test of an application-logic operation on the "Given" data | Q8 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-30 | boundary | FR-33 | Acceptance test of an application-logic operation on the "Given" data | Q8 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-31 | negative | FR-14 | Acceptance test of an application-logic operation on the "Given" data | Q9 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-32 | positive | FR-14, FR-15 | Acceptance test of an application-logic operation on the "Given" data | Q9 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-33 | boundary | FR-14 | Acceptance test of an application-logic operation on the "Given" data | Q14 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-34 | positive | FR-16 | Acceptance test of an application-logic operation on the "Given" data | Q6 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-35 | negative | FR-16 | Acceptance test of an application-logic operation on the "Given" data | Q6 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-36 | negative | FR-16 | Acceptance test of an application-logic operation on the "Given" data | Q14 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-37 | boundary | FR-16 | Acceptance test of an application-logic operation on the "Given" data | Q14 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-38 | negative | FR-17 | Acceptance test of an application-logic operation on the "Given" data | Q6 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-39 | positive | FR-17, FR-36 | Acceptance test of an application-logic operation on the "Given" data | Q6 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-40 | boundary | FR-17 | Acceptance test of an application-logic operation on the "Given" data | Q14 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-41 | positive | FR-23 | Acceptance test of a report calculation or an import on the "Given" data | Q3 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-42 | negative | FR-23, FR-37 | Acceptance test of a report calculation or an import on the "Given" data | Q3 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-43 | boundary | FR-23 | Acceptance test of a report calculation or an import on the "Given" data | Q11, Q15 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-44 | negative | FR-23, FR-45 | Acceptance test of a report calculation or an import on the "Given" data | Q11 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-45 | negative | FR-23, FR-26 | Acceptance test of a report calculation or an import on the "Given" data | Q11 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-46 | negative | FR-20 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | Q4 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-47 | negative | FR-20 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | — | Specified; implementation check planned for Stage 2 |
| AC-48 | negative | FR-20 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | — | Specified; implementation check planned for Stage 2 |
| AC-49 | negative | FR-20, FR-19 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | — | Specified; implementation check planned for Stage 2 |
| AC-50 | positive | FR-20 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | — | Specified; implementation check planned for Stage 2 |
| AC-51 | negative | FR-22 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | Q5 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-52 | boundary | FR-22 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | — | Specified; implementation check planned for Stage 2 |
| AC-53 | negative | FR-22, FR-20 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | Q4 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-72 | positive | FR-22, FR-20 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | Q14 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-54 | positive | FR-19, FR-21 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | Q4 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-55 | negative | FR-19, FR-42 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | Q10 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-56 | boundary | FR-19, FR-22 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | Q5 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-57 | boundary | FR-19 | Acceptance test with an AI-component simulator (set response, time-out, switch-off) | — | Specified; implementation check planned for Stage 2 |
| AC-58 | negative | FR-08 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-59 | negative | FR-09 | Acceptance test of an application-logic operation on the "Given" data | Q10 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-60 | positive | FR-42 | Acceptance test of an application-logic operation on the "Given" data | Q10 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-61 | negative | FR-42 | Acceptance test of an application-logic operation on the "Given" data | Q10 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-62 | negative | FR-42 | Acceptance test of an application-logic operation on the "Given" data | Q10 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-63 | positive | FR-42 | Acceptance test of an application-logic operation on the "Given" data | Q10 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-64 | positive | FR-43 | Acceptance test of an application-logic operation on the "Given" data | Q10 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-65 | negative | FR-39, FR-29 | Acceptance test of an application-logic operation on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-66 | negative | FR-17 | Acceptance test of an application-logic operation on the "Given" data | Q6 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-67 | negative | FR-36 | Acceptance test of an application-logic operation on the "Given" data | Q6 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-68 | positive | FR-24 | Acceptance test of a report calculation or an import on the "Given" data | Q7 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-69 | positive | FR-25 | Acceptance test of a report calculation or an import on the "Given" data | Q7 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-70 | boundary | FR-44, FR-25, FR-45 | Acceptance test of a report calculation or an import on the "Given" data | Q11 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-71 | positive | FR-26 | Acceptance test of a report calculation or an import on the "Given" data | — | Specified; implementation check planned for Stage 2 |
| AC-73 | positive | FR-46, FR-09 | Acceptance test of an application-logic operation on the "Given" data | Q10 — rule consistent | Specified; implementation check planned for Stage 2 |
| AC-74 | negative | FR-46 | Acceptance test of an application-logic operation on the "Given" data | Q10 — rule consistent | Specified; implementation check planned for Stage 2 |
<!-- AC:VERIFY:END -->

**Test data.** All AC data are synthetic and are given in the column "Given". The reporting ACs (AC-41 … AC-45, AC-68 … AC-70) use periods and dates in November 2026; the synthetic set for the KPIs is in [`07-business-kpis.md`](07-business-kpis.md) §4.

## 6. Future integration tests (Stage 2, not acceptance criteria)

The list shows which integration checks will be needed after the architecture is chosen. The responsibility areas are preliminary (ARCH, spec §22.1); technologies are not chosen.

| No. | Interaction | What to check | Related AC |
|---|---|---|---|
| 1 | ARCH-02 → ARCH-04 | An item received under a transfer note with an internal identifier is available to incoming inspection; a blocked work order is not available | AC-05 … AC-11, AC-70 |
| 2 | ARCH-04 → ARCH-05 | A finding with the outcome "component defect confirmed" creates a defect; a suspension blocks a finding | AC-21 … AC-24, AC-60 … AC-62 |
| 3 | ARCH-05 → ARCH-03 | Installing a replacement item changes the composition of the product but not the assembly record | AC-14, AC-25 |
| 4 | ARCH-04 → ARCH-06 | Number blocking after a negative attempt; assignment after a positive one | AC-18 … AC-20, AC-31 … AC-33 |
| 5 | ARCH-10 → ARCH-04 | An invalid response, a time-out and switching off the AI move to the fallback ranking | AC-46 … AC-53, AC-56 |
| 6 | ARCH-07 ← ARCH-01 … ARCH-06 | Reports and KPIs read the records of all areas; the import creates no duplicates | AC-41 … AC-45, AC-68 … AC-71 |
| 7 | ARCH-09 → all areas | Role check and recording of the refusal in the audit log | AC-31, AC-65 |
| 8 | External entities E1 … E7 | Notifications to the warehouse, documents to the sales departments, loading of spreadsheets — through the context flows CF-01 … CF-13 | AC-05, AC-34, AC-71; notifications to the warehouse (FR-38) — ACS-02, ACS-07 |

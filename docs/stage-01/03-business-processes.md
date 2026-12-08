# 03. Business-process models of the assembly workshop (DGM-01 … DGM-06)

> English translation of the Russian original, which is kept locally (D-76). The diagrams referred to here are the English versions; IDs and meaning are unchanged.

| Field | Value |
|---|---|
| Version | 0.3.2-draft (2026-12-08, final correction): DGM-03 — explicit check of work-order completion after the loop over the products (action 3.26, BR-25, D-71); wording of A-01 (D-72). 0.3.1-draft (2026-12-05, TASK 05): DGM-04 — actions 4.25, 4.26 (justification for a repeat test, FR-46, BR-21); UC-06 — FR-46. Version 0.3-draft (2026-12-04, TASK 04). Changes: §6 — suspension of diagnosis (4.22 … 4.24) and rule BR-21; §7, §8.4 — FR-42 … FR-45; §8.5 — balancing of the DFD with the context table CF-01 … CF-13; §8.6 — the cross-model correspondence is separated from the balancing |
| Status | **Draft for HG-01b.** Not reviewed by the student, not reviewed by the teacher |
| Source of truth | [`specs/001-stage-one/spec.md`](../../specs/001-stage-one/spec.md) 0.3.3-draft. If a model and the specification disagree, the specification is right and the model is corrected (CP-02) |
| Method and tools | [`04-modeling-methodology.md`](04-modeling-methodology.md) |
| Sources | [`diagrams/stage-01/source/`](../../diagrams/stage-01/source/) — PlantUML (`.puml`) and diagrams.net (`.drawio`) |
| Renders | [`diagrams/stage-01/rendered/`](../../diagrams/stage-01/rendered/) — SVG and PNG; the reference for viewing is PNG (see 04, §5) |
| Reproduction | `sh diagrams/stage-01/render.sh` — locally, without external rendering servers (D-13, D-28) |
| Verification | `python3 validation/scripts/validate_hg01.py` — groups M (structure of the models), Q (executable model of the rules), Y (synchronisation of FRs/NFRs) |

**Labels.** SOURCE_CONFIRMED — confirmed by the case (SRC-02, statements C-xx); DESIGN_DECISION — design decision; ASSUMPTION — assumption A-xx; OPEN_QUESTION — question OQ-xx.

## 1. Content of the model package

| ID | Title | Notation | State | Source | Render | Processes |
|---|---|---|---|---|---|---|
| DGM-01 | Production of computers in the assembly workshop — context diagram A-0 | IDEF0 (R 50.1.028-2001) | AS-IS | [`DGM-01-idef0-a-0-as-is.drawio`](../../diagrams/stage-01/source/DGM-01-idef0-a-0-as-is.drawio) | [PNG](../../diagrams/stage-01/rendered/DGM-01.png), [SVG](../../diagrams/stage-01/rendered/DGM-01.svg) | BP-00 … BP-09 |
| DGM-02 | Production of computers in the assembly workshop — decomposition A0 | IDEF0 | AS-IS | [`DGM-02-idef0-a0-as-is.drawio`](../../diagrams/stage-01/source/DGM-02-idef0-a0-as-is.drawio) | [PNG](../../diagrams/stage-01/rendered/DGM-02.png), [SVG](../../diagrams/stage-01/rendered/DGM-02.svg) | BP-01 … BP-09 |
| DGM-03 | Main process of computer production | UML 2.5 Activity | TO-BE | [`DGM-03-activity-main-to-be.puml`](../../diagrams/stage-01/source/DGM-03-activity-main-to-be.puml) | [PNG](../../diagrams/stage-01/rendered/DGM-03.png), [SVG](../../diagrams/stage-01/rendered/DGM-03.svg) | BP-00 … BP-08 |
| DGM-04 | Diagnosis, component replacement and repeat test (subprocess) | UML 2.5 Activity | TO-BE | [`DGM-04-activity-diagnostics-to-be.puml`](../../diagrams/stage-01/source/DGM-04-activity-diagnostics-to-be.puml) | [PNG](../../diagrams/stage-01/rendered/DGM-04.png), [SVG](../../diagrams/stage-01/rendered/DGM-04.svg) | BP-05, BP-04 |
| DGM-05 | Use cases of the "Assembly Workshop" ICS | UML 2.5 Use Case | TO-BE | [`DGM-05-use-case-to-be.puml`](../../diagrams/stage-01/source/DGM-05-use-case-to-be.puml) | [PNG](../../diagrams/stage-01/rendered/DGM-05.png), [SVG](../../diagrams/stage-01/rendered/DGM-05.svg) | BP-01 … BP-10 |
| DGM-06 | Data flows of the "Assembly Workshop" ICS — DFD level 1 | DFD, Gane–Sarson notation | TO-BE | [`DGM-06-dfd-level1-to-be.drawio`](../../diagrams/stage-01/source/DGM-06-dfd-level1-to-be.drawio) | [PNG](../../diagrams/stage-01/rendered/DGM-06.png), [SVG](../../diagrams/stage-01/rendered/DGM-06.svg) | BP-01 … BP-09 |

**Differences from the plan of HG-00 v0.2 (§ "Diagram package")** — DESIGN_DECISION:
- DGM-03: the warehouse and the sales departments are not given their own partitions (swimlanes). They are external departments, not performers of the workshop process. Their participation is shown by the foreman's actions (3.11, 3.12, 3.19, 3.20) and by notifications of the ICS (3.7).
- DGM-04: instead of a "certificate of transfer to the rejects department" there is an electronic transfer record (D-22: documents not named in the case were retired).
- DGM-05: the AI assistant and the managers of the sales departments are not user actors (D-25); the departments are shown as secondary actors with the stereotype "department".
- DGM-07 (conditional, ARIS eEPC) was not built: its condition (ARIS Express available or required by the teacher, OQ-20) did not occur.

## 2. How the models are connected

The AS-IS models (DGM-01, DGM-02) describe how the workshop works **today**, without the system being designed. They set the boundary of automation. The TO-BE models describe the work **with the ICS**: DGM-03 and DGM-04 — behaviour (the order of actions and decisions), DGM-05 — the functions of the system for its users, DGM-06 — data (what the system receives, stores and outputs).

| DGM-02 function | Spec process | DGM-03 / DGM-04 actions | DGM-06 process | DGM-05 use cases |
|---|---|---|---|---|
| A1 Receive components and check them against the order and the transfer note | BP-01 | 3.1 … 3.8 | 1 | UC-01, UC-02 |
| A2 Perform incoming inspection of components | BP-02 | 3.9 … 3.13 | 2 | UC-03, UC-09 |
| A3 Assemble the computer | BP-03 | 3.14 | 3 | UC-04 |
| A4 Test the computer and eliminate the fault | BP-04, BP-05 | 3.15, 3.16; 4.1 … 4.26 | 4 | UC-05 … UC-09 |
| A5 Assign a serial number, hand over the computer, issue the warranty card | BP-06 … BP-08 | 3.17 … 3.26 | 5 | UC-10 … UC-12 |
| A6 Produce analytical reports | BP-09 | — (reporting is not part of the product flow) | 6 | UC-13 … UC-17 |
| — (absent in AS-IS) | BP-10 (supporting) | — | not shown at level 1 | UC-19 |
| — | viewing the history (FR-18) | — | reading D1, D3, D4 | UC-18 |

## 3. DGM-01. Context diagram A-0 (IDEF0, AS-IS)

**Identification.** DGM-01 · "Production of computers in the assembly workshop — context diagram A-0" · IDEF0 · AS-IS · node A-0 · `.drawio` source, PNG/SVG render (§1).

**Purpose and viewpoint** (stated on the diagram). The purpose is to show what the assembly workshop receives, what controls it, what it produces and which resources it uses today, in order to define the boundary of automation. The viewpoint is the foreman of the assembly workshop. The mechanisms are only resources confirmed by the case (M1 C-18, M4 C-14) and assumed ones (M2 A-02, M3 A-15). The company's existing IT systems are not known (OQ-10) and are therefore not shown; this is not a statement that they do not exist. The ICS being designed belongs to TO-BE and is not part of AS-IS (A-01).

**Description.** The workshop is represented by one function A0 "Produce (assemble) computers in the assembly workshop". ICOM arrows:

| Code | Role | Class | Arrow | Basis |
|---|---|---|---|---|
| I1 | Input | [P] | Components from the warehouse | C-03 — SOURCE_CONFIRMED |
| I2 | Input | [I] | Note on the transfer of components to the assembly workshop | C-07 — SOURCE_CONFIRMED |
| C1 | Control | [I] | Order for assembly (PT-01) / production job (PT-02) | C-02, C-07; form of the job — A-03 |
| C2 | Control | [I] | Bills of materials of the standard models (PT-02) | C-02; A-03 |
| C3 | Control | [I] | Methods of incoming and final testing | C-05; content not given (C-19) |
| C4 | Control | [I] | Rules for numbering products and issuing warranties | C-11, C-13; A-09, A-10 |
| C5 | Control | [I] | Management requests for reports per period | C-15 … C-17; A-16 |
| O1 | Output | [P] | Computers with serial numbers (to the sales departments) | C-11, C-12 — SOURCE_CONFIRMED |
| O2 | Output | [I] | Order form with serial numbers | C-11 — SOURCE_CONFIRMED |
| O3 | Output | [I] | Warranty cards | C-13 — SOURCE_CONFIRMED |
| O4 | Output | [P] | Faulty components (to the rejects department) | C-10 — SOURCE_CONFIRMED |
| O5 | Output | [I] | Analytical reports RPT-01 … RPT-03 | C-15 … C-17 — SOURCE_CONFIRMED |
| M1 | Mechanism | [M] | Assemblers | C-18 — SOURCE_CONFIRMED |
| M2 | Mechanism | [M] | Workshop foreman, inspector-testers | A-02 — ASSUMPTION |
| M3 | Mechanism | [M] | Test equipment | A-15 — ASSUMPTION |
| M4 | Mechanism | [M] | Spreadsheets with operational information | C-14 — SOURCE_CONFIRMED |

**Physical and information arrows.** IDEF0 does not distinguish them graphically. To avoid mixing components and documents, the project uses a convention (DESIGN_DECISION): the mark [P] and a thick line — a physical object; [I] and a thin line — information or a document; [M] — a mechanism resource. The convention is stated in the diagram legend as a convention of the project, not as an element of R 50.1.028-2001. Control arrows are always information arrows.

**Link to the requirements.** BP-00 … BP-09; UR-01 … UR-12; through the ICOM map (§8.6) — FR-01, FR-02, FR-03, FR-13, FR-15, FR-17, FR-23 … FR-26, FR-28, FR-30.

**Assumptions.** A-01 (the existing information systems of the company and the workshop are not known and are not represented in the models; their absence is not assumed), A-02 (roles beyond the assembler), A-03 (form of the PT-02 job), A-09, A-10, A-15, A-16. The warehouse, the rejects department and the sales departments are sources and recipients of arrows outside the A-0 boundary (C-06).

**Verification.**
- Structural (validator, group M1): one function A0; it has a control and an output; the ICOM codes match the roles; control arrows are only [I]; the [P]/[I] mark of every arrow matches its class; the purpose and the viewpoint are stated — **PASS** (run result in `validation/TASK-03-review-package.md` §8).
- Visual (the agent inspected the PNG, 2026-12-04): after a correction (the M4 label overlapped the legend — the legend was moved) no labels overlap. No inspection by a human has taken place.

## 4. DGM-02. Decomposition A0 (IDEF0, AS-IS)

**Identification.** DGM-02 · "Production of computers in the assembly workshop — decomposition A0" · IDEF0 · AS-IS · node A0, parent — DGM-01.

**Functions** (ordered by dominance; IDEF0 does not define a sequence in time):

| Box | Function | BP | Control | Input | Output | Mechanism |
|---|---|---|---|---|---|---|
| A1 | Receive components and check them against the order and the transfer note | BP-01 | C1 | I1, I2 | Accepted components [P] → A2 | M2 |
| A2 | Perform incoming inspection of components | BP-02 | C3 | Accepted components | Inspected components [P] → A3; for replacement [P] → A4; information on incoming defects [I] → A6; rejected components [P] → O4 | M2, M3 |
| A3 | Assemble the computer | BP-03 | C1, C2 | Inspected components | Assembled computer [P] → A4; assembly information (assembler, date) [I] → A6 | M1 |
| A4 | Test the computer and eliminate the fault | BP-04, BP-05 | C3 | Assembled computer; inspected components for replacement | Computer that passed the test [P] → A5; tests, replacements [I] → A6; O4 | M1, M2, M3 |
| A5 | Assign a serial number, hand over the computer, issue the warranty card | BP-06 … BP-08 | C1, C4 | Computer that passed the test | O1, O2, O3 | M2 |
| A6 | Produce analytical reports | BP-09 | C5 | Operational production information [I] | O5 | M2, M4 |

**Design decisions reflected in the model** (DESIGN_DECISION, submitted for review — `validation/TASK-03-review-package.md` §11):
1. **The order / job (C1) is a control, not an input.** The order is not transformed by the function; it defines what to assemble and for whom — this is how it was shown in HG-00 v0.2. The branches of C1 to A3 and A5 keep the code of the parent arrow.
2. **AS-IS has no information output "requests to the warehouse about replacement and discrepancy".** The case does not describe such an output; how a replacement is obtained and what happens on a discrepancy are assumptions A-07 and A-20. In TO-BE this flow appears as electronic notifications to the warehouse (FR-38; flows F06, F14, F28 of DGM-06).
3. **Testing and fault elimination are combined in A4.** In AS-IS they are one loop of the same performers (C-10: "as part of testing"). The loop is shown in detail in the TO-BE model DGM-04.
4. **Incoming inspection (A2) is a separate function before assembly.** The case names it as a function of the workshop (C-05) but does not give its place in the flow; the place is A-06.
5. The [P]/[I] classes follow the same project convention as in DGM-01.

**Link to the requirements.** BP-01 … BP-09; boxes A1 … A6 are referenced in the FRs through the table "FR → model elements" (`05-functional-requirements.md` §3).

**Assumptions.** A-02, A-06, A-07, A-15, A-20, A-21 (a component rejected at incoming inspection goes to the rejects department: branch A2 → O4).

**Verification.**
- Structural (M2): 6 boxes A1 … A6; the boxes are arranged in a staircase of dominance; every box has a control and an output; the boundary arrows of DGM-02 match the arrows of DGM-01 by code, role and class (ICOM balancing); every boundary arrow reaches a box; internal arrows are marked [P]/[I]; the AS-IS diagrams contain no AI and no designed system — **PASS**.
- Visual (agent, 2026-12-04): about 30 crossings are shown as arcs (`jumpStyle=arc`); fragments were inspected at magnification; no labels overlap. The diagram is dense — a consequence of six boxes and 34 arrows. No inspection by a human has taken place.

## 5. DGM-03. Main process (UML Activity, TO-BE)

**Identification.** DGM-03 · "Main process of computer production" · UML 2.5 Activity (PlantUML) · TO-BE.

**Partitions (swimlanes).** Workshop foreman (ACT-03), AW ICS (the system), Inspector-tester (ACT-02), Assembler (ACT-01).

**Actions:**

| No. | Partition | Action | BP | FR |
|---|---|---|---|---|
| 3.1 | Workshop foreman | Receive the work order | BP-01 | FR-01, FR-02 |
| 3.2 | Workshop foreman | Register the sales department's order (configuration, N computers, recipient department) — branch PT-01 | BP-01 | FR-01 |
| 3.3 | Workshop foreman | Register the production job (model, bill-of-materials version, N computers) — branch PT-02 | BP-01 | FR-02 |
| 3.4 | AW ICS | Create N products with internal identifiers (status "Created — awaiting assembly") | BP-01 | FR-31 |
| 3.5 | Workshop foreman | Receive the components and register the transfer note | BP-01 | FR-03 |
| 3.6 | AW ICS | Check the work order, the transfer note and the actual components | BP-01 | FR-04 |
| 3.7 | AW ICS | Block the work order, register the discrepancy, notify the warehouse; after resolution, accept the missing components | BP-01 | FR-04, FR-38 |
| 3.8 | AW ICS | Work order "Checked — ready for incoming inspection" | BP-01 | FR-04 |
| 3.9 | Inspector-tester | Perform the incoming inspection of the item (loop over the items) | BP-02 | FR-05 |
| 3.10 | AW ICS | Register a defect of the "incoming inspection" stage (item, transfer note, work order; **without a product**) | BP-02 | FR-06 |
| 3.11 | Workshop foreman | Transfer the item to the rejects department and request a replacement from the warehouse | BP-02 | FR-13, FR-12, FR-38 |
| 3.12 | Workshop foreman | Receive the replacement item under a transfer note | BP-02 | FR-03 |
| 3.13 | AW ICS | Admit the item to assembly | BP-02, BP-03 | FR-08 |
| 3.14 | Assembler | Assemble the computer and register the completion of the primary assembly (loop over the N products) | BP-03 | FR-07, FR-08 |
| 3.15 | Inspector-tester | Perform the final test, record the attempt | BP-04 | FR-09 |
| 3.16 | Inspector-tester | Diagnose and eliminate the fault — call behaviour DGM-04 (it returns only after a positive repeat test; until then the product stays in one of the unfinished states of FR-43) | BP-05 | FR-10, FR-42, FR-43 |
| 3.17 | AW ICS | Generate a serial number (repeat on a collision) | BP-06 | FR-14 |
| 3.18 | AW ICS | Assign the number and enter it in the order form of the work order | BP-06 | FR-14, FR-15, FR-30 |
| 3.19 | Workshop foreman | Hand over the product to the manager of the retail sales department | BP-07 | FR-16 |
| 3.20 | Workshop foreman | Hand over the product to the manager of the wholesale and dealer department | BP-07 | FR-16 |
| 3.21 | AW ICS | Status "Handed over — awaiting warranty card" | BP-07 | FR-16, FR-41 |
| 3.22 | Workshop foreman | Issue the warranty card | BP-08 | FR-17, FR-30 |
| 3.23 | Workshop foreman | Add the mandatory data (loop while the data are incomplete) | BP-08 | FR-17 |
| 3.24 | AW ICS | Product status "Completed" | BP-08 | FR-36 |
| 3.25 | AW ICS | Work order "Fulfilled" — only after the check "Are all N products of the work order in the status "Completed"?" answers "yes" (BR-25) | BP-00 | FR-31 |
| 3.26 | AW ICS | Accept event "A product of the work order received the status "Completed"" — a wait while the check answers "no": the work order stays open, the unfinished products continue from where they stopped (resumed diagnosis or a received replacement in DGM-04, then 3.17 … 3.24); after the event the check is repeated (BR-25) | BP-00 | FR-31 |

**Control structures.** Decision "Production type?" (PT-01 / PT-02); loop of repeated reconciliation on a discrepancy (3.6 → 3.7); loop over the items of incoming inspection with a rejection branch; loop "for each of the N products" (3.14 … 3.24); decision "Result of the attempt?" with a call of DGM-04; loop checking the uniqueness of the number (3.17); decision "Recipient department per the work order?"; loop of incomplete warranty data (3.22 ↔ 3.23); after the loop over the products — a loop checking the fulfilment of the work order "Are all N products of the work order in the status "Completed"?" with accept event 3.26; only the "yes" branch leads to 3.25 (BR-25). The absence of products in the status "Created — awaiting assembly" does not by itself complete the work order.

**Key rules visible in the model.** A work order ≠ a computer: one work order creates N products (3.4, D-21, FR-31). A defect of incoming inspection is not linked to a product (3.10, BR-20). A negative test is not a defect: it sends the product to diagnosis (3.16, BR-16). The order "serial number → handover → "Handed over — awaiting warranty card" → warranty card → "Completed"" (3.17 → 3.24, C-11 … C-13, BR-18). Work order "Fulfilled" — only when all N products are "Completed" (3.26 → 3.25, BR-25).

**Notation limits in PlantUML** (details in 04, §6): the "call behaviour" symbol (the rake) is replaced by the text "call behaviour → DGM-04"; the loop over the N products is shown as a `while` loop, not as an expansion region; conditions are written as a question in the decision diamond.

**Assumptions.** A-03 (a common flow for PT-01 and PT-02), A-05, A-06, A-09, A-10, A-20, A-21, A-23.

**Verification.**
- Structural (M4a … M4e): the action numbers are unique; the order 3.17 → 3.18 → 3.19/3.20 → 3.21 → 3.22 → 3.24 is kept; 3.10 is "without a product"; 3.4 creates N products and there is a loop over the products; 3.16 calls DGM-04 — **PASS**. PlantUML renders without errors.
- Visual (agent): no overlaps. No inspection by a human has taken place.

## 6. DGM-04. Diagnosis, replacement and repeat test (UML Activity, TO-BE)

**Identification.** DGM-04 · "Diagnosis, component replacement and repeat test (subprocess)" · UML 2.5 Activity · TO-BE · called from action 3.16 of DGM-03 and returns control to 3.17.

**Partitions.** Inspector-tester (ACT-02); AI assistant (a component of the ICS, ACT-09); AW ICS — deterministic core; Workshop foreman (ACT-03); Assembler (ACT-01).

**Actions:**

| No. | Partition | Action | FR / rule |
|---|---|---|---|
| 4.1 | AI assistant | Produce a draft recommendation: ≤ 3 candidates from the configuration of the product with evidence, or a refusal | FR-19; AI-01 … AI-03 |
| 4.2 | AW ICS — core | Show the recommendation with evidence (a recommendation is not evidence of a defect) | FR-20; BR-17 |
| 4.3 | AW ICS — core | Reject the response, record it in the log; show the fallback ranking | FR-20, FR-22; AI-05, AI-07 |
| 4.4 | AW ICS — core | Show the fallback ranking (frequency of confirmed defects) — the path without AI | FR-22; AI-07 |
| 4.5 | Inspector-tester | Choose an item or a unit to check (from the list or another one) | FR-21; AI-06 |
| 4.6 | Inspector-tester | Physically check the item or the unit | FR-32; A-15 |
| 4.7 | Inspector-tester | Register a finding with evidence (description of the check) | FR-32; BR-17 |
| 4.8 | AW ICS — core | Register the confirmed defect (product, attempt, finding, item) | FR-11 |
| 4.9 | Workshop foreman | Register a replacement request | FR-12 |
| 4.10 | AW ICS — core | Notify the warehouse of the replacement request ("send signal") | FR-38 |
| 4.11 | AW ICS — core | Product status "Awaiting component replacement" | FR-12 |
| 4.12 | Workshop foreman | The replacement item has been received under a transfer note ("accept event") | FR-33 |
| 4.13 | AW ICS — core | Check the four conditions of BR-08 | FR-33; BR-08 |
| 4.14 | Workshop foreman | Reject the item, request another one from the warehouse | FR-33 |
| 4.15 | Assembler | Install the replacement item, remove the faulty one | A-23 |
| 4.16 | Workshop foreman | Register the installation (status "Awaiting repeat test") | FR-34 |
| 4.17 | Workshop foreman | Transfer the removed item to the rejects department and register the transfer | FR-13 |
| 4.18 | Assembler | Eliminate the assembly error | A-23 |
| 4.19 | Workshop foreman | Register the elimination (status "Awaiting repeat test") | FR-35 |
| 4.20 | Inspector-tester | Perform the repeat final test, record a new attempt | FR-09 |
| 4.21 | AW ICS — core | Status "Test passed — awaiting serial number" | FR-09; BR-06 |
| 4.22 | Inspector-tester | Suspend the diagnosis with a reason (status "Diagnosis suspended") — when the cause is not established and work cannot continue now (an additional check, equipment or a specialist is needed) | FR-42; BR-23 |
| 4.23 | Inspector-tester | The resumption condition is met ("accept event") | FR-42 |
| 4.24 | Inspector-tester | Resume the diagnosis (status "Under diagnosis") | FR-42 |
| 4.25 | Inspector-tester | Describe the action: an error of the test bench or of the method was corrected, or the result is unstable (a finding with evidence) | FR-32; FR-46 |
| 4.26 | Workshop foreman | Register the justification for a repeat test (status "Awaiting repeat test") | FR-46; BR-21 |

**The AI red line (CP-05, D-14, D-21).** The AI-assistant partition contains only action 4.1, the draft recommendation. The deterministic core validates the response (4.2/4.3). A human decides what to check (4.5). A confirmed defect (4.8) is registered only after a physical check (4.6) and a finding with evidence (4.7). When the AI is switched off or unavailable, the process takes branch 4.4 and runs in full (SC-05, NFR-12).

**Loops.** The inner diagnosis loop: the outcomes "suspicion not confirmed" or "cause not established" (insufficient evidence) return to the choice of a candidate (ACS-29). The loop of obtaining a replacement: an inadmissible item is rejected (4.14) until an admissible one is received (ACS-08, ACS-31, ACS-32). The outer repeat-test loop: a negative repeat attempt returns the product to diagnosis (ACS-36); in RPT-02 the product is counted once per period.

**Unfinished outcomes (TASK 04 §2.2, D-35).** The model does not force a repeat test without the cause being eliminated:

| Situation | What DGM-04 shows | Product state | FR / rule |
|---|---|---|---|
| Suspicion not confirmed | Return to the choice of a candidate (4.5) | "Under diagnosis" | FR-32; ACS-29 |
| Insufficient evidence, the check can continue | Return to the choice of a candidate (4.5) | "Under diagnosis" | FR-32 |
| Additional investigation, equipment or a specialist is needed | 4.22 → wait 4.23 → 4.24 | "Diagnosis suspended" with a reason | FR-42; BR-23; ACS-48, ACS-50, ACS-52 |
| The replacement part is not in the warehouse | 4.11; wait 4.12 (note on 4.12) | "Awaiting component replacement"; the product is in the list of FR-43 | FR-12, FR-43; ACS-51 |
| The replacement item failed the BR-08 check | 4.14 → 4.12 again | "Awaiting component replacement" | FR-33; ACS-08, ACS-31, ACS-32, ACS-47 |
| Repeated failure after a replacement or a correction | Outer loop: 4.20 → diagnosis again | "Under diagnosis" | FR-09, FR-10; ACS-36 |
| Manual diagnosis without AI | Branch 4.4 (fallback ranking) | Unchanged | FR-22; ACS-18, ACS-35 |
| The failure was caused by an error of the test bench or the method, or the result is unstable or inconclusive | 4.25 → 4.26 → 4.20 (proposed rule, A-26) | "Awaiting repeat test" with justification ENT-23 | FR-46; BR-21; ACS-55 |
| A second inconclusive result in a row | 4.26 is not allowed again: continue the diagnosis (4.5) or suspend it (4.22) | "Under diagnosis" | FR-46; BR-21; AC-74 |
| An attempt at a repeat test without a justification | Not provided for: 4.20 is reachable only after 4.16, 4.19 or 4.26 | — | BR-21; ACS-49 |

In the suspended state the system rejects a test attempt, a finding and a recommendation (BR-23); no functions beyond FR-42 and FR-43 are introduced.

**Display limitation.** PlantUML draws the diamond "Is the item admissible?" in the "Workshop foreman" partition — the partition of the action of the return branch (4.14). The check is performed by the core (4.13); the diamond only chooses the path by its result. This is stated in the notes and in 04, §6.

**Assumptions.** A-07 (the source of a working part is the warehouse), A-15, A-19 (the conditions of BR-08 — D-24, a proposal), A-23 (the physical replacement and the correction of an assembly error are performed by the assembler).

**Verification.**
- Structural (M4f … M4j): the AI partition contains only 4.1, with no recording actions; there is a manual path without AI; 4.8 follows 4.7 and lies in the core partition; there is a repeat-test loop; 4.13 contains all four conditions of BR-08 — **PASS**.
- The executable model of the rules (Q4, Q5, Q8, Q10) reproduces ACS-16, ACS-17, ACS-18, ACS-29, ACS-30, ACS-35, ACS-07, ACS-08, ACS-31, ACS-32, ACS-48 … ACS-52 — **PASS**.
- Changes of TASK 04 (agent, 2026-12-04): 4.22 … 4.24 and the notes on 4.12 and 4.20 were added; the render was inspected by the agent. No inspection by a human has taken place.
- Changes of TASK 05 (agent, 2026-12-05): the exit condition of the diagnosis loop was reworded ("Is further diagnosis needed?"); the choice of the justification for a repeat test is a chain of three branches (component defect / assembly error / error of the test bench or an inconclusive result); 4.25, 4.26 and a note were added; the render (PlantUML, 2026-12-05 00:58) was inspected by the agent at reduced size. No inspection by a human has taken place.
- Visual (agent): three defects of the first renders were corrected: (1) the short notation of signals `>`/`<` was not recognised by PlantUML 1.2026.10 (syntax error) — replaced by the stereotypes `<<sendSignal>>`/`<<acceptEvent>>`, which give the standard UML shapes; (2) the PNG was cut at 4096 px and the "Assembler" partition was lost — the limit was removed (`-DPLANTUML_LIMIT_SIZE=16384` in `render.sh`); (3) the return action 4.14 fell into the AI-assistant partition — it was moved to the foreman's partition. No overlaps. No inspection by a human has taken place.

## 7. DGM-05. Use cases (UML Use Case, TO-BE)

**Identification.** DGM-05 · "Use cases of the "Assembly Workshop" ICS" · UML 2.5 Use Case · TO-BE.

**Actors** (D-25):
- primary (users of the ICS): Assembler (ACT-01), Inspector-tester (ACT-02), Workshop foreman (ACT-03), Workshop / company management (ACT-11), System administrator (ACT-10);
- secondary, with the stereotype "department": Warehouse (ACT-04), Rejects department (ACT-05), Retail sales department (ACT-06), Wholesale and dealer department (ACT-07) — recipients of notifications and documents, not users of the ICS;
- "external data source": Spreadsheets (DOC-08, C-14).
- **Not actors:** the AI assistant (ACT-09) — an internal component of the ICS, used in UC-07; the customer (ACT-08) — outside the boundary, receives the product from the sales department.

**Use cases:**

| UC | Use case | Primary actor | Secondary actors | UR | FR | BP |
|---|---|---|---|---|---|---|
| UC-01 | Register a work order for assembly (N computers) | Workshop foreman | Retail sales department, wholesale and dealer department | UR-01 | FR-01, FR-02, FR-31 | BP-01 |
| UC-02 | Reconcile the work order with the transfer note and the actual components | Workshop foreman | Warehouse | UR-02 | FR-03, FR-04, FR-38, FR-44 | BP-01 |
| UC-03 | Register the incoming inspection of an item | Inspector-tester | — | UR-03 | FR-05, FR-06 | BP-02 |
| UC-04 | Register the primary assembly of a product | Assembler | — | UR-04 | FR-07, FR-08 | BP-03 |
| UC-05 | Register a final-test attempt | Inspector-tester | — | UR-05 | FR-09, FR-10 | BP-04 |
| UC-06 | Diagnose and register a finding (extension point: choice of candidates to check) | Inspector-tester | — | UR-06, UR-07 | FR-11, FR-21, FR-22, FR-32, FR-42, FR-43, FR-46 | BP-05 |
| UC-07 | Get a recommendation from the AI assistant — «extend» of UC-06 under the condition "AI is enabled and a recommendation is requested" | (through UC-06) Inspector-tester | — | UR-07 | FR-19, FR-20 | BP-05 |
| UC-08 | Eliminate a confirmed fault (replacement or correction of an assembly error) | Workshop foreman | Warehouse | UR-15, UR-06 | FR-12, FR-33, FR-34, FR-35, FR-38, FR-43 | BP-05 |
| UC-09 | Register a transfer to the rejects department | Workshop foreman | Rejects department | UR-15 | FR-13 | BP-02, BP-05 |
| UC-10 | Assign a serial number and fill in the order form | Workshop foreman | — | UR-08 | FR-14, FR-15, FR-30 | BP-06 |
| UC-11 | Register the handover of a product | Workshop foreman | Retail sales department, wholesale and dealer department | UR-09 | FR-16 | BP-07 |
| UC-12 | Issue the warranty card and close the product | Workshop foreman | Retail sales department, wholesale and dealer department | UR-10 | FR-17, FR-30, FR-36, FR-41 | BP-08 |
| UC-13 | Produce an analytical report (abstract) | Workshop foreman, Management | — | UR-11 | FR-23 … FR-25, FR-37 | BP-09 |
| UC-14 | "Number of computers assembled per period" — specialisation of UC-13 | (through UC-13) | — | UR-11 | FR-23, FR-37 | BP-09 |
| UC-15 | "Number of defective computers per period, by assembler" — specialisation of UC-13 | (through UC-13) | — | UR-11 | FR-24 | BP-09 |
| UC-16 | "List of the components that fail most often, per period" — specialisation of UC-13 | (through UC-13) | — | UR-11 | FR-25 | BP-09 |
| UC-17 | Import spreadsheet data | Workshop foreman | Spreadsheets | UR-12 | FR-26, FR-45 | BP-09 |
| UC-18 | View the history of a product | Workshop foreman | — | UR-14 | FR-18 | BP-04, BP-05 |
| UC-19 | Manage users, roles and master data | System administrator | — | UR-13 | FR-27 … FR-29, FR-39, FR-40 | BP-10 |

**Relationships.**
- «extend»: UC-07 → UC-06 with the condition "AI is enabled and a recommendation is requested" and the extension point "choice of candidates to check". The direction is correct: the extending use case (UC-07) is optional, and the base one (UC-06) runs without it — that is the manual path (ACS-35).
- Generalisation: UC-14 … UC-16 are specialisations of the abstract UC-13 (in italics), because the three reports share the order "choose a period → calculate → show".
- «include» is **not used** (DESIGN_DECISION). No mandatory behaviour is shared by two or more use cases as a separate user goal. The rights check (FR-39) and logging (FR-29) are cross-cutting properties of the system, not use cases; separating them through «include» would be functional decomposition, which the Use Case notation is not meant to show.

**Coverage.** All 15 URs are represented by use cases; all actors of spec §9, except the customer (outside the boundary) and the AI assistant (a component), are on the diagram.

**Verification.**
- Structural (M5): no actor represents the AI; UC-01 … UC-19 without gaps; the only «extend» is UC-07 → UC-06 with a condition, and the extension point is declared; every use case is reachable by a primary actor (directly, through «extend» or through generalisation); secondary actors have a stereotype; the table of this section matches the diagram — **PASS** (after this document was written; result — review package §8).
- Visual (agent): a long note whose connector crossed the associations was replaced by a legend. **Remaining defects:** the «extend» label partly lies on its dashed line; on the right, two associations cross. Readability is not affected. No inspection by a human has taken place.

## 8. DGM-06. Data-flow diagram, level 1 (DFD, TO-BE)

**Identification.** DGM-06 · "Data flows of the "Assembly Workshop" ICS — DFD level 1" · DFD, Gane–Sarson notation (D-23) · TO-BE.

**Notation** (legend on the diagram). A process is a rounded rectangle with a number in its header; a data store is an open rectangle with an ID (a double bar at the ID marks a duplicate); an external entity is a rectangle with a shadow (a slash in the corner marks a duplicate); an arrow is a named data flow. **Physical movements** (components, computers, faulty parts) **are not shown**: they are not data flows. The supporting process BP-10 (master data, roles, audit) is not shown at level 1.

### 8.1 Processes

| No. | Process | DGM-02 function | BP |
|---|---|---|---|
| 1 (P1) | Registration of work orders and check of deliveries | A1 | BP-01 |
| 2 (P2) | Recording of incoming inspection | A2 | BP-02 |
| 3 (P3) | Recording of primary assembly of products | A3 | BP-03 |
| 4 (P4) | Recording of tests, diagnosis and replacements (includes the AI component: draft recommendation only) | A4 | BP-04, BP-05 |
| 5 (P5) | Serial number, handover, warranty card | A5 | BP-06 … BP-08 |
| 6 (P6) | Import of spreadsheet data and production of reports | A6 | BP-09 |

### 8.2 Data stores

| Code | Data store | Information objects | Written by | Read by |
|---|---|---|---|---|
| D1 | Work orders and products (on the diagram — the main symbol and two duplicates) | ENT-01, ENT-02, ENT-09, ENT-22 | P1, P3, P4, P5 | P3, P4, P5, P6 |
| D2 | Components, transfer notes, master data | ENT-03 … ENT-08 | P1, P2, P3, P4 | P2, P3, P4 |
| D3 | Tests, findings, defects, replacements | ENT-10 … ENT-13, ENT-17, ENT-20, ENT-21 | P2, P4 | P4, P6 |
| D4 | Handovers and warranty cards | ENT-14, ENT-15 | P5 | P5 |
| D5 | Imported spreadsheet data | ENT-19 and the loaded rows | P6 | P6 |

ENT-16 (users and roles) and ENT-18 (audit log) belong to BP-10 and are not shown at level 1.

### 8.3 External entities

| Code | Entity | Actor / document | Duplicates on the diagram |
|---|---|---|---|
| E1 | Warehouse | ACT-04 | 1 |
| E2 | Rejects department | ACT-05 | — |
| E3 | Retail sales department | ACT-06 (as a department) | 1 |
| E4 | Wholesale and dealer department | ACT-07 (as a department) | 1 |
| E5 | Workshop staff (assembler, inspector-tester, workshop foreman) | ACT-01, ACT-02, ACT-03 | 4 |
| E6 | Workshop / company management | ACT-11 | 1 |
| E7 | Spreadsheets | DOC-08 | — |

### 8.4 Data flows

The table was generated from the `.drawio` source (the attributes `code`, `from`, `to` and the label), so the codes and directions match the diagram. Since TASK 04 the label of every flow on the diagram starts with its code Fnn.

| Code | From → to | Content of the flow (label on the diagram) | FR |
|---|---|---|---|
| F01 | E3 → P1 | Assembly order (PT-01) | FR-01 |
| F02 | E4 → P1 | Assembly order (PT-01) | FR-01 |
| F03 | E6 → P1 | Production job (PT-02) | FR-02 |
| F04 | E1 → P1 | Transfer note data | FR-03 |
| F05 | E5 → P1 | Check results | FR-04 |
| F06 | P1 → E1 | Discrepancy notification | FR-04, FR-38 |
| F07 | P1 → D1 | Work order and N products | FR-01, FR-02, FR-31 |
| F08 | P1 → D2 | Transfer note and received items | FR-03, FR-44 |
| F09 | D2 → P2 | Received items | FR-05 |
| F10 | E5 → P2 | Incoming inspection result | FR-05 |
| F11 | P2 → D2 | Item status | FR-06 |
| F12 | P2 → D3 | Incoming inspection defect (no product); record of the transfer to the rejects department | FR-06, FR-13 |
| F13 | P2 → E2 | Data on the transfer to the rejects department | FR-13 |
| F14 | P2 → E1 | Replacement request | FR-12, FR-38 |
| F15 | D2 → P3 | Admitted items | FR-08 |
| F16 | P3 → D2 | Assignment of items to the product | FR-07, FR-08 |
| F17 | E5 → P3 | Primary assembly data | FR-07 |
| F18 | D1 → P3 | Product for assembly | FR-07 |
| F19 | P3 → D1 | Primary assembly record, status | FR-07 |
| F20 | E5 → P4 | Test attempt, finding, evidence, decision, suspension | FR-09, FR-21, FR-32, FR-35, FR-42 |
| F21 | P4 → E5 | Recommendation, candidates; products under diagnosis | FR-19, FR-20, FR-22, FR-43 |
| F22 | D1 → P4 | Product and its composition | FR-09, FR-19, FR-43 |
| F23 | P4 → D1 | Product status | FR-10, FR-34, FR-35, FR-42 |
| F24 | D2 → P4 | Item data for replacement | FR-33 |
| F25 | P4 → D2 | Item status (installed / removed) | FR-34 |
| F26 | D3 → P4 | History of tests and findings | FR-18, FR-22, FR-43 |
| F27 | P4 → D3 | Attempts, findings, defects, replacements, transfers to the rejects department | FR-09, FR-11, FR-12, FR-13, FR-32 … FR-35 |
| F28 | P4 → E1 | Replacement request | FR-12, FR-38 |
| F29 | E1 → P4 | Transfer note for the replacement item | FR-33 |
| F30 | P4 → E2 | Data on the transfer to the rejects department | FR-13 |
| F31 | E5 → P5 | Handover and warranty card data | FR-16, FR-17 |
| F32 | D1 → P5 | Product that passed the test | FR-14 |
| F33 | P5 → D1 | Serial number, status | FR-14, FR-15, FR-36 |
| F34 | P5 → D4 | Handover record; warranty card | FR-16, FR-17 |
| F35 | D4 → P5 | Handover data | FR-17, FR-36, FR-41 |
| F36 | P5 → E3 | Product documents: order form with serial numbers, handover data, warranty card | FR-15, FR-30 |
| F37 | P5 → E4 | Order form with serial numbers, handover data, warranty card (as F36) | FR-15, FR-30 |
| F38 | E7 → P6 | Spreadsheet data (by template) | FR-26, FR-45 |
| F39 | P6 → D5 | Reconciled imported data | FR-26, FR-45 |
| F40 | D5 → P6 | Data for the report | FR-23 … FR-25 |
| F41 | D1 → P6 | Assembly and product data | FR-23, FR-24, FR-37 |
| F42 | D3 → P6 | Attempt and defect data | FR-24, FR-25 |
| F43 | E6 → P6 | Request for a report per period | FR-23 … FR-25 |
| F44 | P6 → E6 | RPT-01: number of computers assembled per period | FR-23, FR-37 |
| F45 | P6 → E6 | RPT-02: number of defective computers by assembler | FR-24 |
| F46 | P6 → E6 | RPT-03: components that fail most often | FR-25 |

### 8.5 Balancing of the level-1 DFD with the context (D-23, D-42)

**What is balanced.** Balancing is a DFD rule: the flows that a higher-level process exchanges with external entities must match the external flows of its decomposition. A separate context DFD (level 0) was not drawn; the context of the ICS is given by the **table of context flows CF-01 … CF-13** (one row is one flow between the ICS as a single process and one external entity in one direction). Every external flow of level 1 is assigned to exactly one context flow; there are no other external flows at level 1. The validator (M3h) checks the column "Level-1 flows" against diagram DGM-06 by entity and direction.

<!-- BOUNDARY:BEGIN -->
| CF | External entity | Direction | Context flow (level 0) | Level-1 flows |
|---|---|---|---|---|
| CF-01 | E1 Warehouse | into the ICS | Data on the transfer of components (transfer note data) | F04, F29 |
| CF-02 | E1 Warehouse | out of the ICS | Notifications to the warehouse: discrepancies, replacement requests | F06, F14, F28 |
| CF-03 | E2 Rejects department | out of the ICS | Data on the transfer of faulty components | F13, F30 |
| CF-04 | E3 Retail sales department | into the ICS | Assembly orders | F01 |
| CF-05 | E3 Retail sales department | out of the ICS | Product documents (order form, handover data, warranty card) | F36 |
| CF-06 | E4 Wholesale and dealer department | into the ICS | Assembly orders | F02 |
| CF-07 | E4 Wholesale and dealer department | out of the ICS | Product documents (order form, handover data, warranty card) | F37 |
| CF-08 | E5 Workshop staff | into the ICS | Records of workshop operations (reconciliation, incoming inspection, assembly, attempts, findings, suspensions, handover, warranty) | F05, F10, F17, F20, F31 |
| CF-09 | E5 Workshop staff | out of the ICS | Recommendations, candidates to check; list of unfinished products | F21 |
| CF-10 | E6 Workshop / company management | into the ICS | Production jobs (PT-02) | F03 |
| CF-11 | E6 Workshop / company management | into the ICS | Requests for reports per period | F43 |
| CF-12 | E6 Workshop / company management | out of the ICS | Reports RPT-01 … RPT-03 | F44, F45, F46 |
| CF-13 | E7 Spreadsheets | into the ICS | Spreadsheet data by template | F38 |
<!-- BOUNDARY:END -->

**Result of the balancing.** 13 context flows; all 23 external flows of level 1 are distributed among them without repeats or gaps; there are no level-1 external flows outside the context. Internal flows (process — data store) do not take part in the balancing. The context flows new in TO-BE are CF-02 (notifications to the warehouse, D-22, FR-38) and CF-09 (recommendations, D-14; list of unfinished products, FR-43).

### 8.6 Cross-model correspondence AS-IS → TO-BE (not balancing)

IDEF0 arrows (DGM-01) **are not** DFD data flows: an IDEF0 arrow can be physical ([P]), a mechanism ([M]) or a control, while a DFD shows only data. Therefore the table below is not balancing but a **mapping between the models**: for every A-0 arrow it shows how its content is reflected in TO-BE (a DFD flow, a rule, master data or "stays outside the ICS"). The validator (M3i) checks only that the list of arrows is complete.

<!-- ICOMMAP:BEGIN -->
| ICOM | DGM-01 arrow | Class | Reflection in TO-BE |
|---|---|---|---|
| I1 | Components from the warehouse | [P] | Physical flow — not shown on the DFD. Its information side is F04, F29 (transfer note data) |
| I2 | Note on the transfer of components to the assembly workshop | [I] | F04 (E1 → P1), F29 (E1 → P4); FR-03, FR-33 |
| C1 | Order for assembly / production job | [I] | F01, F02 (E3, E4 → P1), F03 (E6 → P1); FR-01, FR-02 |
| C2 | Bills of materials of the standard models | [I] | Master data in D2 (ENT-04), entered in BP-10 (FR-28); not shown at level 1 |
| C3 | Methods of incoming and final testing | [I] | Stay outside the ICS: the methods are applied by the staff (A-15); the results arrive through flows F10, F20 |
| C4 | Rules for numbering products and issuing warranties | [I] | Become system rules BR-07, BR-11 and master data (FR-28); OQ-06, OQ-07; no external flow |
| C5 | Management requests for reports per period | [I] | F43 (E6 → P6) |
| O1 | Computers with serial numbers | [P] | Physical flow — not shown. Information side — the handover record (F34 → D4) and documents F36, F37 |
| O2 | Order form with serial numbers | [I] | F36, F37; FR-15, FR-30 |
| O3 | Warranty cards | [I] | F36, F37; FR-17, FR-30 |
| O4 | Faulty components (to the rejects department) | [P] | Physical flow — not shown. Information side — F13, F30 (transfer data); FR-13 |
| O5 | Analytical reports RPT-01 … RPT-03 | [I] | F44, F45, F46; FR-23 … FR-25 |
| M1 | Assemblers | [M] | Part of E5: F17 (primary assembly data) |
| M2 | Workshop foreman, inspector-testers | [M] | Part of E5: F05, F10, F20, F31; they receive F21 |
| M3 | Test equipment | [M] | Stays outside the ICS (A-15); the inspector enters the test results (F10, F20) |
| M4 | Spreadsheets | [M] | E7: F38; FR-26 |
<!-- ICOMMAP:END -->

**Result of the mapping.** All 16 arrows of A-0 are reflected in TO-BE. The physical arrows I1, O1, O4 are not carried over to the DFD — only their information side is.

**Verification.**
- Structural (M3a … M3i): 46 flows with unique codes and names; every flow touches a process (no "entity — entity", "entity — data store" or "data store — data store" flows); every data store is both written and read; every process has an input and an output; there are no physical flows; every duplicate has a main symbol; balancing with CF-01 … CF-13 (M3h) and completeness of the cross-model mapping (M3i) — **PASS** (run result in `validation/TASK-04-review-package.md` §7).
- Corrections after the check of 2026-12-04: (1) all five symbols of entity E5 were marked as duplicates — the E5 next to process 4 was made the main symbol (found by check M3g); (2) the record of the transfer to the rejects department (ENT-13) did not reach any data store — the labels of F12 and F27 were extended with "record of the transfer to the rejects department" (found while checking the flows against FR-13).
- Visual (agent): after the labels of F01, F02, F05, F17 (they overlapped the processes), F26, F30, F31, F34, F36, F43 were corrected, there are no overlaps; the changed fragments (E5, F12, F27) were inspected at magnification. TASK 04: the codes Fnn were added to the labels; the labels of F01, F03, F04, F21, F28, F29, F32, F38 were split into two lines or moved so that they do not cross shapes and lines; the fragments were inspected by the agent. No inspection by a human has taken place.

## 9. Summary of the model checks

| Model | Structural check (validator) | Executable model of the rules | Visual check | Inspection by a human |
|---|---|---|---|---|
| DGM-01 | M0, M1 | — | agent, no overlaps | not done |
| DGM-02 | M0, M2 | — | agent, no overlaps; high density | not done |
| DGM-03 | M0, M4a … M4e | Q1 … Q3, Q6 | agent, no overlaps | not done |
| DGM-04 | M0, M4f … M4j | Q4, Q5, Q8, Q10 | agent, no overlaps | not done |
| DGM-05 | M0, M5 | — | agent; two minor defects (§7) | not done |
| DGM-06 | M0, M3 | Q7, Q11 (reports, import) | agent, no overlaps | not done |

The results of the last validator run are given in `validation/TASK-04-review-package.md` §7 (the TASK 03 run — in `validation/TASK-03-review-package.md` §8). "Visual check by the agent" means that the AI agent viewed the whole PNG render and fragments at magnification. This does not replace a review by the student.

## 10. Assumptions and questions the models rely on

| ID | Where it appears | What changes with a different answer |
|---|---|---|
| A-03, OQ-12 | DGM-03: a common flow for PT-01 and PT-02 | Separate branches or processes for serial production |
| A-06, OQ-03 | DGM-02 A2; DGM-03 3.9 … 3.13 | The place of incoming inspection in the flow |
| A-07, A-19, OQ-04 | DGM-04 4.9 … 4.14; BR-08 | The source and the rules of an admissible replacement |
| A-10, OQ-07 | DGM-03 3.21 … 3.24 | The performer and the content of the warranty card |
| A-15 | DGM-01 M3; DGM-04 4.6 | If the test equipment outputs data — a new external DFD flow |
| A-18, OQ-26 | DGM-06 F41 … F46; Q3, Q7, Q11 | The counting rules of RPT-01 … RPT-03 (spec §14.1) |
| A-24, OQ-06 | DGM-06 F08; FR-44 | Identification of items without a manufacturer's serial number |
| A-25, OQ-08 | DGM-06 F38, F39; FR-45 | Keys for reconciliation and deduplication of the import |
| A-20, OQ-09 | DGM-03 3.6 … 3.8 | Actions on a discrepancy |
| A-21, OQ-14 | DGM-02 A2 → O4; DGM-03 3.11 | What happens to a component rejected at incoming inspection |
| A-23, OQ-23 | DGM-04 4.15, 4.18 | The performer of the physical replacement |
| OQ-20 | The whole package | Whether the set of notations and tools is acceptable (D-13) |

# 05. Functional architecture

> **Status: PRELIMINARY PROPOSAL (TASK 07, corrected in TASK 08).** TG-S1 has not been passed. The functional components below are a design proposal derived from the approved Stage 1 baseline (spec 0.3.2, ARCH-01 … ARCH-10). The prototype implements the part marked in the column "Proto." (TASK 08C, TASK 09); the rest is design.

Statement labels: **[SC]** SOURCE_CONFIRMED, **[DD]** DESIGN_DECISION, **[AS]** ASSUMPTION, **[OQ]** OPEN_QUESTION.

Diagram: **S2-DGM-03** functional architecture ([source](../../diagrams/stage-02/source/S2-DGM-03-functional-architecture.puml), [PNG](../../diagrams/stage-02/rendered/S2-DGM-03-functional-architecture.png)).

## 1. From responsibility areas to components

[SC] SRC-01 p. 2 asks for the functional architecture of the system in Stage 2. [SC] Spec 001 §22.1 defines ten preliminary responsibility areas ARCH-01 … ARCH-10, each with its FRs and business processes. [DD] TASK 07 turns them into **14 functional components** FC-01 … FC-14, using three rules:

1. **One FR, one owner.** Every FR-01 … FR-46 belongs to exactly one FC. The validator checks this by count (group T).
2. **Split an area only where the data owner or the trust level differs.** ARCH-04 is split into incoming inspection (FC-03), final testing and the diagnosis case (FC-05) and the fallback ranking (FC-06), because they own different records and FC-06 must keep working when the AI is off. ARCH-10 is split into the deterministic gateway (FC-12), the agent harness (FC-13) and the MCP data server (FC-14), because they sit on different sides of a trust boundary.
3. **The deterministic core owns every business record.** The AI subsystem (FC-13, FC-14) owns only its own logs and reads a per-request snapshot of three views that FC-12 builds (TC-08). It has no database connection and cannot write any business record.

## 2. Component catalogue

"Owned data" lists the tables of [`schemas/logical-model.sql`](../../schemas/logical-model.sql) that only this component writes. "Proto." is the scope of the educational prototype (yes / partial / no, spec 002 §4.2).

| FC | Name | ARCH | Responsibility | BP | FR | Owned data | Proto. |
|---|---|---|---|---|---|---|---|
| FC-01 | Work orders and products | ARCH-01 | Register PT-01 orders and PT-02 production jobs, create N products, show a product's history | BP-01 | FR-01, FR-02, FR-18, FR-31 | `work_order`, `order_config_line`, `product` | partial |
| FC-02 | Receiving and reconciliation | ARCH-02 | Transfer notes, internal item identifiers, reconciliation with the order, discrepancies, warehouse notifications | BP-01, BP-05 | FR-03, FR-04, FR-38, FR-44 | `transfer_note`, `transfer_note_line`, `component_item`, `reconciliation_discrepancy`, `warehouse_notification` | partial |
| FC-03 | Incoming inspection | ARCH-04 | Record the inspection result of each item; an incoming defect without a product | BP-02 | FR-05, FR-06 | `incoming_inspection` | no |
| FC-04 | Assembly recording | ARCH-03 | Admit only checked, free items; record the primary assembly and the composition | BP-03 | FR-07, FR-08 | `assembly_record`, `product_composition` | partial |
| FC-05 | Final testing and diagnosis case | ARCH-04 | Test attempts, "Under diagnosis", findings, suspension and resumption, retest justification, list of open cases | BP-04, BP-05 | FR-09, FR-10, FR-32, FR-42, FR-43, FR-46 | `final_test_attempt`, `diagnostic_finding`, `diagnosis_suspension`, `retest_justification` | yes |
| FC-06 | Fallback ranking | ARCH-04 | Deterministic ranking of the installed items by the frequency of confirmed defects for the same result code | BP-05 | FR-22 | none (reads `v_mcp_final_defect_facts` and the composition) | yes |
| FC-07 | Defects and replacements | ARCH-05 | Confirmed defects, replacement requests, the four BR-08 checks, installation, assembly-error correction, transfer to the rejects department | BP-02, BP-05 | FR-11, FR-12, FR-13, FR-33, FR-34, FR-35 | `confirmed_defect`, `replacement`, `replacement_receipt_check`, `rejects_transfer`, `assembly_error_correction` | partial |
| FC-08 | Serial number, handover, warranty | ARCH-06 | Serial number after a passed test, order form, handover to a sales department, warranty card, completion, printable forms | BP-06, BP-07, BP-08 | FR-14, FR-15, FR-16, FR-17, FR-30, FR-36, FR-41 | `handover`, `warranty_card`; `product.serial_number` through FC-01 | no |
| FC-09 | Import, reports and KPIs | ARCH-07 | Spreadsheet import by template, duplicate exclusion, RPT-01 … RPT-03, additional indicators, KPI-01 … KPI-09 | BP-09 | FR-23, FR-24, FR-25, FR-26, FR-37, FR-45 | `import_batch`, `import_row`; queries in `schemas/report-kpi-queries.sql` | no |
| FC-10 | Master data | ARCH-08 | MD-01 … MD-04, MD-06: nomenclature with golden record, BOM versions with substitutes, result codes, departments, parameters | BP-10 | FR-28 | `department`, `item_type`, `item_type_xref`, `computer_model`, `bom_version`, `bom_line`, `bom_substitute`, `test_result_code`, `system_parameter` | partial |
| FC-11 | Identity, access and audit | ARCH-09 | Accounts and roles (MD-05), the role–operation check before every status change, the append-only audit log, record cancellations | BP-10 | FR-27, FR-29, FR-39, FR-40 | `role`, `role_permission`, `app_user`, `audit_log`, `record_cancellation` | yes |
| FC-12 | Recommendation gateway (deterministic) | ARCH-10 | Compute and store the fallback record; build the sanitised snapshot (TC-08) and the context hash; issue the signed capability token; start the harness and stop it at 15 s; run checks V1 … V9 on the response; store the recommendation with its evidence; show it only if valid; record the human decision and refuse a stale one | BP-05 | FR-20, FR-21 | `diagnostic_recommendation`, `recommendation_candidate`, `candidate_evidence`, `recommendation_decision`, `tool_call_log` (written from the harness report) | yes |
| FC-13 | Agent harness | ARCH-10 | Run the bounded session: in stub mode a fixed retrieval, in real-model mode a model-directed tool loop whose every call passes the broker (allow-list, arguments, scope, budget, time); return the draft, the call log and the trace | BP-05 | FR-19 | none (no database access, no snapshot access) | yes |
| FC-14 | MCP diagnostic data server | ARCH-10 | Three read-only tools over the per-request snapshot; verify the capability token on every call and keep the server-side call count | BP-05 | — (serves FC-13; implements the proposed amendment to AI-13 and the data side of AI-02) | none (reads the snapshot of the `v_mcp_*` views only, read-only mount) | yes |

[DD] **Coverage:** FR-01 … FR-46 = 46 FRs, each in exactly one row. FC-14 has no FR of its own; it implements AI-13 and the data side of AI-02. ARCH-01 … ARCH-10 are each covered by at least one FC.

[DD] **Why FC-12 writes `tool_call_log`.** The harness has no database credentials (D-79, D-89). It returns its call log to FC-12 together with the draft, and FC-12 stores it. FC-14 also writes each call to its own local log, so the two can be compared.

## 3. Interfaces and dependencies

"Calls" are synchronous operations inside the core (the modular monolith, TC-02). Arrows to the AI subsystem cross a trust boundary (TB-3, TB-4, [`10-threat-model.md`](10-threat-model.md)).

| FC | Main operations offered | Inputs from | Outputs to | Depends on |
|---|---|---|---|---|
| FC-01 | register order / job; create products; product history | User (foreman, management) | FC-02 (order to reconcile), FC-04, FC-08, FC-09 | FC-10 (BOM version), FC-11 |
| FC-02 | register transfer note; reconcile; notify warehouse | Warehouse document DOC-02 (entered by the foreman) | FC-03, FC-04 (admissible items); TC-07 notification to the warehouse | FC-01, FC-10, FC-11 |
| FC-03 | record inspection | Inspector | FC-04 (admission), FC-07 (incoming defect) | FC-02, FC-11 |
| FC-04 | admit item; record assembly; install / remove item in composition | Assembler; FC-07 (replacement installation) | FC-05, FC-09 (RPT-01, RPT-02) | FC-01, FC-03, FC-11 |
| FC-05 | record attempt; record finding; suspend / resume; justify retest; open cases | Inspector, foreman | FC-07 (finding "component defect confirmed"), FC-08 (last attempt passed), FC-12 (case under diagnosis) | FC-04, FC-10 (result codes), FC-11 |
| FC-06 | rank candidates | FC-05 (case), FC-12 (on fallback) | UI-04 | FC-04 (composition), FC-07 (confirmed defects) |
| FC-07 | confirm defect; request replacement; check receipt (BR-08); install; correct assembly error; transfer to rejects | Inspector, foreman | FC-04 (composition change), FC-05 (awaiting retest), FC-02 (warehouse notification), FC-09 | FC-05, FC-10, FC-11 |
| FC-08 | assign serial number; hand over; issue card; complete | Foreman | DOC-03 and DOC-04 printable forms (TC-07); FC-01 (order fulfilled, BR-25) | FC-05, FC-01, FC-11 |
| FC-09 | import file; compute report / KPI | Foreman (file), management | UI-07 | All recording FCs (read), FC-10, FC-11 (RPT-02 access) |
| FC-10 | register / version master records; match source records | Administrator, steward, owner | All FCs | FC-11 |
| FC-11 | authorise operation; log; cancel record | Every FC before a status change | audit log | — |
| FC-12 | request recommendation; validate; decide | Inspector (UI-04), FC-05 | UI-04, UI-05, UI-06; FC-13 (request with capability token) | FC-05, FC-06, FC-04, FC-11, FC-13 |
| FC-13 | run diagnosis session | FC-12 only | FC-12 (draft + call log + snapshot) | FC-14, model provider (TC-06) |
| FC-14 | `get_test_result`, `get_product_components`, `get_component_failure_statistics` | FC-13 only | FC-13 | Per-request snapshot TC-08 (copied by FC-12 from the read-only views of TC-03) |

[DD] There is **no dependency from any core FC to FC-13 or FC-14**, except FC-12. If the AI subsystem is removed, FC-01 … FC-11 and the fallback FC-06 still cover every business process (NFR-12, AI-07).

## 4. Deterministic core and AI subsystem

| | Deterministic core (FC-01 … FC-12) | AI subsystem (FC-13, FC-14) |
|---|---|---|
| What it does | Records facts, enforces business rules, changes statuses, produces documents and reports | Proposes 1 … 3 suspected components with evidence, or abstains |
| Who authorises a change | An authorised human, checked by FC-11 | Nobody: it changes nothing |
| Data access | Full, through its own module boundaries | A per-request snapshot of three read-only views, scoped to one product and one attempt; no database connection |
| Failure effect | The business step cannot be performed | Fallback ranking FR-22; the manual procedure continues |
| Tested by | Deterministic tests (invariants, reports) | Schema and V1 … V9 checks; evaluation by AI-14 … AI-18 on a labelled set |

[SC] CP-05 and AI-04: the AI only proposes, deterministic logic validates and executes, and an authorised human approves. [DD] The functional split puts this rule into the structure: the only bridge between the two columns is FC-12, which is deterministic.

## 5. Non-functional requirements by component

| NFR | Main component(s) | How the architecture addresses it |
|---|---|---|
| NFR-01 Ease of input | FC-05, TC-01 | One-screen test entry (UI-03); result codes from MD-03 |
| NFR-02 Response time | FC-01 … FC-08, TC-02, TC-03 | In-process calls, one transactional store, indexes on foreign keys |
| NFR-03 Report time | FC-09 | Set-based SQL per report (`schemas/report-kpi-queries.sql`) |
| NFR-04 Availability | TC-02, TC-03 | Single server in working hours; no dependency of the core on the AI |
| NFR-05 Recovery | TC-03 | Daily backup and restore test (production, [`06-technical-architecture.md`](06-technical-architecture.md) §4) |
| NFR-06 Least privilege | FC-11 | `role_permission` checked before every status change |
| NFR-07 Auditability | FC-11 | `audit_log` with hash chain; no update or delete (trigger) |
| NFR-08 Serial-number uniqueness | FC-08, TC-03 | UNIQUE on `product.serial_number` |
| NFR-09 Spreadsheet import | FC-09 | Template check; whole-file rejection; error report |
| NFR-10 Exchange with departments | FC-08, FC-02, TC-07 | Printable forms; notification outbox |
| NFR-11 AI response time | FC-12, FC-13 | 15 s budget, ≤ 4 tool calls (D-84) |
| NFR-12 Degradation | FC-06, FC-12 | Fallback ranking; AI switch `AI_ENABLED` (MD-06) |
| NFR-13 Reproducible models | repository | Diagram and model sources in Git; `render.sh`, `gen_from_model.py --check` |
| NFR-14 Russian interface | TC-01, FC-08 | Russian labels and forms ([`11-ui-design.md`](11-ui-design.md) §5) |
| NFR-15 Personal data | FC-11, FC-09, FC-14 | RPT-02 restricted to ACT-03 and ACT-11; MCP views without people |
| NFR-16 Report reproducibility | FC-09 | Reports filter by event time and exclude cancellations; same data → same result |
| NFR-17 Immutability of evidence | FC-05, FC-07, FC-11 | Triggers block update and delete; correction only by `record_cancellation` |

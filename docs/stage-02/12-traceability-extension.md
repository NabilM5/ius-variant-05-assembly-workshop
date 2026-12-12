# 12. Traceability extension for Stage 2

> **Status: PRELIMINARY PROPOSAL (TASK 07, corrected in TASK 08; AI rows updated in TASK 09 and TASK 09B).** TG-S1 has not been passed. This document extends the Stage 1 matrix (`docs/stage-01/11-traceability-matrix.md`, unchanged, D-87) to the proposed architecture. "Checked now" means a check of the **design artifacts** by `validation/scripts/validate_stage2.py` on synthetic data; "planned" means a test of the future system.

Statement labels: **[SC]** SOURCE_CONFIRMED, **[DD]** DESIGN_DECISION, **[AS]** ASSUMPTION, **[OQ]** OPEN_QUESTION.

## 1. How to read the chain

[DD] Each requirement is followed from the specification to the place where it will be built and tested:

**EARS → FR → Stage 1 model element → information object (ENT) → logical relation → functional component (FC) → technical container (TC) → acceptance criteria (planned tests) → design check now (INV-xx, R, G, P, A, U).**

The INV-xx IDs are the invariant tests of validator group I. They try to break a rule in the logical model and pass only if the model rejects the operation.

## 2. EARS requirements

| EARS | FR | Stage 1 model element | ENT | Logical relations | FC | TC | Planned tests | Checked now |
|---|---|---|---|---|---|---|---|---|
| EARS-01 | FR-31 | DGM-03: 3.2, 3.3 → 3.4 | ENT-01, ENT-02 | `work_order`, `product` | FC-01 | TC-01, TC-02, TC-03 | AC-01 … AC-04 | INV-01, INV-02, INV-04 |
| EARS-02 | FR-04 | DGM-03: 3.6 → 3.7 | ENT-01, ENT-08 | `reconciliation_discrepancy`, `warehouse_notification` | FC-02 | TC-02, TC-03, TC-07 | AC-05 … AC-08 | — (a service rule over several records; see §8, item 3) |
| EARS-03 | FR-06 | DGM-03: 3.9 → 3.10 | ENT-06, ENT-11 | `incoming_inspection`, `confirmed_defect` | FC-03 | TC-01, TC-02, TC-03 | AC-09 … AC-11 | INV-14 |
| EARS-04 | FR-07 | DGM-03: 3.14 | ENT-09, ENT-02 | `assembly_record`, `product_composition` | FC-04 | TC-01, TC-02, TC-03 | AC-12 … AC-14 | INV-05, INV-06 |
| EARS-05 | FR-09 | DGM-03: 3.15; DGM-04: 4.20 | ENT-10 | `final_test_attempt` | FC-05 | TC-01, TC-02, TC-03 | AC-15 … AC-17 | INV-07, INV-08, INV-09, C2 |
| EARS-06 | FR-10 | DGM-03: 3.15 → 3.16 | ENT-02, ENT-10 | `product`, `final_test_attempt` | FC-05 | TC-01, TC-02, TC-03 | AC-18 … AC-20 | INV-15 |
| EARS-07 | FR-11 | DGM-04: 4.7 → 4.8 | ENT-11, ENT-20 | `confirmed_defect`, `diagnostic_finding` | FC-07 | TC-01, TC-02, TC-03 | AC-21 … AC-24 | INV-11, INV-12, INV-13, INV-28, INV-35 … INV-38, INV-40, C1, C4 |
| EARS-08 | FR-33 | DGM-04: 4.13 → 4.14 | ENT-12, ENT-06, ENT-07, ENT-04 | `replacement_receipt_check`, `bom_substitute` | FC-07 | TC-01, TC-02, TC-03 | AC-25 … AC-30 | INV-21 |
| EARS-09 | FR-14 | DGM-03: 3.17 | ENT-02 | `product.serial_number` | FC-08 | TC-01, TC-02, TC-03 | AC-31 … AC-33 | INV-16 |
| EARS-10 | FR-16 | DGM-03: 3.19, 3.20 → 3.21 | ENT-14, ENT-02 | `handover` | FC-08 | TC-01, TC-02, TC-03 | AC-34 … AC-37 | INV-20 |
| EARS-11 | FR-17 | DGM-03: 3.21 → 3.22 | ENT-15 | `warranty_card` | FC-08 | TC-01, TC-02, TC-03 | AC-38 … AC-40 | INV-17, INV-18 |
| EARS-12 | FR-23 | DGM-05: UC-14; DGM-06: P6 | ENT-09, ENT-02, ENT-01, ENT-19 | `assembly_record`, `import_row`; query RPT-01 | FC-09 | TC-01, TC-02, TC-03 | AC-41 … AC-45 | R.RPT-01, INV-29 |
| EARS-13 | FR-20 | DGM-04: 4.1 → decision → 4.3 | ENT-17 | `diagnostic_recommendation`, `recommendation_candidate`, `candidate_evidence` | FC-12 | TC-02, TC-03, TC-08 | AC-46 … AC-50 | G (V1 … V9), INV-24, INV-25, INV-42 … INV-46, E1 |
| EARS-14 | FR-22 | DGM-04: 4.3, 4.4 | ENT-17, ENT-11 | `v_mcp_final_defect_facts`, `system_parameter` | FC-06 | TC-02, TC-03 | AC-51 … AC-53, AC-72 | G (V7 mutations: late answer, call limit, state change) |
| EARS-15 | FR-19 | DGM-04: 4.1, 4.2; DGM-05: UC-07 | ENT-17, ENT-27 | `diagnostic_recommendation`, `tool_call_log` | FC-13 | TC-04, TC-05, TC-06, TC-08, TC-09 | AC-54 … AC-57 | INV-23, INV-26, INV-47, P2, P3, G-CAP |

## 3. Functional requirements → component → container

"Prototype" is the scope of the educational prototype (spec 002 §4.2, steps P-01 … P-09).

| FR | FC | TC | Main relations | Prototype |
|---|---|---|---|---|
| FR-01 | FC-01 | TC-01, TC-02, TC-03 | `work_order`, `order_config_line` | no |
| FR-02 | FC-01 | TC-01, TC-02, TC-03 | `work_order` (with `bom_version`) | no |
| FR-03 | FC-02 | TC-01, TC-02, TC-03 | `transfer_note`, `transfer_note_line`, `component_item` | no |
| FR-04 | FC-02 | TC-01, TC-02, TC-03 | `reconciliation_discrepancy`; `work_order.status` | no |
| FR-05 | FC-03 | TC-01, TC-02, TC-03 | `incoming_inspection` | no |
| FR-06 | FC-03 | TC-01, TC-02, TC-03 | `incoming_inspection`; `confirmed_defect` (stage INCOMING, written through FC-07) | no |
| FR-07 | FC-04 | TC-01, TC-02, TC-03 | `assembly_record`, `product_composition` | no |
| FR-08 | FC-04 | TC-01, TC-02, TC-03 | reads `component_item`, `incoming_inspection` | no |
| FR-09 | FC-05 | TC-01, TC-02, TC-03 | `final_test_attempt` | yes (P-01) |
| FR-10 | FC-05 | TC-01, TC-02, TC-03 | `product.status` | yes (P-01) |
| FR-11 | FC-07 | TC-01, TC-02, TC-03 | `confirmed_defect` (stage FINAL) | yes (P-09) |
| FR-12 | FC-07 | TC-01, TC-02, TC-03 | `replacement` | no |
| FR-13 | FC-07 | TC-01, TC-02, TC-03 | `rejects_transfer` | no |
| FR-14 | FC-08 | TC-01, TC-02, TC-03 | `product.serial_number` | no |
| FR-15 | FC-08 | TC-01, TC-02, TC-03 | `product`, `work_order` (order form view) | no |
| FR-16 | FC-08 | TC-01, TC-02, TC-03 | `handover` | no |
| FR-17 | FC-08 | TC-01, TC-02, TC-03 | `warranty_card` | no |
| FR-18 | FC-01 | TC-01, TC-02, TC-03 | reads `product` and its history (`audit_log` and the event relations) | no |
| FR-19 | FC-13 | TC-04, TC-05, TC-06, TC-08, TC-09 | `diagnostic_recommendation` and `tool_call_log` (stored by FC-12) | yes (P-03, P-04) |
| FR-20 | FC-12 | TC-02, TC-03, TC-08 | `diagnostic_recommendation` (with `context_snapshot`, `context_sha256`, `case_version`), `recommendation_candidate`, `candidate_evidence` | yes (P-05) |
| FR-21 | FC-12 | TC-01, TC-02, TC-03 | `recommendation_decision` | yes (P-07) |
| FR-22 | FC-06 | TC-02, TC-03 | reads `v_mcp_final_defect_facts`, `product_composition` | yes (P-06) |
| FR-23 | FC-09 | TC-01, TC-02, TC-03 | query RPT-01 | no |
| FR-24 | FC-09 | TC-01, TC-02, TC-03 | query RPT-02 | no |
| FR-25 | FC-09 | TC-01, TC-02, TC-03 | query RPT-03 | no |
| FR-26 | FC-09 | TC-01, TC-02, TC-03 | `import_batch` | no |
| FR-27 | FC-11 | TC-01, TC-02, TC-03 | `app_user` | no |
| FR-28 | FC-10 | TC-01, TC-02, TC-03 | `item_type`, `item_type_xref` (with history), `test_result_code`, `computer_model`, `bom_version`, `bom_line`, `bom_substitute` | no |
| FR-29 | FC-11 | TC-02, TC-03 | `audit_log` | partial (P-09) |
| FR-30 | FC-08 | TC-02, TC-07 | printable DOC-03, DOC-04 (reads `product`, `warranty_card`) | no |
| FR-31 | FC-01 | TC-01, TC-02, TC-03 | `product` | no |
| FR-32 | FC-05 | TC-01, TC-02, TC-03 | `diagnostic_finding` (composite keys to attempt and recommendation) | yes (P-08) |
| FR-33 | FC-07 | TC-01, TC-02, TC-03 | `replacement_receipt_check` | no |
| FR-34 | FC-07 | TC-01, TC-02, TC-03 | `replacement`; `product_composition` (through FC-04) | no |
| FR-35 | FC-07 | TC-01, TC-02, TC-03 | `assembly_error_correction` | no |
| FR-36 | FC-08 | TC-01, TC-02, TC-03 | `product.status` (trigger BR-18) | no |
| FR-37 | FC-09 | TC-01, TC-02, TC-03 | additional indicators beside RPT-01 (query in FC-09) | no |
| FR-38 | FC-02 | TC-02, TC-07 | `warehouse_notification` | no |
| FR-39 | FC-11 | TC-01, TC-02, TC-03 | `role_permission` | partial (P-03) |
| FR-40 | FC-11 | TC-01, TC-02, TC-03 | `app_user` | no |
| FR-41 | FC-08 | TC-01, TC-02, TC-03 | reads `handover`, `warranty_card` | no |
| FR-42 | FC-05 | TC-01, TC-02, TC-03 | `diagnosis_suspension` | no |
| FR-43 | FC-05 | TC-01, TC-02, TC-03 | reads `product`, `replacement`, `diagnosis_suspension` | partial (P-02) |
| FR-44 | FC-02 | TC-01, TC-02, TC-03 | `component_item.item_id` | no |
| FR-45 | FC-09 | TC-01, TC-02, TC-03 | `import_row` | no |
| FR-46 | FC-05 | TC-01, TC-02, TC-03 | `retest_justification` | no |

[DD] The FC column is checked against `05-functional-architecture.md` §2 by validator check T6, and both are checked against diagram S2-DGM-03 (T4).

## 4. Non-functional requirements

| NFR | FC / TC | Design element | Checked now | Planned verification |
|---|---|---|---|---|
| NFR-01 | FC-05 / TC-01 | One-screen attempt entry (UI-03) | — | Timed task with trained users |
| NFR-02 | FC-01 … FC-08 / TC-02, TC-03 | In-process calls, one store, indexed keys | — | Load test with 20 users |
| NFR-03 | FC-09 / TC-02, TC-03 | Set-based report queries | R (queries run) | Timing on 12 months of generated data |
| NFR-04 | TC-02, TC-03 | Core independent of the AI | A4 | Availability monitoring in operation |
| NFR-05 | TC-03 | Backups, restore (06 §4) | — | Practised restore |
| NFR-06 | FC-11 | `role_permission` check before every status change | — (matrix modelled) | API tests per role |
| NFR-07 | FC-11 | Append-only `audit_log` with hash chain | INV-27 | Audit completeness test |
| NFR-08 | FC-08 / TC-03 | UNIQUE serial number | INV-16 | Concurrent assignment test |
| NFR-09 | FC-09 | `import_batch`, `import_row`; whole-file rejection | R (import rows counted, duplicate excluded) | Import tests with faulty files |
| NFR-10 | FC-08, FC-02 / TC-07 | Printable forms; notification outbox | — | Form review with the departments |
| NFR-11 | FC-12, FC-13, FC-14 / TC-04, TC-05 | 15 s deadline enforced by FC-12 (harness stopped), ≤ 4 calls counted by FC-14 including denied calls (D-84, D-91) | G (V7), G-CAP, INV-47; prototype timing with two models, synthetic cases (doc 13 §4, §6) | Timing in operation |
| NFR-12 | FC-06, FC-12 | Fallback ranking; `AI_ENABLED` switch | A1, A3 | Scenarios with the AI off |
| NFR-13 | repository | Diagram and model sources in Git, generator `--check` | D1 … D4 | — |
| NFR-14 | TC-01, FC-08 | Russian labels (11 §5) | U1, U3 | Interface review |
| NFR-15 | FC-11, FC-09, FC-14 | Views without people; the inspector's free text stays in the core (04 §5); RPT-02 restricted | P1, P5, P7, S2 | Access tests per role |
| NFR-16 | FC-09 | Event-time periods; cancellations excluded | R (same result on re-run) | Repeat calculation test |
| NFR-17 | FC-05, FC-07, FC-11 | Immutability triggers; `record_cancellation` sets a one-time cancellation pointer | INV-09, INV-10, INV-11, INV-39 … INV-41, C1, C2 | API tests for change and delete |

## 5. AI requirements

| AI | Design element | Where | Checked now | Planned tests |
|---|---|---|---|---|
| AI-01 | Request only for a product under diagnosis, on request, with the switch on | FC-12; trigger on `diagnostic_recommendation`; MD-06 | INV-23 | AC-54 … AC-57 |
| AI-02 | Read-only input without people | DC-01; per-request snapshot of the `v_mcp_*` views; no symptom and no note (04 §5; proposed amendment AM-02) | P1, P5, P7, S2 | ACS-16 |
| AI-03 | 1 … 3 candidates with confidence and evidence, or ABSTAIN | Recommendation schema | S2, G (V2, V4) | AC-46 … AC-50 |
| AI-04 | No business actions | No write tools; no action field; no AI column in `confirmed_defect` | A1, A2, A5, P3, P4, INV-26 | AC-54 |
| AI-05 | Deterministic validation | V1 … V9 (09 §4) | G | AC-46 … AC-50, ACS-17 |
| AI-06 | Human review before any business effect | Gates H-A … H-D; UI-04, UI-05; trigger BR-17 | INV-12, INV-13, U4 | AC-21 … AC-24 |
| AI-07 | Degradation to the fallback | FC-06; outcomes A, I, T | G (V7) | AC-51 … AC-53, AC-72, ACS-35 |
| AI-08 | Evidence for every candidate shown | V6, V8, V9; `candidate_evidence` | G (V6, V8, V9) | AC-48, AC-50 |
| AI-09 | Accuracy measured by AIM-01 … AIM-11 | `validation/scripts/benchmark_task09.py`; doc 13 | AIM-01 … AIM-07, AIM-09, AIM-11 measured on synthetic cases (TASK 09) | Evaluation on real labelled cases; AIM-08, AIM-10 |
| AI-10 | Synthetic labelled data; statistics from confirmed defects | `basis` = CONFIRMED_FINAL_DEFECTS; view `v_mcp_final_defect_facts` | S2, L5; L9 (synthetic set of 22 cases, frozen by hash) | Evaluation set of at least 200 real cases (AI-16, G0) |
| AI-11 | The note is untrusted data | Not sent to the model (04 §5); command-like text stops the AI request (09 §4.1); V8 | P7, G (V8); `test_note_exclusion.py`. TASK 09: quoting the note did not stop two real models from following a command in it (doc 13 §5), so TASK 09C excluded it | AC-49, ACS-23 |
| AI-12 | Logging of each request | `diagnostic_recommendation` with the evidence record (snapshot, hash, versions), `tool_call_log`, MCP server log, `audit_log` | M2 (tables exist), INV-26, E1 | ACS-17 |
| AI-13 | Agent permissions through MCP | Manifest; signed capability token (D-91); proposed amendment AM-01 (D-81: new names, no write tool) | P2, P3, P4, G-CAP | — |
| AI-14 | Evaluation data separated in time | DQ-06; `window_end` check of the statistics tool | Design and evaluation cases separated and frozen (D-114); no separation in time, because the data are synthetic | Evaluation run on real cases |
| AI-15 | All outcomes stay in the denominators | Outcome rows V, A, I, T are stored, never deleted | Doc 13 §4: all outcomes counted; 6 requests that never reached the model are listed separately | Evaluation report on real cases |
| AI-16 | Enabling policy | 07 §5 conclusion; doc 13 §8 | G0 not met, so the AI stays off in operation (D-115, proposed) | Decision after evaluation on real cases |
| AI-17 | Form checks vs semantic checks | 09 §4 (V1 … V9 check form and consistency, not truth) | G | AC-46 … AC-50 |
| AI-18 | Evaluation report rules; synthetic marked | 09 §9; doc 13 | L5, L9 | Evaluation report on real cases |

## 6. Reports and KPIs

All values are from the **synthetic** November 2026 dataset and are compared with hand calculations (validator group R).

| Indicator | Query (`schemas/report-kpi-queries.sql`) | FC | Synthetic result | Check |
|---|---|---|---|---|
| RPT-01 | RPT-01 | FC-09 | PT-01: 2, PT-02: 2 | R.RPT-01 |
| RPT-02 | RPT-02 | FC-09 | Assembler A: 1 / 1; Assembler B: 1 / 1 | R.RPT-02 |
| RPT-03 | RPT-03 | FC-09 | RAM-16 FINAL 1, RAM-16 INCOMING 1, SSD-1T FINAL 1 | R.RPT-03 |
| KPI-01 | KPI-01 | FC-09 | 4 | R.KPI-01 |
| KPI-02 | KPI-02 | FC-09 | 95.0 h | R.KPI-02 |
| KPI-03 | KPI-03 | FC-09 | 50.0 % | R.KPI-03 |
| KPI-04 | KPI-04 | FC-09 | 7.14 % | R.KPI-04 |
| KPI-05 | KPI-05 | FC-09 | SSD-1T 33.33 %; others 0 % | R.KPI-05 |
| KPI-06 | KPI-06 | FC-09 | 0.0 % | R.KPI-06 |
| KPI-07 | KPI-07 | FC-09 | 19.0 h | R.KPI-07 |
| KPI-08 | KPI-08 | FC-09 | 13.5 h | R.KPI-08 |
| KPI-09 | KPI-09 | FC-09 | 118.0 h | R.KPI-09 |

## 7. Stage 2 requirements

The coverage of S2-TR-01 … S2-TR-12 and their status are kept only in `validation/stage2-compliance-checklist.md` (as Stage 1 does, D-15).

## 8. Gaps and inconsistencies found

1. **AI-13 tool names.** Stage 1 names `get_product_composition`, `get_failure_stats` and a write tool `create_recommendation_draft`. Stage 2 proposes `get_product_components`, `get_component_failure_statistics` and no write tool, recorded as the controlled amendment AM-01 (spec 002 §2.1, D-81). Spec 001 is unchanged until the student decides.
2. **BR-25 depends on spec 0.3.3**, which the student has not confirmed. The trigger and INV-19 are labelled accordingly.
3. **EARS-02 (reconciliation)** compares a work order, a transfer note and the items actually received. A row constraint cannot express it; it is a rule of FC-02, tested only by the planned AC-05 … AC-08.
4. **FR-06 crosses components.** The incoming inspection (FC-03) creates an incoming defect, which FC-07 owns. FC-03 calls FC-07; the defect table keeps one owner.
5. **NFR-01 … NFR-05 and NFR-10** cannot be checked on design artifacts. They need the prototype or a deployed system.
6. **Interface word for the finding.** The Russian interface uses a shorter word for the finding than the spec term (11 §5, open for the student).
7. **Mock-up data.** UI-06 shows two requests that are not in the synthetic dataset; the example context has failure counts that the November dataset does not produce (09 §9). Both are labelled.
8. **OQ-30.** Whether a PT-01 order may contain different configurations is open; the model allows it.
9. **Stage 1 matrix unchanged.** Doc 11 still ends at ARCH (D-87); this document is the extension.
10. **FALLBACK record missing from the dataset (TASK 08).** Doc 09 §7 requires one FALLBACK record for every request; the synthetic dataset has only the AI record REC-1. There is also no column that links the AI and FALLBACK records of one request. Both are left for the implementation step and listed in the TASK 08 review package.
11. **Checks are of the design, not of a running system (TASK 08).** INV-31 … INV-50, C1 … C4, G-CAP and E1 run against the DDL and reference models in the validator. The prototype now tests part of them at runtime (TASK 08C, TASK 09: `tests/runtime/`); the planned AC tests of the whole system are still not built.
12. **The evaluation is synthetic (TASK 09, TASK 09B).** The planned measurements are complete; their limits are in doc 13 §9 and §11. AI-09 and AI-14 … AI-16 are not satisfied by it: they need real labelled cases.
13. **No check detects a wrong but consistent suggestion** (L-33). V9 rejects answers whose evidence or explanation is about another part. The note can no longer cause such a suggestion, because the model does not get it (TASK 09C), but a model can be wrong for other reasons.

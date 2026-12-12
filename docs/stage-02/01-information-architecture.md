# 01. Information architecture

> **Status: PRELIMINARY PROPOSAL** (TASK 07, corrected in TASK 08: REV-S2-05, REV-S2-07, REV-S2-09). TG-S1 has not been received, so this is a proposal for the student's review, not a Stage 2 result. Labels: SOURCE_CONFIRMED / DESIGN_DECISION / ASSUMPTION / OPEN_QUESTION (CP-01.R1). Unless marked otherwise, every element here is a DESIGN_DECISION.

## 1. Approach

The information architecture is built in three steps. Each step has its own artifact.

| Level | Question it answers | Artifact |
|---|---|---|
| Conceptual | Which information objects does the workshop need, and how are they related? | §2; diagram **S2-DGM-04** |
| Logical | Which relations, keys and constraints store them without loss or duplication? | [`schemas/logical-model.sql`](../../schemas/logical-model.sql); [`02-data-dictionary.md`](02-data-dictionary.md); diagrams **S2-DGM-05a … 05d** |
| Physical | Which engine stores them? | SQLite for the prototype, PostgreSQL for production ([`06-technical-architecture.md`](06-technical-architecture.md) §4) |

The starting point is the Stage 1 catalogue ENT-01 … ENT-23 (spec 001 §12.2), which stays unchanged. Six objects are added (ENT-24 … ENT-29, D-83, **proposed**) because the architecture needs them and Stage 1 had no ID for them.

## 2. Conceptual model

Kinds of object:
- **M:** master data.
- **T:** business transaction.
- **E:** recorded event, immutable or append-only.
- **A:** AI output, not business truth.
- **L:** log.

The prototype column says whether the educational prototype (spec 002 §4.2) uses the object.

| ENT | Information object | Kind | Owning component | Key relationships (S2-DGM-04) | Prototype |
|---|---|---|---|---|---|
| ENT-01 | Work order (PT-01 order / PT-02 production job) | T | FC-01 | 1 work order — 1..N products; recipient department; BOM version for PT-02 | partial |
| ENT-02 | Product (one computer) | T | FC-01 | Has 0..1 assembly record, 0..n attempts, 0..1 handover, 0..1 card | yes |
| ENT-03 | Item type (component nomenclature) | M | FC-10 | Classifies physical items; used in BOM lines | yes |
| ENT-04 | Standard model and BOM version with allowed substitutes | M | FC-10 | Model 1 — n versions; version 1 — n lines; line 0 — n substitutes | no |
| ENT-05 | Transfer note (DOC-02) | T | FC-02 | Delivers 1..n items; optional link to a work order | no |
| ENT-06 | Component item (physical instance) | T | FC-02 | One item type; assigned to at most one product (BR-15) | yes |
| ENT-07 | Incoming-inspection result | E | FC-03 | One per item | no |
| ENT-08 | Reconciliation discrepancy (+ warehouse notification) | E | FC-02 | Blocks a work order | no |
| ENT-09 | Primary-assembly record | E | FC-04 | Exactly one per assembled product; one assembler | partial |
| ENT-10 | Final test attempt | E | FC-05 | Product 1 — n attempts; attempt No. ≥ 2 has one justification | yes |
| ENT-11 | Confirmed component defect | E | FC-07 | One per item; FINAL from a finding, INCOMING from an inspection | yes |
| ENT-12 | Replacement (request → receipt checks → installation) | T | FC-07 | Defect 1 — n replacements; replacement 1 — n receipt checks | no |
| ENT-13 | Transfer to the rejects department | E | FC-07 | One per faulty item | no |
| ENT-14 | Handover | E | FC-08 | One per product | no |
| ENT-15 | Warranty card (DOC-04) | E | FC-08 | One per product, after the handover | no |
| ENT-16 | User and role | M | FC-11 | User — one role; role — n permissions | yes |
| ENT-17 | Diagnostic recommendation and the human decision | A | FC-12 | Attempt 1 — n recommendations; 0..3 candidates; 0..1 decision | yes |
| ENT-18 | Audit-log entry | L | FC-11 | Refers to any record (polymorphic) | yes |
| ENT-19 | Import batch and its rows | T | FC-09 | Batch 1 — n rows | no |
| ENT-20 | Diagnostic finding | E | FC-05 | Attempt 1 — n findings; optional link to a recommendation | yes |
| ENT-21 | Assembly-error correction | E | FC-07 | One per finding "assembly error confirmed" | no |
| ENT-22 | Diagnosis suspension | E | FC-05 | Product 1 — n; at most one open | no |
| ENT-23 | Retest justification | E | FC-05 | Allows exactly one later attempt | no |
| **ENT-24** | Department | M | FC-10 | Recipient of work orders and handovers. *Why new:* BR-10 needs a recipient value that can be checked | partial |
| **ENT-25** | Test result code | M | FC-10 | Codes the failed attempts. *Why new:* FR-28 names "test result codes", but they had no ENT | yes |
| **ENT-26** | Composition entry | T | FC-04, FC-07 | Product 1 — n entries; item 1 — n entries (history). *Why new:* "current composition" is the candidate set of the AI (AI-03), the cohort of KPI-05 and the basis of BR-15. ENT-09 and ENT-12 alone cannot answer "which items are in the product now" | yes |
| **ENT-27** | Tool-call log entry | L | FC-13 → FC-12 | Recommendation 1 — n calls. *Why new:* SRC-01 Stage 2 requires tool-call logging; AI-12 logs the request but not each call | yes |
| **ENT-28** | Cancellation record | L | FC-11 | Cancels one immutable record. *Why new:* NFR-17 allows correction only "by a cancellation record" | yes |
| **ENT-29** | System parameter (normative) | M | FC-10 | AI switch, time limit, call limit. *Why new:* AI-01 needs a setting; SRC-11 p. 17 says normatives belong in tables, not in code | yes |

The **component nomenclature** (ENT-03, "what kind of part") and the **physical component instance** (ENT-06, "this particular part") are different objects. Master-data governance and the golden record apply to ENT-03 only ([`03-master-data-governance.md`](03-master-data-governance.md)).

## 3. Cross-cutting objects

These three are not drawn on S2-DGM-04, because they relate to almost every entity.

| Object | Rule |
|---|---|
| Audit entry (ENT-18) | Written in the same transaction as every status change, account change and refusal (FR-29). Append-only: triggers reject UPDATE and DELETE. Each entry stores the hash of the previous one (`prev_hash`, `entry_hash`), so a deleted or edited entry breaks the chain (THR-08). `actor_kind` separates a user, the system and the AI harness |
| Cancellation record (ENT-28) | The only way to correct an attempt, a finding or a defect (NFR-17). Reports and the MCP views exclude cancelled records. The corrected record is entered again as a new record |
| System parameter (ENT-29) | Holds the values that the specification marks "engineering target, requires validation" (AI_TIMEOUT_S = 15 from NFR-11; AI_MAX_TOOL_CALLS = 4, D-84) and the AI switch (AI-01). Changes are audited |

## 4. From conceptual to logical: why not one table per entity

The logical model has **43 relations** for 29 conceptual objects. The mapping follows three rules: a repeating group becomes its own relation (first normal form), an object with independent stages gets one relation per independently recorded stage, and a value with no life of its own stays a column.

| Conceptual object | Logical relations | Justification |
|---|---|---|
| ENT-03 Item type (golden record) | `item_type`, `item_type_xref` | The golden record is one row; the cross-reference keeps which source records (warehouse codes, BOM lines, spreadsheet names) were matched to it, by which rule and who reviewed the match ([`03-master-data-governance.md`](03-master-data-governance.md) §4) |
| ENT-04 Standard model and BOM | `computer_model`, `bom_version`, `bom_line`, `bom_substitute` | Versions are immutable once approved (FR-28), and work orders keep their version. Lines and allowed substitutes are repeating groups. BR-08 condition 2 reads `bom_substitute` |
| ENT-05 Transfer note | `transfer_note`, `transfer_note_line` | Lines are a repeating group; reconciliation (FR-04) compares the quantities per line |
| ENT-01 Work order | `work_order`, `order_config_line` | The PT-01 individual configuration is a repeating group. A line may be bound to one product if the configurations in one order differ (OQ-30) |
| ENT-12 Replacement | `replacement`, `replacement_receipt_check` | The request and the installation are one record. Receipt **checks** are separate because a rejected item (BR-08) does not end the wait (KPI-09) and must be kept |
| ENT-17 Recommendation and decision | `diagnostic_recommendation`, `recommendation_candidate`, `candidate_evidence`, `recommendation_decision` | Up to 3 candidates, each with 1..5 evidence references (AI-03). The decision is made later, by a different person, so it is a separate record (FR-21) |
| ENT-16 User and role | `app_user`, `role`, `role_permission` | The role–operation matrix (FR-39) is a relation of its own; a user has one role (FR-27) |
| ENT-19 Import | `import_batch`, `import_row` | A file is accepted or rejected as a whole (FR-26). Rows keep their event key and deduplication status (FR-45, BR-22) |
| ENT-08 / ENT-12 notifications | `warehouse_notification` | An outbox: the notification is stored in the same transaction as the business record and delivered later. The method waits for OQ-10 |
| Serial number | **column** `product.serial_number` (UNIQUE) | It has no life of its own: one per product, assigned once (BR-07). A UNIQUE constraint at storage level is what NFR-08 asks for. Refused assignments go to the audit log (EARS-09) |
| DOC-03 order form | **no table**: a printable view of `work_order` + `product.serial_number` | FR-15 writes the number "in the same operation"; the form is generated from it, so a separate copy could only drift |
| Product status history | **no table**: the audit log | Every transition is already an audit entry with the old and new value (FR-29). A second history table would duplicate it |
| KPI-07 diagnosis episode | **no table**: derived by a query | An episode is defined from ENT-10 and ENT-20 (spec KPI-07), so storing it would duplicate them |

## 5. Entity lifecycles

**Product (ENT-02).** The statuses are those of spec 001 §12.3. Each transition is performed only by its FR, by a role with the right (FR-39), and writes an audit entry.

| From | To | Operation | Guard |
|---|---|---|---|
| — | CREATED | FR-31 | Registration of the work order (N products) |
| CREATED | ASSEMBLED | FR-07 | One assembly record (BR-05) |
| ASSEMBLED / AWAITING_RETEST | TEST_PASSED | FR-09 | Attempt PASSED; attempt No. ≥ 2 has a justification (BR-21) |
| ASSEMBLED / AWAITING_RETEST | UNDER_DIAGNOSIS | FR-09, FR-10 | Attempt FAILED; no defect is created (BR-16) |
| UNDER_DIAGNOSIS | DIAGNOSIS_SUSPENDED → UNDER_DIAGNOSIS | FR-42 | Reason mandatory; nothing is recorded while suspended (BR-23, trigger) |
| UNDER_DIAGNOSIS | AWAITING_REPLACEMENT | FR-12 | A confirmed FINAL defect exists |
| AWAITING_REPLACEMENT / UNDER_DIAGNOSIS | AWAITING_RETEST | FR-34, FR-35, FR-46 | A retest justification of the right kind |
| TEST_PASSED | SERIAL_ASSIGNED | FR-14, FR-15 | Last attempt PASSED (trigger BR-06); number unique (UQ) |
| SERIAL_ASSIGNED | HANDED_OVER | FR-16 | Recipient = department of the work order (BR-10) |
| HANDED_OVER | COMPLETED | FR-17, FR-36 | Warranty card issued after the handover (triggers BR-11, BR-18) |

**Component item (ENT-06):** RECEIVED → INSPECTION_PASSED or DEFECTIVE_INCOMING → (RESERVED_FOR_REPLACEMENT →) INSTALLED → REMOVED_FAULTY → TRANSFERRED_TO_REJECTS. The rule `assigned_product_id IS NOT NULL ⇔ status ∈ {RESERVED_FOR_REPLACEMENT, INSTALLED}` and the single column together make BR-15 structural.

**Work order (ENT-01):** REGISTERED → CHECKED or BLOCKED_DISCREPANCY → CHECKED → FULFILLED, only after all N products are COMPLETED (BR-25, trigger; BR-25 depends on the 0.3.3 confirmation).

**Recommendation (ENT-17):** requested → outcome V / A / I / T is stored with `shown_to_user` → 0..1 human decision (accept a candidate for checking, or reject). A recommendation never changes state after its decision, and it never changes any business record (BR-13).

**Replacement (ENT-12):** REQUESTED → (receipt check REJECTED)* → RECEIVED (an accepted check) → INSTALLED; CANCELLED is possible before installation.

## 6. Integrity constraints

| Level | Count | Examples |
|---|---|---|
| Primary keys | 43 | Every relation; composite keys for lines, candidates and evidence |
| Foreign keys | Every reference; checked with `PRAGMA foreign_key_check` on the synthetic data set (0 violations) | `product.work_order_id`, `candidate_evidence (recommendation_id, rank)` |
| Composite foreign keys (cross-record rules, REV-S2-05) | 6 | A finding's attempt belongs to the finding's product `(attempt_id, product_id)`; a defect names the same finding, attempt, product and item `(finding_id, attempt_id, product_id, item_id)`; a finding's recommendation is for the same case; an accepted candidate belongs to its recommendation `(recommendation_id, accepted_rank)` |
| Unique | Single, composite and partial | `product.serial_number` (BR-07), `assembly_record.product_id` (BR-05), `rejects_transfer.item_id` (FR-13). Partial, on active rows only: `(product_id, attempt_no)` of attempts, one defect per item (RPT-03) and per finding, one current cross-reference per source record, one open composition entry per item, one open suspension per product |
| CHECK (single row) | In 39 relations | Event time ≤ registration time (BR-24); stage rules of a defect (BR-20); attempt No. ≥ 2 ⇔ justification (BR-21); ACCEPTED ⇔ all four BR-08 flags; allow-list of tool names (CTL-02); an ambiguous master-data match goes to human review (REV-S2-09) |
| Triggers (several rows) | 32 | Immutability of attempts, findings and defects, except a one-time cancellation marker (NFR-17); append-only audit (NFR-07); BR-06, BR-11, BR-17, BR-18, BR-23, BR-25; candidates only from the current composition (FR-20); findings only for the current failed attempt and an installed item; defects only from an active finding of the current case; permissions of the author and the confirming user (FR-39); stale recommendations rejected; tool-call budget (D-84); cross-reference history (REV-S2-09); the AI and FALLBACK records of one request describe the same case, and one decision per request (D-101, TASK 08C) |
| Domain services (FC) | All transition rules of §5 | The core checks a rule **before** writing, inside one transaction. The database rules are a second line of defence (CP-04), not the only one |

[DD] **Correction by cancellation (NFR-17).** An attempt, a finding or a defect is never changed. To correct one, a cancellation record (ENT-28) with a reason is inserted; a trigger then sets the target's `cancellation_id` once. A record cannot be cancelled while an active record rests on it (defect before finding, finding and defect before attempt). Because uniqueness applies to active rows only, the corrected record can then be entered. Validator cases C1 and C2 show this path works; INV-37 … INV-41 show the misuse is rejected.

[DD] **Diagnostic case version (REV-S2-05).** `product.diag_version` rises whenever a new attempt is registered, the composition changes or a record of the case is cancelled. A recommendation stores the version it was built for. It can be accepted for checking only while the version is unchanged and the product is still under diagnosis (INV-42). A finding and a defect must refer to the product's current failed attempt.

[DD] Plain single-column foreign keys alone would not enforce these rules. Each rule is therefore expressed as a composite foreign key or a trigger, and the domain service checks it first.

`validation/scripts/validate_stage2.py`, group I, attempts 53 violating operations (INV-01 … INV-53) on the synthetic data set. Each must be rejected with the expected message. It also runs four legitimate correction and diagnosis paths (C1 … C4), which must be accepted.

## 7. Event time and registration time

As BR-24 requires, every event relation has `occurred_at` (when it happened), `occurred_at_quality` and `recorded_at` (when it was entered; set by the system).

- **Periods.** Reports and KPIs filter on `occurred_at` in the half-open interval [start; end) in MSK. Nothing is ever filtered on `recorded_at`. In the synthetic check, P-3 is assembled at 2026-11-30 23:59 and registered on 2026-12-01 08:10, and it is counted in November.
- **Late entries.** A late entry is `recorded_at ≥ period end` with `occurred_at` inside the period. It is listed in the report's data-quality block (UI-07).
- **Imported dates without a time.** They are stored as 00:00 of that day with quality INCOMPLETE. This keeps comparisons correct and lets the duration KPIs exclude them (spec §14.1).
- **No silent substitution.** The interface may propose the current time, but the record needs an explicit confirmation (UI-05, the checkbox "I confirm this time"). A CHECK rejects `occurred_at > recorded_at`.

## 8. Can all three reports and all nine KPIs be computed?

Each indicator was written as an SQL query over the logical model ([`schemas/report-kpi-queries.sql`](../../schemas/report-kpi-queries.sql)). The queries were run on a **synthetic** data set ([`validation/stage2/synthetic-dataset.sql`](../../validation/stage2/synthetic-dataset.sql)) and compared with values calculated by hand. This proves that the model has the data each indicator needs. It does not prove that an implemented system is correct.

| Indicator | Data sources (relations) | Period by | Synthetic result for November 2026 (expected = actual) |
|---|---|---|---|
| RPT-01 / KPI-01 | `assembly_record`, `product`, `work_order`, `import_row` | assembly `occurred_at` | PT-01: 2, PT-02: 2, total 4 (one imported duplicate excluded; one late entry included) |
| RPT-02 | `final_test_attempt`, `assembly_record`, `import_row` | attempt `occurred_at` | Assembler A: 1 computer / 1 attempt; Assembler B: 1 / 1 |
| RPT-03 | `confirmed_defect`, `component_item`, `import_row` | confirmation `occurred_at` | RAM-16 FINAL 1, RAM-16 INCOMING 1, SSD-1T FINAL 1 |
| KPI-02 | `handover`, `assembly_record` | handover | 95.0 h |
| KPI-03 | `final_test_attempt` (attempt No. 1) | attempt | 50.0 % |
| KPI-04 | `incoming_inspection` | inspection | 7.14 % (1 of 14) |
| KPI-05 | `product_composition`, `component_item`, `confirmed_defect` | installation | SSD-1T: 33.33 % (1 of 3) |
| KPI-06 | `diagnostic_finding` | finding | 0.0 % |
| KPI-07 | `final_test_attempt`, `diagnostic_finding` | first established finding | 19.0 h |
| KPI-08 | `warranty_card`, `handover` | card | 13.5 h |
| KPI-09 | `replacement`, `replacement_receipt_check` | accepted receipt | 118.0 h |

**Gaps found and closed by the model:** KPI-05 needs the installation cohort, so ENT-26 was added. KPI-09 needs the rejected receipts, so the receipt check became a separate relation. RPT-02 needs the assembler, so it is kept in `assembly_record` but is absent from every MCP view (NFR-15, AI-02).

## 9. Assumptions and open questions added by TASK 07 and TASK 08

| ID | Kind | Text |
|---|---|---|
| OQ-30 | OPEN_QUESTION | Can one PT-01 order contain computers with different configurations? The model allows it (`order_config_line.product_id`), but Stage 1 does not say |
| OQ-31 | OPEN_QUESTION | Does SRC-01 Stage 2 item 2, “implement one fragment of the system by an agent in a harness”, mean an agent that performs a system function at run time (the project's reading, D-14), or a fragment whose code is written by a coding agent? Both readings are discussed in `07-architecture-comparison.md` §5 |
| OQ-32 | OPEN_QUESTION | Is a local model stub acceptable for the Stage 2 demonstration, or must a real model provider be called? This affects cost, data transfer and the API key (D-82) |
| OQ-33 | OPEN_QUESTION | Which department of the company owns the component nomenclature: the warehouse, engineering or the workshop? `03-master-data-governance.md` assumes the warehouse (A-28) |
| OQ-34 | OPEN_QUESTION | How long are the evidence records kept: the context snapshot (`context_snapshot`, ≤ 32 KB), the raw model response (`response_json`, ≤ 64 KB) and the per-request snapshot files of TC-08? The design keeps the first two with the recommendation and deletes the TC-08 file when the request ends; the retention period, the archive and who may read raw responses (role `audit_ro`) need the company's records and audit policy (TASK 08, REV-S2-07) |
| A-28 | ASSUMPTION | The nomenclature owner is the warehouse (it issues DOC-02 with item types); the workshop foreman is the steward for the workshop's use of it. To be confirmed (OQ-33) |

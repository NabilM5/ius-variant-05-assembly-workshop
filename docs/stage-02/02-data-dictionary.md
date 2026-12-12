# 02. Data dictionary

> **Status: PRELIMINARY PROPOSAL** (TASK 07, regenerated in TASK 08 after the REV-S2-05, REV-S2-07 and REV-S2-09 model changes). The teacher gate TG-S1 has not been received, so Stage 2 runs only as a proposal. The student has not reviewed this document. Every column below is a DESIGN_DECISION unless its description cites a source.

**Source of truth.** The logical model is the annotated DDL [`schemas/logical-model.sql`](../../schemas/logical-model.sql). The tables below are generated from it by `python3 diagrams/stage-02/tools/gen_from_model.py`, so do not edit the generated block by hand. The same run writes the logical ER views S2-DGM-05a … 05d.

**Conventions**

| Item | Rule |
|---|---|
| Identifiers | `TEXT` primary keys hold internal identifiers. A product gets its identifier when the work order is registered (FR-31), long before it gets a serial number (BP-06). A component item always gets an internal identifier, whether or not it has a manufacturer serial number (FR-44) |
| Time | Event records have `occurred_at` (event time), `occurred_at_quality` (`CONFIRMED`, `INCOMPLETE`, `ESTIMATED`) and `recorded_at` (registration time), as BR-24 requires. Timestamps are ISO 8601 with the MSK offset. A CHECK rejects an event time later than the registration time |
| Null | "yes" means the value may be absent. Most optional columns are conditional, and a table-level CHECK then states the condition, e.g. `confirmed_defect.product_id` is mandatory for stage `FINAL` and forbidden for stage `INCOMING` (BR-20) |
| Keys | PK = primary key; FK = foreign key; UQ = single-column unique constraint. Composite and partial unique constraints are listed under "Constraints" |
| Prototype scope | `yes` = used by the educational prototype; `partial` = only the columns that the diagnostic workflow reads; `no` = full system only |
| Production mapping | `TEXT` ids → `text` (or `uuid`), timestamps → `timestamptz`, `INTEGER` flags → `boolean`, triggers → PL/pgSQL triggers (06-technical-architecture §4) |

<!-- DATA-DICTIONARY:BEGIN -->
### Master data

#### `department` — ENT-24

Organisational unit: the workshop, its management and the four adjacent departments (warehouse, rejects department, retail sales, wholesale and dealer). Prototype scope: **partial**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `dept_code` | TEXT | no | PK | Code, e.g. WAREHOUSE, REJECTS, RETAIL_SALES, WHOLESALE_DEALER |
| `name` | TEXT | no | — | Display name (Russian in the interface, NFR-14) |
| `kind` | TEXT | no | — | Place relative to the workshop |
| `is_product_recipient` | INTEGER | no | — | 1 only for the two sales departments (BR-10) |

#### `role` — ENT-16

User role (assembler, inspector-tester, foreman, administrator, management). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `role_code` | TEXT | no | PK | ASSEMBLER, INSPECTOR, FOREMAN, ADMIN, MANAGEMENT |
| `name` | TEXT | no | — | Display name |

#### `role_permission` — ENT-16

Role-operation matrix checked before every status change (FR-39, BR-12). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `role_code` | TEXT | no | PK, FK → role.role_code | Role |
| `operation_code` | TEXT | no | PK | Operation, e.g. REGISTER_FINDING, CONFIRM_DEFECT, ASSIGN_SERIAL |

#### `app_user` — ENT-16

User account; holds the minimum personal data (display name only). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `user_id` | TEXT | no | PK | Internal identifier |
| `login` | TEXT | no | UQ | Login name |
| `display_name` | TEXT | no | — | Name shown in records and RPT-02 (personal data, NFR-15) |
| `role_code` | TEXT | no | FK → role.role_code | Exactly one role (FR-27) |
| `dept_code` | TEXT | no | FK → department.dept_code | Department of the user |
| `status` | TEXT | no | — | FR-40 |

#### `item_type` — ENT-03

Component nomenclature item (golden record of the item type); NOT a physical component. Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `item_type_code` | TEXT | no | PK | Golden-record code, e.g. SSD-1T |
| `name` | TEXT | no | — | Standard name |
| `category_code` | TEXT | no | — | Classifier group, e.g. STORAGE, MEMORY (SRC-11 p. 11) |
| `manufacturer` | TEXT | yes | — | Manufacturer, if known |
| `manufacturer_part_no` | TEXT | yes | — | Manufacturer part number, if known |
| `tracked_by_serial` | INTEGER | no | — | Whether items carry a manufacturer serial |
| `status` | TEXT | no | — | Retired types cannot be used in new BOM versions |
| `record_version` | INTEGER | no | — | Golden-record version, incremented by each approved change |

Constraints: `UNIQUE (manufacturer, manufacturer_part_no)`.

#### `item_type_xref` — ENT-03

Cross-reference of source records (warehouse codes, BOM lines, spreadsheet names) to the item-type golden record, with the match rule and the reviewer. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `source_system` | TEXT | no | PK | Where the source record comes from |
| `source_key` | TEXT | no | PK | Key or text of the record in that source |
| `item_type_code` | TEXT | no | FK → item_type.item_type_code | Golden record it was matched to |
| `match_rule` | TEXT | no | — | Rule that matched it (03-master-data-governance §4) |
| `reviewed_by` | TEXT | yes | FK → app_user.user_id | Steward who confirmed a reviewed match |
| `candidate_count` | INTEGER | no | — | Golden records the rule found; more than one = ambiguous, human review required (REV-S2-09) |
| `valid_from` | TEXT | no | PK | When this mapping became current |
| `valid_to` | TEXT | yes | — | When it was superseded; NULL = current. Rows are never changed otherwise (history) |
| `change_reason` | TEXT | yes | — | Why the previous mapping was superseded |

Constraints: `UNIQUE (source_system, source_key) — partial index`; `CHECK (match_rule <> 'M3_REVIEWED_SIMILAR' OR reviewed_by IS NOT NULL)`; `CHECK (candidate_count = 1 OR match_rule = 'M3_REVIEWED_SIMILAR'), -- an ambiguous exact or normalised match goes to human review`; `CHECK (valid_to IS NULL OR valid_from < valid_to)`.

#### `computer_model` — ENT-04

Standard computer model of serial production (PT-02). Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `model_code` | TEXT | no | PK | Model code |
| `name` | TEXT | no | — | Model name |
| `status` | TEXT | no | — | Lifecycle |

#### `bom_version` — ENT-04

Version of the bill of materials of a standard model; changed only by a new version (FR-28). Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `bom_version_id` | TEXT | no | PK | Identifier |
| `model_code` | TEXT | no | FK → computer_model.model_code | Model |
| `version_no` | INTEGER | no | — | Version number |
| `status` | TEXT | no | — | Only APPROVED versions are used in work orders |
| `approved_by` | TEXT | yes | FK → app_user.user_id | Approver (data owner) |
| `approved_at` | TEXT | yes | — | Approval time |

Constraints: `UNIQUE (model_code, version_no)`; `CHECK ((status = 'DRAFT') OR (approved_by IS NOT NULL AND approved_at IS NOT NULL))`.

#### `bom_line` — ENT-04

Line of a BOM version: item type and quantity. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `bom_version_id` | TEXT | no | PK, FK → bom_version.bom_version_id | BOM version |
| `line_no` | INTEGER | no | PK | Line number |
| `item_type_code` | TEXT | no | FK → item_type.item_type_code | Required item type |
| `quantity` | INTEGER | no | — | Quantity per computer |

#### `bom_substitute` — ENT-04

Explicitly allowed substitute (analogue) for a BOM line, used by the BR-08 check. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `bom_version_id` | TEXT | no | PK, FK → bom_line.bom_version_id (composite) | BOM version |
| `line_no` | INTEGER | no | PK, FK → bom_line.line_no (composite) | BOM line |
| `substitute_type_code` | TEXT | no | PK, FK → item_type.item_type_code | Allowed substitute item type |

#### `test_result_code` — ENT-25

Codifier of final-test result codes (FR-28); used by the fallback ranking and the AI context. Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `result_code` | TEXT | no | PK | Code, e.g. E-BOOT-01 |
| `test_step` | TEXT | no | — | Test step the code belongs to |
| `description` | TEXT | no | — | Meaning of the code |
| `status` | TEXT | no | — | Lifecycle |

#### `system_parameter` — ENT-29

Normative parameter kept outside the code (SRC-11 p. 17): AI switch, time limit, tool-call limit. Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `param_code` | TEXT | no | PK | AI_ENABLED, AI_TIMEOUT_S, AI_MAX_TOOL_CALLS, ... |
| `value` | TEXT | no | — | Current value |
| `unit` | TEXT | yes | — | Unit, if any |
| `basis` | TEXT | no | — | Source of the value, e.g. NFR-11 (engineering target, requires validation) |
| `changed_by` | TEXT | no | FK → app_user.user_id | Who changed it last |
| `changed_at` | TEXT | no | — | When |

### Core production flow

#### `work_order` — ENT-01

Work order: a sales order (PT-01) or a production job (PT-02) for N computers. Prototype scope: **partial**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `work_order_id` | TEXT | no | PK | Internal identifier |
| `order_number` | TEXT | no | UQ | Number of DOC-01 |
| `production_type` | TEXT | no | — | Both production types (CP-01.R4) |
| `source_dept_code` | TEXT | no | FK → department.dept_code | Who issued it: a sales department (PT-01) or management (PT-02) |
| `recipient_dept_code` | TEXT | no | FK → department.dept_code | Recipient of the products (BR-10) |
| `quantity_n` | INTEGER | no | — | N computers |
| `bom_version_id` | TEXT | yes | FK → bom_version.bom_version_id | PT-02 only: the BOM version fixed at registration (FR-02, FR-28) |
| `status` | TEXT | no | — | Lifecycle of ENT-01 |
| `registered_by` | TEXT | no | FK → app_user.user_id | Foreman |
| `occurred_at` | TEXT | no | — | Event time of the registration |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |

Constraints: `CHECK (occurred_at <= recorded_at)`; `CHECK ((production_type = 'PT-02' AND bom_version_id IS NOT NULL) OR (production_type = 'PT-01' AND bom_version_id IS NULL))`.

#### `order_config_line` — ENT-01

Individual configuration of a PT-01 order; a line may apply to one product only (OQ-30). Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `work_order_id` | TEXT | no | PK, FK → work_order.work_order_id | PT-01 work order |
| `line_no` | INTEGER | no | PK | Line number |
| `item_type_code` | TEXT | no | FK → item_type.item_type_code | Item type |
| `quantity` | INTEGER | no | — | Quantity per computer |
| `product_id` | TEXT | yes | FK → product.product_id | Optional: the line applies to one product only |

#### `product` — ENT-02

One computer: internal identifier from registration, serial number only after a passed final test. Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `product_id` | TEXT | no | PK | Internal identifier, assigned when the work order is registered (FR-31) |
| `work_order_id` | TEXT | no | FK → work_order.work_order_id | Work order (many products per order) |
| `seq_in_order` | INTEGER | no | — | Position 1 … N in the order |
| `status` | TEXT | no | — | Lifecycle of ENT-02 (spec §12.3) |
| `serial_number` | TEXT | yes | UQ | Serial number (BP-06); NULL until assigned; unique (BR-07, NFR-08) |
| `serial_assigned_at` | TEXT | yes | — | When the serial number was assigned |
| `serial_assigned_by` | TEXT | yes | FK → app_user.user_id | Who assigned it |
| `diag_version` | INTEGER | no | — | Version of the diagnostic case; raised by triggers on a new attempt, a composition change or a cancellation (REV-S2-05) |

Constraints: `UNIQUE (work_order_id, seq_in_order)`; `CHECK ((serial_number IS NULL) = (serial_assigned_at IS NULL))`; `CHECK (serial_number IS NOT NULL OR status NOT IN ('SERIAL_ASSIGNED','HANDED_OVER','COMPLETED'))`.

#### `transfer_note` — ENT-05

Note on the transfer of components from the warehouse (DOC-02), for a work order or for a replacement. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `note_id` | TEXT | no | PK | Identifier |
| `note_number` | TEXT | no | UQ | Number of DOC-02 |
| `work_order_id` | TEXT | yes | FK → work_order.work_order_id | Work order; NULL for a note that delivers replacement items |
| `registered_by` | TEXT | no | FK → app_user.user_id | Foreman |
| `occurred_at` | TEXT | no | — | Date of the note |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |

Constraints: `CHECK (occurred_at <= recorded_at)`.

#### `transfer_note_line` — ENT-05

Line of a transfer note: item type and quantity. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `note_id` | TEXT | no | PK, FK → transfer_note.note_id | Transfer note |
| `line_no` | INTEGER | no | PK | Line number |
| `item_type_code` | TEXT | no | FK → item_type.item_type_code | Item type |
| `quantity` | INTEGER | no | — | Quantity on the note |

#### `component_item` — ENT-06

Physical component instance with an internal identifier (FR-44); assigned to at most one product (BR-15). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `item_id` | TEXT | no | PK | Internal identifier, always assigned (FR-44) |
| `item_type_code` | TEXT | no | FK → item_type.item_type_code | Nomenclature item it belongs to |
| `manufacturer_serial` | TEXT | yes | — | Manufacturer serial number, if any (A-24) |
| `note_id` | TEXT | no | FK → transfer_note.note_id | Transfer note it arrived with (BR-08 condition 1) |
| `status` | TEXT | no | — | Lifecycle of ENT-06 |
| `assigned_product_id` | TEXT | yes | FK → product.product_id | The one product it is reserved for or installed in; one column = at most one product (BR-15) |

Constraints: `UNIQUE (item_type_code, manufacturer_serial)`; `CHECK ((status IN ('RESERVED_FOR_REPLACEMENT','INSTALLED')) = (assigned_product_id IS NOT NULL))`.

#### `reconciliation_discrepancy` — ENT-08

Discrepancy between work order, transfer note and actual components (FR-04). Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `discrepancy_id` | TEXT | no | PK | Identifier |
| `work_order_id` | TEXT | no | FK → work_order.work_order_id | Blocked work order |
| `note_id` | TEXT | no | FK → transfer_note.note_id | Note being reconciled |
| `item_type_code` | TEXT | no | FK → item_type.item_type_code | Item type with the discrepancy |
| `expected_qty` | INTEGER | no | — | Expected quantity |
| `actual_qty` | INTEGER | no | — | Actual quantity |
| `state` | TEXT | no | — | Resolution state |
| `occurred_at` | TEXT | no | — | When the discrepancy was found |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |
| `resolved_at` | TEXT | yes | — | When it was resolved |

Constraints: `CHECK (expected_qty <> actual_qty)`; `CHECK (occurred_at <= recorded_at)`; `CHECK ((state = 'RESOLVED') = (resolved_at IS NOT NULL))`.

#### `assembly_record` — ENT-09

Primary assembly of a product: exactly one per product and one responsible assembler (BR-05). Prototype scope: **partial**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `assembly_id` | TEXT | no | PK | Identifier |
| `product_id` | TEXT | no | FK → product.product_id, UQ | Product; UNIQUE = one record per product (BR-05, BR-19) |
| `assembler_id` | TEXT | no | FK → app_user.user_id | Responsible assembler (RPT-02); never passed to the AI (AI-02) |
| `occurred_at` | TEXT | no | — | Completion of the primary assembly (RPT-01 period) |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |

Constraints: `CHECK (occurred_at <= recorded_at)`.

#### `product_composition` — ENT-26

Composition history: which item was in which product, from when to when (assembly or replacement). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `composition_id` | TEXT | no | PK | Identifier |
| `product_id` | TEXT | no | FK → product.product_id | Product |
| `item_id` | TEXT | no | FK → component_item.item_id | Installed item |
| `source` | TEXT | no | — | How it got into the product |
| `assembly_id` | TEXT | yes | FK → assembly_record.assembly_id | Set when source = ASSEMBLY |
| `replacement_id` | TEXT | yes | FK → replacement.replacement_id | Set when source = REPLACEMENT |
| `installed_at` | TEXT | no | — | Event time of the installation (KPI-05 cohort) |
| `removed_at` | TEXT | yes | — | Event time of the removal; NULL = currently installed |
| `removal_replacement_id` | TEXT | yes | FK → replacement.replacement_id | Replacement that removed it |

Constraints: `UNIQUE (item_id) — partial index`; `CHECK ((source = 'ASSEMBLY' AND assembly_id IS NOT NULL AND replacement_id IS NULL) OR (source = 'REPLACEMENT' AND replacement_id IS NOT NULL AND assembly_id IS NULL))`; `CHECK ((removed_at IS NULL) = (removal_replacement_id IS NULL))`; `CHECK (removed_at IS NULL OR installed_at <= removed_at)`.

### Quality, diagnosis and replacement

#### `incoming_inspection` — ENT-07

Incoming-inspection result of one component item (FR-05); one result per item. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `inspection_id` | TEXT | no | PK | Identifier |
| `item_id` | TEXT | no | FK → component_item.item_id, UQ | Inspected item |
| `result` | TEXT | no | — | Result |
| `description` | TEXT | yes | — | Description of the inspection |
| `inspector_id` | TEXT | no | FK → app_user.user_id | Inspector-tester |
| `occurred_at` | TEXT | no | — | Event time |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |

Constraints: `CHECK (occurred_at <= recorded_at)`.

#### `final_test_attempt` — ENT-10

One final-test attempt; attempts are separate records, never changed (NFR-17). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `attempt_id` | TEXT | no | PK | Identifier |
| `product_id` | TEXT | no | FK → product.product_id | Product |
| `attempt_no` | INTEGER | no | — | Sequence number of the attempt |
| `result` | TEXT | no | — | Result |
| `test_step` | TEXT | no | — | Test step |
| `result_code` | TEXT | yes | FK → test_result_code.result_code | Result code; mandatory for FAILED |
| `symptom` | TEXT | yes | — | Observed symptom |
| `inspector_note` | TEXT | yes | — | Free text of the inspector, for people only: UNTRUSTED, never sent to the AI (AI-11, D-121) |
| `inspector_id` | TEXT | no | FK → app_user.user_id | Inspector-tester |
| `justification_id` | TEXT | yes | FK → retest_justification.justification_id | Mandatory for attempt No. >= 2 (BR-21); used once by an active attempt |
| `occurred_at` | TEXT | no | — | Time the test was performed |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |
| `cancellation_id` | TEXT | yes | FK → record_cancellation.cancellation_id | Set once when the attempt is cancelled (NFR-17); NULL = active |

Constraints: `UNIQUE (justification_id) — partial index`; `UNIQUE (product_id, attempt_no) — partial index`; `UNIQUE (attempt_id, product_id)`; `CHECK ((attempt_no = 1 AND justification_id IS NULL) OR (attempt_no > 1 AND justification_id IS NOT NULL))`; `CHECK (result = 'PASSED' OR result_code IS NOT NULL)`; `CHECK (occurred_at <= recorded_at)`.

#### `diagnostic_finding` — ENT-20

Human finding after a physical check, with mandatory evidence; the only basis of a final-inspection defect (BR-17). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `finding_id` | TEXT | no | PK | Identifier |
| `product_id` | TEXT | no | FK → product.product_id | Product |
| `attempt_id` | TEXT | no | FK → final_test_attempt.attempt_id (composite) | Negative attempt being diagnosed; composite key with product_id (REV-S2-05) |
| `checked_item_id` | TEXT | yes | FK → component_item.item_id | Checked item, if the check concerned one item; must be in the current composition (trigger) |
| `checked_unit` | TEXT | yes | — | Checked unit or assembly operation, if not one item |
| `outcome` | TEXT | no | — | Four outcomes (ENT-20) |
| `evidence` | TEXT | no | — | Description of the check performed (mandatory) |
| `author_id` | TEXT | no | FK → app_user.user_id | Inspector-tester |
| `recommendation_id` | TEXT | yes | FK → diagnostic_recommendation.recommendation_id (composite) | Recommendation that led to the check, if any (information only); same product and attempt (composite key) |
| `occurred_at` | TEXT | no | — | Time of the check |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |
| `cancellation_id` | TEXT | yes | FK → record_cancellation.cancellation_id | Set once when the finding is cancelled (NFR-17); NULL = active |

Constraints: `UNIQUE (finding_id, attempt_id, product_id, checked_item_id)`; `CHECK (checked_item_id IS NOT NULL OR checked_unit IS NOT NULL)`; `CHECK (outcome <> 'COMPONENT_DEFECT_CONFIRMED' OR checked_item_id IS NOT NULL)`; `CHECK (occurred_at <= recorded_at)`.

#### `confirmed_defect` — ENT-11

Confirmed component defect of the incoming or final inspection stage; has no link to any AI record. Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `defect_id` | TEXT | no | PK | Identifier |
| `item_id` | TEXT | no | FK → component_item.item_id | Defective item; one active defect per item, counted once in RPT-03 |
| `stage` | TEXT | no | — | Inspection stage |
| `confirmed_by` | TEXT | no | FK → app_user.user_id | Authorised user |
| `product_id` | TEXT | yes | FK → product.product_id | FINAL only; NULL for INCOMING (BR-20) |
| `attempt_id` | TEXT | yes | FK → final_test_attempt.attempt_id (composite) | FINAL only; composite key with product_id |
| `finding_id` | TEXT | yes | FK → diagnostic_finding.finding_id (composite) | FINAL only: the human finding with evidence (BR-17); composite key with attempt, product, item |
| `inspection_id` | TEXT | yes | FK → incoming_inspection.inspection_id | INCOMING only |
| `note_id` | TEXT | yes | FK → transfer_note.note_id | INCOMING: the note the item came with |
| `work_order_id` | TEXT | yes | FK → work_order.work_order_id | INCOMING: the work order, if the item came under one |
| `occurred_at` | TEXT | no | — | Confirmation time (RPT-03 period) |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |
| `cancellation_id` | TEXT | yes | FK → record_cancellation.cancellation_id | Set once when the defect is cancelled (NFR-17); NULL = active |

Constraints: `UNIQUE (inspection_id) — partial index`; `UNIQUE (finding_id) — partial index`; `UNIQUE (item_id) — partial index`; `CHECK ((stage = 'FINAL' AND product_id IS NOT NULL AND attempt_id IS NOT NULL AND finding_id IS NOT NULL AND inspection_id IS NULL) OR (stage = 'INCOMING' AND product_id IS NULL AND attempt_id IS NULL AND finding_id IS NULL AND inspection_id IS NOT NULL AND note_id IS NOT NULL))`; `CHECK (occurred_at <= recorded_at)`.

#### `replacement` — ENT-12

Component replacement in three stages: request, accepted receipt, installation. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `replacement_id` | TEXT | no | PK | Identifier |
| `defect_id` | TEXT | no | FK → confirmed_defect.defect_id | Confirmed defect being replaced |
| `product_id` | TEXT | yes | FK → product.product_id | Product (final-inspection defects); NULL for incoming defects (A-21) |
| `requested_type_code` | TEXT | no | FK → item_type.item_type_code | Requested item type |
| `requested_by` | TEXT | no | FK → app_user.user_id | Foreman |
| `requested_at` | TEXT | no | — | Event time of the request (KPI-09 start) |
| `status` | TEXT | no | — | Stage reached |
| `accepted_check_id` | TEXT | yes | FK → replacement_receipt_check.check_id | Receipt check that accepted an item |
| `removed_item_id` | TEXT | yes | FK → component_item.item_id | Removed faulty item |
| `installed_item_id` | TEXT | yes | FK → component_item.item_id | Installed replacement item |
| `installed_by` | TEXT | yes | FK → app_user.user_id | Assembler who installed it (A-23) |
| `installed_at` | TEXT | yes | — | Event time of the installation |
| `recorded_at` | TEXT | no | — | Registration time of the request |

Constraints: `CHECK (status NOT IN ('RECEIVED','INSTALLED') OR accepted_check_id IS NOT NULL)`; `CHECK (status <> 'INSTALLED' OR (removed_item_id IS NOT NULL AND installed_item_id IS NOT NULL AND installed_at IS NOT NULL AND product_id IS NOT NULL))`; `CHECK (requested_at <= recorded_at)`.

#### `replacement_receipt_check` — ENT-12

Check of a received replacement item against the four BR-08 conditions; rejected checks are kept. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `check_id` | TEXT | no | PK | Identifier |
| `replacement_id` | TEXT | no | FK → replacement.replacement_id | Replacement request |
| `item_id` | TEXT | no | FK → component_item.item_id | Offered item |
| `note_id` | TEXT | no | FK → transfer_note.note_id | Note it arrived with |
| `c1_note_ok` | INTEGER | no | — | BR-08 (1): received under a transfer note |
| `c2_type_ok` | INTEGER | no | — | BR-08 (2): same type or allowed substitute |
| `c3_inspection_ok` | INTEGER | no | — | BR-08 (3): positive incoming inspection |
| `c4_free_ok` | INTEGER | no | — | BR-08 (4): not assigned to another product |
| `result` | TEXT | no | — | Derived result |
| `checked_by` | TEXT | no | FK → app_user.user_id | Foreman |
| `occurred_at` | TEXT | no | — | Event time (KPI-09 end when ACCEPTED) |
| `recorded_at` | TEXT | no | — | Registration time |

Constraints: `CHECK ((result = 'ACCEPTED') = (c1_note_ok = 1 AND c2_type_ok = 1 AND c3_inspection_ok = 1 AND c4_free_ok = 1))`; `CHECK (occurred_at <= recorded_at)`.

#### `rejects_transfer` — ENT-13

Transfer of a faulty item to the rejects department; one per item (FR-13). Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `transfer_id` | TEXT | no | PK | Identifier |
| `item_id` | TEXT | no | FK → component_item.item_id, UQ | Faulty item; UNIQUE rejects a repeated transfer |
| `defect_id` | TEXT | no | FK → confirmed_defect.defect_id, UQ | Confirmed defect |
| `transferred_by` | TEXT | no | FK → app_user.user_id | Foreman |
| `occurred_at` | TEXT | no | — | Event time |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |

Constraints: `CHECK (occurred_at <= recorded_at)`.

#### `assembly_error_correction` — ENT-21

Correction of a confirmed assembly error; no new assembly record (BR-19). Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `correction_id` | TEXT | no | PK | Identifier |
| `product_id` | TEXT | no | FK → product.product_id | Product |
| `finding_id` | TEXT | no | FK → diagnostic_finding.finding_id, UQ | Finding "assembly error confirmed" |
| `performer_id` | TEXT | no | FK → app_user.user_id | Who corrected it |
| `registered_by` | TEXT | no | FK → app_user.user_id | Foreman |
| `occurred_at` | TEXT | no | — | Event time |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |

Constraints: `CHECK (occurred_at <= recorded_at)`.

#### `diagnosis_suspension` — ENT-22

Suspension and resumption of a diagnosis with a mandatory reason (FR-42, BR-23). Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `suspension_id` | TEXT | no | PK | Identifier |
| `product_id` | TEXT | no | FK → product.product_id | Product |
| `reason` | TEXT | no | — | Mandatory reason |
| `suspended_by` | TEXT | no | FK → app_user.user_id | Who suspended |
| `suspended_at` | TEXT | no | — | When |
| `resumed_by` | TEXT | yes | FK → app_user.user_id | Who resumed |
| `resumed_at` | TEXT | yes | — | When |

Constraints: `UNIQUE (product_id) — partial index`; `CHECK ((resumed_by IS NULL) = (resumed_at IS NULL))`; `CHECK (resumed_at IS NULL OR suspended_at <= resumed_at)`.

#### `retest_justification` — ENT-23

Justification for a repeat final test, one of four kinds (BR-21). Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `justification_id` | TEXT | no | PK | Identifier |
| `product_id` | TEXT | no | FK → product.product_id | Product |
| `kind` | TEXT | no | — | Four kinds |
| `finding_id` | TEXT | no | FK → diagnostic_finding.finding_id | Finding on the current attempt |
| `replacement_id` | TEXT | yes | FK → replacement.replacement_id | Kind REPLACEMENT_INSTALLED |
| `correction_id` | TEXT | yes | FK → assembly_error_correction.correction_id | Kind ASSEMBLY_ERROR_CORRECTED |
| `action_description` | TEXT | no | — | What was done (evidence) |
| `allowed_by` | TEXT | no | FK → app_user.user_id | Foreman |
| `occurred_at` | TEXT | no | — | Event time |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |

Constraints: `CHECK ((kind = 'REPLACEMENT_INSTALLED') = (replacement_id IS NOT NULL))`; `CHECK ((kind = 'ASSEMBLY_ERROR_CORRECTED') = (correction_id IS NOT NULL))`; `CHECK (occurred_at <= recorded_at)`.

### Output: handover, warranty, notifications

#### `handover` — ENT-14

Handover of a product to a manager of the recipient department. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `handover_id` | TEXT | no | PK | Identifier |
| `product_id` | TEXT | no | FK → product.product_id, UQ | Product (one handover) |
| `recipient_dept_code` | TEXT | no | FK → department.dept_code | Department from the work order |
| `manager_name` | TEXT | no | — | Receiving manager (external person, not a user, D-25) |
| `registered_by` | TEXT | no | FK → app_user.user_id | Foreman |
| `occurred_at` | TEXT | no | — | Event time |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |

Constraints: `CHECK (occurred_at <= recorded_at)`.

#### `warranty_card` — ENT-15

Warranty card (DOC-04), issued only after handover; mandatory fields await OQ-07. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `card_id` | TEXT | no | PK | Identifier |
| `card_number` | TEXT | no | UQ | Number of DOC-04 |
| `product_id` | TEXT | no | FK → product.product_id, UQ | Product (one card) |
| `serial_number` | TEXT | no | — | Serial number printed on the card |
| `issued_by` | TEXT | no | FK → app_user.user_id | Foreman (A-10) |
| `occurred_at` | TEXT | no | — | Issue time |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `recorded_at` | TEXT | no | — | Registration time |

Constraints: `CHECK (occurred_at <= recorded_at)`.

#### `warehouse_notification` — ENT-08

Outbox of electronic notifications to the warehouse (FR-38): a discrepancy or a replacement request. Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `notification_id` | TEXT | no | PK | Identifier |
| `kind` | TEXT | no | — | Kind |
| `discrepancy_id` | TEXT | yes | FK → reconciliation_discrepancy.discrepancy_id | For DISCREPANCY |
| `replacement_id` | TEXT | yes | FK → replacement.replacement_id | For REPLACEMENT_REQUEST |
| `created_at` | TEXT | no | — | When it was created |
| `delivery_status` | TEXT | no | — | Exchange method: OQ-10 |

Constraints: `CHECK ((kind = 'DISCREPANCY' AND discrepancy_id IS NOT NULL AND replacement_id IS NULL) OR (kind = 'REPLACEMENT_REQUEST' AND replacement_id IS NOT NULL AND discrepancy_id IS NULL))`.

### Reporting: spreadsheet import

#### `import_batch` — ENT-19

One uploaded spreadsheet file; a file with any error is rejected as a whole (FR-26). Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `batch_id` | TEXT | no | PK | Identifier |
| `file_name` | TEXT | no | — | Original file name |
| `file_sha256` | TEXT | no | — | File hash (evidence) |
| `template_code` | TEXT | no | — | Approved template (OQ-08) |
| `template_version` | INTEGER | no | — | Template version |
| `status` | TEXT | no | — | Whole-file decision |
| `error_count` | INTEGER | no | — | Number of errors found |
| `error_report` | TEXT | yes | — | Error protocol (rows without a date, unmatched keys) |
| `loaded_by` | TEXT | no | FK → app_user.user_id | Foreman |
| `loaded_at` | TEXT | no | — | Registration (load) time; never an event time |

Constraints: `CHECK ((status = 'ACCEPTED') = (error_count = 0))`.

#### `import_row` — ENT-19

Row of an accepted file, matched by event key; duplicates are kept but excluded (FR-45, BR-22). Prototype scope: **no**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `batch_id` | TEXT | no | PK, FK → import_batch.batch_id | Batch |
| `row_no` | INTEGER | no | PK | Row number in the file |
| `event_kind` | TEXT | no | — | Kind of historical event |
| `event_key` | TEXT | no | — | Event key (spec §14.1) |
| `product_ref` | TEXT | yes | — | Product identifier from the file |
| `production_type` | TEXT | yes | — | For ASSEMBLY rows |
| `assembler_ref` | TEXT | yes | — | For ASSEMBLY / TEST_ATTEMPT rows (RPT-02) |
| `attempt_no` | INTEGER | yes | — | For TEST_ATTEMPT rows |
| `result` | TEXT | yes | — | For TEST_ATTEMPT rows |
| `item_ref` | TEXT | yes | — | For DEFECT rows: internal id or "type + manufacturer serial" |
| `item_type_code` | TEXT | yes | FK → item_type.item_type_code | For DEFECT rows |
| `stage` | TEXT | yes | — | For DEFECT rows |
| `occurred_at` | TEXT | no | — | Event time from the file (a date only = 00:00 with INCOMPLETE) |
| `occurred_at_quality` | TEXT | no | — | BR-24 |
| `dedup_status` | TEXT | no | — | Result of matching |
| `duplicate_of` | TEXT | yes | — | Matched system record or earlier row |

Constraints: `CHECK ((dedup_status = 'EXCLUDED_DUPLICATE') = (duplicate_of IS NOT NULL))`.

### AI assistance, audit and tool calls

#### `diagnostic_recommendation` — ENT-17

Draft recommendation from the AI or the fallback ranking; information only, never evidence. Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `recommendation_id` | TEXT | no | PK | Identifier |
| `product_id` | TEXT | no | FK → product.product_id | Product under diagnosis |
| `attempt_id` | TEXT | no | FK → final_test_attempt.attempt_id (composite) | Negative attempt; composite key with product_id |
| `source` | TEXT | no | — | Producer |
| `outcome` | TEXT | no | — | Valid, abstained, invalid, timeout/unavailable (spec §18.1) |
| `shown_to_user` | INTEGER | no | — | Shown only if valid (EARS-13) |
| `validation_result` | TEXT | no | — | Result of the deterministic checks V1 … V9 |
| `model_id` | TEXT | yes | — | Model identifier (AI only) |
| `model_version` | TEXT | yes | — | Model version (AI-12) |
| `prompt_version` | TEXT | yes | — | Prompt version (AI-12) |
| `contract_version` | TEXT | no | — | Diagnostic-context contract version (DC-01) |
| `context_sha256` | TEXT | no | — | SHA-256 of context_snapshot (REV-S2-07) |
| `response_json` | TEXT | yes | — | Raw response (AI only), bounded; audit role only (REV-S2-07) |
| `requested_by` | TEXT | no | FK → app_user.user_id | Inspector who asked |
| `requested_at` | TEXT | no | — | Request time |
| `responded_at` | TEXT | yes | — | Response time; NULL on timeout |
| `case_version` | INTEGER | no | — | product.diag_version when the request was made; a stale recommendation cannot be accepted (REV-S2-05) |
| `context_snapshot` | TEXT | no | — | Bounded, sanitised DC-01 context given to the model: reproducible evidence (REV-S2-07) |
| `diag_request_id` | TEXT | no | — | Shared identifier of one diagnostic request: the AI record and the FALLBACK record of the request carry the same value; equals request_id of the DC-01 snapshot (TASK 08C, D-101) |

Constraints: `UNIQUE (diag_request_id, source)`; `UNIQUE (recommendation_id, attempt_id, product_id)`; `CHECK (source = 'AI' OR (outcome = 'V' AND model_id IS NULL))`; `CHECK (shown_to_user = 0 OR outcome = 'V')`; `CHECK (outcome <> 'T' OR responded_at IS NULL)`.

#### `recommendation_candidate` — ENT-17

Candidate item of a recommendation (1 to 3), always an item of the product's current composition. Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `recommendation_id` | TEXT | no | PK, FK → diagnostic_recommendation.recommendation_id | Recommendation |
| `rank` | INTEGER | no | PK | Rank 1 … 3 (AI-03) |
| `item_id` | TEXT | no | FK → component_item.item_id | Suspected item |
| `confidence` | TEXT | yes | — | AI confidence category |
| `fallback_score` | INTEGER | yes | — | Fallback only: number of confirmed defects of the type for the code |

Constraints: `UNIQUE (recommendation_id, item_id)`.

#### `candidate_evidence` — ENT-17

Evidence reference of a candidate: points to a field of the context snapshot (AI-08). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `recommendation_id` | TEXT | no | PK, FK → recommendation_candidate.recommendation_id (composite) | Recommendation |
| `rank` | INTEGER | no | PK, FK → recommendation_candidate.rank (composite) | Candidate rank |
| `ref_seq` | INTEGER | no | PK | Order of the reference |
| `ref_kind` | TEXT | no | — | What it points to |
| `ref_id` | TEXT | no | — | Identifier inside the context snapshot |

#### `recommendation_decision` — ENT-17

Human decision on a recommendation: accept a candidate for checking or reject; changes no business data (FR-21). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `decision_id` | TEXT | no | PK | Identifier |
| `recommendation_id` | TEXT | no | FK → diagnostic_recommendation.recommendation_id, UQ | One decision per recommendation |
| `decision` | TEXT | no | — | Decision |
| `accepted_rank` | INTEGER | yes | FK → recommendation_candidate.rank (composite) | Candidate chosen for the physical check |
| `comment` | TEXT | yes | — | Optional comment |
| `decided_by` | TEXT | no | FK → app_user.user_id | Inspector-tester |
| `decided_at` | TEXT | no | — | Time of the decision |

Constraints: `CHECK ((decision = 'ACCEPT_FOR_CHECK') = (accepted_rank IS NOT NULL))`.

#### `tool_call_log` — ENT-27

Log of every MCP tool call made for a recommendation, including denied calls. Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `call_id` | TEXT | no | PK | Identifier |
| `recommendation_id` | TEXT | no | FK → diagnostic_recommendation.recommendation_id | Session |
| `seq_no` | INTEGER | no | — | Order in the session |
| `tool_name` | TEXT | no | — | Requested tool, as asked by the model |
| `allowed` | INTEGER | no | — | 1 only for the three allow-listed tools |
| `arguments_json` | TEXT | no | — | Arguments after scope binding |
| `status` | TEXT | no | — | Outcome |
| `result_sha256` | TEXT | yes | — | Hash of the returned data |
| `error_code` | TEXT | yes | — | Error code, if any |
| `started_at` | TEXT | no | — | Start time |
| `duration_ms` | INTEGER | yes | — | Duration |

Constraints: `UNIQUE (recommendation_id, seq_no)`; `CHECK (allowed = 1 OR status = 'DENIED')`; `CHECK (allowed = 0 OR tool_name IN ('get_test_result','get_product_components','get_component_failure_statistics'))`.

#### `audit_log` — ENT-18

Append-only audit log with a hash chain; every status change, account change and refusal (FR-29). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `audit_id` | INTEGER | no | PK | Sequence number |
| `entity_table` | TEXT | no | — | Table of the changed record |
| `entity_id` | TEXT | no | — | Identifier of the changed record |
| `operation` | TEXT | no | — | Operation code or REFUSED:<code> |
| `old_value_json` | TEXT | yes | — | Old value |
| `new_value_json` | TEXT | yes | — | New value |
| `actor_kind` | TEXT | no | — | Who acted |
| `actor_user_id` | TEXT | yes | FK → app_user.user_id | User, if actor_kind = USER |
| `reason` | TEXT | yes | — | Reason (mandatory for corrections, BR-24) |
| `recorded_at` | TEXT | no | — | Time |
| `prev_hash` | TEXT | no | — | Hash of the previous entry |
| `entry_hash` | TEXT | no | UQ | Hash of this entry (tamper evidence) |

Constraints: `CHECK ((actor_kind = 'USER') = (actor_user_id IS NOT NULL))`.

#### `record_cancellation` — ENT-28

Cancellation of an immutable record (attempt, finding, defect) with a reason; the only way to correct it (NFR-17). Prototype scope: **yes**.

| Column | Type | Null | Key | Description |
|---|---|---|---|---|
| `cancellation_id` | TEXT | no | PK | Identifier |
| `target_table` | TEXT | no | — | Cancelled record kind |
| `target_id` | TEXT | no | — | Cancelled record |
| `reason` | TEXT | no | — | Mandatory reason |
| `cancelled_by` | TEXT | no | FK → app_user.user_id | Author |
| `recorded_at` | TEXT | no | — | Time |

Constraints: `UNIQUE (target_table, target_id)`.
<!-- DATA-DICTIONARY:END -->

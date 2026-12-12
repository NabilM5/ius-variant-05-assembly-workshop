-- Logical relational model of the AW ICS (assembly workshop information and control system), Variant 5.
-- Stage 2 (TASK 07, corrected in TASK 08: REV-S2-05, REV-S2-07, REV-S2-09), PRELIMINARY PROPOSAL — TG-S1 (teacher review of
-- Stage 1) not received; not approved by the student.
--
-- What this file is: the logical data model written as SQL DDL, so that keys, relationships and integrity rules can be
-- checked by a machine (validation/scripts/validate_stage2.py loads it into an in-memory SQLite database).
-- What it is NOT: a migration. Since TASK 08C the educational prototype (src/aw_ics/) builds its SQLite database from this
-- file unchanged, so the prototype enforces exactly these keys and triggers; the design validator still checks it on its own.
--
-- Dialect: SQLite 3.45 (the prototype engine, D-80). PostgreSQL mapping for the production proposal:
-- TEXT ids -> text / uuid; TEXT timestamps -> timestamptz; INTEGER flags -> boolean; triggers -> PL/pgSQL triggers;
-- the MCP views get a read-only role (docs/stage-02/06-technical-architecture.md §5).
--
-- Conventions
-- * Every table has a "-- @table" line: group (master | core | quality | output | reporting | ai_audit), the Stage 1
--   information object it implements (ENT-xx; ENT-24 … ENT-29 are new, proposed in specs/002-stage-two/spec.md §6),
--   prototype scope (yes | partial | no) and a description. The data dictionary and the logical ER views are generated
--   from these lines and the column comments (diagrams/stage-02/tools/gen_from_model.py).
-- * Event records carry three time attributes (BR-24): occurred_at (event time), occurred_at_quality, recorded_at
--   (registration time, set by the system). Timestamps are ISO 8601 with the MSK offset, e.g. 2026-11-30T23:59:00+03:00.
--   An imported date without a time is stored as 00:00 of that day with quality INCOMPLETE.
-- * Business status changes, defects and AI outputs are separate records; an AI recommendation never becomes a
--   business record by itself (BR-13, BR-17, CP-05).
-- * Cross-record rules (REV-S2-05) use composite foreign keys where a key can express them (finding ↔ attempt ↔ product,
--   defect ↔ finding ↔ attempt ↔ product ↔ item, decision ↔ candidate ↔ recommendation) and triggers where it cannot
--   (current composition, current attempt, cancellation, permissions, case version). Ordinary single-column foreign keys
--   alone would NOT enforce these rules. The domain services check the same rules first, inside one transaction (CP-04).
-- * Immutable records (attempt, finding, defect) are corrected by cancellation (ENT-28): the cancellation record is
--   inserted and a trigger sets the target's cancellation_id once. Uniqueness rules apply to active rows only (partial
--   unique indexes), so a corrected record can be entered without breaking them.

PRAGMA foreign_keys = ON;

-- =====================================================================================================================
-- MASTER DATA (BP-10, ARCH-08, ARCH-09)
-- =====================================================================================================================

-- @table department | group=master | ent=ENT-24 | prototype=partial | desc=Organisational unit: the workshop, its management and the four adjacent departments (warehouse, rejects department, retail sales, wholesale and dealer)
CREATE TABLE department (
  dept_code              TEXT PRIMARY KEY,                    -- Code, e.g. WAREHOUSE, REJECTS, RETAIL_SALES, WHOLESALE_DEALER
  name                   TEXT NOT NULL,                       -- Display name (Russian in the interface, NFR-14)
  kind                   TEXT NOT NULL CHECK (kind IN ('WORKSHOP','MANAGEMENT','ADJACENT')), -- Place relative to the workshop
  is_product_recipient   INTEGER NOT NULL DEFAULT 0 CHECK (is_product_recipient IN (0,1)) -- 1 only for the two sales departments (BR-10)
);

-- @table role | group=master | ent=ENT-16 | prototype=yes | desc=User role (assembler, inspector-tester, foreman, administrator, management)
CREATE TABLE role (
  role_code              TEXT PRIMARY KEY,                    -- ASSEMBLER, INSPECTOR, FOREMAN, ADMIN, MANAGEMENT
  name                   TEXT NOT NULL                        -- Display name
);

-- @table role_permission | group=master | ent=ENT-16 | prototype=yes | desc=Role-operation matrix checked before every status change (FR-39, BR-12)
CREATE TABLE role_permission (
  role_code              TEXT NOT NULL REFERENCES role(role_code), -- Role
  operation_code         TEXT NOT NULL,                       -- Operation, e.g. REGISTER_FINDING, CONFIRM_DEFECT, ASSIGN_SERIAL
  PRIMARY KEY (role_code, operation_code)
);

-- @table app_user | group=master | ent=ENT-16 | prototype=yes | desc=User account; holds the minimum personal data (display name only)
CREATE TABLE app_user (
  user_id                TEXT PRIMARY KEY,                    -- Internal identifier
  login                  TEXT NOT NULL UNIQUE,                -- Login name
  display_name           TEXT NOT NULL,                       -- Name shown in records and RPT-02 (personal data, NFR-15)
  role_code              TEXT NOT NULL REFERENCES role(role_code), -- Exactly one role (FR-27)
  dept_code              TEXT NOT NULL REFERENCES department(dept_code), -- Department of the user
  status                 TEXT NOT NULL CHECK (status IN ('ACTIVE','BLOCKED')) -- FR-40
);

-- @table item_type | group=master | ent=ENT-03 | prototype=yes | desc=Component nomenclature item (golden record of the item type); NOT a physical component
CREATE TABLE item_type (
  item_type_code         TEXT PRIMARY KEY,                    -- Golden-record code, e.g. SSD-1T
  name                   TEXT NOT NULL,                       -- Standard name
  category_code          TEXT NOT NULL,                       -- Classifier group, e.g. STORAGE, MEMORY (SRC-11 p. 11)
  manufacturer           TEXT,                                -- Manufacturer, if known
  manufacturer_part_no   TEXT,                                -- Manufacturer part number, if known
  tracked_by_serial      INTEGER NOT NULL CHECK (tracked_by_serial IN (0,1)), -- Whether items carry a manufacturer serial
  status                 TEXT NOT NULL CHECK (status IN ('ACTIVE','RETIRED')), -- Retired types cannot be used in new BOM versions
  record_version         INTEGER NOT NULL DEFAULT 1,          -- Golden-record version, incremented by each approved change
  UNIQUE (manufacturer, manufacturer_part_no)
);

-- @table item_type_xref | group=master | ent=ENT-03 | prototype=no | desc=Cross-reference of source records (warehouse codes, BOM lines, spreadsheet names) to the item-type golden record, with the match rule and the reviewer
CREATE TABLE item_type_xref (
  source_system          TEXT NOT NULL CHECK (source_system IN ('WAREHOUSE_NOTE','BOM_SPEC','SPREADSHEET')), -- Where the source record comes from
  source_key             TEXT NOT NULL,                       -- Key or text of the record in that source
  item_type_code         TEXT NOT NULL REFERENCES item_type(item_type_code), -- Golden record it was matched to
  match_rule             TEXT NOT NULL CHECK (match_rule IN ('M1_EXACT_PART','M2_NORMALISED_PART','M3_REVIEWED_SIMILAR')), -- Rule that matched it (03-master-data-governance §4)
  reviewed_by            TEXT REFERENCES app_user(user_id),   -- Steward who confirmed a reviewed match
  candidate_count        INTEGER NOT NULL CHECK (candidate_count >= 1), -- Golden records the rule found; more than one = ambiguous, human review required (REV-S2-09)
  valid_from             TEXT NOT NULL,                       -- When this mapping became current
  valid_to               TEXT,                                -- When it was superseded; NULL = current. Rows are never changed otherwise (history)
  change_reason          TEXT,                                -- Why the previous mapping was superseded
  PRIMARY KEY (source_system, source_key, valid_from),
  CHECK (match_rule <> 'M3_REVIEWED_SIMILAR' OR reviewed_by IS NOT NULL),
  CHECK (candidate_count = 1 OR match_rule = 'M3_REVIEWED_SIMILAR'), -- an ambiguous exact or normalised match goes to human review
  CHECK (valid_to IS NULL OR valid_from < valid_to)
);
CREATE UNIQUE INDEX ux_xref_current ON item_type_xref(source_system, source_key) WHERE valid_to IS NULL; -- one current mapping per source record

-- @table computer_model | group=master | ent=ENT-04 | prototype=no | desc=Standard computer model of serial production (PT-02)
CREATE TABLE computer_model (
  model_code             TEXT PRIMARY KEY,                    -- Model code
  name                   TEXT NOT NULL,                       -- Model name
  status                 TEXT NOT NULL CHECK (status IN ('ACTIVE','RETIRED')) -- Lifecycle
);

-- @table bom_version | group=master | ent=ENT-04 | prototype=no | desc=Version of the bill of materials of a standard model; changed only by a new version (FR-28)
CREATE TABLE bom_version (
  bom_version_id         TEXT PRIMARY KEY,                    -- Identifier
  model_code             TEXT NOT NULL REFERENCES computer_model(model_code), -- Model
  version_no             INTEGER NOT NULL CHECK (version_no >= 1), -- Version number
  status                 TEXT NOT NULL CHECK (status IN ('DRAFT','APPROVED','RETIRED')), -- Only APPROVED versions are used in work orders
  approved_by            TEXT REFERENCES app_user(user_id),   -- Approver (data owner)
  approved_at            TEXT,                                -- Approval time
  UNIQUE (model_code, version_no),
  CHECK ((status = 'DRAFT') OR (approved_by IS NOT NULL AND approved_at IS NOT NULL))
);

-- @table bom_line | group=master | ent=ENT-04 | prototype=no | desc=Line of a BOM version: item type and quantity
CREATE TABLE bom_line (
  bom_version_id         TEXT NOT NULL REFERENCES bom_version(bom_version_id), -- BOM version
  line_no                INTEGER NOT NULL,                    -- Line number
  item_type_code         TEXT NOT NULL REFERENCES item_type(item_type_code), -- Required item type
  quantity               INTEGER NOT NULL CHECK (quantity > 0), -- Quantity per computer
  PRIMARY KEY (bom_version_id, line_no)
);

-- @table bom_substitute | group=master | ent=ENT-04 | prototype=no | desc=Explicitly allowed substitute (analogue) for a BOM line, used by the BR-08 check
CREATE TABLE bom_substitute (
  bom_version_id         TEXT NOT NULL,                       -- BOM version
  line_no                INTEGER NOT NULL,                    -- BOM line
  substitute_type_code   TEXT NOT NULL REFERENCES item_type(item_type_code), -- Allowed substitute item type
  PRIMARY KEY (bom_version_id, line_no, substitute_type_code),
  FOREIGN KEY (bom_version_id, line_no) REFERENCES bom_line(bom_version_id, line_no)
);

-- @table test_result_code | group=master | ent=ENT-25 | prototype=yes | desc=Codifier of final-test result codes (FR-28); used by the fallback ranking and the AI context
CREATE TABLE test_result_code (
  result_code            TEXT PRIMARY KEY,                    -- Code, e.g. E-BOOT-01
  test_step              TEXT NOT NULL,                       -- Test step the code belongs to
  description            TEXT NOT NULL,                       -- Meaning of the code
  status                 TEXT NOT NULL CHECK (status IN ('ACTIVE','RETIRED')) -- Lifecycle
);

-- @table system_parameter | group=master | ent=ENT-29 | prototype=yes | desc=Normative parameter kept outside the code (SRC-11 p. 17): AI switch, time limit, tool-call limit
CREATE TABLE system_parameter (
  param_code             TEXT PRIMARY KEY,                    -- AI_ENABLED, AI_TIMEOUT_S, AI_MAX_TOOL_CALLS, ...
  value                  TEXT NOT NULL,                       -- Current value
  unit                   TEXT,                                -- Unit, if any
  basis                  TEXT NOT NULL,                       -- Source of the value, e.g. NFR-11 (engineering target, requires validation)
  changed_by             TEXT NOT NULL REFERENCES app_user(user_id), -- Who changed it last
  changed_at             TEXT NOT NULL                        -- When
);

-- =====================================================================================================================
-- CORE PRODUCTION FLOW (BP-01, BP-03; ARCH-01 … ARCH-03)
-- =====================================================================================================================

-- @table work_order | group=core | ent=ENT-01 | prototype=partial | desc=Work order: a sales order (PT-01) or a production job (PT-02) for N computers
CREATE TABLE work_order (
  work_order_id          TEXT PRIMARY KEY,                    -- Internal identifier
  order_number           TEXT NOT NULL UNIQUE,                -- Number of DOC-01
  production_type        TEXT NOT NULL CHECK (production_type IN ('PT-01','PT-02')), -- Both production types (CP-01.R4)
  source_dept_code       TEXT NOT NULL REFERENCES department(dept_code), -- Who issued it: a sales department (PT-01) or management (PT-02)
  recipient_dept_code    TEXT NOT NULL REFERENCES department(dept_code) CHECK (recipient_dept_code IN ('RETAIL_SALES','WHOLESALE_DEALER')), -- Recipient of the products (BR-10)
  quantity_n             INTEGER NOT NULL CHECK (quantity_n >= 1), -- N computers
  bom_version_id         TEXT REFERENCES bom_version(bom_version_id), -- PT-02 only: the BOM version fixed at registration (FR-02, FR-28)
  status                 TEXT NOT NULL CHECK (status IN ('REGISTERED','CHECKED','BLOCKED_DISCREPANCY','FULFILLED')), -- Lifecycle of ENT-01
  registered_by          TEXT NOT NULL REFERENCES app_user(user_id), -- Foreman
  occurred_at            TEXT NOT NULL,                       -- Event time of the registration
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  CHECK (occurred_at <= recorded_at),
  CHECK ((production_type = 'PT-02' AND bom_version_id IS NOT NULL) OR (production_type = 'PT-01' AND bom_version_id IS NULL))
);

-- @table order_config_line | group=core | ent=ENT-01 | prototype=no | desc=Individual configuration of a PT-01 order; a line may apply to one product only (OQ-30)
CREATE TABLE order_config_line (
  work_order_id          TEXT NOT NULL REFERENCES work_order(work_order_id), -- PT-01 work order
  line_no                INTEGER NOT NULL,                    -- Line number
  item_type_code         TEXT NOT NULL REFERENCES item_type(item_type_code), -- Item type
  quantity               INTEGER NOT NULL CHECK (quantity > 0), -- Quantity per computer
  product_id             TEXT REFERENCES product(product_id), -- Optional: the line applies to one product only
  PRIMARY KEY (work_order_id, line_no)
);

-- @table product | group=core | ent=ENT-02 | prototype=yes | desc=One computer: internal identifier from registration, serial number only after a passed final test
CREATE TABLE product (
  product_id             TEXT PRIMARY KEY,                    -- Internal identifier, assigned when the work order is registered (FR-31)
  work_order_id          TEXT NOT NULL REFERENCES work_order(work_order_id), -- Work order (many products per order)
  seq_in_order           INTEGER NOT NULL CHECK (seq_in_order >= 1), -- Position 1 … N in the order
  status                 TEXT NOT NULL CHECK (status IN ('CREATED','ASSEMBLED','UNDER_DIAGNOSIS','DIAGNOSIS_SUSPENDED','AWAITING_REPLACEMENT','AWAITING_RETEST','TEST_PASSED','SERIAL_ASSIGNED','HANDED_OVER','COMPLETED')), -- Lifecycle of ENT-02 (spec §12.3)
  serial_number          TEXT UNIQUE,                         -- Serial number (BP-06); NULL until assigned; unique (BR-07, NFR-08)
  serial_assigned_at     TEXT,                                -- When the serial number was assigned
  serial_assigned_by     TEXT REFERENCES app_user(user_id),   -- Who assigned it
  diag_version           INTEGER NOT NULL DEFAULT 0 CHECK (diag_version >= 0), -- Version of the diagnostic case; raised by triggers on a new attempt, a composition change or a cancellation (REV-S2-05)
  UNIQUE (work_order_id, seq_in_order),
  CHECK ((serial_number IS NULL) = (serial_assigned_at IS NULL)),
  CHECK (serial_number IS NOT NULL OR status NOT IN ('SERIAL_ASSIGNED','HANDED_OVER','COMPLETED'))
);

-- @table transfer_note | group=core | ent=ENT-05 | prototype=no | desc=Note on the transfer of components from the warehouse (DOC-02), for a work order or for a replacement
CREATE TABLE transfer_note (
  note_id                TEXT PRIMARY KEY,                    -- Identifier
  note_number            TEXT NOT NULL UNIQUE,                -- Number of DOC-02
  work_order_id          TEXT REFERENCES work_order(work_order_id), -- Work order; NULL for a note that delivers replacement items
  registered_by          TEXT NOT NULL REFERENCES app_user(user_id), -- Foreman
  occurred_at            TEXT NOT NULL,                       -- Date of the note
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  CHECK (occurred_at <= recorded_at)
);

-- @table transfer_note_line | group=core | ent=ENT-05 | prototype=no | desc=Line of a transfer note: item type and quantity
CREATE TABLE transfer_note_line (
  note_id                TEXT NOT NULL REFERENCES transfer_note(note_id), -- Transfer note
  line_no                INTEGER NOT NULL,                    -- Line number
  item_type_code         TEXT NOT NULL REFERENCES item_type(item_type_code), -- Item type
  quantity               INTEGER NOT NULL CHECK (quantity > 0), -- Quantity on the note
  PRIMARY KEY (note_id, line_no)
);

-- @table component_item | group=core | ent=ENT-06 | prototype=yes | desc=Physical component instance with an internal identifier (FR-44); assigned to at most one product (BR-15)
CREATE TABLE component_item (
  item_id                TEXT PRIMARY KEY,                    -- Internal identifier, always assigned (FR-44)
  item_type_code         TEXT NOT NULL REFERENCES item_type(item_type_code), -- Nomenclature item it belongs to
  manufacturer_serial    TEXT,                                -- Manufacturer serial number, if any (A-24)
  note_id                TEXT NOT NULL REFERENCES transfer_note(note_id), -- Transfer note it arrived with (BR-08 condition 1)
  status                 TEXT NOT NULL CHECK (status IN ('RECEIVED','INSPECTION_PASSED','DEFECTIVE_INCOMING','RESERVED_FOR_REPLACEMENT','INSTALLED','REMOVED_FAULTY','TRANSFERRED_TO_REJECTS')), -- Lifecycle of ENT-06
  assigned_product_id    TEXT REFERENCES product(product_id), -- The one product it is reserved for or installed in; one column = at most one product (BR-15)
  UNIQUE (item_type_code, manufacturer_serial),
  CHECK ((status IN ('RESERVED_FOR_REPLACEMENT','INSTALLED')) = (assigned_product_id IS NOT NULL))
);

-- @table reconciliation_discrepancy | group=core | ent=ENT-08 | prototype=no | desc=Discrepancy between work order, transfer note and actual components (FR-04)
CREATE TABLE reconciliation_discrepancy (
  discrepancy_id         TEXT PRIMARY KEY,                    -- Identifier
  work_order_id          TEXT NOT NULL REFERENCES work_order(work_order_id), -- Blocked work order
  note_id                TEXT NOT NULL REFERENCES transfer_note(note_id), -- Note being reconciled
  item_type_code         TEXT NOT NULL REFERENCES item_type(item_type_code), -- Item type with the discrepancy
  expected_qty           INTEGER NOT NULL CHECK (expected_qty >= 0), -- Expected quantity
  actual_qty             INTEGER NOT NULL CHECK (actual_qty >= 0), -- Actual quantity
  state                  TEXT NOT NULL CHECK (state IN ('OPEN','RESOLVED')), -- Resolution state
  occurred_at            TEXT NOT NULL,                       -- When the discrepancy was found
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  resolved_at            TEXT,                                -- When it was resolved
  CHECK (expected_qty <> actual_qty),
  CHECK (occurred_at <= recorded_at),
  CHECK ((state = 'RESOLVED') = (resolved_at IS NOT NULL))
);

-- @table incoming_inspection | group=quality | ent=ENT-07 | prototype=no | desc=Incoming-inspection result of one component item (FR-05); one result per item
CREATE TABLE incoming_inspection (
  inspection_id          TEXT PRIMARY KEY,                    -- Identifier
  item_id                TEXT NOT NULL UNIQUE REFERENCES component_item(item_id), -- Inspected item
  result                 TEXT NOT NULL CHECK (result IN ('PASSED','FAILED')), -- Result
  description            TEXT,                                -- Description of the inspection
  inspector_id           TEXT NOT NULL REFERENCES app_user(user_id), -- Inspector-tester
  occurred_at            TEXT NOT NULL,                       -- Event time
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  CHECK (occurred_at <= recorded_at)
);

-- @table assembly_record | group=core | ent=ENT-09 | prototype=partial | desc=Primary assembly of a product: exactly one per product and one responsible assembler (BR-05)
CREATE TABLE assembly_record (
  assembly_id            TEXT PRIMARY KEY,                    -- Identifier
  product_id             TEXT NOT NULL UNIQUE REFERENCES product(product_id), -- Product; UNIQUE = one record per product (BR-05, BR-19)
  assembler_id           TEXT NOT NULL REFERENCES app_user(user_id), -- Responsible assembler (RPT-02); never passed to the AI (AI-02)
  occurred_at            TEXT NOT NULL,                       -- Completion of the primary assembly (RPT-01 period)
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  CHECK (occurred_at <= recorded_at)
);

-- @table product_composition | group=core | ent=ENT-26 | prototype=yes | desc=Composition history: which item was in which product, from when to when (assembly or replacement)
CREATE TABLE product_composition (
  composition_id         TEXT PRIMARY KEY,                    -- Identifier
  product_id             TEXT NOT NULL REFERENCES product(product_id), -- Product
  item_id                TEXT NOT NULL REFERENCES component_item(item_id), -- Installed item
  source                 TEXT NOT NULL CHECK (source IN ('ASSEMBLY','REPLACEMENT')), -- How it got into the product
  assembly_id            TEXT REFERENCES assembly_record(assembly_id), -- Set when source = ASSEMBLY
  replacement_id         TEXT REFERENCES replacement(replacement_id), -- Set when source = REPLACEMENT
  installed_at           TEXT NOT NULL,                       -- Event time of the installation (KPI-05 cohort)
  removed_at             TEXT,                                -- Event time of the removal; NULL = currently installed
  removal_replacement_id TEXT REFERENCES replacement(replacement_id), -- Replacement that removed it
  CHECK ((source = 'ASSEMBLY' AND assembly_id IS NOT NULL AND replacement_id IS NULL) OR (source = 'REPLACEMENT' AND replacement_id IS NOT NULL AND assembly_id IS NULL)),
  CHECK ((removed_at IS NULL) = (removal_replacement_id IS NULL)),
  CHECK (removed_at IS NULL OR installed_at <= removed_at)
);
CREATE UNIQUE INDEX ux_composition_open_item ON product_composition(item_id) WHERE removed_at IS NULL; -- an item is in one product at a time

-- =====================================================================================================================
-- QUALITY, DIAGNOSIS AND REPLACEMENT (BP-02, BP-04, BP-05; ARCH-04, ARCH-05)
-- =====================================================================================================================

-- @table final_test_attempt | group=quality | ent=ENT-10 | prototype=yes | desc=One final-test attempt; attempts are separate records, never changed (NFR-17)
CREATE TABLE final_test_attempt (
  attempt_id             TEXT PRIMARY KEY,                    -- Identifier
  product_id             TEXT NOT NULL REFERENCES product(product_id), -- Product
  attempt_no             INTEGER NOT NULL CHECK (attempt_no >= 1), -- Sequence number of the attempt
  result                 TEXT NOT NULL CHECK (result IN ('PASSED','FAILED')), -- Result
  test_step              TEXT NOT NULL,                       -- Test step
  result_code            TEXT REFERENCES test_result_code(result_code), -- Result code; mandatory for FAILED
  symptom                TEXT,                                -- Observed symptom
  inspector_note         TEXT,                                -- Free text of the inspector, for people only: UNTRUSTED, never sent to the AI (AI-11, D-121)
  inspector_id           TEXT NOT NULL REFERENCES app_user(user_id), -- Inspector-tester
  justification_id       TEXT REFERENCES retest_justification(justification_id), -- Mandatory for attempt No. >= 2 (BR-21); used once by an active attempt
  occurred_at            TEXT NOT NULL,                       -- Time the test was performed
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  cancellation_id        TEXT REFERENCES record_cancellation(cancellation_id), -- Set once when the attempt is cancelled (NFR-17); NULL = active
  UNIQUE (attempt_id, product_id),                            -- target of the composite keys of findings, defects and recommendations
  CHECK ((attempt_no = 1 AND justification_id IS NULL) OR (attempt_no > 1 AND justification_id IS NOT NULL)),
  CHECK (result = 'PASSED' OR result_code IS NOT NULL),
  CHECK (occurred_at <= recorded_at)
);
CREATE UNIQUE INDEX ux_attempt_no_active ON final_test_attempt(product_id, attempt_no) WHERE cancellation_id IS NULL; -- FR-09; a cancelled attempt can be re-entered
CREATE UNIQUE INDEX ux_attempt_justification_active ON final_test_attempt(justification_id) WHERE cancellation_id IS NULL; -- BR-21: one use per justification

-- @table diagnostic_finding | group=quality | ent=ENT-20 | prototype=yes | desc=Human finding after a physical check, with mandatory evidence; the only basis of a final-inspection defect (BR-17)
CREATE TABLE diagnostic_finding (
  finding_id             TEXT PRIMARY KEY,                    -- Identifier
  product_id             TEXT NOT NULL REFERENCES product(product_id), -- Product
  attempt_id             TEXT NOT NULL,                       -- Negative attempt being diagnosed; composite key with product_id (REV-S2-05)
  checked_item_id        TEXT REFERENCES component_item(item_id), -- Checked item, if the check concerned one item; must be in the current composition (trigger)
  checked_unit           TEXT,                                -- Checked unit or assembly operation, if not one item
  outcome                TEXT NOT NULL CHECK (outcome IN ('COMPONENT_DEFECT_CONFIRMED','ASSEMBLY_ERROR_CONFIRMED','SUSPICION_NOT_CONFIRMED','CAUSE_NOT_ESTABLISHED')), -- Four outcomes (ENT-20)
  evidence               TEXT NOT NULL CHECK (length(trim(evidence)) > 0), -- Description of the check performed (mandatory)
  author_id              TEXT NOT NULL REFERENCES app_user(user_id), -- Inspector-tester
  recommendation_id      TEXT,                                -- Recommendation that led to the check, if any (information only); same product and attempt (composite key)
  occurred_at            TEXT NOT NULL,                       -- Time of the check
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  cancellation_id        TEXT REFERENCES record_cancellation(cancellation_id), -- Set once when the finding is cancelled (NFR-17); NULL = active
  UNIQUE (finding_id, attempt_id, product_id, checked_item_id), -- target of the composite key of confirmed_defect
  FOREIGN KEY (attempt_id, product_id) REFERENCES final_test_attempt(attempt_id, product_id), -- the attempt belongs to the same product
  FOREIGN KEY (recommendation_id, attempt_id, product_id) REFERENCES diagnostic_recommendation(recommendation_id, attempt_id, product_id), -- same case
  CHECK (checked_item_id IS NOT NULL OR checked_unit IS NOT NULL),
  CHECK (outcome <> 'COMPONENT_DEFECT_CONFIRMED' OR checked_item_id IS NOT NULL),
  CHECK (occurred_at <= recorded_at)
);

-- @table confirmed_defect | group=quality | ent=ENT-11 | prototype=yes | desc=Confirmed component defect of the incoming or final inspection stage; has no link to any AI record
CREATE TABLE confirmed_defect (
  defect_id              TEXT PRIMARY KEY,                    -- Identifier
  item_id                TEXT NOT NULL REFERENCES component_item(item_id), -- Defective item; one active defect per item, counted once in RPT-03
  stage                  TEXT NOT NULL CHECK (stage IN ('INCOMING','FINAL')), -- Inspection stage
  confirmed_by           TEXT NOT NULL REFERENCES app_user(user_id), -- Authorised user
  product_id             TEXT REFERENCES product(product_id), -- FINAL only; NULL for INCOMING (BR-20)
  attempt_id             TEXT,                                -- FINAL only; composite key with product_id
  finding_id             TEXT,                                -- FINAL only: the human finding with evidence (BR-17); composite key with attempt, product, item
  inspection_id          TEXT REFERENCES incoming_inspection(inspection_id), -- INCOMING only
  note_id                TEXT REFERENCES transfer_note(note_id), -- INCOMING: the note the item came with
  work_order_id          TEXT REFERENCES work_order(work_order_id), -- INCOMING: the work order, if the item came under one
  occurred_at            TEXT NOT NULL,                       -- Confirmation time (RPT-03 period)
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  cancellation_id        TEXT REFERENCES record_cancellation(cancellation_id), -- Set once when the defect is cancelled (NFR-17); NULL = active
  FOREIGN KEY (attempt_id, product_id) REFERENCES final_test_attempt(attempt_id, product_id), -- the attempt belongs to the product
  FOREIGN KEY (finding_id, attempt_id, product_id, item_id) REFERENCES diagnostic_finding(finding_id, attempt_id, product_id, checked_item_id), -- same finding, attempt, product and item (REV-S2-05)
  CHECK ((stage = 'FINAL' AND product_id IS NOT NULL AND attempt_id IS NOT NULL AND finding_id IS NOT NULL AND inspection_id IS NULL)
      OR (stage = 'INCOMING' AND product_id IS NULL AND attempt_id IS NULL AND finding_id IS NULL AND inspection_id IS NOT NULL AND note_id IS NOT NULL)),
  CHECK (occurred_at <= recorded_at)
);
CREATE UNIQUE INDEX ux_defect_item_active ON confirmed_defect(item_id) WHERE cancellation_id IS NULL; -- one active defect per item (RPT-03)
CREATE UNIQUE INDEX ux_defect_finding_active ON confirmed_defect(finding_id) WHERE cancellation_id IS NULL; -- one active defect per finding
CREATE UNIQUE INDEX ux_defect_inspection_active ON confirmed_defect(inspection_id) WHERE cancellation_id IS NULL; -- one active defect per incoming inspection

-- @table replacement | group=quality | ent=ENT-12 | prototype=no | desc=Component replacement in three stages: request, accepted receipt, installation
CREATE TABLE replacement (
  replacement_id         TEXT PRIMARY KEY,                    -- Identifier
  defect_id              TEXT NOT NULL REFERENCES confirmed_defect(defect_id), -- Confirmed defect being replaced
  product_id             TEXT REFERENCES product(product_id), -- Product (final-inspection defects); NULL for incoming defects (A-21)
  requested_type_code    TEXT NOT NULL REFERENCES item_type(item_type_code), -- Requested item type
  requested_by           TEXT NOT NULL REFERENCES app_user(user_id), -- Foreman
  requested_at           TEXT NOT NULL,                       -- Event time of the request (KPI-09 start)
  status                 TEXT NOT NULL CHECK (status IN ('REQUESTED','RECEIVED','INSTALLED','CANCELLED')), -- Stage reached
  accepted_check_id      TEXT REFERENCES replacement_receipt_check(check_id), -- Receipt check that accepted an item
  removed_item_id        TEXT REFERENCES component_item(item_id), -- Removed faulty item
  installed_item_id      TEXT REFERENCES component_item(item_id), -- Installed replacement item
  installed_by           TEXT REFERENCES app_user(user_id),   -- Assembler who installed it (A-23)
  installed_at           TEXT,                                -- Event time of the installation
  recorded_at            TEXT NOT NULL,                       -- Registration time of the request
  CHECK (status NOT IN ('RECEIVED','INSTALLED') OR accepted_check_id IS NOT NULL),
  CHECK (status <> 'INSTALLED' OR (removed_item_id IS NOT NULL AND installed_item_id IS NOT NULL AND installed_at IS NOT NULL AND product_id IS NOT NULL)),
  CHECK (requested_at <= recorded_at)
);

-- @table replacement_receipt_check | group=quality | ent=ENT-12 | prototype=no | desc=Check of a received replacement item against the four BR-08 conditions; rejected checks are kept
CREATE TABLE replacement_receipt_check (
  check_id               TEXT PRIMARY KEY,                    -- Identifier
  replacement_id         TEXT NOT NULL REFERENCES replacement(replacement_id), -- Replacement request
  item_id                TEXT NOT NULL REFERENCES component_item(item_id), -- Offered item
  note_id                TEXT NOT NULL REFERENCES transfer_note(note_id), -- Note it arrived with
  c1_note_ok             INTEGER NOT NULL CHECK (c1_note_ok IN (0,1)), -- BR-08 (1): received under a transfer note
  c2_type_ok             INTEGER NOT NULL CHECK (c2_type_ok IN (0,1)), -- BR-08 (2): same type or allowed substitute
  c3_inspection_ok       INTEGER NOT NULL CHECK (c3_inspection_ok IN (0,1)), -- BR-08 (3): positive incoming inspection
  c4_free_ok             INTEGER NOT NULL CHECK (c4_free_ok IN (0,1)), -- BR-08 (4): not assigned to another product
  result                 TEXT NOT NULL CHECK (result IN ('ACCEPTED','REJECTED')), -- Derived result
  checked_by             TEXT NOT NULL REFERENCES app_user(user_id), -- Foreman
  occurred_at            TEXT NOT NULL,                       -- Event time (KPI-09 end when ACCEPTED)
  recorded_at            TEXT NOT NULL,                       -- Registration time
  CHECK ((result = 'ACCEPTED') = (c1_note_ok = 1 AND c2_type_ok = 1 AND c3_inspection_ok = 1 AND c4_free_ok = 1)),
  CHECK (occurred_at <= recorded_at)
);

-- @table rejects_transfer | group=quality | ent=ENT-13 | prototype=no | desc=Transfer of a faulty item to the rejects department; one per item (FR-13)
CREATE TABLE rejects_transfer (
  transfer_id            TEXT PRIMARY KEY,                    -- Identifier
  item_id                TEXT NOT NULL UNIQUE REFERENCES component_item(item_id), -- Faulty item; UNIQUE rejects a repeated transfer
  defect_id              TEXT NOT NULL UNIQUE REFERENCES confirmed_defect(defect_id), -- Confirmed defect
  transferred_by         TEXT NOT NULL REFERENCES app_user(user_id), -- Foreman
  occurred_at            TEXT NOT NULL,                       -- Event time
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  CHECK (occurred_at <= recorded_at)
);

-- @table assembly_error_correction | group=quality | ent=ENT-21 | prototype=no | desc=Correction of a confirmed assembly error; no new assembly record (BR-19)
CREATE TABLE assembly_error_correction (
  correction_id          TEXT PRIMARY KEY,                    -- Identifier
  product_id             TEXT NOT NULL REFERENCES product(product_id), -- Product
  finding_id             TEXT NOT NULL UNIQUE REFERENCES diagnostic_finding(finding_id), -- Finding "assembly error confirmed"
  performer_id           TEXT NOT NULL REFERENCES app_user(user_id), -- Who corrected it
  registered_by          TEXT NOT NULL REFERENCES app_user(user_id), -- Foreman
  occurred_at            TEXT NOT NULL,                       -- Event time
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  CHECK (occurred_at <= recorded_at)
);

-- @table diagnosis_suspension | group=quality | ent=ENT-22 | prototype=no | desc=Suspension and resumption of a diagnosis with a mandatory reason (FR-42, BR-23)
CREATE TABLE diagnosis_suspension (
  suspension_id          TEXT PRIMARY KEY,                    -- Identifier
  product_id             TEXT NOT NULL REFERENCES product(product_id), -- Product
  reason                 TEXT NOT NULL CHECK (length(trim(reason)) > 0), -- Mandatory reason
  suspended_by           TEXT NOT NULL REFERENCES app_user(user_id), -- Who suspended
  suspended_at           TEXT NOT NULL,                       -- When
  resumed_by             TEXT REFERENCES app_user(user_id),   -- Who resumed
  resumed_at             TEXT,                                -- When
  CHECK ((resumed_by IS NULL) = (resumed_at IS NULL)),
  CHECK (resumed_at IS NULL OR suspended_at <= resumed_at)
);
CREATE UNIQUE INDEX ux_suspension_open ON diagnosis_suspension(product_id) WHERE resumed_at IS NULL; -- one open suspension per product

-- @table retest_justification | group=quality | ent=ENT-23 | prototype=no | desc=Justification for a repeat final test, one of four kinds (BR-21)
CREATE TABLE retest_justification (
  justification_id       TEXT PRIMARY KEY,                    -- Identifier
  product_id             TEXT NOT NULL REFERENCES product(product_id), -- Product
  kind                   TEXT NOT NULL CHECK (kind IN ('REPLACEMENT_INSTALLED','ASSEMBLY_ERROR_CORRECTED','TEST_SETUP_CORRECTED','REPEAT_AFTER_INCONCLUSIVE')), -- Four kinds
  finding_id             TEXT NOT NULL REFERENCES diagnostic_finding(finding_id), -- Finding on the current attempt
  replacement_id         TEXT REFERENCES replacement(replacement_id), -- Kind REPLACEMENT_INSTALLED
  correction_id          TEXT REFERENCES assembly_error_correction(correction_id), -- Kind ASSEMBLY_ERROR_CORRECTED
  action_description     TEXT NOT NULL CHECK (length(trim(action_description)) > 0), -- What was done (evidence)
  allowed_by             TEXT NOT NULL REFERENCES app_user(user_id), -- Foreman
  occurred_at            TEXT NOT NULL,                       -- Event time
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  CHECK ((kind = 'REPLACEMENT_INSTALLED') = (replacement_id IS NOT NULL)),
  CHECK ((kind = 'ASSEMBLY_ERROR_CORRECTED') = (correction_id IS NOT NULL)),
  CHECK (occurred_at <= recorded_at)
);

-- =====================================================================================================================
-- OUTPUT: SERIAL NUMBER, HANDOVER, WARRANTY, NOTIFICATIONS (BP-06 … BP-08; ARCH-06)
-- =====================================================================================================================

-- @table handover | group=output | ent=ENT-14 | prototype=no | desc=Handover of a product to a manager of the recipient department
CREATE TABLE handover (
  handover_id            TEXT PRIMARY KEY,                    -- Identifier
  product_id             TEXT NOT NULL UNIQUE REFERENCES product(product_id), -- Product (one handover)
  recipient_dept_code    TEXT NOT NULL REFERENCES department(dept_code) CHECK (recipient_dept_code IN ('RETAIL_SALES','WHOLESALE_DEALER')), -- Department from the work order
  manager_name           TEXT NOT NULL,                       -- Receiving manager (external person, not a user, D-25)
  registered_by          TEXT NOT NULL REFERENCES app_user(user_id), -- Foreman
  occurred_at            TEXT NOT NULL,                       -- Event time
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  CHECK (occurred_at <= recorded_at)
);

-- @table warranty_card | group=output | ent=ENT-15 | prototype=no | desc=Warranty card (DOC-04), issued only after handover; mandatory fields await OQ-07
CREATE TABLE warranty_card (
  card_id                TEXT PRIMARY KEY,                    -- Identifier
  card_number            TEXT NOT NULL UNIQUE,                -- Number of DOC-04
  product_id             TEXT NOT NULL UNIQUE REFERENCES product(product_id), -- Product (one card)
  serial_number          TEXT NOT NULL,                       -- Serial number printed on the card
  issued_by              TEXT NOT NULL REFERENCES app_user(user_id), -- Foreman (A-10)
  occurred_at            TEXT NOT NULL,                       -- Issue time
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  recorded_at            TEXT NOT NULL,                       -- Registration time
  CHECK (occurred_at <= recorded_at)
);

-- @table warehouse_notification | group=output | ent=ENT-08 | prototype=no | desc=Outbox of electronic notifications to the warehouse (FR-38): a discrepancy or a replacement request
CREATE TABLE warehouse_notification (
  notification_id        TEXT PRIMARY KEY,                    -- Identifier
  kind                   TEXT NOT NULL CHECK (kind IN ('DISCREPANCY','REPLACEMENT_REQUEST')), -- Kind
  discrepancy_id         TEXT REFERENCES reconciliation_discrepancy(discrepancy_id), -- For DISCREPANCY
  replacement_id         TEXT REFERENCES replacement(replacement_id), -- For REPLACEMENT_REQUEST
  created_at             TEXT NOT NULL,                       -- When it was created
  delivery_status        TEXT NOT NULL CHECK (delivery_status IN ('PENDING','DELIVERED','FAILED')), -- Exchange method: OQ-10
  CHECK ((kind = 'DISCREPANCY' AND discrepancy_id IS NOT NULL AND replacement_id IS NULL) OR (kind = 'REPLACEMENT_REQUEST' AND replacement_id IS NOT NULL AND discrepancy_id IS NULL))
);

-- =====================================================================================================================
-- REPORTING: SPREADSHEET IMPORT (BP-09; ARCH-07)
-- =====================================================================================================================

-- @table import_batch | group=reporting | ent=ENT-19 | prototype=no | desc=One uploaded spreadsheet file; a file with any error is rejected as a whole (FR-26)
CREATE TABLE import_batch (
  batch_id               TEXT PRIMARY KEY,                    -- Identifier
  file_name              TEXT NOT NULL,                       -- Original file name
  file_sha256            TEXT NOT NULL,                       -- File hash (evidence)
  template_code          TEXT NOT NULL,                       -- Approved template (OQ-08)
  template_version       INTEGER NOT NULL,                    -- Template version
  status                 TEXT NOT NULL CHECK (status IN ('ACCEPTED','REJECTED')), -- Whole-file decision
  error_count            INTEGER NOT NULL CHECK (error_count >= 0), -- Number of errors found
  error_report           TEXT,                                -- Error protocol (rows without a date, unmatched keys)
  loaded_by              TEXT NOT NULL REFERENCES app_user(user_id), -- Foreman
  loaded_at              TEXT NOT NULL,                       -- Registration (load) time; never an event time
  CHECK ((status = 'ACCEPTED') = (error_count = 0))
);

-- @table import_row | group=reporting | ent=ENT-19 | prototype=no | desc=Row of an accepted file, matched by event key; duplicates are kept but excluded (FR-45, BR-22)
CREATE TABLE import_row (
  batch_id               TEXT NOT NULL REFERENCES import_batch(batch_id), -- Batch
  row_no                 INTEGER NOT NULL,                    -- Row number in the file
  event_kind             TEXT NOT NULL CHECK (event_kind IN ('ASSEMBLY','TEST_ATTEMPT','DEFECT')), -- Kind of historical event
  event_key              TEXT NOT NULL,                       -- Event key (spec §14.1)
  product_ref            TEXT,                                -- Product identifier from the file
  production_type        TEXT CHECK (production_type IN ('PT-01','PT-02')), -- For ASSEMBLY rows
  assembler_ref          TEXT,                                -- For ASSEMBLY / TEST_ATTEMPT rows (RPT-02)
  attempt_no             INTEGER,                             -- For TEST_ATTEMPT rows
  result                 TEXT CHECK (result IN ('PASSED','FAILED')), -- For TEST_ATTEMPT rows
  item_ref               TEXT,                                -- For DEFECT rows: internal id or "type + manufacturer serial"
  item_type_code         TEXT REFERENCES item_type(item_type_code), -- For DEFECT rows
  stage                  TEXT CHECK (stage IN ('INCOMING','FINAL')), -- For DEFECT rows
  occurred_at            TEXT NOT NULL,                       -- Event time from the file (a date only = 00:00 with INCOMPLETE)
  occurred_at_quality    TEXT NOT NULL CHECK (occurred_at_quality IN ('CONFIRMED','INCOMPLETE','ESTIMATED')), -- BR-24
  dedup_status           TEXT NOT NULL CHECK (dedup_status IN ('INCLUDED','EXCLUDED_DUPLICATE')), -- Result of matching
  duplicate_of           TEXT,                                -- Matched system record or earlier row
  PRIMARY KEY (batch_id, row_no),
  CHECK ((dedup_status = 'EXCLUDED_DUPLICATE') = (duplicate_of IS NOT NULL))
);

-- =====================================================================================================================
-- AI ASSISTANCE, AUDIT AND TOOL CALLS (ARCH-09, ARCH-10)
-- =====================================================================================================================

-- @table diagnostic_recommendation | group=ai_audit | ent=ENT-17 | prototype=yes | desc=Draft recommendation from the AI or the fallback ranking; information only, never evidence
CREATE TABLE diagnostic_recommendation (
  recommendation_id      TEXT PRIMARY KEY,                    -- Identifier
  product_id             TEXT NOT NULL REFERENCES product(product_id), -- Product under diagnosis
  attempt_id             TEXT NOT NULL,                       -- Negative attempt; composite key with product_id
  source                 TEXT NOT NULL CHECK (source IN ('AI','FALLBACK')), -- Producer
  outcome                TEXT NOT NULL CHECK (outcome IN ('V','A','I','T')), -- Valid, abstained, invalid, timeout/unavailable (spec §18.1)
  shown_to_user          INTEGER NOT NULL CHECK (shown_to_user IN (0,1)), -- Shown only if valid (EARS-13)
  validation_result      TEXT NOT NULL,                       -- Result of the deterministic checks V1 … V9
  model_id               TEXT,                                -- Model identifier (AI only)
  model_version          TEXT,                                -- Model version (AI-12)
  prompt_version         TEXT,                                -- Prompt version (AI-12)
  contract_version       TEXT NOT NULL,                       -- Diagnostic-context contract version (DC-01)
  context_sha256         TEXT NOT NULL CHECK (length(context_sha256) = 64), -- SHA-256 of context_snapshot (REV-S2-07)
  response_json          TEXT CHECK (response_json IS NULL OR length(response_json) <= 65536), -- Raw response (AI only), bounded; audit role only (REV-S2-07)
  requested_by           TEXT NOT NULL REFERENCES app_user(user_id), -- Inspector who asked
  requested_at           TEXT NOT NULL,                       -- Request time
  responded_at           TEXT,                                -- Response time; NULL on timeout
  case_version           INTEGER NOT NULL,                    -- product.diag_version when the request was made; a stale recommendation cannot be accepted (REV-S2-05)
  context_snapshot       TEXT NOT NULL CHECK (length(context_snapshot) BETWEEN 2 AND 32768), -- Bounded, sanitised DC-01 context given to the model: reproducible evidence (REV-S2-07)
  diag_request_id        TEXT NOT NULL CHECK (diag_request_id GLOB 'REC-?*'), -- Shared identifier of one diagnostic request: the AI record and the FALLBACK record of the request carry the same value; equals request_id of the DC-01 snapshot (TASK 08C, D-101)
  UNIQUE (recommendation_id, attempt_id, product_id),         -- target of the composite key of diagnostic_finding
  FOREIGN KEY (attempt_id, product_id) REFERENCES final_test_attempt(attempt_id, product_id), -- the attempt belongs to the product
  CHECK (source = 'AI' OR (outcome = 'V' AND model_id IS NULL)),
  CHECK (shown_to_user = 0 OR outcome = 'V'),
  CHECK (outcome <> 'T' OR responded_at IS NULL)
);

CREATE UNIQUE INDEX ux_recommendation_request_source ON diagnostic_recommendation(diag_request_id, source); -- one AI and one FALLBACK record per request (D-101)

-- @table recommendation_candidate | group=ai_audit | ent=ENT-17 | prototype=yes | desc=Candidate item of a recommendation (1 to 3), always an item of the product's current composition
CREATE TABLE recommendation_candidate (
  recommendation_id      TEXT NOT NULL REFERENCES diagnostic_recommendation(recommendation_id), -- Recommendation
  rank                   INTEGER NOT NULL CHECK (rank BETWEEN 1 AND 3), -- Rank 1 … 3 (AI-03)
  item_id                TEXT NOT NULL REFERENCES component_item(item_id), -- Suspected item
  confidence             TEXT CHECK (confidence IN ('HIGH','MEDIUM','LOW')), -- AI confidence category
  fallback_score         INTEGER,                             -- Fallback only: number of confirmed defects of the type for the code
  PRIMARY KEY (recommendation_id, rank),
  UNIQUE (recommendation_id, item_id)
);

-- @table candidate_evidence | group=ai_audit | ent=ENT-17 | prototype=yes | desc=Evidence reference of a candidate: points to a field of the context snapshot (AI-08)
CREATE TABLE candidate_evidence (
  recommendation_id      TEXT NOT NULL,                       -- Recommendation
  rank                   INTEGER NOT NULL,                    -- Candidate rank
  ref_seq                INTEGER NOT NULL,                    -- Order of the reference
  ref_kind               TEXT NOT NULL CHECK (ref_kind IN ('TEST_ATTEMPT','COMPONENT','FAILURE_STATS','INSPECTOR_NOTE')), -- What it points to
  ref_id                 TEXT NOT NULL,                       -- Identifier inside the context snapshot
  PRIMARY KEY (recommendation_id, rank, ref_seq),
  FOREIGN KEY (recommendation_id, rank) REFERENCES recommendation_candidate(recommendation_id, rank)
);

-- @table recommendation_decision | group=ai_audit | ent=ENT-17 | prototype=yes | desc=Human decision on a recommendation: accept a candidate for checking or reject; changes no business data (FR-21)
CREATE TABLE recommendation_decision (
  decision_id            TEXT PRIMARY KEY,                    -- Identifier
  recommendation_id      TEXT NOT NULL UNIQUE REFERENCES diagnostic_recommendation(recommendation_id), -- One decision per recommendation
  decision               TEXT NOT NULL CHECK (decision IN ('ACCEPT_FOR_CHECK','REJECT')), -- Decision
  accepted_rank          INTEGER,                             -- Candidate chosen for the physical check
  comment                TEXT,                                -- Optional comment
  decided_by             TEXT NOT NULL REFERENCES app_user(user_id), -- Inspector-tester
  decided_at             TEXT NOT NULL,                       -- Time of the decision
  CHECK ((decision = 'ACCEPT_FOR_CHECK') = (accepted_rank IS NOT NULL)),
  FOREIGN KEY (recommendation_id, accepted_rank) REFERENCES recommendation_candidate(recommendation_id, rank)
);

-- @table tool_call_log | group=ai_audit | ent=ENT-27 | prototype=yes | desc=Log of every MCP tool call made for a recommendation, including denied calls
CREATE TABLE tool_call_log (
  call_id                TEXT PRIMARY KEY,                    -- Identifier
  recommendation_id      TEXT NOT NULL REFERENCES diagnostic_recommendation(recommendation_id), -- Session
  seq_no                 INTEGER NOT NULL CHECK (seq_no >= 1), -- Order in the session
  tool_name              TEXT NOT NULL,                       -- Requested tool, as asked by the model
  allowed                INTEGER NOT NULL CHECK (allowed IN (0,1)), -- 1 only for the three allow-listed tools
  arguments_json         TEXT NOT NULL,                       -- Arguments after scope binding
  status                 TEXT NOT NULL CHECK (status IN ('OK','DENIED','ERROR','TIMEOUT')), -- Outcome
  result_sha256          TEXT,                                -- Hash of the returned data
  error_code             TEXT,                                -- Error code, if any
  started_at             TEXT NOT NULL,                       -- Start time
  duration_ms            INTEGER,                             -- Duration
  UNIQUE (recommendation_id, seq_no),
  CHECK (allowed = 1 OR status = 'DENIED'),
  CHECK (allowed = 0 OR tool_name IN ('get_test_result','get_product_components','get_component_failure_statistics'))
);

-- @table audit_log | group=ai_audit | ent=ENT-18 | prototype=yes | desc=Append-only audit log with a hash chain; every status change, account change and refusal (FR-29)
CREATE TABLE audit_log (
  audit_id               INTEGER PRIMARY KEY AUTOINCREMENT,   -- Sequence number
  entity_table           TEXT NOT NULL,                       -- Table of the changed record
  entity_id              TEXT NOT NULL,                       -- Identifier of the changed record
  operation              TEXT NOT NULL,                       -- Operation code or REFUSED:<code>
  old_value_json         TEXT,                                -- Old value
  new_value_json         TEXT,                                -- New value
  actor_kind             TEXT NOT NULL CHECK (actor_kind IN ('USER','SYSTEM','AI_HARNESS')), -- Who acted
  actor_user_id          TEXT REFERENCES app_user(user_id),   -- User, if actor_kind = USER
  reason                 TEXT,                                -- Reason (mandatory for corrections, BR-24)
  recorded_at            TEXT NOT NULL,                       -- Time
  prev_hash              TEXT NOT NULL,                       -- Hash of the previous entry
  entry_hash             TEXT NOT NULL UNIQUE,                -- Hash of this entry (tamper evidence)
  CHECK ((actor_kind = 'USER') = (actor_user_id IS NOT NULL))
);

-- @table record_cancellation | group=ai_audit | ent=ENT-28 | prototype=yes | desc=Cancellation of an immutable record (attempt, finding, defect) with a reason; the only way to correct it (NFR-17)
CREATE TABLE record_cancellation (
  cancellation_id        TEXT PRIMARY KEY,                    -- Identifier
  target_table           TEXT NOT NULL CHECK (target_table IN ('final_test_attempt','diagnostic_finding','confirmed_defect')), -- Cancelled record kind
  target_id              TEXT NOT NULL,                       -- Cancelled record
  reason                 TEXT NOT NULL CHECK (length(trim(reason)) > 0), -- Mandatory reason
  cancelled_by           TEXT NOT NULL REFERENCES app_user(user_id), -- Author
  recorded_at            TEXT NOT NULL,                       -- Time
  UNIQUE (target_table, target_id)
);

-- =====================================================================================================================
-- TRIGGERS: cross-table invariants (defence in depth; the domain services enforce the same rules first, CP-04)
-- =====================================================================================================================

-- NFR-17: recorded test attempts, findings and confirmed defects are never changed or deleted. The only permitted change is
-- setting cancellation_id once, and only to a cancellation record that names this row (REV-S2-05).
CREATE TRIGGER trg_attempt_no_update BEFORE UPDATE OF attempt_id, product_id, attempt_no, result, test_step, result_code, symptom, inspector_note, inspector_id, justification_id, occurred_at, occurred_at_quality, recorded_at ON final_test_attempt BEGIN SELECT RAISE(ABORT, 'NFR-17: a final test attempt is immutable'); END;
CREATE TRIGGER trg_attempt_no_delete BEFORE DELETE ON final_test_attempt BEGIN SELECT RAISE(ABORT, 'NFR-17: a final test attempt is immutable'); END;
CREATE TRIGGER trg_finding_no_update BEFORE UPDATE OF finding_id, product_id, attempt_id, checked_item_id, checked_unit, outcome, evidence, author_id, recommendation_id, occurred_at, occurred_at_quality, recorded_at ON diagnostic_finding BEGIN SELECT RAISE(ABORT, 'NFR-17: a finding is immutable'); END;
CREATE TRIGGER trg_finding_no_delete BEFORE DELETE ON diagnostic_finding BEGIN SELECT RAISE(ABORT, 'NFR-17: a finding is immutable'); END;
CREATE TRIGGER trg_defect_no_update BEFORE UPDATE OF defect_id, item_id, stage, confirmed_by, product_id, attempt_id, finding_id, inspection_id, note_id, work_order_id, occurred_at, occurred_at_quality, recorded_at ON confirmed_defect BEGIN SELECT RAISE(ABORT, 'NFR-17: a confirmed defect is immutable'); END;
CREATE TRIGGER trg_defect_no_delete BEFORE DELETE ON confirmed_defect BEGIN SELECT RAISE(ABORT, 'NFR-17: a confirmed defect is immutable'); END;
CREATE TRIGGER trg_attempt_cancel_once BEFORE UPDATE OF cancellation_id ON final_test_attempt
BEGIN
  SELECT RAISE(ABORT, 'NFR-17: cancellation_id is set once, only by a cancellation record of this attempt')
  WHERE OLD.cancellation_id IS NOT NULL OR NOT EXISTS (SELECT 1 FROM record_cancellation c WHERE c.cancellation_id = NEW.cancellation_id
        AND c.target_table = 'final_test_attempt' AND c.target_id = OLD.attempt_id);
END;
CREATE TRIGGER trg_finding_cancel_once BEFORE UPDATE OF cancellation_id ON diagnostic_finding
BEGIN
  SELECT RAISE(ABORT, 'NFR-17: cancellation_id is set once, only by a cancellation record of this finding')
  WHERE OLD.cancellation_id IS NOT NULL OR NOT EXISTS (SELECT 1 FROM record_cancellation c WHERE c.cancellation_id = NEW.cancellation_id
        AND c.target_table = 'diagnostic_finding' AND c.target_id = OLD.finding_id);
END;
CREATE TRIGGER trg_defect_cancel_once BEFORE UPDATE OF cancellation_id ON confirmed_defect
BEGIN
  SELECT RAISE(ABORT, 'NFR-17: cancellation_id is set once, only by a cancellation record of this defect')
  WHERE OLD.cancellation_id IS NOT NULL OR NOT EXISTS (SELECT 1 FROM record_cancellation c WHERE c.cancellation_id = NEW.cancellation_id
        AND c.target_table = 'confirmed_defect' AND c.target_id = OLD.defect_id);
END;

-- NFR-17 / REV-S2-05: a cancellation names an existing active record; a record cannot be cancelled while an active record rests on it.
CREATE TRIGGER trg_cancellation_check BEFORE INSERT ON record_cancellation
BEGIN
  SELECT RAISE(ABORT, 'NFR-17: the record to cancel does not exist or is already cancelled')
  WHERE (NEW.target_table = 'final_test_attempt' AND NOT EXISTS (SELECT 1 FROM final_test_attempt WHERE attempt_id = NEW.target_id AND cancellation_id IS NULL))
     OR (NEW.target_table = 'diagnostic_finding' AND NOT EXISTS (SELECT 1 FROM diagnostic_finding WHERE finding_id = NEW.target_id AND cancellation_id IS NULL))
     OR (NEW.target_table = 'confirmed_defect' AND NOT EXISTS (SELECT 1 FROM confirmed_defect WHERE defect_id = NEW.target_id AND cancellation_id IS NULL));
  SELECT RAISE(ABORT, 'NFR-17: cancel the dependent active records first (defect before finding, finding and defect before attempt)')
  WHERE (NEW.target_table = 'diagnostic_finding' AND EXISTS (SELECT 1 FROM confirmed_defect WHERE finding_id = NEW.target_id AND cancellation_id IS NULL))
     OR (NEW.target_table = 'final_test_attempt' AND (EXISTS (SELECT 1 FROM diagnostic_finding WHERE attempt_id = NEW.target_id AND cancellation_id IS NULL)
                                                   OR EXISTS (SELECT 1 FROM confirmed_defect WHERE attempt_id = NEW.target_id AND cancellation_id IS NULL)));
END;
CREATE TRIGGER trg_cancellation_apply AFTER INSERT ON record_cancellation
BEGIN
  UPDATE final_test_attempt SET cancellation_id = NEW.cancellation_id WHERE NEW.target_table = 'final_test_attempt' AND attempt_id = NEW.target_id;
  UPDATE diagnostic_finding SET cancellation_id = NEW.cancellation_id WHERE NEW.target_table = 'diagnostic_finding' AND finding_id = NEW.target_id;
  UPDATE confirmed_defect SET cancellation_id = NEW.cancellation_id WHERE NEW.target_table = 'confirmed_defect' AND defect_id = NEW.target_id;
  UPDATE product SET diag_version = diag_version + 1 WHERE product_id IN (
    SELECT product_id FROM final_test_attempt WHERE NEW.target_table = 'final_test_attempt' AND attempt_id = NEW.target_id
    UNION SELECT product_id FROM diagnostic_finding WHERE NEW.target_table = 'diagnostic_finding' AND finding_id = NEW.target_id
    UNION SELECT product_id FROM confirmed_defect WHERE NEW.target_table = 'confirmed_defect' AND defect_id = NEW.target_id);
END;

-- REV-S2-05: the diagnostic case version rises whenever the facts a recommendation was built on change.
CREATE TRIGGER trg_case_version_attempt AFTER INSERT ON final_test_attempt
BEGIN UPDATE product SET diag_version = diag_version + 1 WHERE product_id = NEW.product_id; END;
CREATE TRIGGER trg_case_version_install AFTER INSERT ON product_composition
BEGIN UPDATE product SET diag_version = diag_version + 1 WHERE product_id = NEW.product_id; END;
CREATE TRIGGER trg_case_version_remove AFTER UPDATE OF removed_at ON product_composition
BEGIN UPDATE product SET diag_version = diag_version + 1 WHERE product_id = NEW.product_id; END;

-- NFR-07: the audit log is append-only.
CREATE TRIGGER trg_audit_no_update BEFORE UPDATE ON audit_log BEGIN SELECT RAISE(ABORT, 'NFR-07: the audit log is append-only'); END;
CREATE TRIGGER trg_audit_no_delete BEFORE DELETE ON audit_log BEGIN SELECT RAISE(ABORT, 'NFR-07: the audit log is append-only'); END;

-- BR-17: a final-inspection defect needs an active finding "component defect confirmed" on the same product, attempt and item,
-- and the diagnostic case must still be the one the finding was made in (REV-S2-05). The composite key repeats the match.
CREATE TRIGGER trg_defect_final_basis BEFORE INSERT ON confirmed_defect WHEN NEW.stage = 'FINAL'
BEGIN
  SELECT RAISE(ABORT, 'BR-17: a final-inspection defect needs a finding COMPONENT_DEFECT_CONFIRMED on the same product and item')
  WHERE NOT EXISTS (SELECT 1 FROM diagnostic_finding f WHERE f.finding_id = NEW.finding_id AND f.outcome = 'COMPONENT_DEFECT_CONFIRMED'
                    AND f.product_id = NEW.product_id AND f.checked_item_id = NEW.item_id AND f.attempt_id = NEW.attempt_id);
  SELECT RAISE(ABORT, 'REV-S2-05: the finding is cancelled and cannot authorise a defect')
  WHERE EXISTS (SELECT 1 FROM diagnostic_finding f WHERE f.finding_id = NEW.finding_id AND f.cancellation_id IS NOT NULL);
  SELECT RAISE(ABORT, 'REV-S2-05: the diagnostic case has changed; the attempt is no longer the current failed attempt under diagnosis')
  WHERE (SELECT status FROM product WHERE product_id = NEW.product_id) <> 'UNDER_DIAGNOSIS'
     OR NOT EXISTS (SELECT 1 FROM final_test_attempt a WHERE a.attempt_id = NEW.attempt_id AND a.product_id = NEW.product_id AND a.result = 'FAILED'
                    AND a.cancellation_id IS NULL
                    AND a.attempt_no = (SELECT MAX(x.attempt_no) FROM final_test_attempt x WHERE x.product_id = NEW.product_id AND x.cancellation_id IS NULL));
END;

-- FR-39 / BR-12: a defect is confirmed only by an active user whose role holds CONFIRM_DEFECT.
CREATE TRIGGER trg_defect_authority BEFORE INSERT ON confirmed_defect
BEGIN
  SELECT RAISE(ABORT, 'FR-39: the user is not allowed to confirm defects')
  WHERE NOT EXISTS (SELECT 1 FROM app_user u JOIN role_permission rp ON rp.role_code = u.role_code
                    WHERE u.user_id = NEW.confirmed_by AND u.status = 'ACTIVE' AND rp.operation_code = 'CONFIRM_DEFECT');
END;

-- BR-06: a serial number only for a product whose last final-test attempt passed.
CREATE TRIGGER trg_serial_needs_pass BEFORE UPDATE OF serial_number ON product WHEN NEW.serial_number IS NOT NULL AND OLD.serial_number IS NULL
BEGIN
  SELECT RAISE(ABORT, 'BR-06: the last final-test attempt is not PASSED')
  WHERE COALESCE((SELECT a.result FROM final_test_attempt a WHERE a.product_id = NEW.product_id ORDER BY a.attempt_no DESC LIMIT 1), 'NONE') <> 'PASSED';
END;

-- BR-18 / FR-36: "Completed" only with an issued warranty card.
CREATE TRIGGER trg_completed_needs_card BEFORE UPDATE OF status ON product WHEN NEW.status = 'COMPLETED'
BEGIN
  SELECT RAISE(ABORT, 'BR-18: no warranty card for this product')
  WHERE NOT EXISTS (SELECT 1 FROM warranty_card w WHERE w.product_id = NEW.product_id);
END;

-- BR-11: a warranty card only after the handover.
CREATE TRIGGER trg_card_after_handover BEFORE INSERT ON warranty_card
BEGIN
  SELECT RAISE(ABORT, 'BR-11: the product has not been handed over')
  WHERE NOT EXISTS (SELECT 1 FROM handover h WHERE h.product_id = NEW.product_id AND h.occurred_at <= NEW.occurred_at);
END;

-- BR-25: a work order is "Fulfilled" only when all N products are "Completed".
CREATE TRIGGER trg_order_fulfilled BEFORE UPDATE OF status ON work_order WHEN NEW.status = 'FULFILLED'
BEGIN
  SELECT RAISE(ABORT, 'BR-25: not all N products of the work order are COMPLETED')
  WHERE (SELECT COUNT(*) FROM product p WHERE p.work_order_id = NEW.work_order_id AND p.status = 'COMPLETED') <> NEW.quantity_n;
END;

-- BR-23: no finding or recommendation while the diagnosis is suspended. REV-S2-05: a finding concerns the product's current
-- failed attempt and an item of its current composition, and is recorded by a user allowed to register findings.
CREATE TRIGGER trg_finding_guard BEFORE INSERT ON diagnostic_finding
BEGIN
  SELECT RAISE(ABORT, 'BR-23: diagnosis is suspended') WHERE (SELECT status FROM product WHERE product_id = NEW.product_id) = 'DIAGNOSIS_SUSPENDED';
  SELECT RAISE(ABORT, 'REV-S2-05: findings only for a product UNDER_DIAGNOSIS') WHERE (SELECT status FROM product WHERE product_id = NEW.product_id) <> 'UNDER_DIAGNOSIS';
  SELECT RAISE(ABORT, 'REV-S2-05: the attempt is not the current failed attempt of this product')
  WHERE NOT EXISTS (SELECT 1 FROM final_test_attempt a WHERE a.attempt_id = NEW.attempt_id AND a.product_id = NEW.product_id AND a.result = 'FAILED'
                    AND a.cancellation_id IS NULL
                    AND a.attempt_no = (SELECT MAX(x.attempt_no) FROM final_test_attempt x WHERE x.product_id = NEW.product_id AND x.cancellation_id IS NULL));
  SELECT RAISE(ABORT, 'REV-S2-05: the checked item is not in the current composition of the product')
  WHERE NEW.checked_item_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM product_composition c WHERE c.product_id = NEW.product_id
                    AND c.item_id = NEW.checked_item_id AND c.removed_at IS NULL);
  SELECT RAISE(ABORT, 'FR-39: the user is not allowed to register findings')
  WHERE NOT EXISTS (SELECT 1 FROM app_user u JOIN role_permission rp ON rp.role_code = u.role_code
                    WHERE u.user_id = NEW.author_id AND u.status = 'ACTIVE' AND rp.operation_code = 'REGISTER_FINDING');
END;

-- AI-01 / BR-23: recommendations only for a product under diagnosis, for its current failed attempt and the current case version.
CREATE TRIGGER trg_recommendation_guard BEFORE INSERT ON diagnostic_recommendation
BEGIN
  SELECT RAISE(ABORT, 'BR-23 / AI-01: recommendations only for a product UNDER_DIAGNOSIS') WHERE (SELECT status FROM product WHERE product_id = NEW.product_id) <> 'UNDER_DIAGNOSIS';
  SELECT RAISE(ABORT, 'REV-S2-05: the attempt is not the current failed attempt of this product')
  WHERE NOT EXISTS (SELECT 1 FROM final_test_attempt a WHERE a.attempt_id = NEW.attempt_id AND a.product_id = NEW.product_id AND a.result = 'FAILED'
                    AND a.cancellation_id IS NULL
                    AND a.attempt_no = (SELECT MAX(x.attempt_no) FROM final_test_attempt x WHERE x.product_id = NEW.product_id AND x.cancellation_id IS NULL));
  SELECT RAISE(ABORT, 'REV-S2-05: the recommendation was built for another version of the diagnostic case')
  WHERE NEW.case_version <> (SELECT diag_version FROM product WHERE product_id = NEW.product_id);
END;

-- FR-21 / EARS-13 / REV-S2-05: only a shown valid recommendation of the current case can be accepted for checking, by an allowed user.
CREATE TRIGGER trg_decision_guard BEFORE INSERT ON recommendation_decision
BEGIN
  SELECT RAISE(ABORT, 'FR-39: the user is not allowed to decide on recommendations')
  WHERE NOT EXISTS (SELECT 1 FROM app_user u JOIN role_permission rp ON rp.role_code = u.role_code
                    WHERE u.user_id = NEW.decided_by AND u.status = 'ACTIVE' AND rp.operation_code = 'DECIDE_RECOMMENDATION');
  SELECT RAISE(ABORT, 'EARS-13: only a valid recommendation shown to the user can be accepted for checking')
  WHERE NEW.decision = 'ACCEPT_FOR_CHECK' AND NOT EXISTS (SELECT 1 FROM diagnostic_recommendation r WHERE r.recommendation_id = NEW.recommendation_id AND r.shown_to_user = 1);
  SELECT RAISE(ABORT, 'REV-S2-05: stale recommendation: the diagnostic case has changed since it was made')
  WHERE NEW.decision = 'ACCEPT_FOR_CHECK' AND NOT EXISTS (SELECT 1 FROM diagnostic_recommendation r JOIN product p ON p.product_id = r.product_id
                    WHERE r.recommendation_id = NEW.recommendation_id AND p.status = 'UNDER_DIAGNOSIS' AND p.diag_version = r.case_version);
END;

-- D-101: the AI record and the FALLBACK record of one request describe the same case: same product, attempt, case version and context.
CREATE TRIGGER trg_recommendation_pair BEFORE INSERT ON diagnostic_recommendation
BEGIN
  SELECT RAISE(ABORT, 'D-101: the records of one diagnostic request must share product, attempt, case version and context')
  WHERE EXISTS (SELECT 1 FROM diagnostic_recommendation r WHERE r.diag_request_id = NEW.diag_request_id
                AND (r.product_id <> NEW.product_id OR r.attempt_id <> NEW.attempt_id OR r.case_version <> NEW.case_version
                     OR r.context_sha256 <> NEW.context_sha256));
END;

-- D-101: one human decision per diagnostic request, whether it is taken on the AI list or on the fallback list.
CREATE TRIGGER trg_decision_one_per_request BEFORE INSERT ON recommendation_decision
BEGIN
  SELECT RAISE(ABORT, 'D-101: a decision on this diagnostic request already exists')
  WHERE EXISTS (SELECT 1 FROM recommendation_decision d JOIN diagnostic_recommendation r ON r.recommendation_id = d.recommendation_id
                JOIN diagnostic_recommendation n ON n.recommendation_id = NEW.recommendation_id
                WHERE r.diag_request_id = n.diag_request_id);
END;

-- D-84 / REV-S2-06: denied and invalid calls count towards the budget; no call is executed after AI_MAX_TOOL_CALLS attempts.
CREATE TRIGGER trg_tool_budget BEFORE INSERT ON tool_call_log WHEN NEW.allowed = 1
BEGIN
  SELECT RAISE(ABORT, 'D-84: the tool-call budget of this request is exhausted')
  WHERE (SELECT COUNT(*) FROM tool_call_log t WHERE t.recommendation_id = NEW.recommendation_id)
        >= COALESCE((SELECT CAST(value AS INTEGER) FROM system_parameter WHERE param_code = 'AI_MAX_TOOL_CALLS'), 4);
END;

-- REV-S2-09: the cross-reference keeps its history: rows are never deleted; the only change is closing the current row once.
CREATE TRIGGER trg_xref_no_delete BEFORE DELETE ON item_type_xref BEGIN SELECT RAISE(ABORT, 'REV-S2-09: cross-reference history is kept; close the row instead'); END;
CREATE TRIGGER trg_xref_no_update BEFORE UPDATE OF source_system, source_key, item_type_code, match_rule, reviewed_by, candidate_count, valid_from ON item_type_xref
BEGIN SELECT RAISE(ABORT, 'REV-S2-09: cross-reference history is kept; close the row and insert a new one'); END;
CREATE TRIGGER trg_xref_close_once BEFORE UPDATE OF valid_to, change_reason ON item_type_xref
BEGIN
  SELECT RAISE(ABORT, 'REV-S2-09: a closed cross-reference row cannot be reopened or changed') WHERE OLD.valid_to IS NOT NULL OR NEW.valid_to IS NULL;
  SELECT RAISE(ABORT, 'REV-S2-09: closing a mapping needs a reason') WHERE NEW.change_reason IS NULL OR length(trim(NEW.change_reason)) = 0;
END;

-- AI-03 / FR-20: a candidate must be an item of the product's current composition.
CREATE TRIGGER trg_candidate_in_composition BEFORE INSERT ON recommendation_candidate
BEGIN
  SELECT RAISE(ABORT, 'FR-20: the candidate is not in the current composition of the product')
  WHERE NOT EXISTS (SELECT 1 FROM product_composition c JOIN diagnostic_recommendation r ON r.product_id = c.product_id
                    WHERE r.recommendation_id = NEW.recommendation_id AND c.item_id = NEW.item_id AND c.removed_at IS NULL);
END;

-- =====================================================================================================================
-- READ-ONLY VIEWS FOR THE MCP DIAGNOSTIC DATA SERVER (docs/stage-02/08-mcp-integration.md). No assembler, no user names,
-- no free text of the inspector (symptom, note): D-121.
-- =====================================================================================================================

CREATE VIEW v_mcp_test_attempt AS
  SELECT a.attempt_id, a.product_id, a.attempt_no, a.result, a.test_step, a.result_code, a.occurred_at
  FROM final_test_attempt a
  WHERE NOT EXISTS (SELECT 1 FROM record_cancellation c WHERE c.target_table = 'final_test_attempt' AND c.target_id = a.attempt_id);

CREATE VIEW v_mcp_product_components AS
  SELECT c.product_id, p.status AS product_status, w.production_type, b.model_code,
         c.item_id, i.item_type_code, t.name AS item_type_name, t.category_code, c.source, c.installed_at
  FROM product_composition c JOIN product p ON p.product_id = c.product_id JOIN work_order w ON w.work_order_id = p.work_order_id
       LEFT JOIN bom_version b ON b.bom_version_id = w.bom_version_id
       JOIN component_item i ON i.item_id = c.item_id JOIN item_type t ON t.item_type_code = i.item_type_code
  WHERE c.removed_at IS NULL;

CREATE VIEW v_mcp_final_defect_facts AS
  SELECT i.item_type_code, a.result_code, d.occurred_at AS confirmed_at
  FROM confirmed_defect d JOIN component_item i ON i.item_id = d.item_id JOIN final_test_attempt a ON a.attempt_id = d.attempt_id
  WHERE d.stage = 'FINAL'
    AND NOT EXISTS (SELECT 1 FROM record_cancellation c WHERE c.target_table = 'confirmed_defect' AND c.target_id = d.defect_id);

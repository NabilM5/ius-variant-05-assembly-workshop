# 03. Master data governance

> **Status: PRELIMINARY PROPOSAL (TASK 07, corrected in TASK 08: REV-S2-09).** TG-S1 has not been passed (`logs/human-gates.md`). This document is a design proposal for the student's review. It is not approved by the teacher and is not implemented. All examples are **synthetic**.

Statement labels: **[SC]** SOURCE_CONFIRMED, **[DD]** DESIGN_DECISION, **[AS]** ASSUMPTION, **[OQ]** OPEN_QUESTION.

## 1. What counts as master data here

[SC] SRC-11 p. 3 defines *NSI* (master and reference data) as the "conditionally constant" part of corporate information, which is the basis for unifying the data of business processes. SRC-11 pp. 11, 14–17 name the kinds of *NSI*. The table maps each kind to this project.

| Kind (SRC-11) | Meaning | Example in AW ICS | Entity |
|---|---|---|---|
| *Spravochnik* (reference book), p. 24 | A growing list W of records that business records refer to | Item types; standard models and BOM versions | MD-01, MD-02 |
| *Klassifikator* (classifier), pp. 11–12 | Groupings with codes, used to fill attributes of reference-book records | `item_type.category_code` (STORAGE, MEMORY, …) | part of MD-01 |
| *Kodifikator* (codifier), p. 16 | Codes made by the developers of a database for internal needs, without check-digit rules | Final-test result codes (E-BOOT-01, …) | MD-03 |
| *Identifikator* (identifier), p. 15 | Codes issued outside by authorised bodies, with check-digit rules | Manufacturer part number; manufacturer serial number of a component | attribute only, not mastered here |
| *Normativ* (normative value), p. 17 | A number taken from a document, kept in a table instead of in the program code | AI switch, model time limit, tool-call limit | MD-06 |

[DD] **Master data are not transaction data.** Work orders, products, test attempts, findings, defects and replacements are transaction records (ENT-01, ENT-05 … ENT-15). They *refer* to master data and are never governed as master data.

[DD] **Nomenclature is not an instance.** The item type ENT-03 ("SSD 1 TB, model X") is master data. A physical component instance ENT-06 ("this SSD, received on transfer note TN-7") is a transaction record. The golden record of §4 applies to ENT-03 only.

## 2. Master-data catalogue (MD-01 … MD-06)

[SC] SRC-16 (homework No. 4) asks for 5–7 master entities with a source of truth and an owner. [SC] The week-8 lecture (SRC-15, ASR, @40 900–41 400, corroborating SRC-16) says every entity, especially a golden one, must have a system that is its source of truth, preferably one, and an owner; otherwise the data are "orphans". [DD] The project has six master entities. Each one has exactly one owner and exactly one source of truth.

| ID | Entity | ENT | Tables (`schemas/logical-model.sql`) | Kind | Owner (accountable) | Steward (maintains) | Source of truth | Identifier |
|---|---|---|---|---|---|---|---|---|
| MD-01 | Item type (component nomenclature) | ENT-03 | `item_type`, `item_type_xref` | Reference book + classifier | Warehouse (ACT-04) **[AS] A-28, [OQ] OQ-33** | Workshop foreman (ACT-03) for the workshop's use of the codes | AW ICS `item_type` (golden record) | `item_type_code`, e.g. `SSD-1T`; natural key (manufacturer, manufacturer_part_no) when known |
| MD-02 | Standard computer model and BOM version with allowed substitutes | ENT-04 | `computer_model`, `bom_version`, `bom_line`, `bom_substitute` | Reference book | Workshop management (ACT-11) — it approves what a standard model contains **[AS]** | Workshop foreman (ACT-03) | AW ICS `bom_version` with status APPROVED | `model_code` + `version_no` |
| MD-03 | Final-test result code | ENT-25 | `test_result_code` | Codifier | Workshop foreman (ACT-03) **[AS]** | Inspector-tester (ACT-02) proposes new codes | AW ICS `test_result_code` | `result_code`, e.g. `E-BOOT-01` |
| MD-04 | Department | ENT-24 | `department` | Reference book (enterprise structure, SRC-11 p. 5) | Workshop management (ACT-11) | Administrator (ACT-10) | AW ICS `department` in the prototype; the company's HR or ERP structure in production **[OQ]** | `dept_code` |
| MD-05 | User account and role | ENT-16 | `app_user`, `role`, `role_permission` | Reference book | Workshop management (ACT-11) decides who gets which role | Administrator (ACT-10) registers, changes and blocks accounts (FR-27, FR-40) | AW ICS `app_user`; the role–operation matrix `role_permission` (FR-39) | `user_id`; `login` unique |
| MD-06 | System parameter | ENT-29 | `system_parameter` | Normative value | Workshop management (ACT-11) | Administrator (ACT-10) | AW ICS `system_parameter` | `param_code`, e.g. `AI_TIMEOUT_S` |

[DD] Every MD table carries either a `status` (ACTIVE / RETIRED, DRAFT / APPROVED / RETIRED, ACTIVE / BLOCKED) or a change stamp (`changed_by`, `changed_at`). A master record is **never deleted** once a transaction record refers to it. It is retired instead, so old records keep their meaning.

## 3. Quality rules and change process per entity

| ID | Quality rules (checked on entry) | Change process | Stage 1 basis |
|---|---|---|---|
| MD-01 | Code unique; name not empty; category from the classifier; (manufacturer, part number) unique when both are given; `tracked_by_serial` set; a RETIRED type cannot be added to a new BOM version | The steward proposes; the owner approves; `record_version` + 1; the old code is never reused | FR-28, SRC-11 pp. 5–6 (serial-number control attribute on the nomenclature card) |
| MD-02 | Exactly one APPROVED version is used for a new work order; a version is not edited after approval; each line has quantity ≥ 1; a substitute differs from the line item type | A change = a new version (DRAFT → APPROVED by the owner). Earlier work orders keep their version | FR-28, BR-08 condition 2 |
| MD-03 | Code unique; it belongs to one test step; it has a description | The inspector-tester proposes; the foreman approves; RETIRED codes stay valid for old attempts | FR-28, FR-22 (fallback ranking uses the code) |
| MD-04 | Exactly four ADJACENT departments; `is_product_recipient` = 1 only for RETAIL_SALES and WHOLESALE_DEALER | Changed only when the company structure changes; logged | CP-01.R4, BR-10 |
| MD-05 | One role per user; login unique; a BLOCKED user cannot sign in or act; only the display name is stored (NFR-15) | Registration (FR-27); role change and blocking (FR-40); every change goes to the audit log (FR-29) | FR-27, FR-39, FR-40, NFR-15 |
| MD-06 | Value within the bounds stated in `basis`; the unit is set; every change is attributed | The administrator changes the value after the owner agrees; logged. Values without a source are marked "engineering target, requires validation" | AI-07, NFR-11, D-84 |

## 4. Golden record for the component nomenclature (MD-01)

### 4.1 Why it is needed

[SC] Case C-03 and C-07 (SRC-02 p. 5): the workshop receives components from the warehouse with a transfer note (DOC-02). [SC] Case C-14 (SRC-02 p. 6): the reports also use operational information from spreadsheets (DOC-08). [AS] The same item type may therefore be written differently in the warehouse transfer notes, in the BOM of a standard model and in the old spreadsheets. If the names are not matched, KPI-05 (component defect rate by item type) and RPT-03 count one item type as several, and the AI context (DC-01) gets split failure statistics.

### 4.2 Three synthetic sources

All rows below are **synthetic**. They were made up to show the rules and are not taken from the workshop.

| Source | Source key | Name in the source | Manufacturer | Part number | Other |
|---|---|---|---|---|---|
| S1 Warehouse transfer note (DOC-02) | WH-55012 | SSD drive 1Tb NVMe | VendorX | VX-NV1T | unit "pcs" |
| S2 BOM of a standard model (ENT-04) | BOM-OFFICE-1, line 4 | SSD 1TB M.2 NVMe | VendorX | VXNV1T | quantity 1 |
| S3 Old spreadsheet (DOC-08) | row 214 | ssd vendorx 1 tb | — | — | defects 2 |
| S1 | WH-55013 | SSD drive 1Tb NVMe | VendorZ | VZ-1TB-M2 | unit "pcs" |
| S3 | row 215 | SSD 1TB (VendorZ) | — | — | defects 0 |

### 4.3 Matching rules

[SC] SRC-11 p. 25 describes the decision rule R(x, W) for aligning reference books. A new value x is transformed (x̃ = Transform(x)) and compared with each record wᵢ of the reference book W by a similarity ρ(x̃, wᵢ) with a threshold ρmax. If a match is possible, x is identified with wᵢ. If not, W is extended: W = W ∪ {x̃}. [DD] The project applies this rule in three steps, from strict to loose.

| Rule | Condition | Result | Example |
|---|---|---|---|
| M1 exact part number | Same manufacturer and same part number, and **exactly one** golden record has it | Automatic match | — |
| M2 normalised part number | Same manufacturer; part numbers equal after removing spaces, hyphens and slashes and converting to upper case, and the normalised value points to **exactly one** golden record | Automatic match | S1 `VX-NV1T` ≈ S2 `VXNV1T` → `SSD-1T` |
| M3 reviewed similarity | No part number in the source; the normalised name contains the same category, capacity and manufacturer as a golden record | **Proposal only.** The steward confirms or rejects it; the match is stored with `reviewed_by` (CHECK in `item_type_xref`) | S3 row 214 "ssd vendorx 1 tb" → proposed `SSD-1T` |
| No match | None of the above | A new golden record is proposed (W = W ∪ {x̃}); the owner approves it | S1 WH-55013 VendorZ → new `SSD-1T-B` |

[DD] **Ambiguity goes to a human (REV-S2-09).** Normalisation can make two different part numbers equal (for example `VX-NV1T` and `VX-N-V1T` from two vendors' catalogues). If M1 or M2 finds more than one golden record, the match is **not** automatic: it becomes a review case like M3, and the row stores `candidate_count` > 1 with the steward's decision. The model enforces this: `CHECK (candidate_count = 1 OR match_rule = 'M3_REVIEWED_SIMILAR')` together with the reviewer CHECK (INV-48).

[DD] M3 never matches automatically. The threshold ρmax of SRC-11 is replaced by a human decision, because the workshop has too few item types to tune a threshold, and a wrong match would merge the defect statistics of two different parts. **[AS]** The number of item types is not given in the case.

### 4.4 Conflicts and survivorship

| Attribute | Survivorship rule | Why |
|---|---|---|
| `item_type_code` | Created once by the owner; never taken from a source | Codes of the sources differ and change |
| `name` | The name approved by the owner. Source names are kept only in `item_type_xref.source_key` | Russian and English spellings differ (S1 vs S2) |
| `manufacturer`, `manufacturer_part_no` | The value from S1 (warehouse) wins over S2 (BOM); S3 never supplies them | The warehouse holds the delivery documents |
| `category_code` | Chosen by the steward from the classifier | No source has a classifier |
| `tracked_by_serial` | Owner decision | It is a rule, not a fact of any source |
| Defect counts from S3 | **Not survived.** Spreadsheet counts are not copied into master data; they enter only RPT and KPI history through the import of FR-26 and FR-45 (`import_batch`, `import_row`) | Counts are transaction data, not master data |

[DD] **Conflict example.** S1 gives the part number `VX-NV1T`, S2 gives `VXNV1T`. M2 treats them as one, and the golden record keeps the S1 spelling. If S1 and S2 had *different* manufacturers for the same name, no rule would match, and the steward would see both rows in the review queue.

### 4.5 Human review

- [DD] The review queue holds every M3 proposal and every "no match" record.
- [DD] The steward (foreman) confirms or rejects a match. The owner (warehouse, A-28) approves a new golden record.
- [DD] Every decision is stored in `item_type_xref` (`match_rule`, `reviewed_by`, `candidate_count`, `valid_from`) and in the audit log (FR-29).
- [DD] **History is kept (REV-S2-09).** A mapping is never deleted or edited. To correct a match, the current row is closed (`valid_to`, mandatory `change_reason`) and a new row is inserted; a partial unique index allows one current row per source record. Triggers block deletion, editing and reopening (INV-49, INV-50); validator case C3 shows the supersede path. The golden record stays, because transaction records may already refer to it.

### 4.6 Result

| Golden record | Name | Manufacturer | Part number | Category | Matched source records |
|---|---|---|---|---|---|
| `SSD-1T` | SSD 1 TB NVMe M.2 | VendorX | VX-NV1T | STORAGE | S1 WH-55012 (M1 base), S2 BOM-OFFICE-1 line 4 (M2), S3 row 214 (M3, reviewed) |
| `SSD-1T-B` | SSD 1 TB NVMe M.2, analogue B | VendorZ | VZ-1TB-M2 | STORAGE | S1 WH-55013 (new record), S3 row 215 (M3, reviewed) |

[DD] Both golden records are rows of `item_type` in the synthetic dataset (`validation/stage2/synthetic-dataset.sql`); `SSD-1T-B` is also the allowed substitute of BOM-OFFICE-1 line 4. KPI-05 counts them separately: `SSD-1T` 3 items / 1 defect, `SSD-1T-B` 1 item / 0 defects. Without the golden record, the spreadsheet name "ssd vendorx 1 tb" would be a third item type with its own count.

## 5. Centralised or decentralised?

[SC] SRC-11 pp. 45–46 describe a centralised architecture (master data kept in one main store and sent to subscribers) and a decentralised one (a virtual database that queries the systems where the data are kept), plus a hybrid. [SC] SRC-11 p. 47 gives the general processing scheme: consolidate the source records, clean them, put them in a central repository, send updates to client systems.

[DD] **Proposed: centralised within AW ICS, as a working assumption.** The case describes no system that serves master data to the workshop (C-14 mentions only spreadsheets), so AW ICS is designed to keep MD-01 … MD-06 itself. [OQ] The company's existing systems are **unknown** (OQ-10); the case neither confirms nor excludes an ERP or MDM system. If one exists or is introduced, MD-01 and MD-04 should be mastered there and AW ICS becomes a subscriber. That variant is not designed.

## 6. Semantic layer: one meaning per term

[SC] SRC-16 asks for a paragraph on the semantic layer. [DD] A semantic layer is a fixed set of business terms with one definition each, which every report, KPI, screen and the AI context use in the same way. The most important term in this project is "**confirmed component defect**".

- [DD] It means an active row of `confirmed_defect` (ENT-11), that is, one that has not been cancelled. For stage FINAL it rests on a diagnostic finding "component defect confirmed" on the same product, attempt and item (BR-17, trigger in the logical model). For stage INCOMING it rests on an incoming inspection (BR-20).
- [DD] It is **not** a suspected component, an AI recommendation, or a candidate the inspector accepted for checking. These are four different states, and the interface shows them with different labels (`11-ui-design.md` §4).
- [DD] RPT-03, KPI-04, KPI-05 and the failure statistics given to the AI (`get_component_failure_statistics`, basis `CONFIRMED_FINAL_DEFECTS`) all read the same view of confirmed defects, so they cannot disagree.
- [DD] Other fixed terms: "test attempt" (one row, never edited), "product" (from registration, before a serial number exists), "handover" (to one of the two sales departments only).

## 7. Open questions and assumptions

- **A-28 [AS]** The warehouse owns the nomenclature (MD-01); the foreman is the steward.
- **OQ-33 [OQ]** Which department owns the nomenclature? The case does not say.
- **[OQ]** The owner of MD-02 (management) and MD-03 (foreman) are assumptions for the same reason. They are listed for confirmation at the next gate and are not given new IDs, because they follow from the Stage 1 role model (ACT-03, ACT-10, ACT-11).

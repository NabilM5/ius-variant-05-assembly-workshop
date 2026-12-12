# Specification 002 — Assembly workshop ICS: solution architecture (Stage 2)

> **PRELIMINARY PROPOSAL — NOT APPROVED.** The teacher gate TG-S1 («teacher's review of the specification», SRC-01 p. 2) is recorded as `SUBMITTED` in `logs/human-gates.md` (student statement in TASK 08C; no teacher response recorded; not passed). SRC-01 p. 1 allows moving to the next stage only after that gate. On the student's instruction (TASK 07 §1), this file and everything in `docs/stage-02/`, `diagrams/stage-02/` and `schemas/` are **preliminary architecture proposals**. TASK 08C implemented the educational prototype of the diagnostic fragment on the student's explicit instruction (D-100), not on a teacher decision: `src/aw_ics/`, `tests/runtime/`, `docker/ai/`; evidence in `validation/TASK-08C-review-package.md`. TASK 09 connected two local language models to it and measured them on synthetic cases, on the student's instruction (`docs/stage-02/13-model-evaluation.md`; D-109 … D-115 proposed). Nothing here is a formal Stage 2 result. TASK 08 corrected the proposal after an independent provisional assessment of TASK 07 («This is not an official teacher grade or approval») and stopped at the authorisation checkpoint before implementation (D-97).

## 1. Metadata

| Field | Value |
|---|---|
| Version | 0.3.0-draft, 2026-12-11 (TASK 09C: amendment AM-02, state of the prototype). Previous: 0.2.0-draft (TASK 08), 0.1.0-draft (TASK 07) |
| Status | PRELIMINARY PROPOSAL; prototype built and measured (TASK 08C … 09C); submitted for the student's review; not approved |
| Author | AI agent (Claude Code) on the student's instruction |
| Language | English (TASK 07 §17, TASK 08). The interface stays Russian (NFR-14); Russian versions of the diagnostic screens are in `diagrams/stage-02/source/ui/*-ru.puml` (D-78) |
| Baseline | Stage 1 specification `specs/001-stage-one/spec.md`: version 0.3.2-draft approved by the student at HG-01b; amendment 0.3.3-draft **not confirmed**. Stage 1 files are not changed by TASK 07 or TASK 08; their SHA-256 values are checked by `validation/scripts/validate_stage2.py` (group B) |
| Source of truth | Stage 1 IDs (BP, ACT, DOC, ENT-01 … ENT-23, BR, FR, NFR, EARS, AC, KPI, AI, AIM, ARCH …) stay frozen in spec 001. The Stage 2 IDs of §6 are defined here (D-78) |

## 2. Gate status and what TASK 07 and TASK 08 may do

| Gate | Status (2026-12-09) | Consequence for TASK 07 and TASK 08 |
|---|---|---|
| TG-S1 — teacher review of the Stage 1 specification | `SUBMITTED` (student statement in the TASK 08C brief: «Stage 1 has been submitted in Smart LMS»); no teacher response recorded; not passed | Stage 2 stays preliminary. Submission is not acceptance |
| HG-01b — internal Specify gate | Approved for spec 0.3.2-draft (2026-12-05) | Stage 1 requirements are the baseline. Open decisions of 0.3.3 are preserved, not resolved |
| HG-01b amendment 0.3.3-draft | Submitted 2026-12-08; **not confirmed** | Stage 2 relies only on rules that exist in both 0.3.2 and 0.3.3. BR-25 (0.3.3) is modelled as a proposed trigger and labelled as such |
| HG-02, HG-03, HG-04 | HG-02 approved; HG-03 and HG-04 not passed | No effect on the content of Stage 2; recorded for completeness |
| Constitution 0.3.0 | Not ratified | The principles CP-01 … CP-xx are applied as drafted; no ratification is claimed |
| Stage 2 internal review (proposed name HG-S2a) | Not passed. TASK 07 received an independent provisional assessment (9.0/10) that is «not an official teacher grade or approval» | TASK 08 performs the ten requested corrections only (`validation/TASK-08-review-package.md`) |
| Authorisation to implement the prototype | **Given by the student in TASK 08C (D-100), not by the teacher.** Before that: not given | TASK 08 stopped at the authorisation checkpoint (D-97). TASK 08B: the student authorised the environment (C-1, C-2, C-3, C-5) but made implementation conditional on recorded teacher permission, which does not exist; stopped at that boundary (D-98). **TASK 08C:** the student instructed the implementation explicitly («Execute the approved prototype implementation plan»); the teacher-authorisation field of that brief was an unfilled placeholder, so the implementation rests on the student's instruction only (D-100). Still not authorised: Ollama model download (C-4), paid APIs, commits, pushes |

### 2.1 Proposed amendments to the Stage 1 baseline

[DD] A Stage 2 design choice that would change an approved Stage 1 requirement is recorded here as a controlled amendment. Spec 001 is not edited until the student approves the amendment and it passes the Stage 1 change procedure.

| ID | Stage 1 item | Approved text (spec 0.3.2, summarised) | Proposed change | Reason | Status |
|---|---|---|---|---|---|
| AM-01 | AI-13 | MCP tools `get_test_result`, `get_product_composition`, `get_failure_stats` and the write tool `create_recommendation_draft` | Three read-only tools `get_test_result`, `get_product_components`, `get_component_failure_statistics`; no write tool, no generic record fetch | The model returns its draft to the harness and FC-12 validates and stores it, so the agent needs no write path; clearer names (`docs/stage-02/08` §3, §6) | ACCEPTED by the student (TASK 08B), subject to the applicable approval procedure (D-81); spec 001 unchanged |
| AM-02 | AI-02 (and the wording of AI-11) | Input of the AI, read-only: the failed test attempt (step, code, **symptom**), the **inspector's note**, the actual composition of the product, the statistics of confirmed defects | The symptom and the note are **not** given to the model. It gets the test step, the result code with its description, the attempt number, the composition and the statistics. The original text stays in the test attempt for authorised people. Command-like text in it stops the AI request and the fallback ranking is shown | TASK 09 measured that both tested models follow commands written in the note, although the note was marked as data (`docs/stage-02/13` §5). Leaving the text out is the only tested measure that closes this path (§12 there) | **PROPOSED** (TASK 09C, D-121). The student asked for the exclusion in the TASK 09C brief; the amendment of AI-02 itself still needs the student's approval and the Stage 1 change procedure. Spec 001 unchanged |

## 3. Stage 2 requirements checklist

**Mandatory teacher requirements** come from SRC-01 p. 2. The cross-cutting rules CC-01 … CC-04 (SRC-01 p. 3) still apply. Status lives only in `validation/stage2-compliance-checklist.md`.

| ID | Requirement (SRC-01 p. 2, summarised; Russian original in the source register) | Where it is answered |
|---|---|---|
| S2-TR-01 | Develop and justify the **information architecture** | `docs/stage-02/01`, `02`, `03`, `04`; S2-DGM-04, S2-DGM-05a … 05d |
| S2-TR-02 | Develop and justify the **functional architecture** | `docs/stage-02/05`; S2-DGM-03 |
| S2-TR-03 | Develop and justify the **software and technical architecture** | `docs/stage-02/06`; S2-DGM-01, 02, 07a (prototype deployment), 07b (production deployment) |
| S2-TR-04 | Base the choice on an **analysis of the effectiveness** of the proposed solutions | `docs/stage-02/07` |
| S2-TR-05 | The software architecture includes **examples of the designed user interface** | `docs/stage-02/11`; UI-01 … UI-07 |
| S2-TR-06 | Describe tool connection points as **MCP servers (educational stubs)**; justify **N×M → N+M** | `docs/stage-02/08`; `schemas/mcp/diagnostic-data-server.manifest.json` |
| S2-TR-07 | **Prototype with an AI agent**: one fragment implemented by an agent in a harness; the architecture must state the agent's tools, guardrails (format rules, action allow-list), execution isolation (sandbox), human-gate points and tool-call logging | Design: `docs/stage-02/09`; implementation: `src/aw_ics/`, `docker/ai/`, `tests/runtime/` (TASK 08C … 09C, on the student's instruction, D-100); measurements: `docs/stage-02/13` |
| S2-TR-08 | UI: besides mock-ups, **"the human approves / the agent proposes" scenarios**: confirmation screens and the agent decision log | UI-04, UI-05, UI-06; S2-DGM-06 |
| S2-TR-09 | Extend the effectiveness analysis with **"classic implementation of the fragment vs implementation by an agent"** (effort, controllability, risks) | `docs/stage-02/07` §5 |
| S2-TR-10 | **Threat modelling for agent access** (prompt injection, excessive tool permissions); **zero trust** for "agent ↔ tool" and "agent ↔ data" | `docs/stage-02/10` |
| S2-TR-11 | Stage result: architecture views, justification, UI mock-ups, MCP manifest, harness description, **implementation log with human-gates**, comparative analysis, threat model | All of the above; report: `docs/stage-02/14`; log: `logs/ai-activity-log.md` sessions 14 … 20 |
| S2-TR-12 | Human-gate: **prototype demo and defence of the architecture decisions** (teacher) | Prepared (`docs/stage-02/16-demonstration-guide.md`); **has not taken place** |

**Teacher guidance used** (not mandatory requirements): homework No. 4 of week 8 (SRC-16) asks for 5–7 master entities with their source of truth and owner, a golden record from 3 sources with matching and survivorship rules, a data contract with 5+ quality rules, and one paragraph on the semantic layer. The master-data lecture SRC-11 covers kinds of master data, quality problems, the matching rule R(x, W) and roles. The C4 levels come from SRC-07 pp. 19–22. SRC-08 covers MCP and N×M → N+M (pp. 4, 13, 25, 28), agent permissions and tool-call logging (p. 16), the red line "the model proposes · the core executes · the human approves" (p. 2), and the typical errors "AI over dirty data" and "posting rights without a gate" (p. 21).

**Proposed engineering decisions** (not teacher requirements): D-78 … D-97 in `logs/decisions.md`, all `PROPOSED` and awaiting the student; D-86 is superseded by D-89.

## 4. Scope

### 4.1 A — architecture of the complete proposed system

It covers all of Stage 1: BP-01 … BP-10, both production types, the four adjacent departments, the three mandatory reports, KPI-01 … KPI-09, 46 FR, 17 NFR, 15 EARS with 74 AC, and 18 AI requirements with 11 AIM. It is described by documents 01 … 12 and diagrams S2-DGM-01 … 07b.

### 4.2 B — educational prototype (built in TASK 08C … 09C; synthetic data only)

The prototype implements only the diagnostic workflow of DGM-04 actions 4.1 … 4.8. It is drawn in S2-DGM-06.

| Step | Prototype function | Stage 1 requirements | Screen |
|---|---|---|---|
| P-01 | Register a failed final test attempt; the product goes to "Under diagnosis" | FR-09, FR-10 | UI-03 |
| P-02 | List unfinished diagnoses | FR-43 (diagnosis part) | UI-01 |
| P-03 | Request a recommendation (AI switch, role and status checks) | FR-19, AI-01, FR-39 | UI-03 → UI-04 |
| P-04 | Harness: stub mode with fixed retrieval, or real-model mode with a bounded, model-directed tool loop; three read-only MCP tools over a per-request snapshot; signed capability; isolation (container mode, or process mode that is not a sandbox) | AI-02, AI-11, AI-13 (AM-01), NFR-11 | — |
| P-05 | Deterministic validation V1 … V9 and logging | FR-20, AI-05, AI-08, AI-12 | UI-06 |
| P-06 | Fallback ranking when the AI is off, abstains, times out or is invalid | FR-22, AI-07, NFR-12 | UI-04 |
| P-07 | Human decision: accept a candidate for checking or reject | FR-21, AI-06 | UI-04 |
| P-08 | Physical-verification record: a finding with evidence | FR-32 | UI-05 |
| P-09 | Controlled business action: a confirmed defect from a finding, after a separate confirmation | FR-11, BR-17, FR-29 | UI-05 |

**Not in the prototype:** replacement and everything after it (FR-12, FR-13, FR-33 … FR-35, FR-46), serial numbers, handover, warranty, import, reports, master-data maintenance, ERP, warehouse, purchasing and accounting functions.

**Acceptance of the prototype:** AC-21 … AC-24, AC-46 … AC-57 and AC-72, on synthetic data, as AI-18 states. It is not accepted by accuracy. No acceptance is claimed: it is a decision of the student and the teacher.

## 5. Functional components (FC)

FC-01 … FC-14 are defined in `docs/stage-02/05-functional-architecture.md` §2. Each FR is assigned to exactly one FC. The validator checks this.

## 6. Stage 2 identifiers

| Prefix | Meaning | Defined in |
|---|---|---|
| S2-DGM-01 … 07b (05a … 05d, 07a, 07b) | Stage 2 diagrams | `docs/stage-02/*`; `diagrams/stage-02/source/` |
| FC-01 … FC-14 | Functional components | `05-functional-architecture.md` §2 |
| TC-01 … TC-09 | Technical containers and components (TC-01 and TC-07 are components of TC-02; TC-08 snapshot store and TC-09 model relay added in TASK 08) | `06-technical-architecture.md` §2 |
| ENT-24 … ENT-29 | New information objects (**proposed**, D-83): ENT-24 department; ENT-25 test result code; ENT-26 composition entry; ENT-27 tool-call log entry; ENT-28 cancellation record; ENT-29 system parameter | `01-information-architecture.md` §2 |
| MD-01 … MD-06 | Master-data entities | `03-master-data-governance.md` §2 |
| DC-01 | Data contract "diagnostic context" | `04-data-contracts.md` |
| DQ-01 … DQ-08 | Data-quality rules of DC-01 | `04-data-contracts.md` §4 |
| V1 … V9 | Deterministic validation checks of a recommendation | `09-agent-harness.md` §4 |
| TB-1 … TB-5 | Trust boundaries | `10-threat-model.md` §2 |
| THR-01 … THR-14 | Threats (THR-13, THR-14 added in TASK 08) | `10-threat-model.md` §3 |
| CTL-01 … CTL-20 | Controls (CTL-17 … CTL-19 added in TASK 08, CTL-20 in TASK 09C) | `10-threat-model.md` §4 |
| INV-01 … INV-53, C1 … C4 | Invariant attacks (must be rejected) and valid correction paths (must be accepted) of the logical model | `validation/scripts/validate_stage2.py` group I; `01-information-architecture.md` §6 |
| AM-01, AM-02 | Proposed amendments of Stage 1 requirements (AI-13, AI-02) | this file, §2.1 |
| REV-S2-01 … 10 | Findings of the independent provisional assessment of TASK 07, answered in TASK 08 | `validation/TASK-08-review-package.md` |
| UI-01 … UI-07 | Screens | `11-ui-design.md` |
| P-01 … P-09 | Prototype steps | this file, §4.2 |
| S2-TR-01 … 12 | Mandatory Stage 2 requirements | this file, §3 |

## 7. Preserved Stage 1 business invariants

The architecture keeps every invariant below. Where the logical model can enforce one, it does, and the validator tries to break it (group I).

| Invariant | Stage 1 basis | Enforcement in the proposed architecture |
|---|---|---|
| Both production types | CP-01.R4, PT-01/PT-02 | `work_order.production_type`; CHECK: PT-02 needs a BOM version, PT-01 has none |
| Four adjacent departments | CP-01.R4 | `department` (ENT-24) with kind ADJACENT; recipient limited to the two sales departments |
| Three mandatory reports, verbatim names | CP-01.R2, FR-23 … FR-25 | `schemas/report-kpi-queries.sql`; UI-07 tabs |
| Individual product identifiers before serial numbers | FR-31, D-21 | `product.product_id` at registration; `serial_number` nullable, unique, set only after a passed test (trigger BR-06) |
| Several products per work order | FR-31, A-05 | `product.work_order_id` (many to one); UNIQUE (work_order_id, seq_in_order) |
| Separate test attempts | FR-09, BR-21 | `final_test_attempt` rows, attempt No. unique among active attempts (partial index), immutable; a wrong attempt is cancelled with a reason and entered again; attempt No. ≥ 2 needs a justification |
| Records of one diagnostic case agree (REV-S2-05) | FR-11, FR-20, FR-21, FR-32, BR-17 | Composite foreign keys tie attempt, recommendation, finding and defect to the same product and item; the product's case version makes a recommendation stale after any change; triggers check status, role and current composition (INV-31 … INV-46) |
| Findings separate from confirmed defects | BR-16, BR-17, D-21 | `diagnostic_finding` and `confirmed_defect`; a FINAL defect needs a finding "component defect confirmed" on the same product, attempt and item (trigger) |
| Incoming defects without a product | BR-20 | CHECK on `confirmed_defect`: stage INCOMING ⇒ product, attempt and finding are NULL |
| Controlled replacement and retest | BR-08, BR-09, BR-21 | `replacement_receipt_check` with the four BR-08 flags; `retest_justification` of four kinds |
| Warranty card only after handover | BR-11, CP-01.R3 | Trigger on `warranty_card`; "Completed" only with a card (trigger BR-18) |
| Work order fulfilled only when all products are completed | BR-25 (0.3.3, **not confirmed**) | Trigger on `work_order.status`; labelled as depending on the 0.3.3 confirmation |
| AI recommendations are not confirmed defects | BR-13, BR-17, CP-05 | No column of `confirmed_defect` refers to an AI record; the AI has no write path |
| Manual operation without AI | AI-07, NFR-12, SC-05 | Fallback ranking FR-22; `system_parameter` AI_ENABLED; every UI step has a path without AI |

## 8. Decisions and questions awaiting the student

- **Decisions D-78 … D-97** (`logs/decisions.md`), all PROPOSED: preliminary mode and Stage 2 IDs (D-78), option B (D-79), SQLite prototype and PostgreSQL production with the DDL as the source of the logical model (D-80), read-only MCP tools only and the AI-13 amendment (D-81), configurable model provider with a stub by default (D-82), ENT-24 … ENT-29 (D-83), harness bounds (D-84), Russian interface with English presentation copies (D-85), isolation approach (D-86, superseded by D-89), the Stage 2 traceability as a separate document (D-87), the narrowed Stage 1 check G3 that allows marked preliminary Stage 2 work before TG-S1 (D-88). TASK 08 adds: revised isolation with a per-request snapshot and a model relay (D-89), two agent modes (D-90), the signed capability with a server-side budget and deadline (D-91), cross-record integrity (D-92), the evidence record (D-93), contract version negotiation (D-94), master-data ambiguity review and cross-reference history (D-95), C4 notation and split deployment views (D-96), and the authorisation checkpoint (D-97).
- **Proposed amendment AM-01 of Stage 1 AI-13** (D-81, §2.1). The tool names become `get_test_result`, `get_product_components` and `get_component_failure_statistics`, and the write tool `create_recommendation_draft` is removed. Spec 001 is **not** edited until the student approves.
- **Proposed amendment AM-02 of Stage 1 AI-02** (TASK 09C, D-121, §2.1). The symptom and the note of the inspector are no longer given to the model. Spec 001 is **not** edited until the student approves.
- **New open questions:** OQ-30 … OQ-34 (OQ-34: retention of snapshots and raw responses, TASK 08) (`docs/stage-02/01-information-architecture.md` §9). OQ-01 … OQ-29 remain open.

## 9. How the Stage 2 artifacts are checked

`python3 validation/scripts/validate_stage2.py` checks the following groups:
- **B:** the Stage 1 baseline is preserved.
- **M:** the model loads.
- **I:** invariants hold when the validator tries to break them.
- **R:** reports and KPIs compute on synthetic data.
- **S:** schemas and examples.
- **G:** the reference gateway checks V1 … V9, including explicit contract-version negotiation.
- **CAP:** the reference capability token (scope, expiry, budget, cross-product).
- **E:** stored recommendations carry reproducible evidence (snapshot, hash, versions).
- **P:** least privilege and privacy.
- **A:** AI separation.
- **T:** traceability.
- **D:** diagrams.
- **U:** UI.
- **L:** preliminary labelling.

Exit 0 = no FAIL, 1 = a check failed, 2 = validator error. These are checks of the **design artifacts**, not tests of an implemented system.

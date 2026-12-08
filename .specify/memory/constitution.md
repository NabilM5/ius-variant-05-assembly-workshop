---
document: constitution
project: "AW ICS (assembly workshop) — Variant 5"
course: "Management Information System Design, HSE University MIEM, 2026/2027"
version: 0.3.0-draft
status: DRAFT                   # HG-01a: direction conditionally approved by the student on 2026-12-04; not ratified
ratified: null                  # the approval date and quote are added only after the corrected version is approved
approved_by: null
last_amended: 2026-12-04
author: "AI agent (Claude Code) on the student's instruction; draft"
sdd_tool: "documented analogue of GitHub Spec Kit (D-05); the Spec Kit CLI was not run"
language: "English translation of the Russian original, kept locally (D-76); IDs and meaning unchanged"
precedence:                     # highest to lowest
  - SRC-01   # official assignment
  - SRC-02   # Variant 5 case, pp. 5–6
  - constitution
  - specs/001-stage-one/spec.md
  - plan.md
  - tasks.md
principles:
  - {id: CP-01, title: "Fidelity to the official business case", level: MUST}
  - {id: CP-02, title: "The specification is the single source of truth", level: MUST}
  - {id: CP-03, title: "Traceability and verifiability of requirements", level: MUST}
  - {id: CP-04, title: "Deterministic core of the business logic", level: MUST}
  - {id: CP-05, title: "Human control over significant AI recommendations", level: MUST}
  - {id: CP-06, title: "Data integrity, security and least privilege", level: MUST}
  - {id: CP-07, title: "Versioning, auditability and reproducibility", level: MUST}
---

# Constitution of the "AW ICS (assembly workshop)" project (Variant 5)

**Purpose.** The constitution sets 7 architectural principles and constraints that govern the specification, the models, the plan, the tasks and all later stages of the project (requirement TR-09, SRC-01 p. 1: "5–7 architectural principles and constraints as a machine-readable document").

**Status.** Draft 0.3.0-draft. The direction of version 0.1.0-draft was **conditionally approved by the student** at HG-01a (2026-12-04), subject to the corrections of TASK 03 §2. **Not ratified**; not reviewed by the teacher.

**Changes in 0.3.0 (MINOR, TASK 04, D-34).** CP-03.R1: the trace chain now follows the order of TASK 04 §7 — the process-model element is included explicitly, and EARS comes before AC (an AC refines an EARS requirement or an FR); check CP-03.V4 and violation condition CP-03.X5 were added. The meaning of the other rules is unchanged.

**Changes in 0.2.0 (MINOR).** CP-01.V2: the range of case statements was corrected to C-01 … C-19 (it said C-18, a consistency error). CP-05: rule CP-05.R8 and check CP-05.V4 were added — an AI recommendation is not evidence of a fault (TASK 03 §2.3, D-21).

**Format.** Every principle has the same structure: normative statement → engineering rationale → mandatory rules (`CP-xx.Rn`) → verification criteria (`CP-xx.Vn`) → violation conditions (`CP-xx.Xn`) → sources. The keywords "MUST" and "MUST NOT" mark obligation. Rule IDs are stable and are used in the checklists and the audit.

---

## CP-01. Fidelity to the official business case

**Normative statement.** The project MUST keep the subject area of Variant 5 — processes, roles, documents and reports (SRC-02 pp. 5–6) — unchanged. Anything that is not in the case MUST be introduced only with the label ASSUMPTION or DESIGN_DECISION.

**Engineering rationale.** Cross-cutting requirement CC-04 forbids changing the content of the subject area; modern approaches are applied to the execution and integration layer. The case is short (two pages), so the risk of silently "inventing" facts is high. An explicit label separates a fact from a design choice and makes the project defensible.

**Mandatory rules.**
- CP-01.R1 — Every statement about the subject area carries one of the labels: SOURCE_CONFIRMED, DESIGN_DECISION, ASSUMPTION, OPEN_QUESTION.
- CP-01.R2 — The names of the three reports are used verbatim: “Number of computers assembled per period”, “Number of defective computers per period, by assembler”, “List of the components that fail most often, per period”.
- CP-01.R3 — The order of the case's steps does not change; in particular, the warranty card is issued after the product is handed over (BP-07 → BP-08).
- CP-01.R4 — Both production types and all four departments (warehouse, rejects department, retail sales department, wholesale and dealer department) are present in the models and the requirements.
- CP-01.R5 — The content of the Variant 1 example (roles, processes, numbers, constraints) is not used; the example serves only as a template for structure.
- CP-01.R6 — A role, document or rule that is absent from the case is introduced only as an ASSUMPTION with a reference to an open question (OQ-xx).

**Verification criteria.**
- CP-01.V1 — The text of the case extract matches the text layer of the PDF (script comparison).
- CP-01.V2 — Every case statement C-01 … C-19 maps to at least one BP, PT, DOC, RPT or ACT element (C-19 maps to the labels ASSUMPTION and "engineering target, requires validation").
- CP-01.V3 — A keyword search for Variant 1 terms in the project artifacts gives 0 matches outside the list of prohibitions.
- CP-01.V4 — Every element without the SOURCE_CONFIRMED label refers to an A-xx, D-xx or OQ-xx.

**Violation conditions.**
- CP-01.X1 — A process, role, document or report of the case has been removed, renamed or merged.
- CP-01.X2 — The order of the case's steps has been changed.
- CP-01.X3 — An assumption is presented as a fact.
- CP-01.X4 — A function outside the boundary (purchasing, sales, repair in the rejects department) has been added without a recorded decision.

**Sources.** SRC-01 p. 3 (CC-04); SRC-02 pp. 5–6; `docs/sources/variant-05-case-extract.md`.

---

## CP-02. The specification is the single source of truth

**Normative statement.** The file `specs/001-stage-one/spec.md` MUST be the single source of truth about the requirements of Stage 1. The models, the EARS specification, the plan, the tasks and the report are derived from it and refer to its IDs. If they disagree, the specification is corrected first, then the derived artifacts.

**Engineering rationale.** Cross-cutting requirement CC-01: "the specification is the single source of truth (SDD principle)"; the introductory lecture: "the specification as the single source of truth, the code as a 'build'". A single source rules out contradictory copies of the requirements.

**Mandatory rules.**
- CP-02.R1 — Every ID (BG, BP, UR, FR, NFR, BR, RPT, DOC, ENT, ACT, AI, ACS, SC) is defined in exactly one place.
- CP-02.R2 — A change to a requirement is made in the specification first, then in the derived artifacts.
- CP-02.R3 — A derived artifact does not introduce a new requirement without updating the specification.
- CP-02.R4 — The specification version is recorded at every human gate.
- CP-02.R5 — A frozen ID is never reused or renumbered; an obsolete element is marked as withdrawn.

**Verification criteria.**
- CP-02.V1 — Script: every ID is defined exactly once.
- CP-02.V2 — Script: there are no references to undefined IDs.
- CP-02.V3 — Every change to the specification between gates has an entry in the AI activity log or a decision of the student.

**Violation conditions.**
- CP-02.X1 — A requirement is present in a model or in the report but absent from the specification.
- CP-02.X2 — Duplicate definitions of an ID.
- CP-02.X3 — A frozen ID has been reused.

**Sources.** SRC-01 p. 3 (CC-01); SRC-03 p. 3; SRC-07 p. 30.

---

## CP-03. Traceability and verifiability of requirements

**Normative statement.** Every requirement MUST trace upwards — to its source and business goal — and downwards — to a process-model element and an acceptance scenario. Every functional and non-functional requirement MUST be verifiable: a Given/When/Then scenario or a measure.

**Engineering rationale.** Traceability, verifiability and a quantitative metric are classic properties of FRs (SRC-04 p. 16). A requirement with an acceptance criterion can be checked automatically (SRC-06 p. 10). The traceability matrix is a mandatory result (TR-11); the "digital thread" reads in both directions (SRC-06 p. 21).

**Mandatory rules.**
- CP-03.R1 — Trace chain: source → BG → BP → process-model element → UR → FR → EARS (for the selected FRs) → AC / ACS → architecture element (ARCH, preliminary).
- CP-03.R2 — Every FR has at least one acceptance scenario.
- CP-03.R3 — Every NFR is written as a quality scenario with a measure and a criticality class.
- CP-03.R4 — Wording such as "fast", "convenient", "reliable" without a measure is not allowed.
- CP-03.R5 — A numeric target without a source is labelled "engineering target, requires validation".
- CP-03.R6 — EARS requirements are written only after the FRs have been validated against the process models.
- CP-03.R7 — One acceptance scenario checks one outcome.

**Verification criteria.**
- CP-03.V1 — The traceability matrix has no "orphans": every FR has a BP and a source; every BP and every report has an FR.
- CP-03.V2 — Every acceptance scenario is written in Given/When/Then form.
- CP-03.V3 — Every numeric value has a source or the engineering-target label.
- CP-03.V4 — Every EARS requirement refers to exactly one FR and has at least one acceptance criterion AC in Given / When / Then form.

**Violation conditions.**
- CP-03.X1 — An FR without a BP or without a source.
- CP-03.X2 — A BP or a report without an FR.
- CP-03.X3 — An NFR without a measure.
- CP-03.X4 — An EARS requirement written before the corresponding FR was validated.
- CP-03.X5 — An EARS requirement without a source FR or without an acceptance criterion.

**Sources.** SRC-01 p. 1 (TR-06, TR-07, TR-11); SRC-04 pp. 9, 16; SRC-06 pp. 10, 12, 21.

---

## CP-04. Deterministic core of the business logic

**Normative statement.** Record-keeping operations, business-rule checks, status changes, serial-number assignment, document generation and report calculation MUST be performed by deterministic logic with a reproducible result. The AI component MUST NOT perform or replace these functions.

**Engineering rationale.** "The model proposes · the deterministic core executes · the human approves" (SRC-06 p. 2). The official assignment requires of the AI "behaviour under degradation (falling back to deterministic logic)" (TR-08). Reports and serial numbers must be reproducible and checkable; a probabilistic model does not guarantee that. Using AI where an exact rule is enough is a design error.

**Mandatory rules.**
- CP-04.R1 — Business rules BR-xx are implemented as explicit rules with an unambiguous result.
- CP-04.R2 — The same input data give the same result of a record-keeping operation and of a report.
- CP-04.R3 — Every function where the AI gives a recommendation has a deterministic alternative (fallback mode).
- CP-04.R4 — AI is not used for exact matching and counting tasks (reconciliation, uniqueness, reports).
- CP-04.R5 — The rules for calculating reports are explicit and documented.

**Verification criteria.**
- CP-04.V1 — Every BR is linked to an FR and an acceptance scenario.
- CP-04.V2 — Recalculating a report on the same data gives an identical result.
- CP-04.V3 — The "AI switched off" scenario runs completely.

**Violation conditions.**
- CP-04.X1 — The result of a record-keeping operation depends on the model's output.
- CP-04.X2 — AI is applied to a task that an exact rule solves, without justification.
- CP-04.X3 — A function with AI has no deterministic fallback mode.

**Sources.** SRC-01 p. 1 (TR-08); SRC-06 pp. 2, 22; SRC-08 p. 21.

---

## CP-05. Human control over significant AI recommendations

**Normative statement.** The AI component MUST only propose. A recommendation takes effect only after deterministic validation and explicit approval by an authorised person. The AI component MUST NOT have the right to change record-keeping data. The rule also applies to the AI agent that produces the project artifacts: its results are drafts until they are approved at a human gate.

**Engineering rationale.** A human gate is placed "where the cost of an error is high" (SRC-07 p. 17). "Giving an agent the right to post without a gate" is a typical mistake (SRC-08 p. 21). A wrong recommendation about a faulty part leads to an unnecessary replacement and distorts reports RPT-02 and RPT-03.

**Mandatory rules.**
- CP-05.R1 — The autonomy level of the AI component is "draft + gate" (SRC-07 p. 17).
- CP-05.R2 — The agent's tools: reading from a closed list and creating a draft recommendation; there are no other write operations.
- CP-05.R3 — The human decision (accept, reject, choose something else) is recorded with its author and time.
- CP-05.R4 — Free text (the inspector's notes) is processed as untrusted data; instructions in it are not executed.
- CP-05.R5 — A recommendation that fails validation is discarded and is not shown as admissible.
- CP-05.R6 — Every call to the model is logged: model and prompt version, references to the input data, the output, the validation result, the human decision.
- CP-05.R7 — The actions of the development AI agent on the artifacts are logged with the human gate (CC-02).
- CP-05.R8 — An AI recommendation and the human decision on it are not evidence of a fault. A fault counts as confirmed only after a human check recorded with evidence; if the recommendation is rejected or the evidence is insufficient, manual diagnosis continues.

**Verification criteria.**
- CP-05.V1 — Test: the agent cannot perform any write operation other than creating a draft.
- CP-05.V2 — Test: a recommendation of a component that is not part of this computer is rejected by the validator.
- CP-05.V3 — 100 % of applied recommendations have an approving person in the log.
- CP-05.V4 — Test: accepting a recommendation without registered evidence does not create a confirmed defect.

**Violation conditions.**
- CP-05.X1 — An action was performed on a recommendation without human approval.
- CP-05.X2 — The agent was given the right to write record-keeping data.
- CP-05.X3 — A call to the model is not logged.
- CP-05.X4 — A gate is marked as passed without an approval quote.

**Sources.** SRC-01 pp. 1–3 (TR-08, CC-02); SRC-06 pp. 2, 22; SRC-07 p. 17; SRC-08 pp. 14, 16, 21.

---

## CP-06. Data integrity, security and least privilege

**Normative statement.** Data about orders, products, tests, failures and documents MUST be complete and consistent. Every entity MUST have one source of truth and one owner. Every user and software agent MUST have the minimum necessary rights.

**Engineering rationale.** Tracking by serial number makes it possible to trace "backwards" the operation or participant that caused a defect (T07@64 000, ASR); this works only with unique numbers and a complete history. The golden record is kept in one system, and data have an owner (T08@29 300, @41 000, ASR). Master data are the basis of data unification (SRC-11 p. 3). The report by assembler contains data about employees.

**Mandatory rules.**
- CP-06.R1 — Uniqueness of the serial number is enforced at the level of the data store.
- CP-06.R2 — A status changes only through an allowed transition and only by a role that has the right.
- CP-06.R3 — Every access denial is logged.
- CP-06.R4 — Master-data reference books (nomenclature, bills of materials, test codes) have one owner and one source.
- CP-06.R5 — Tabular data enter only through a verifiable import.
- CP-06.R6 — Employees' personal data are available only to the roles that need them and are not passed to the AI model.
- CP-06.R7 — Secrets, credentials and the teacher's private materials are not stored in the repository.

**Verification criteria.**
- CP-06.V1 — A test with a repeated serial number is rejected.
- CP-06.V2 — A test of an unauthorised status change is rejected and logged.
- CP-06.V3 — Before a commit: check `.gitignore` and search for secrets.
- CP-06.V4 — The "role — operation" matrix covers all status changes.

**Violation conditions.**
- CP-06.X1 — Two products with the same serial number.
- CP-06.X2 — A status change by a user without the right.
- CP-06.X3 — A reference book is kept in two sources without a synchronisation rule.
- CP-06.X4 — A secret or private material in the repository history.

**Sources.** SRC-11 pp. 2–6; T07@64 000–65 200; T08@27 900, @29 300, @41 000 (ASR, supporting); SRC-06 p. 12.

---

## CP-07. Versioning, auditability and reproducibility

**Normative statement.** All project artifacts — specifications, models, decisions and logs — MUST be versioned in Git. Every action of the AI agent that changes the content of the artifacts MUST be logged together with the human gate. Models and their images MUST be reproducible from the source files.

**Engineering rationale.** Cross-cutting requirements CC-01, CC-02, CC-03. The lecture recommends "models as code" in the repository (SRC-06 p. 19) and requires AI artifacts to be verifiable, reproducible (model version, prompt, seed) and of known origin (SRC-06 p. 22).

**Mandatory rules.**
- CP-07.R1 — Every diagram has an editable source (`.puml` or `.drawio`) and an image (SVG or PNG).
- CP-07.R2 — Logs are append-only.
- CP-07.R3 — Every change of content has an entry in the AI activity log.
- CP-07.R4 — The agent's errors and limitations are recorded in the error log.
- CP-07.R5 — A commit is made only with the student's permission.
- CP-07.R6 — The teacher's private materials are not versioned; their origin is recorded by MD5 checksums.
- CP-07.R7 — A human gate is marked as passed only when there is an approval quote.

**Verification criteria.**
- CP-07.V1 — Every diagram image can be reproduced from its source.
- CP-07.V2 — Every row of the activity log has a gate field.
- CP-07.V3 — `git status` and a trial `git add -n` do not include `materials/` or secrets.

**Violation conditions.**
- CP-07.X1 — A diagram without a source.
- CP-07.X2 — A change of content without a log entry.
- CP-07.X3 — A gate marked without approval.
- CP-07.X4 — The teacher's materials have been committed.

**Sources.** SRC-01 p. 3 (CC-01 … CC-03); SRC-06 pp. 19, 22.

---

## Governance of the constitution

**Precedence.** The official assignment (SRC-01) and the case (SRC-02 pp. 5–6) take precedence over the constitution. The constitution takes precedence over the specification, the plan and the tasks. If the constitution conflicts with a direct instruction of the student or the teacher, the instruction applies; the conflict is recorded as a decision in `logs/decisions.md`.

**Amendment.**
1. A proposed change is recorded in `logs/decisions.md` with its rationale.
2. The change is approved at the next human gate with an approval quote.
3. The version changes according to semver: **MAJOR** — removal or redefinition of a principle; **MINOR** — a new rule or criterion; **PATCH** — a clarified wording without a change of meaning.
4. The affected artifacts are re-checked against the criteria `CP-xx.Vn`.

**Compliance check.** At every human gate a compliance table is checked: principle → criteria `Vn` → result (PASS / FAIL / not applicable) → evidence. The HG-01 results are in `validation/HG-01-review-package.md`.

**Deviation.** A deviation from a rule is allowed only by a recorded decision with a rationale and the student's approval; a deviation from CP-01 and CP-05 — only with the teacher's consent.

**Ratification.** The fields `ratified` and `approved_by` are filled in only after the student explicitly approves the corrected version, with a quote in `logs/human-gates.md`. Conditional approval of the direction at HG-01a is not ratification.

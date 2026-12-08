# Stage 1 plan (Plan) — AW ICS of the assembly workshop, Variant 5

> English translation of the Russian original, which is kept locally (D-76). IDs and meaning are unchanged.

> **Approved by the student at the internal Plan gate HG-02 (2026-12-05)** after the specification was approved at HG-01b; this allows the Tasks phase (`tasks.md`). Not reviewed by the teacher — this is not an approval by the teacher. The text of the plan is version 0.2-draft without changes in substance; only the status fields were updated (header, §8, §12, §14). Tables §9, §16.2 and §18 show the state at the moment of approval; the current state is in `tasks.md` and `validation/stage1-audit.md`.

| Field | Value |
|---|---|
| Version | 0.2-draft (2026-12-05, TASK 06: aligned with specification 0.3.2-draft, kinds of verification, the actual path to HG-01b / HG-02); **approved at HG-02 on 2026-12-05**. 0.1-draft (TASK 05) — in commit `237ad52` |
| Specification | [`spec.md`](spec.md) 0.3.2-draft — approved by the student at HG-01b on 2026-12-05 (internal gate); not reviewed by the teacher |
| Constitution | [`../../.specify/memory/constitution.md`](../../.specify/memory/constitution.md) 0.3.0-draft |
| Prepared by | The AI agent (Claude Code) on the student's instruction; approved by the student (HG-02) |
| Labels | SOURCE_CONFIRMED / DESIGN_DECISION / ASSUMPTION / OPEN_QUESTION — as in the specification |

## 1. Summary

The plan describes **how to complete Stage 1** of the project "Design of an automation system for the assembly workshop of a manufacturing company" (Variant 5) and how to check that the stage is ready for submission.

**How this plan came about.** The work was iterative: analysis of the sources and boundaries (TASK 01, TASK 02), the constitution and the preliminary specification (TASK 02), the process models and refinement of the FRs / NFRs (TASK 03), KPIs, EARS, acceptance criteria and AI requirements (TASK 04), targeted corrections REV-01 … REV-06 (TASK 05). This plan **consolidates** the artefacts already created in TASK 01 … TASK 04, describes the actual course of the work and plans only the remaining work. It was written in TASK 05, after most of the Stage 1 work, and does not pretend to be a document that preceded it.

**Key points.**
- The Stage 1 specification is technically prepared (spec 0.3.2-draft, structural check — 0 FAIL; there is no implemented system and no real AI evaluation), but **not approved**: the internal gate HG-01b is open, the official teacher review TG-S1 has not taken place.
- The remaining work is grouped into seven work packages WP-01 … WP-07 (§16). This is the proposed structure of the future `tasks.md` (D-53, PROPOSED).
- The readiness criteria (§18) separate "technically ready for submission" from "formally accepted by the teacher". Stage 1 has not been formally accepted.
- Stage 2 is blocked until TG-S1 (G-04).

## 2. Official sources

The priority of the sources is in `docs/sources/source-register.md`; in short:

| Code | Document | What the plan takes from it |
|---|---|---|
| SRC-01 | Assignment description (course PDF), pp. 1–3 | Content of Stage 1 (TR-01 … TR-13), cross-cutting requirements CC-01 … CC-04, the cycle "Specify → (human gate) → Plan → (human gate) → Tasks", the teacher's review of the specification (p. 2) |
| SRC-02 | Case variants (course PDF), pp. 5–6 (Variant 5) | The subject area — without changes (CC-04, CP-01) |
| SRC-03 | Introductory lecture | Course rules, content of the stages |
| SRC-04 … SRC-06, SRC-11 | Course lectures | Methods: FR model, notations, KPIs, EARS, acceptance criteria, master data |
| SRC-07, SRC-08 | Lectures on modern architectures | Human gates, agent rights, levels of AI autonomy |
| SRC-18 | Example report of Variant 1 | **Only the structure** of the report (WP-03); the content is not used (CP-01.R5) |
| SRC-23 | Smart LMS | Deadlines (§16) |

## 3. Scope of the plan

**Included:**
- review and approval of the corrected specification (HG-01b);
- inspection of the six process models by the student;
- the Stage 1 report, including the section "What the AI agent did badly and why" (CC-03);
- audit of traceability and compliance, packaging of the repository for submission;
- preparation for the defence;
- submission of the specification for review by the teacher (TG-S1) and corrections after the review.

**Not included** (Stage 2 and later, after TG-S1):
- architecture, choice of technologies, DBMS, deployment topology, user interface;
- implementation of the MCP server and of the AI-agent prototype;
- system code, implementation tests, integration tests.

The preliminary architecture responsibility areas ARCH-01 … ARCH-10 (spec §22.1) remain preliminary: they are groups of FRs for tracing, not an architectural decision.

## 4. Constitution check

| Principle | What is required of the plan | How it is done | Result |
|---|---|---|---|
| CP-01 Fidelity to the official business case | The plan adds no facts about the company; the content of Variant 1 is not used | All facts come from the spec; new rules are labelled ASSUMPTION / DESIGN_DECISION (A-26, A-27); checks V1, V2 | Compliant |
| CP-02 The specification is the single source of truth | The plan refers to the spec and does not copy the requirements | The texts of FRs / NFRs / EARS / AC are not given in the plan; the copies in documents 05 … 11 are generated by `sync_requirements.py` | Compliant |
| CP-03 Traceability and verifiability | Every work package has official IDs and verifiable acceptance criteria | §16 (column "Official IDs"), §18 (how each criterion is checked) | Compliant |
| CP-04 Deterministic core | The AI only proposes; decisions on enablement follow a deterministic policy | AI-16 (G0 … G5); the Stage 2 prototype is demonstrated but enabled in operation only by AI-16 | Compliant |
| CP-05 Human control over the AI | Significant decisions are taken by a human | Gates are approved by the student or the teacher (§15); the AI agent does not mark a gate as passed and does not set `[x]` | Compliant |
| CP-06 Data integrity and security | The repository contains no closed materials and no secrets | `materials/` in `.gitignore`; index check before a commit (WP-05); no publication and no push | Compliant |
| CP-07 Versioning, auditability and reproducibility | The results are reproduced by commands; the history is not rewritten | §17: commands, exit codes, commits; the logs are append-only | Compliant |

No violations were found. The check was performed by the AI agent; the student confirms the result at HG-02.

## 5. Technical and methodological context

| Aspect | Decision | Basis |
|---|---|---|
| Development method | Specification-Driven Development: constitution → specification → plan → tasks, with a human gate between the stages | SRC-01 p. 1 |
| SDD tool | An analogue of GitHub Spec Kit: the same file structure (`.specify/memory/constitution.md`, `specs/001-stage-one/spec.md`, `plan.md`, `tasks.md`), the steps are performed by hand with an AI agent. **The Spec Kit CLI was not run** and not installed | D-05 |
| Nature of Stage 1 | Documents, models, requirements; there is no system code | SRC-01 pp. 1–2; B-17 |
| Verification | Python 3 scripts (standard library only; checked on Python 3.13.1): validator, reference model of the rules, mutation checks, exit-code regression | D-26, D-46 |
| Language | Academic documents — Russian; logs and QA records — English with Russian quotations; IDs and code — English | D-16 |
| Constraints | No publication and no push; no public rendering servers; no package installation without permission; `materials/` — read-only; both installed Java versions are not changed | The student's instructions (TASK 02 … TASK 06) |
| Context of Stages 2–3 | ARCH-01 … ARCH-10 are preliminary responsibility areas; technologies are not chosen | spec §22.1; D-41 |

## 6. Modelling method and tools

The justification of the choice of notations is in [`docs/stage-01/04-modeling-methodology.md`](../../docs/stage-01/04-modeling-methodology.md) (TR-02, B-06).

| Model | Notation | Tool | Source | Render |
|---|---|---|---|---|
| DGM-01 | IDEF0, A-0, AS-IS | diagrams.net 32.7.4 | `.drawio` (generated by `gen_drawio.py`; after a manual edit the `.drawio` file is the source, D-28) | SVG, PNG |
| DGM-02 | IDEF0, A0, AS-IS | diagrams.net 32.7.4 | `.drawio` | SVG, PNG |
| DGM-03 | UML Activity, main TO-BE flow | PlantUML 1.2026.10 | `.puml` | SVG, PNG |
| DGM-04 | UML Activity, diagnosis and repeat test TO-BE (v0.4) | PlantUML 1.2026.10 | `.puml` | SVG, PNG |
| DGM-05 | UML Use Case TO-BE | PlantUML 1.2026.10 (+ Graphviz 16.1.2) | `.puml` | SVG, PNG |
| DGM-06 | DFD level 1 TO-BE | diagrams.net 32.7.4 | `.drawio` | SVG, PNG |

- Rendering — only locally: `sh diagrams/stage-01/render.sh` (D-13, D-28).
- ARIS Express is not used: officially only Windows is supported, and the work is done on macOS. Whether the replacement is acceptable is question OQ-20 to the teacher.
- Mermaid diagrams are not presented as UML, BPMN or IDEF0.

## 7. Repository structure

```
assembly-workshop-ius/
├── .specify/memory/constitution.md     constitution (CP-01 … CP-07)
├── specs/001-stage-one/
│   ├── spec.md                         specification — the single source of truth
│   ├── plan.md                         this draft plan (HG-02)
│   └── checklists/requirements.md      checklist of requirement quality
├── docs/
│   ├── glossary.md, sources/           glossary, register and extracts of the sources
│   └── stage-01/00 … 12-*.md           analysis, models, FRs, NFRs, KPIs, EARS, AC, AI, tracing, assumptions
├── diagrams/stage-01/                  source/ (editable), rendered/ (SVG, PNG), tools/, render.sh
├── validation/
│   ├── stage1-compliance-checklist.md  the only place of the requirement statuses (D-15)
│   ├── *-review-package.md             review packages (HG-01, TASK 03 … TASK 05); FINAL-GATE-REVIEW.md
│   └── scripts/                        validator, synchronisation, reference model, mutation and regression checks
├── logs/                               AI activity log, decisions, human gates, errors and limitations
├── learning/                           learning notes (English with Russian terms)
├── archive/                            snapshot of HG-00 v0.1
└── materials/                          copies of the teacher's materials — read-only, not in Git
```

`tasks.md` will appear in `specs/001-stage-one/` only after HG-02 (check X4).

## 8. Existing Stage 1 artefacts

The table records **what has already been done and when**. The TASK numbers correspond to the sessions of the log `logs/ai-activity-log.md`.

| Artefact | Created | Changed | Current version | Commit | Status |
|---|---|---|---|---|---|
| Analysis of the sources and boundaries (`docs/stage-01/00-…`), source register | TASK 01 (sessions 1–2) | TASK 02 … TASK 05 | v0.2 | `d6f63df` | HG-00 v0.2 approved by the student as the internal base |
| Constitution | TASK 02 | TASK 03, TASK 04 | 0.3.0-draft | `d6f63df` → `a34c26d` | Direction accepted (HG-01a conditionally) |
| Specification `spec.md` | TASK 02 (0.1.0) | TASK 03 (0.2.0), TASK 04 (0.3.0), TASK 05 (0.3.1), TASK 06 (0.3.2) | 0.3.2-draft | 0.3.0 — `a34c26d`; 0.3.1 — `237ad52`; 0.3.2 — fifth commit (D-58) | HG-01b open |
| Glossary | TASK 02 | TASK 03 … TASK 06 | 0.4.1-draft | 0.3 — `a34c26d`; 0.4 — `237ad52`; 0.4.1 — not committed | Draft |
| Models DGM-01 … DGM-06, documents 03, 04 | TASK 03 | TASK 04, TASK 05 (DGM-04 v0.4) | 03 — 0.3.1-draft, 04 — 0.1-draft | `5aa076b`, `a34c26d` | Visual inspection by the student **not confirmed** |
| FRs, NFRs (05, 06) | TASK 03 | TASK 04, TASK 05 (FR-46), TASK 06 (FR-26, FINAL-01) | 05 — 0.3.2-draft, 06 — 0.2-draft | `5aa076b`, `a34c26d`, `237ad52`; 05 0.3.2 — not committed | Draft |
| KPIs, EARS, AC, AI requirements (07 … 10) | TASK 04 | TASK 05 (REV-02 … REV-04), TASK 06 (07 — FINAL-01, 10 — FINAL-02) | 07 — 0.3-draft, 08 and 09 — 0.2-draft, 10 — 0.3-draft | 0.1 — `a34c26d`; 0.2 — `237ad52`; 07 and 10 0.3 — not committed | Draft |
| Tracing (11), assumptions and questions (12) | TASK 02 | TASK 03 … TASK 05; 12 — also TASK 06 (A-27) | 11 — 0.3.1-draft, 12 — 0.6 | `a34c26d`, `237ad52`; 12 v0.6 — not committed | Draft |
| Verification scripts | TASK 02 (validator) | TASK 03 … TASK 06 (reference model, mutations, regression) | — | `237ad52` + changes of TASK 06 | All checks run, codes — §17 |
| Logs, compliance checklist | TASK 01 | Every session | — | `237ad52` + changes of TASK 06 | Maintained |
| Plan `plan.md` | **TASK 05** | TASK 06 | 0.2-draft | 0.1 — `237ad52`; 0.2 — fifth commit (D-58) | Approved at HG-02 on 2026-12-05 |

**Totals at the time of writing:** FR-01 … FR-46, NFR-01 … NFR-17, KPI-01 … KPI-09, EARS-01 … EARS-15, AC-01 … AC-74, ACS-01 … ACS-55, AI-01 … AI-18, AIM-01 … AIM-11, BR-01 … BR-24, ENT-01 … ENT-23, 27 assumptions A, 29 open questions OQ. The numbers are taken from the spec and document 12; the summary status counters are calculated by a script (compliance checklist §4).

## 9. Remaining Stage 1 work

| No. | Work | Why it is not done | Package |
|---|---|---|---|
| 1 | Approval of specification 0.3.2-draft by the student (HG-01b); assumptions A-26, A-27 (decisions D-46 … D-53 accepted to continue the preparation) | Requires the student's decision | WP-01 |
| 2 | Visual inspection of the six rendered diagrams by the student | The student said that the inspection has not been confirmed yet | WP-02 |
| 3 | The Stage 1 report (structure per SRC-18, section CC-03) | Planned after the specification is approved | WP-03 |
| 4 | Final audit of traceability and compliance, HG-04 | Depends on WP-01 … WP-03 | WP-04 |
| 5 | Commit of the TASK 06 changes; packaging for submission | The TASK 06 commit is not authorised (TASK 05 is committed — `237ad52`); the form of submission is not known (OQ-17, OQ-24) | WP-05 |
| 6 | Preparation for the defence | Depends on the report | WP-06 |
| 7 | Submission of the specification for review by the teacher, corrections | Requires HG-01b and the teacher's answer (OQ-25) | WP-07 |
| 8 | `tasks.md` with the structure WP-01 … WP-07 | Created only after HG-02 | — (HG-03) |

## 10. Requirements validation strategy

| Level | What it checks | How | Who |
|---|---|---|---|
| Structural check | Presence and form of the sections, IDs, references, copies of the requirements, gate statuses, absence of measurements without a source | `python3 validation/scripts/validate_hg01.py`: code 0 — all checks passed, 1 — there is a FAIL, 2 — an error of the validator itself (D-46) | The AI agent runs it, the student reads the result |
| Exit-code regression | That the validator really returns 1 for an injected error and 2 for its own error | `python3 validation/scripts/validator_exit_regression.py` on temporary copies of the repository | AI agent |
| Consistency of the rules | BR rules, reports, KPIs, AIM, policy AI-16 on synthetic scenarios | `python3 validation/scripts/reference_model.py` | AI agent |
| Strength of the checks | Every deliberate error is caught by the expected check, not by an accidental exception | `reference_model_mutations.py`, `checks_task04_mutations.py` | AI agent |
| Semantic check of the business rules | Wording, assumptions, conformance of the rules and models to the case, readability of the diagrams | Comparison by the AI agent; manual review of the packages of TASK 03 … TASK 06 | AI agent; finally — **the student** |
| Acceptance tests of the implemented system | That the system meets the AC | None: there is no system; AC — "Specified; implementation check planned for Stage 2" | — |
| Empirical evaluation of the AI | Quality of the AI component on real labelled cases (AI-16) | None: there is no model and no real data; the calculations of doc 10 are synthetic | — |
| Official check | The Stage 1 specification | Review TG-S1 | **The teacher** |

Limitation: the scripts check the structure and the consistency of the rules, but not the meaning of the requirements. The reference model is not an implementation of the system; its results are not a passed acceptance.

## 11. Traceability strategy

- Chain: source → BG → BP → model element → UR → FR → EARS → AC / ACS → ARCH (CP-03.R1, TR-11).
- The canonical tables are only in the spec; sections §1 … §5 and §8 of document 11 are generated by `python3 validation/scripts/sync_requirements.py` (not edited by hand).
- Forward and backward checks (FR without BP, BP without FR, EARS without AC, AC without EARS / FR, ARCH without FR, etc.) are calculated by a script; the result is doc 11 §8.
- After a change of the spec: `sync_requirements.py` → `validate_hg01.py`; code 0 is the condition for submitting a package.
- After HG-02 the references of the work packages to the official IDs (§16) are added to the tracing — in `tasks.md`.

## 12. Acceptance and quality gates

| Gate | Kind | What is checked | Pass condition | Current state |
|---|---|---|---|---|
| HG-01b | Internal Specify gate | Specification 0.3.2-draft and documents 03 … 12 | Validator code 0; a quotation of the student's approval in `logs/human-gates.md` | **Passed on 2026-12-05** (student) |
| HG-02 | Internal Plan gate | This plan | HG-01b passed; a quotation of the student's approval; the DRAFT mark removed after approval | **Passed on 2026-12-05** (student), DRAFT mark removed |
| HG-03 | Internal tasks gate | `tasks.md` per WP-01 … WP-07 | HG-02 passed; every task has an acceptance criterion and an official ID | `tasks.md` is created after HG-02 and submitted to the student |
| HG-04 | Internal audit of Stage 1 | Report, compliance checklist, learning materials | All criteria of §18 are technically met or the deviations are explained | Not started |
| TG-S1 | **Official review by the teacher** | The Stage 1 specification | The teacher's decision, recorded with a quotation | Not submitted |

The validator checks the state of the gates (group X): a passed gate without a quotation — FAIL; a violation of the order — FAIL; `plan.md` without the DRAFT mark while HG-02 is open — FAIL; `tasks.md` before HG-02 — FAIL. Stage 2 starts only after TG-S1 (G-04).

## 13. Risk register

Probability and impact are an expert estimate of the AI agent and require confirmation by the student.

| No. | Risk | Probability | Impact | Measures | Link |
|---|---|---|---|---|---|
| 1 | The teacher's review does not arrive before the deadlines; Stage 2 cannot start | Medium | High | Submit the specification right after HG-01b (WP-07); ask about the order and the deadlines | OQ-21, OQ-25; D-51 |
| 2 | The teacher does not accept key assumptions (production types, defects, counting rules, justifications for a repeat test) | Medium | Medium | The rules are isolated in BRs and FRs; changes are propagated by the synchronisation script; the questions were sent in advance | A-03, A-11, A-18, A-26; OQ-01, OQ-02, OQ-28 |
| 3 | Layout or readability errors in the diagrams that the scripts do not catch | Medium | Medium | Visual inspection by the student (WP-02) | TASK 05 §1, TASK 06 §1: the inspection is not confirmed |
| 4 | The teacher requires ARIS instead of PlantUML / diagrams.net | Low | High | Justification in doc 04; the sources are editable; question OQ-20 | OQ-20; D-13 |
| 5 | The copies of the requirements diverge from the spec | Low | Medium | Copies are only generated; checks W1, W2 | D-43 |
| 6 | False confidence in the checks (the validator checks the form, not the meaning) | Medium | Medium | Reference model, mutation checks, exit-code regression; manual review | D-26, D-46; L-16 |
| 7 | Lack of time: the deadlines of Stages 2 and 3 are close | High | High | Internal deadline 2026-12-10 23:59 MSK; finish Stage 1 technically on 2026-12-05 | D-20; A-22 |
| 8 | Closed materials or secrets get into Git | Low | High | `materials/` in `.gitignore`; index check before every commit; no push | D-06, D-19 |
| 9 | The AI agent records non-existent statements, numbers or times | Medium | High | Checks G1, G2, G4, X1; error log; time only from `date` | E-24, E-34 |

## 14. Dependencies

| Dependency | Kind | What it affects | State |
|---|---|---|---|
| The teacher's answers to the OQs (doc 12 §5) | External | P0 assumptions, the gate order (OQ-21), the form and content of the submission (OQ-17, OQ-24), the level of detail of the plan and the tasks (OQ-22) | The questions are ready to send; no answers |
| Review TG-S1 | External | Transition to Stage 2 | Not submitted |
| Approval by the student HG-01b → HG-02 → HG-03 | Internal, sequential | `tasks.md`, report, audit | HG-01b and HG-02 passed on 2026-12-05; HG-03 — after `tasks.md` |
| The student's permission to commit | Internal | WP-05 | TASK 05 committed with permission (`237ad52`, D-54); the fifth commit (corrections of TASK 06, the approved spec and plan, gate records) is authorised (D-58); the report and the submission package are not committed without a separate permission |
| Local tools: PlantUML, Graphviz, OpenJDK, diagrams.net, Python 3 | Technical | Rendering of the models and the checks | Installed (doc 04 §3) |
| Update order: spec → `sync_requirements.py` → validator | Technical | Consistency of documents 05 … 11 | Followed |

## 15. Responsibility at the human gates

| Gate | Approved by | What the student does | What the AI agent does | Record |
|---|---|---|---|---|
| HG-01b | Student | Reads `validation/FINAL-GATE-REVIEW.md`, decides on A-26, A-27, approves specification 0.3.2-draft or requests corrections | Prepares the package, corrects, runs the checks | `logs/human-gates.md`, quotation |
| HG-02 | Student | Checks the plan, the work packages and the readiness criteria | Removes the DRAFT mark **only** after the quotation of the approval | The same |
| HG-03 | Student | Checks `tasks.md` | Creates `tasks.md` after HG-02 | The same |
| HG-04 | Student | Checks the report and the final audit | Prepares the report, updates the checklist | The same |
| TG-S1 | **Teacher** | Submits the specification, passes on the answer | Records the decision only from the teacher's quotation | A separate TG-S1 record |

The order of the gates, their kind and the uncertainty of the deadlines — `logs/human-gates.md`, section "Gate sequence" (D-51, PROPOSED). The AI agent does not mark a gate as passed and does not set `[x]`.

## 16. Schedule and deliverables

### 16.1 Work packages (proposed structure of `tasks.md`, D-53)

The effort is an estimate of the AI agent in hours of work of the student and the agent together; the actual effort was not measured.

| WP | Goal | Dependencies | Result (artefact) | Acceptance criteria | Role | Effort (estimate) | Official IDs |
|---|---|---|---|---|---|---|---|
| WP-01 | Final validation of the specification | Package `validation/FINAL-GATE-REVIEW.md` | spec.md (approved version), decisions D-46 … D-53 with a status, HG-01b record | Code 0 for `validate_hg01.py`, `reference_model.py`, both mutation checks and the regression; a quotation of the HG-01b approval; the P0 assumptions have a decision | Student — review and approval; AI agent — corrections and checks | 2–3 h | TR-03 … TR-09, TR-11, B-08, B-09, B-15 |
| WP-02 | Inspection of the process models | Rendered DGM-01 … DGM-06; can run in parallel with WP-01 | An inspection record for each diagram (date, remarks); corrected sources and renders | The student viewed all six diagrams; the remarks are closed or recorded; checks M0 … M5 — PASS | Student — inspection; AI agent — corrections and re-rendering | 1.5–2 h | TR-01, TR-02, TR-12, B-01, B-02, B-06, B-14 |
| WP-03 | Preparation of the Stage 1 report | WP-01, WP-02 | The Stage 1 report (structure per SRC-18) with the section "What the AI agent did badly and why" | TR-01 … TR-12 covered; numbers and wording — only from the spec; check V2 against Variant 1 = 0; the CC-03 section relies on the error log | AI agent — draft; student — editing and approval | 3–4 h | TR-01 … TR-12, CC-03, CC-04 |
| WP-04 | Audit of traceability and compliance | WP-01 … WP-03 | Updated compliance checklist, HG-04 record | The counters are calculated by a script; no FAIL rows; tracing self-checks — PASS; HG-04 quotation | AI agent — checks; student — approval of HG-04 | 1–1.5 h | TR-10, TR-11, CC-01, CC-02, B-07, B-11, B-12, B-13 |
| WP-05 | Packaging of the repository and the submission | WP-04; the student's permission to commit; form of submission (OQ-17, OQ-24) | Local commits with permission; a submission package in the form given by the teacher | The index is checked for closed materials, secrets and temporary files; `materials/` not in Git; no push without permission | Student — permission and sending; AI agent — preparation and check | 1 h | CC-01, TR-10, B-11, B-16, B-17 |
| WP-06 | Preparation for the defence | WP-03 | A list of defence questions with answers, learning notes | The student explains each decision and each check in their own words; the answers refer to the artefacts | Student; AI agent — questions and explanations | 2 h | TR-02, TR-06, TR-08, TR-09, CC-03 |
| WP-07 | Teacher's review and corrections | HG-01b (submission right after it, D-51); the review date is not known (OQ-25) | A TG-S1 record with the teacher's quotation; corrected spec; answers to the OQs | TG-S1 is recorded only from the teacher's message; for each remark — a decision or a change; Stage 2 — only after TG-S1 | Teacher — review; student — submission and corrections; AI agent — corrections | 1 h submission + 2–4 h corrections (depends on the remarks) | TR-13, TR-10 |

Total estimate: 13.5–19.5 h (an estimate; requires checking by the student).

### 16.2 Calendar

| Date (MSK) | What | Condition |
|---|---|---|
| 2026-12-05 | Review of the final-gate package by the student (WP-01), inspection of the diagrams (WP-02); on approval — HG-01b, then HG-02 and `tasks.md` (HG-03). The student's working goal is to finish Stage 1 technically on this day | The student's approvals |
| Right after HG-01b | Submission of the specification for the teacher's review (WP-07) and of the questions of doc 12 §5 | HG-01b passed |
| 2026-12-05 … 06 | Report (WP-03), audit (WP-04), packaging (WP-05) | WP-01, WP-02 |
| 2026-12-07 (Mon, class day) | Questions to the teacher in class; possible review | — |
| 2026-12-08 … 10 | Corrections after the review (WP-07), preparation for the defence (WP-06); Stage 2 — only after TG-S1 | TG-S1 |
| **2026-12-10 23:59** | Internal deadline of the consolidated project (D-20) | — |
| 2026-12-11 23:59 | Deadline of the overall practical assignment (SRC-23) | — |
| 2026-12-15 00:00 | Deadline of Stages 1 and 2 (SRC-23) | — |
| 2026-12-17 00:00 | Deadline of Stage 3 (SRC-23) | — |

## 17. Reproducibility and version control

**Commands (from the repository root):**

| Command | Purpose | Expected code |
|---|---|---|
| `python3 validation/scripts/sync_requirements.py` | Regenerate the copies of the requirements and the tracing | 0 |
| `python3 validation/scripts/validate_hg01.py` | All checks; the last line is "RESULT: n PASS / m FAIL — exit k" | 0 — all passed; 1 — there is a FAIL; 2 — validator error |
| `python3 validation/scripts/validator_exit_regression.py` | Make sure that the validator returns 0 / 1 / 2 in the control cases | 0 |
| `python3 validation/scripts/reference_model.py` | Scenarios of the reference model of the rules | 0 |
| `python3 validation/scripts/reference_model_mutations.py` | Every deliberate error in the rules is caught by the expected check | 0 |
| `python3 validation/scripts/checks_task04_mutations.py` | Every deliberate error in the documents is caught by the expected validator check | 0 |
| `sh diagrams/stage-01/render.sh` | Local rendering of DGM-01 … DGM-06 | 0 |

**Version control.**
- Local commits with the student's permission: `d6f63df` (base), `5aa076b` (TASK 03), `a34c26d` (TASK 04), `237ad52` (TASK 05, including version 0.1 of this plan). The changes of TASK 06 **are not committed**: there is no permission to commit.
- The repository is not published, no push is made.
- Before every commit — a check of the index for closed materials, credentials, temporary files and unrelated changes.
- The logs `logs/*.md` are append-only; previous versions of the documents stay in the Git history and are not rewritten.
- Times in the logs — only from `date`, a file modification time or the correspondence; an estimated end time is not recorded (E-24).

## 18. Definition of Done of Stage 1

"Technically ready" — the artefact exists and the checks are passed; it can be submitted. "Formally accepted" — a human decision: of the student at an internal gate and **of the teacher at TG-S1**. The state is as of the time the draft was written (2026-12-05). Formal acceptance of Stage 1 is not claimed.

| No. | Criterion | How it is checked | Official IDs | Technically ready | Formally accepted |
|---|---|---|---|---|---|
| 1 | The subject area of Variant 5 is kept without changes | V1 (verbatim comparison), V2 (Variant 1 = 0), statement labels | CC-04 | Yes | No — HG-01b, TG-S1 |
| 2 | Both production types are reflected in the models | Q2; DGM-03 3.2 / 3.3 | B-01 | Yes | No — HG-01b, TG-S1 |
| 3 | All four departments are represented | M5e, M3h | B-02 | Yes | No — HG-01b, TG-S1 |
| 4 | All three mandatory reports are covered | T8, R1 (verbatim names), R2 | B-04 | Yes | No — HG-01b, TG-S1 |
| 5 | The process models are checked | M0 … M5, Y3, Y4; visual inspection by the student | TR-01, TR-12, B-14 | Partly — scripts PASS, **inspection by the student not confirmed** (WP-02) | No |
| 6 | The notations and tools are justified | doc 04; OQ-20 | TR-02, B-06 | Yes (question OQ-20 is open) | No — HG-01b, TG-S1 |
| 7 | Functional and non-functional requirements | Y1 … Y6, N1, T1 … T5 | TR-03, TR-05, B-07 | Yes (FR-01 … FR-46, NFR-01 … NFR-17) | No — HG-01b, TG-S1 |
| 8 | Business KPIs | KP1 … KP6, EV1 | TR-04 | Yes (KPI-01 … KPI-09) | No — HG-01b, TG-S1 |
| 9 | Exactly 15 EARS requirements | E1 … E3 | TR-06, B-08 | Yes | No — HG-01b, TG-S1 |
| 10 | Acceptance criteria for every EARS requirement | E4, E5 (a direct criterion for every EARS requirement), A1 … A5 | TR-07, B-09 | Yes | No — HG-01b, TG-S1 |
| 11 | A constitution with 5–7 principles | Constitution check (7 principles, YAML) | TR-09, B-10 | Yes | No — HG-01b, TG-S1 |
| 12 | Requirements for the AI component and the evaluation method | KP4, KP5, AP1, AP2; Q13 | TR-08 | Yes (AI-01 … AI-18, AIM-01 … AIM-11, AI-16) | No — HG-01b, TG-S1 |
| 13 | SDD specification, plan and tasks | S checks, X1 … X4, P1 … P6 | TR-10, B-11 | Partly — the spec exists; the plan is a draft; `tasks.md` after HG-02 | No — HG-01b, HG-02, HG-03 |
| 14 | A complete traceability matrix | T1 … T11, doc 11 §8 | TR-11, B-13 | Yes | No — HG-01b, TG-S1 |
| 15 | Editable sources and renders of the diagrams | M0; `render.sh` | TR-01 | Yes | No — HG-01b |
| 16 | The artefacts are under version control | `git log`, `git status` | CC-01 | Partly — commits up to and including TASK 05 (`237ad52`); the changes of TASK 06 are not committed (no permission) | No — WP-05 |
| 17 | An honest log of the AI actions and a section on the agent's errors | A gate column in every row; error log | CC-02, CC-03, B-12 | Yes (kept continuously) | No — HG-04 |
| 18 | Assumptions and open questions are recorded explicitly | doc 12; I3 (all IDs are defined) | B-15 | Yes (27 A, 29 OQ) | No — HG-01b, TG-S1 |
| 19 | The internal review is completed | Quotations of HG-01b, HG-02, HG-03, HG-04 in `logs/human-gates.md` | TR-10, B-12 | No — the gates are not passed | No |
| 20 | The official review by the teacher is recorded separately | A TG-S1 record with the teacher's quotation | TR-13 | No — not submitted; the place for the record is prepared | No — only the teacher |

**Stage 1 is considered technically ready for submission** when criteria 1–18 are "Yes" and criterion 19 is met. **Stage 1 is considered formally accepted** only after TG-S1 is recorded from the teacher's message.

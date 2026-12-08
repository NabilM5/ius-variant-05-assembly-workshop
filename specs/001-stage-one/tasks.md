# Stage 1 tasks (Tasks) — AW ICS of the assembly workshop, Variant 5

> English translation of the Russian original, which is kept locally (D-76). IDs, statuses and meaning are unchanged.

| Field | Value |
|---|---|
| Version | 0.3 (2026-12-06) — task WP03-T5 added: refinement of the layout and diagrams of the report (D-66, D-67); WP02-T1 refers to the diagram views instead of fragments. 0.2 (2026-12-05) — task WP03-T4 added: English version of the report and the diagrams (D-64, D-65). 0.1 (2026-12-05, TASK 06) — created after the plan was approved at the internal gate HG-02 |
| Plan | [`plan.md`](plan.md) 0.2-draft, approved by the student at HG-02 on 2026-12-05; the task structure is the work packages WP-01 … WP-07 (plan §16.1, D-53) |
| Specification | [`spec.md`](spec.md) 0.3.2-draft, approved by the student at HG-01b on 2026-12-05 |
| Status | **Submitted to the internal gate HG-03** (review of the tasks by the student); not approved. Not reviewed by the teacher |
| Prepared by | The AI agent (Claude Code) on the student's instruction |

## 1. How to read

**Statuses.** `- [ ]` not started · `- [~]` in progress · `- [?]` done and awaiting the student's decision · `- [x]` accepted by the student. The AI agent **never** sets `[x]`: the student closes the mark. The tasks of the student and the teacher stay unfinished until a human has actually done them.

**Roles.** Student — reviews, approves, inspects the diagrams, sends materials to the teacher. AI agent — prepares the artefacts, corrects, runs the checks, keeps the logs. Teacher — review of the specification (TG-S1) and answers to the questions of doc 12 §5.

**Kind of verification** in the acceptance criteria — per the table "Kinds of verification and their state" (spec §1): a structural check (the validator) is not a semantic check, acceptance of a system, an AI evaluation or an approval by the teacher.

## 2. Work done before the plan existed (history, not execution of the plan)

The work of TASK 01 … TASK 05 was done **before** `plan.md` (TASK 05) and this file (TASK 06) existed. The table records the history; it does **not** claim that the work followed this plan.

| ID | What was done | Assignment | Artefacts | Commit | Human decision |
|---|---|---|---|---|---|
| H-01 | Analysis of the sources, boundaries and requirements of the assignment | TASK 01, TASK 02 | `docs/stage-01/00-hg00-initial-analysis.md`, `docs/sources/` | `d6f63df` | HG-00 v0.2 approved by the student on 2026-12-04 |
| H-02 | Constitution and preliminary specification | TASK 02 | `.specify/memory/constitution.md`, `spec.md` 0.1.0 | `d6f63df` | HG-01a — direction approved conditionally |
| H-03 | Process models DGM-01 … DGM-06, FRs and NFRs | TASK 03 | `diagrams/stage-01/`, docs 03 … 06 | `5aa076b` | Direction of TASK 03 accepted (not a gate) |
| H-04 | KPIs, EARS, acceptance criteria, AI requirements, tracing | TASK 04 | docs 07 … 12, `spec.md` 0.3.0 | `a34c26d` | Direction of TASK 04 accepted (not a gate) |
| H-05 | Corrections REV-01 … REV-06, draft plan | TASK 05 | `spec.md` 0.3.1, `plan.md` 0.1 | `237ad52` | Direction of TASK 05 accepted (not a gate) |
| H-06 | Final corrections FINAL-01 … FINAL-04; HG-01b and HG-02 | TASK 06 | `spec.md` 0.3.2, `plan.md` 0.2, `validation/FINAL-GATE-REVIEW.md` | `c4cd50a` | HG-01b, then HG-02 approved by the student on 2026-12-05 |

## 3. Tasks by work package

### WP-01. Final validation of the specification

| ID | Task | Role | Dependencies | Artefact | Acceptance criteria | Official IDs | Status |
|---|---|---|---|---|---|---|---|
| WP01-T1 | Prepare the final-gate package and corrections FINAL-01 … FINAL-04 | AI agent | — | `validation/FINAL-GATE-REVIEW.md`, spec 0.3.2-draft | Nine sections of the package; code 0 for the six check commands | TR-03 … TR-08, TR-11 | [?] done (TASK 06) |
| WP01-T2 | Decision on the specification at HG-01b | Student | WP01-T1 | HG-01b record in `logs/human-gates.md` | A quotation of the approval; not an approval by the teacher | TR-10, CC-02 | [?] approved by the student on 2026-12-05 (quotation); the student closes the mark |
| WP01-T3 | Ratify constitution 0.3.0-draft by an explicit approval | Student | — | A quotation in `logs/human-gates.md`; the fields `ratified`, `approved_by` | An explicit quotation that refers to the constitution (section "Ratification"); the approval of the specification at HG-01b is not a ratification | TR-09 | [ ] not started |
| WP01-T4 | Final run of the checks after TASK 06 | AI agent | WP01-T2 | Exit codes in `validation/TASK-06-review-package.md` | `validate_hg01.py`, regression, reference model, both mutation checks, synchronisation — code 0 | CC-01 | [?] done |

### WP-02. Inspection of the process models by a human

| ID | Task | Role | Dependencies | Artefact | Acceptance criteria | Official IDs | Status |
|---|---|---|---|---|---|---|---|
| WP02-T1 | View DGM-01 … DGM-06 (the canonical PNGs in `diagrams/stage-01/rendered/` and the diagram views in the report) and record remarks | Student | — | The student's message with the result for each diagram | For each of the six diagrams — "no remarks" or a list of remarks | TR-01, TR-12, B-14 | [ ] not started |
| WP02-T2 | Fix the remarks, re-render, repeat checks M0 … M5 | AI agent | WP02-T1 | Sources and renders of DGM-xx | M checks — PASS; the remarks are closed or recorded | TR-01, TR-12 | [ ] not started (waits for WP02-T1) |
| WP02-T3 | Record the fact of the inspection in `logs/human-gates.md` and `docs/stage-01/03-business-processes.md` §9 | AI agent | WP02-T1 | A record with the student's quotation | Recorded only from the student's message; without a message the inspection is not recorded | B-12 | [ ] not started |

### WP-03. Stage 1 report

| ID | Task | Role | Dependencies | Artefact | Acceptance criteria | Official IDs | Status |
|---|---|---|---|---|---|---|---|
| WP03-T1 | Write the Stage 1 report in Russian | AI agent | WP01-T2 | `docs/stage-01/13-stage1-report.md` | Structure of TASK 06 §6; the catalogues are generated copies of the spec (check RP1); section 12 from the error log | TR-01 … TR-12, CC-03, CC-04 | [?] done |
| WP03-T2 | Produce DOCX and PDF, check the layout | AI agent | WP03-T1 | `docs/stage-01/report/Variant_05_Stage_1_Report_RU.docx`, `.pdf` | Cyrillic text, numbering of pages, figures and tables, readability of the diagrams, no tables beyond the margins — checked on the rendered pages | TR-01 | [?] done (limitations — in `validation/TASK-06-review-package.md`) |
| WP03-T3 | Read, edit and approve the report | Student | WP03-T2 | Decision at HG-04 | The student's quotation | CC-03 | [ ] not started |
| WP03-T4 | Prepare the English version of the report (technically consistent with the Russian one; the Russian text stays the main one) and English versions of diagrams DGM-01 … DGM-06; produce DOCX and PDF | AI agent | WP03-T2 | `docs/stage-01/13-stage1-report.en.md`, `docs/stage-01/report/Variant_05_Stage_1_Report_EN.docx`, `.pdf`; `diagrams/stage-01/source/en/`, `diagrams/stage-01/rendered/en/` | Checks TR1 … TR4 — PASS (the same sections, IDs, table rows, figures and captions as in the original; Cyrillic only inside quotation marks; the English diagrams are current); `check_report.py --lang en` without FAIL; pages viewed | D-64, D-65 | [?] done |
| WP03-T5 | Refine the layout and diagrams of the report after the PDF review: diagram views instead of fragments (D-66), layout rules (D-67), the wording about DFD balancing, terminology and independence of the English version, section 12; rebuild DOCX, PDF and the submission package | AI agent | WP03-T4 | `diagrams/stage-01/views/`, the RU and EN reports (DOCX, PDF), `validation/TASK-06.1-report-quality-review.md` | The content of the specification is not changed; all views together cover each model (check DV); validator — code 0; the PDF pages are viewed; the actual number of pages before and after is recorded | D-66, D-67 | [?] done (TASK 06.1) |

### WP-04. Audit of traceability and compliance

| ID | Task | Role | Dependencies | Artefact | Acceptance criteria | Official IDs | Status |
|---|---|---|---|---|---|---|---|
| WP04-T1 | Audit TR-01 … TR-13, CC-01 … CC-04 | AI agent | WP03-T1 | `validation/stage1-audit.md` | For each item — source, evidence, check, result, statuses of the student and the teacher, remainder; the counters are calculated by a script | TR-01 … TR-13, CC-01 … CC-04 | [?] done |
| WP04-T2 | Update the compliance checklist | AI agent | WP04-T1 | `validation/stage1-compliance-checklist.md` | Statuses only in the checklist (D-15); PASS — only with an approval; TR-13 — not PASS | TR-10, CC-02 | [?] done |
| WP04-T3 | Approve the audit, the report and the learning materials (HG-04) | Student | WP03-T3, WP04-T1 | HG-04 record | The student's quotation | B-12 | [ ] not started |

### WP-05. Packaging of the repository and the submission package

| ID | Task | Role | Dependencies | Artefact | Acceptance criteria | Official IDs | Status |
|---|---|---|---|---|---|---|---|
| WP05-T1 | Build the submission package and the ZIP archive | AI agent | WP03-T2, WP04-T1 | `submission/stage-01/`, `Variant_05_Stage_1_Submission.zip` | No closed materials, secrets, caches; a README with navigation | CC-01, B-16 | [?] done |
| WP05-T2 | Allow (or not) the commit of the report and the submission package | Student | WP05-T1 | A quotation of the permission | Without permission no commit is made | CC-01 | [ ] not started |
| WP05-T3 | Ask the teacher about the form of the Stage 1 submission | Student → teacher | — | Answer to OQ-17, OQ-24 | The answer is recorded in doc 12 | — | [ ] not started |
| WP05-T4 | Upload the package to Smart LMS | Student | WP05-T1, WP05-T3 | Confirmation of the upload | The agent uploads nothing | — | [ ] not started |

### WP-06. Preparation for the defence

| ID | Task | Role | Dependencies | Artefact | Acceptance criteria | Official IDs | Status |
|---|---|---|---|---|---|---|---|
| WP06-T1 | Prepare the defence guide | AI agent | WP03-T1 | `learning/stage1-defense-guide.md` | Introduction, talk script, six diagrams, ten decisions, 30 + 10 questions with answers, glossary | TR-02, TR-06, TR-08, TR-09 | [?] done |
| WP06-T2 | Rehearse the talk and explain the decisions in their own words | Student | WP06-T1 | — | The student answers the questions without reading | — | [ ] not started |

### WP-07. Teacher's review and corrections

| ID | Task | Role | Dependencies | Artefact | Acceptance criteria | Official IDs | Status |
|---|---|---|---|---|---|---|---|
| WP07-T1 | Send the specification and the questions of doc 12 §5 to the teacher | Student | WP01-T2 | The sent message | The student reports the fact of sending | TR-13 | [ ] not started |
| WP07-T2 | Review of the Stage 1 specification (TG-S1) | Teacher | WP07-T1 | The teacher's decision | Recorded only from the teacher's message with a quotation | TR-13 | [ ] not started |
| WP07-T3 | Make the corrections after the review, record TG-S1 | AI agent, student | WP07-T2 | Corrected spec; TG-S1 record | For each remark — a decision or a change; checks — code 0 | TR-13, CC-01 | [ ] not started |
| WP07-T4 | Move on to Stage 2 | Student | WP07-T2 | — | Only after TG-S1 (G-04); this file does not allow it | — | [ ] blocked until TG-S1 |

## 4. Internal gate HG-03

- [ ] The student checks this file: every task has a role, dependencies, an artefact, an acceptance criterion and official IDs; the history is separated from the remaining work.

# Stage 2 compliance checklist

> **Status: PRELIMINARY, READY FOR THE STUDENT'S REVIEW (TASK 09C).** TG-S1 is SUBMITTED with no teacher response recorded (not passed), so all Stage 2 work stays preliminary. The prototype was built on the student's instruction (D-100), not on a teacher decision. This file is the **only** place where the status of the Stage 2 requirements S2-TR-01 … S2-TR-12 is recorded (D-15). No row is `PASS`: none has been approved by the student, and none has been reviewed by the teacher.

| Field | Value |
|---|---|
| Version | 0.7, 2026-12-11 (final review: report in the layout of the student's Stage 1 report, section numbers of the report updated, conditional acceptance of the technical results recorded; no requirement changed its status). Previous: 0.6 (TASK 09C), 0.5 (TASK 09B), 0.4 (TASK 09), 0.3 (TASK 08C), 0.2 (TASK 08), 0.1 (TASK 07) |
| Prepared by | AI agent |
| Validation run | `.venv/bin/python validation/scripts/run_all_checks.py --out validation/evidence/task09c/checks`: 13 checks, one log with exit code per check, summary in `validation/evidence/task09c/checks/checks-summary.json`. Results of earlier tasks: `validation/evidence/task08c/`, `task09/`, `task09b/`. The checks of documents and report were repeated after the change of the report layout: `validation/evidence/task09c-review/checks/` |
| Student's statement on 2026-12-11 | “The TASK 09C technical results are conditionally accepted.” This is not an approval of a requirement: the final academic and technical review is open, so every row stays `PENDING` |
| Requirement source | SRC-01 p. 2 (Stage 2); summarised in `specs/002-stage-two/spec.md` §3 |

## 1. Status scheme (D-15, as for Stage 1)

| Column | Question | Values |
|---|---|---|
| **Artifact** | Does the artifact exist, and how complete is it? | `ABSENT` · `DRAFT_PARTIAL` · `DRAFT_COMPLETE` |
| **Internal validation** | Has the agent's own check been run? | `NOT_RUN` · `PASSED` · `ISSUES` · `N/A` |
| **Student approval** | Has the student approved it? | `—` (not submitted) · `PENDING (TASK 07 review)` · `PENDING (TASK 08 review)` · `PENDING (TASK 08C review)` · `PENDING (TASK 09, TASK 09B review)` · `PENDING (TASK 09C review)`: technical results conditionally accepted, final review open · `APPROVED (…)` |
| **Teacher approval** | Has the teacher accepted it? | `NOT_SUBMITTED` · `PENDING` · `ACCEPTED (date)` |

Overall: `NOT_STARTED` · `IN_PROGRESS` · `PARTIAL` · `FAIL` · `PENDING_APPROVAL` · `PASS` (rules as in `validation/stage1-compliance-checklist.md` §1). For Stage 2 the applicable approval of a design requirement is the student's, then the teacher's at the Stage 2 human-gate (S2-TR-12).

## 2. Stage 2 requirements

| ID | Requirement (SRC-01 p. 2) | Artifact(s) | Artifact | Internal validation | Student approval | Teacher approval | **Overall** | Evidence / remaining issue |
|---|---|---|---|---|---|---|---|---|
| S2-TR-01 | Information architecture | `docs/stage-02/01` … `04`; `schemas/logical-model.sql`; S2-DGM-04, S2-DGM-05a … 05d | DRAFT_COMPLETE | PASSED (groups M, I, R, S, P, E: model loads, 53 invariant attacks rejected and the valid correction paths accepted, 3 reports and 9 KPIs computed on synthetic data, evidence hash reproduced). TASK 08C: the prototype runs on this DDL unchanged | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | TASK 08C: shared request id of the AI and FALLBACK records (D-101, INV-51 … INV-53); the dataset now holds the FALLBACK record of REC-1. Owner of the nomenclature is an assumption (A-28, OQ-33); retention open (OQ-34). TASK 09C: the view for the AI and contract DC-01 1.1 contain no free text (AM-02, proposed) |
| S2-TR-02 | Functional architecture | `docs/stage-02/05`; S2-DGM-03 | DRAFT_COMPLETE | PASSED (T1 … T5: 46 FR each in one FC; 10 ARCH covered; diagram = document; every table has one owner) | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | — |
| S2-TR-03 | Software and technical architecture | `docs/stage-02/06`; S2-DGM-01, 02, 07a, 07b | DRAFT_COMPLETE | PASSED (A4, D1 … D6). TASK 08C: TC-01 … TC-05 and TC-08 built; D-89 isolation verified by 8 Docker tests (`validation/evidence/task08c/isolation-evidence.json`). TASK 09: model relay TC-09 built (D-109), 3 more Docker tests | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | TASK 09C: text and diagrams compared with the code and corrected (E-92). Not built: process mode (D-107). The egress network of the relay is limited by the program only, not by Docker. Production environment unknown (OQ-10) |
| S2-TR-04 | Effectiveness analysis behind the choice | `docs/stage-02/07` §2 … §4 | DRAFT_COMPLETE | PASSED (T9: weights 100, scores recomputed) | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | Scores are expert judgements, not measurements; costs belong to Stage 3 |
| S2-TR-05 | Examples of the designed interface | `docs/stage-02/11`; UI-01 … UI-07 | DRAFT_COMPLETE | PASSED (U1 … U4, D1 … D3) | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | TASK 08: every screen states its scenario moment; identifiers, statuses and times follow the dataset (REV-S2-10). Mock-ups for all seven screens; five of them also work in the prototype (screenshots in the report, section 6); the Russian finding word is open (11 §5) |
| S2-TR-06 | MCP connection points as educational stubs; N×M → N+M | `docs/stage-02/08`; `schemas/mcp/diagnostic-data-server.manifest.json`; `src/aw_ics/ai/mcp_server.py` | DRAFT_COMPLETE | PASSED (S3, P2 … P4, G-CAP). TASK 08C: server implemented with the official SDK 2.3.0; runtime tests; protocol exchange recorded (`validation/evidence/task08c/mcp-protocol-REC-5.txt`) | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | The N×M example is hypothetical and gives no reduction for N = M = 1 (stated) |
| S2-TR-07 | Prototype: one fragment implemented by an agent in a harness (tools, guardrails, isolation, human gates, tool-call logging) | Design: `docs/stage-02/09`; S2-DGM-06, 07a. Implementation: `src/aw_ics/`, `docker/ai/`, `tests/runtime/` | DRAFT_COMPLETE | PASSED: runtime tests with Docker; two real models through the same harness; 17 control scenarios with a scripted hostile model; mutation check of the safeguards (`runtime_mutations.py`) | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | Built on the student's instruction (D-100), not on a teacher decision. Measured on synthetic cases only (doc 13): neither model beats the fallback, also in the final version (doc 13 §12). AI-16 evaluation on real cases not done (L-31); the AI runs in the demonstration profile only (D-123) |
| S2-TR-08 | "Human approves / agent proposes" screens and the agent decision log | UI-04, UI-05, UI-06; `docs/stage-02/11` §3, §4; working screens in `src/aw_ics/web/` | DRAFT_COMPLETE | PASSED (U2, U4). TASK 08C: the screens work; accepting creates no finding and no defect (web test FR-21); 12 screenshots in `validation/evidence/task08c/screens/` | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | Russian labels written by the AI agent, not yet reviewed by the student |
| S2-TR-09 | Classic vs agent implementation of the fragment | `docs/stage-02/07` §5; `docs/stage-02/13` | DRAFT_COMPLETE | PASSED (TASK 09: benchmark on a frozen synthetic set, L9; tables generated from the raw results) | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | TASK 09C: conditions A to E in one table (doc 13 §12). Synthetic comparison only; the value for the workshop is unknown until the AI-16 evaluation on real cases; OQ-31 on the meaning of the task |
| S2-TR-10 | Threat modelling for agent access; Zero Trust | `docs/stage-02/10` | DRAFT_COMPLETE | PASSED (T10, T11). TASK 08C: allow-list, argument schemas, capability scope and expiry, budget, replay, injection (V2), output escaping, CSRF, CSP, isolation tested at runtime. TASK 09: relay allow-lists; provider failures and forbidden tool requests (12 of 12 as expected). TASK 09B: 17 of 17 control scenarios, V9 included | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | Prototype sign-in only (D-105); no TLS (localhost). The real models followed commands in the note (doc 13 §5). TASK 09C: the note and the symptom are no longer sent to the model, and marked text stops the AI request (doc 13 §12.2, §12.3). This is not a general protection against prompt injection: names in the master data are text too, and the filter missed 7 of 20 commands |
| S2-TR-11 | Stage result package incl. implementation log with human-gates | Report `docs/stage-02/report/Variant_05_Stage_2_Report_EN.pdf` (source `docs/stage-02/14-stage2-report.en.md`); report checklist `validation/stage2-final-review/04-report-compliance-checklist.md`; template `docs/templates/`; `submission/stage-02/`; demonstration guide `docs/stage-02/16-demonstration-guide.md`; review packages TASK-07 … TASK-09C; `logs/ai-activity-log.md` sessions 14 … 21 | DRAFT_COMPLETE | PASSED (report check, package scan for secrets) | PENDING (TASK 09C review) | NOT_SUBMITTED | **PENDING_APPROVAL** | Not submitted to Smart LMS, not committed, not pushed: these steps need the student's permission |
| S2-TR-12 | Human-gate: prototype demonstration and defence (teacher) | — | ABSENT | N/A | — | NOT_SUBMITTED | **NOT_STARTED** | The prototype exists and runs; the demonstration is prepared (doc 16); the demonstration to the teacher has not taken place |

## 3. Teacher guidance (SRC-16 homework No. 4, not mandatory)

| Item | Artifact | Overall | Note |
|---|---|---|---|
| 5–7 master entities with source of truth and owner | `docs/stage-02/03` §2 (MD-01 … MD-06) | PENDING_APPROVAL | Six entities |
| Golden record from 3 sources with matching and survivorship rules | `docs/stage-02/03` §4 | PENDING_APPROVAL | Synthetic sources; human review for similarity matches |
| Data contract with fields, types, SLA, 5+ quality rules | `docs/stage-02/04` (DC-01, DQ-01 … DQ-08) | PENDING_APPROVAL | Schema checked (S1, S2) |
| Semantic layer paragraph | `docs/stage-02/03` §6 | PENDING_APPROVAL | Term "confirmed component defect" |

## 4. Summary

| Overall | Count |
|---|---|
| NOT_STARTED | 1 |
| IN_PROGRESS | 0 |
| PARTIAL | 0 |
| FAIL | 0 |
| PENDING_APPROVAL | 11 |
| PASS | 0 |
| **Total** | **12** |

## 5. Audit against the official assignment (TASK 09C)

Basis: SRC-01 (the description of the assignment), p. 2, Stage 2, and the cross-cutting requirements on p. 3. Approval of every row: student **pending**, teacher **not submitted**.

| # | Required by SRC-01 | Artifact | Evidence and result of the check | Open point |
|---|---|---|---|---|
| 1 | Information architecture | Docs 01 … 04; S2-DGM-04, 05a … 05d; report section 3 | The SQL model loads; 53 forbidden operations are rejected; reports and KPIs are computed on synthetic data | Owner of the nomenclature (OQ-33), retention (OQ-34) |
| 2 | Functional architecture | Doc 05; S2-DGM-03; report section 4 | 46 of 46 functional requirements belong to exactly one component | — |
| 3 | Software and technical architecture | Doc 06; S2-DGM-01, 02, 07a, 07b; report section 5 | Prototype runs; Docker limits tested | Infrastructure of the company unknown (OQ-10) |
| 4 | Justification by an analysis of effectiveness | Doc 07 §2 … §4; report section 2 | Weights and scores are recomputed by the validator | Scores are expert judgement; no cost data before Stage 3 |
| 5 | Examples of the user interface | Doc 11; UI-01 … UI-07; report section 6 | Mock-ups for seven screens, five working screens | Russian labels reviewed by the agent on 2026-12-12; five texts corrected (D-128); the student's confirmation is open |
| 6 | Connection points as MCP servers (educational stubs), manifest | Doc 08; `schemas/mcp/` | Server built with the official SDK; protocol exchange recorded | — |
| 7 | Reason for N×M → N+M | Doc 08; report section 7.1 | Calculation with a hypothetical example; stated that 1 × 1 gains nothing | — |
| 8 | One fragment implemented by an agent in a harness | Doc 09; `src/aw_ics/ai/` | Two real models and a stub run through the same harness | Meaning of “implement by an agent” (OQ-31) |
| 9 | Set of tools of the agent | Manifest 0.3.0: three read-only tools | Every other tool name is refused (tests) | AM-01 changes AI-13, not yet approved by the teacher (`validation/stage2-final-review/03-amendments.md`) |
| 10 | Guardrails: format rules, allow-list of actions | Doc 09 §4: V1 … V9; DC-02 schema; allow-list | Tests and control scenarios | The checks do not judge whether the advice is right |
| 11 | Isolated execution (sandbox) | Doc 06 §5; `docker/ai/` | Docker tests of user, files, network, limits | Outgoing network of the relay is limited by its program only |
| 12 | Points of human gates | Doc 09; H-A … H-E; report section 8.1 | A defect without a human finding or by a person without the right is refused by service and database | — |
| 13 | Logging of tool calls | Tables `tool_call_log`, `audit_log`; UI-06 | Two logs are compared for every request; hash chain tested | — |
| 14 | Screens “the human approves, the agent proposes”, decision log of the agent | UI-04, UI-05, UI-06 | Accepting creates no finding and no defect (tests) | — |
| 15 | Classical against agent implementation: effort, controllability, risks | Docs 07 §5, 13 §12; report section 9 | Tables generated from the recorded rows | Synthetic cases only; effort described by size, not by hours |
| 16 | Threat modelling: prompt injection, excessive rights of tools | Doc 10: 14 threats, 20 controls | 17 controls built and tested; targeted experiment before and after | Not a general protection |
| 17 | Zero Trust for agent–tool and agent–data | Doc 10; report section 8.2 | Token, scope, schema and contents checked at every call | — |
| 18 | Implementation log with human gates | `logs/ai-activity-log.md`, `logs/human-gates.md` | Every session logged; no gate marked as passed without a quotation | TG-S1 open |
| 19 | p. 3: versions in the repository, specification as the single source | Spec 001 frozen, spec 002 | Stage 1 validator | Stage 1 amendment 0.3.3 and all Stage 2 work are **not committed** |
| 20 | p. 3: section «What the AI agent did badly and why» | Report section 11.1; doc 17 | Material for the final combined report | The full section belongs to the final report |
| 21 | p. 3: subject area unchanged | Spec 001 | No process, role, document or report was changed | AM-01, AM-02 change inputs of the AI only |
| 22 | Human gate: demonstration and defence | Doc 16 | Prepared | **Not held** |

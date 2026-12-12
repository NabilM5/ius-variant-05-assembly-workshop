# 11. User interface design

> **Status: PRELIMINARY PROPOSAL (TASK 07, corrected in TASK 08).** TG-S1 has not been passed. The mock-ups are low-fidelity drawings (PlantUML Salt) of the whole interface. The prototype implements the diagnosis workflow of UI-01, UI-03, UI-04, UI-05 and UI-06 in Russian; its screenshots are in `validation/evidence/`. All data on them are **synthetic**.

Statement labels: **[SC]** SOURCE_CONFIRMED, **[DD]** DESIGN_DECISION, **[AS]** ASSUMPTION, **[OQ]** OPEN_QUESTION.

**Language.** [SC] NFR-14: 100 % of the interface and printable forms are in Russian. [DD] The working interface is therefore Russian. For the English report, every screen also has an English **presentation copy** (D-85). UI-04 and UI-05, the two "human approves / agent proposes" screens, are drawn in both languages. §5 is the label catalogue that keeps the two consistent. This is the only place in the Stage 2 documents where Russian text is part of the deliverable.

## 1. Navigation

[DD] One top menu, the same on every screen. Items a role cannot use are hidden; the server still checks every operation (FR-39).

| Menu item (EN · RU) | Screens | Assembler ACT-01 | Inspector ACT-02 | Foreman ACT-03 | Admin ACT-10 | Management ACT-11 |
|---|---|---|---|---|---|---|
| Dashboard · Сводка | UI-01 | ✔ | ✔ | ✔ | ✔ | ✔ |
| Work orders · Основания | UI-02 | read | read | ✔ | — | read |
| Tests · Испытания | UI-03 | — | ✔ | read | — | — |
| Diagnosis · Диагностика | UI-04, UI-05 | — | ✔ | ✔ | — | — |
| Reports · Отчёты | UI-07 | — | — | ✔ (incl. RPT-02) | — | ✔ (incl. RPT-02) |
| Decision log · Журнал решений | UI-06 | — | own requests | ✔ | — | read |
| Administration · Администрирование | (not drawn) | — | — | — | ✔ | — |

[SC] NFR-15: RPT-02 (assemblers) is available only to ACT-03 and ACT-11. [AS] The other cells follow the Stage 1 role model (ACT descriptions in spec 001 §9) and are to be confirmed with the role matrix `role_permission`.

## 2. Screens

| Screen | Purpose | Main user | Requirements | Source (EN · RU) | Rendered |
|---|---|---|---|---|---|
| UI-01 Dashboard | Products by status, unfinished diagnoses, AI switch state, control lists | All | FR-43, FR-41, NFR-12 | [EN](../../diagrams/stage-02/source/ui/UI-01-dashboard.puml) | [PNG](../../diagrams/stage-02/rendered/ui/UI-01-dashboard.png) |
| UI-02 Work orders | Work orders of both production types; N products with internal IDs before serial numbers; completion check | Foreman | FR-01, FR-02, FR-31, FR-14, BR-25 | [EN](../../diagrams/stage-02/source/ui/UI-02-work-orders.puml) | [PNG](../../diagrams/stage-02/rendered/ui/UI-02-work-orders.png) |
| UI-03 Final tests | Attempts as separate, unchangeable rows; event and registration time; entry to diagnosis | Inspector | FR-09, FR-10, BR-21, NFR-17 | [EN](../../diagrams/stage-02/source/ui/UI-03-final-tests.puml) | [PNG](../../diagrams/stage-02/rendered/ui/UI-03-final-tests.png) |
| UI-04 AI recommendation | Suspected components with evidence; accept for inspection or reject; "why you see this"; legend | Inspector | FR-19 … FR-22, AI-03, AI-06, AI-08, AI-11, EARS-13 … EARS-15 | [EN](../../diagrams/stage-02/source/ui/UI-04-ai-recommendation.puml) · [RU](../../diagrams/stage-02/source/ui/UI-04-ai-recommendation-ru.puml) | [PNG EN](../../diagrams/stage-02/rendered/ui/UI-04-ai-recommendation.png) · [PNG RU](../../diagrams/stage-02/rendered/ui/UI-04-ai-recommendation-ru.png) |
| UI-05 Review and finding | Step 1: finding with mandatory evidence; step 2: separate confirmation of the defect | Inspector, foreman | FR-32, FR-11, BR-17, BR-24, NFR-17 | [EN](../../diagrams/stage-02/source/ui/UI-05-review-and-finding.puml) · [RU](../../diagrams/stage-02/source/ui/UI-05-review-and-finding-ru.puml) | [PNG EN](../../diagrams/stage-02/rendered/ui/UI-05-review-and-finding.png) · [PNG RU](../../diagrams/stage-02/rendered/ui/UI-05-review-and-finding-ru.png) |
| UI-06 Decision log | Every request, outcome, human decision, finding and defect; tool calls including denied ones | Foreman | AI-12, AI-15, FR-29 | [EN](../../diagrams/stage-02/source/ui/UI-06-decision-log.puml) | [PNG](../../diagrams/stage-02/rendered/ui/UI-06-decision-log.png) |
| UI-07 Reports | The three mandatory reports with their exact names; KPI tab; data-quality notes (late entries, imports) | Foreman, management | FR-23 … FR-26, FR-45, BR-22, BR-24 | [EN](../../diagrams/stage-02/source/ui/UI-07-reports.puml) | [PNG](../../diagrams/stage-02/rendered/ui/UI-07-reports.png) |

[DD] UI-06 shows two more requests (REC-5, REC-6) than the synthetic dataset contains, to show the I and T outcomes. They exist only on the mock-up and are set in italics there.

[DD] **One story, stated moments (REV-S2-10).** Every screen shows the state of the synthetic dataset (`validation/stage2/synthetic-dataset.sql`) at one stated moment, written on the screen as "State at …". Identifiers, statuses and times are taken from the dataset. A product therefore has one status per screen: P-2 is "Under diagnosis" from 2026-11-06 15:00 until the replacement request on 2026-11-07 11:00, and "Completed" only from 2026-11-14 09:00.

| Screen | State at | What the dataset says at that moment |
|---|---|---|
| UI-01 | 2026-11-07 08:00 | P-1 Completed (warranty card W-1, 11-06 12:00); P-2 Under diagnosis since 11-06 15:00, I-08 accepted for inspection (DEC-1); P-3 Created; no control-list entries |
| UI-03 | 2026-11-06 15:10 | Attempt A-2-1 FAILED at 15:00, registered 15:03; no recommendation yet |
| UI-04 | 2026-11-06 16:01 | REC-1 asked at 16:00:00, answered at 16:00:07; 4 tool calls, 1 denied; no decision yet |
| UI-05 | 2026-11-07 10:04 | DEC-1 at 11-06 16:05; finding F-1 at 10:00, registered 10:02; defect D-2 not yet confirmed (10:05) |
| UI-06 | 2026-11-30 18:00 | REC-1 with DEC-1, F-1, D-2; tool calls TC-1 … TC-4 |
| UI-02 | 2026-12-01 11:00 | P-2 Completed (11-14); P-3 passed attempt A-3-1 on 12-01 10:00, no serial number yet; WO-1 Fulfilled, WO-2 1 of 2 |
| UI-07 | 2026-12-02 10:00 | November reports after the import batch B-1 (12-02 09:00); values = the check set of `validate_stage2.py` group R |

[DD] Fallback records: every request also stores a FALLBACK recommendation (doc 09 §7). UI-04 shows the fallback ranking of REC-1 (I-08, I-05, I-07: confirmed-defect counts 7, 3, 1 for E-BOOT-01 in the snapshot) and UI-06 lists fallback records under the Source filter. [OQ] The synthetic dataset does not yet contain the FALLBACK row of REC-1; the prototype creates it at run time (TASK 08 review package, remaining issues).

## 3. "The agent proposes / the human approves" (S2-TR-08)

[SC] SRC-01 p. 2 asks for scenarios of the form "the human approves / the agent proposes": confirmation screens and the agent decision log.

| Scenario | Agent proposes | Human approves | Screen |
|---|---|---|---|
| S-1 Accept a candidate | 1 … 3 suspected components with evidence | The inspector presses "Accept for inspection" on one row, or "Reject recommendation" | UI-04 |
| S-2 Record what was found | — | The inspector records the finding with evidence, for any item, also one the AI did not name | UI-05 step 1 |
| S-3 Confirm the defect | — | A separate confirmation creates the confirmed defect from the finding; the screen says the AI is not the basis | UI-05 step 2 |
| S-4 Review the agent | — | The foreman reviews outcomes, decisions and denied tool calls | UI-06 |
| S-5 Work without the agent | — (switched off, abstained, invalid or late) | The inspector uses the fallback ranking or checks by hand | UI-03, UI-04 |

## 4. Four states that must never be confused

[DD] The brief asks to distinguish the **suspected component**, the **AI recommendation**, the **accepted candidate** and the **confirmed defect**. They differ in who created them and what they allow.

| State | What it is | Created by | Record | Visual on UI-04 / UI-05 | What it allows |
|---|---|---|---|---|---|
| AI recommendation | The whole answer of the assistant for one request: a list or an abstention | FC-12 after V1 … V9 | `diagnostic_recommendation` | Amber banner "AI RECOMMENDATION — SUSPECTED COMPONENTS, NOT CONFIRMED DEFECTS" | Nothing; information only |
| Suspected component | One row of a recommendation or of the fallback ranking | AI or fallback | `recommendation_candidate` | Amber square, rank, confidence word, evidence | Nothing until a human decides |
| Accepted candidate | A suspected component the inspector chose to check | Inspector (FR-21) | `recommendation_decision` | Blue square and label "ACCEPTED FOR INSPECTION — NOT A DEFECT" | Physical check |
| Confirmed defect | A physical defect proven by a human finding | Inspector or foreman, separate confirmation (FR-11) | `confirmed_defect` | Red square; confirmation box with "cannot be changed later" | Replacement request, reports, statistics |

[DD] Between the accepted candidate and the confirmed defect there is a fifth, human step: the **finding** (`diagnostic_finding`, green square). A finding can also say "suspicion not confirmed", and then no defect exists. The legend on UI-04 shows these states with fixed colours, and the colour is never the only signal: each state also has its own words.

## 5. Russian–English label catalogue (NFR-14)

[DD] The Russian labels follow the terms of the Russian spec 001 (statuses §12.3, report names §14). The English labels follow the English spec and the terminology decision D-68.

| Kind | Russian (working interface) | English (presentation copy) |
|---|---|---|
| Menu | Сводка · Основания · Испытания · Диагностика · Отчёты · Журнал решений · Администрирование | Dashboard · Work orders · Tests · Diagnosis · Reports · Decision log · Administration |
| Product status | «Создано — ожидает сборки» | Created — awaiting assembly |
| Product status | «Собрано — ожидает теста» | Assembled — awaiting test |
| Product status | «Under diagnosis» | Under diagnosis |
| Product status | «Diagnosis suspended» | Diagnosis suspended |
| Product status | «Awaiting component replacement» | Awaiting component replacement |
| Product status | «Ожидает повторного теста» | Awaiting repeat test |
| Product status | «Тест пройден — ожидает серийного номера» | Test passed — awaiting serial number |
| Product status | «Серийный номер присвоен — ожидает отпуска» | Serial number assigned — awaiting handover |
| Product status | «Handed over — awaiting warranty card» | Handed over — awaiting warranty card |
| Product status | «Completed» | Completed |
| Report RPT-01 | «Количество собранных компьютеров за период» | Number of computers assembled per period |
| Report RPT-02 | «Количество бракованных компьютеров за период в разрезе сборщиков» | Number of defective computers per period, by assembler |
| Report RPT-03 | «Список наиболее часто выходящих из строя комплектующих за период» | List of the components that fail most often, per period |
| Finding outcome | «дефект комплектующего подтверждён» | component defect confirmed |
| Finding outcome | «ошибка сборки подтверждена» | assembly error confirmed |
| Finding outcome | «подозрение не подтверждено» | suspicion not confirmed |
| Finding outcome | «причина не установлена» | cause not established |
| State | Рекомендация ИИ | AI recommendation |
| State | Подозреваемый компонент | Suspected component |
| State | Принят к проверке | Accepted for inspection |
| State | Заключение зарегистрировано | Finding recorded |
| State | Подтверждённый дефект | Confirmed (physical) defect |
| Button | Принять к проверке · Отклонить рекомендацию · Проверить другой экземпляр · Показать резервное ранжирование | Accept for inspection · Reject recommendation · Check another item · Show fallback ranking |
| Button | Сохранить заключение · Подтвердить дефект · Отмена | Save finding · Confirm defect · Cancel |
| Banner | РЕКОМЕНДАЦИЯ ИИ — ПОДОЗРЕВАЕМЫЕ КОМПОНЕНТЫ, А НЕ ПОДТВЕРЖДЁННЫЕ ДЕФЕКТЫ | AI RECOMMENDATION — SUSPECTED COMPONENTS, NOT CONFIRMED DEFECTS |

[OQ] The Russian word for the finding in the interface is «заключение» (a short, familiar word for the inspector), while the spec uses «диагностическая находка». The meaning is the same; the student should confirm the interface word.

[DD] The prototype builds only part of UI-06 and UI-05, and names them accordingly: the menu item and the title of UI-06 are «Журнал агента» and «Журнал агента и вызовов инструментов», because the built screen shows the agent's requests and tool calls, not every decision; the button of UI-05 step 1 is «Зарегистрировать заключение». The product statuses on the built screens are exactly the names above (corrected on 2026-12-12, D-128).

## 6. Design rules used on every screen

- [DD] A decision that cannot be undone has its own confirmation step and says so (UI-05 step 2).
- [DD] Event time and registration time are both visible where they can differ (UI-03, UI-07).
- [DD] Every AI output shows where it came from (model, prompt and contract versions) and that it passed V1 … V9 (UI-04 "Why you see this").
- [DD] The fallback ranking is always one click away (UI-03, UI-04). The built screen UI-04 shows both lists in one table and says whether they start with the same item (D-117).
- [DD] The inspector's symptom and note are shown on UI-04 with the remark that they were not given to the model (D-121). If they contain command-like text, the AI is not asked: the screen says why and shows the fallback ranking (D-122). The message speaks about the text, not about the person who wrote it.
- [DD] The rationale text of the model, the inspector note and every other free-text field are shown as escaped plain text, never as HTML (Jinja2 autoescape, no `|safe`; a strict Content-Security-Policy without inline scripts; doc 04 §5, THR-14, REV-S2-04).
- [DD] Every screen states the moment of the synthetic scenario it shows ("State at …"), so that statuses of one product never contradict each other across screens (REV-S2-10).

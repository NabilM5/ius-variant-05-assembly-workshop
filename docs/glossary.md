# Glossary of the project "AW ICS of the assembly workshop" (Variant 5)

> English translation of the Russian original, which is kept locally (D-76). The terms are given in English; quotations from the case and the course are given in English translation.

| Field | Value |
|---|---|
| Version | 0.4.1-draft (2026-12-05, TASK 06: quality mark of the event time). 0.4-draft (2026-12-05, TASK 05: event time, justification for a repeat test, AI evaluation policy, role of the evidence, gate, DoD, WP). Versions 0.1 … 0.3 — in commits `d6f63df`, `5aa076b`, `a34c26d` |
| Status | Draft. The direction of HG-01a was conditionally approved by the student on 2026-12-04; version 0.2 is not approved |
| Related documents | [`../specs/001-stage-one/spec.md`](../specs/001-stage-one/spec.md); `sources/variant-05-case-extract.md` |

**Origin of a term:**
- **Case** — the term or its direct form is in the text of Variant 5 (SRC-02 pp. 5–6);
- **Course** — the term is defined in the course materials (lectures, assignment);
- **Proposed** — the term was introduced by the project for precision; the case term is given next to it in the models.

**Rule.** If a case term and a proposed term mean the same thing, the **case term** is used in the models and reports; the proposed term serves as an explanation. Ambiguities are marked ⚠ and linked to open questions.

| Term | Definition in the project | Origin | Source | Ambiguity / note |
|---|---|---|---|---|
| Assembly order | The work-order document (DOC-01) under which the workshop assembles computers: for assembly to order — an order of a sales department; for serial production — a production job for a standard model. A work order covers N ≥ 1 computers and **is not a computer** (see "Product") | Case ("order", "order form"); the refinement "for assembly" and the form for PT-02 are proposed | SRC-02 p. 5; A-03, A-04 | ⚠ For serial production the kind of "order" is not defined (OQ-02). The relation "order" / "order form" — A-04 |
| Component | A part or a unit from which a computer is assembled; arrives from the warehouse under a transfer note | Case ("components", "part/unit", "input components") | SRC-02 pp. 5–6 | The case uses the synonyms "components", "input components", "part/unit". The project uses "component"; a concrete unit is a "component item" (ENT-06) |
| Item type | A record of the reference book that uniquely defines a kind of component or product (item code, name, unit of measure, whether it is tracked by serial numbers) | Course | SRC-11 pp. 5–6 | Not a case term. Used for grouping in RPT-03 |
| Bill of materials (BOM) | The list of item types and quantities of which a product consists; for a standard model — an approved version; allowed substitutes are given in the bill of materials | Course | SRC-11 p. 5 ("Bill of materials (BOM)") | Not a case term; for PT-02 — A-03; for PT-01 the composition is given in the order. Substitutes — A-19 (OQ-04) |
| Serial production | A production type: assembly of standard models (PT-02) | Case | SRC-02 p. 5 ("serial production (assembly of standard models)") | ⚠ Differences in the flow from assembly to order are not described (A-03, OQ-12) |
| Assembly to order | A production type: assembly of a computer to an individual order (PT-01) | Case | SRC-02 p. 5 | ⚠ The source of the order (retail / wholesale) is assumption A-03 |
| Incoming testing (incoming inspection) | Checking component items before they are used in assembly (BP-02) | Case ("testing of input components"); "incoming inspection" is a proposed synonym | SRC-02 p. 5 | ⚠ In the case it is a function, not a step of the process; the place and scope of the check — A-06 (OQ-03) |
| Finished product | An assembled computer (ENT-02) at the stages from the completion of the primary assembly to the handover | Case ("finished product", "assembled product") | SRC-02 p. 5 | The case already applies the term to an assembled but untested computer ("testing of the finished product"). In the project the product status specifies the stage |
| Defective product (defective computer) | For RPT-02: a product that has at least one negative final-test attempt in the report period; counted once per period. A negative attempt does not mean an established cause (see "Confirmed defect") | Case (term); the definition is proposed | SRC-02 p. 6; A-11, A-18 | ⚠ **The case gives no definition** (OQ-01): it may mean only defects caused by the assembly, or also warranty returns |
| Faulty component | A component item with a **confirmed defect** (ENT-11): at incoming inspection — a negative result of the check of the item itself; at final inspection — a human diagnostic finding with evidence. It is transferred to the rejects department | Case ("faulty part/unit", "components that fail") | SRC-02 pp. 5–6; A-12, A-21 | ⚠ Whether warranty returns are counted — OQ-05. An AI recommendation and a negative test of a product do not by themselves make an item faulty (BR-16, BR-17, CP-05.R8) |
| Serial number | A unique identifier of an assembled product; assigned after a positive final test and entered in the order form | Case | SRC-02 p. 5; T07@64 000 (ASR, confirming); A-09 | ⚠ The format, the generator and the recording of component serial numbers are not given (OQ-06) |
| Transfer note (note on the transfer of components) | A warehouse document (DOC-02) that accompanies the transfer of components to the assembly workshop | Case: "note on the transfer of components to the assembly workshop"; "transfer note" is a proposed general term | SRC-02 p. 5 | The models use the **case term** "note on the transfer of components". Its fields are not given |
| Warranty card | A document (DOC-04) issued for an assembled product after it is handed over to the sales manager; until it is issued the product is in the status "Handed over — awaiting warranty card", after that — "Completed" | Case | SRC-02 p. 6; A-10 | ⚠ The performer and the mandatory content are not given (OQ-07). The order "handover → warranty card" follows the case |
| Master data | The relatively permanent part of the data on which the recording operations rely: item types, bills of materials, test codes, roles | Course | SRC-11 pp. 2–3 ("a relatively permanent component of corporate information … a basis for the unification and normalisation of data") | Not a case term |
| Golden record | The reference version of a record about an entity, recognised as reliable, which is kept in one system and used by all others | Course | T08@27 900, @29 300 (ASR: "a golden record is the reference"; "it always lives in one system"); SRC-16 | The definition is taken from a transcript (ASR) and worded by the project; no written definition was found in the lectures. In the project — for master-data reference books and the product record |
| Source of truth | The only place where an entity or an artefact is kept and changed; all other copies are derived from it | Course | SRC-01 p. 3 ("the specification is the single source of truth"); SRC-03 p. 3; T08@41 000 (ASR) | Used in two senses: (1) for the project — `spec.md` (CP-02); (2) for the ICS data — one system that owns an entity (CP-06) |

## Additional project terms

| Term | Definition | Origin | Source |
|---|---|---|---|
| Assembler | A workshop worker who performs the assembly; a product is attributed to them in RPT-02 | Case (from the name of RPT-02) | SRC-02 p. 6 |
| Rejects department (warranty service) | The department to which faulty parts are moved | Case | SRC-02 p. 5 |
| Reconciliation | Comparison of the order, the transfer note and the actual components (BP-01) | Case | SRC-02 p. 5 |
| Handover of a product | Passing an assembled product from the workshop to a retail / wholesale sales manager (BP-07) | Case | SRC-02 p. 5 |
| Human gate | A recorded approval by a human of the result of a stage or phase | Course | SRC-01 pp. 1–3 |
| Fallback ranking | A deterministic list of candidates by the frequency of confirmed defects (FR-22), used without AI | Proposed | spec §16, §18 |
| Product (unit of record) | A separate computer (ENT-02) with an internal identifier before the serial number is assigned; each has its own assembly record, test attempts, defects, replacements, serial number, handover and warranty card. A work order for N computers creates N products | Proposed (the case terms are "product", "computer") | spec §10, §12.2; A-05; D-21 |
| Assembled computer (for RPT-01) | A product whose primary physical assembly is completed (record ENT-09). Successful testing, assignment of the serial number, handover and the warranty card are **other events** and are not included in the main counter of RPT-01 | Case (term); the definition is proposed | SRC-02 p. 6; A-18; ⚠ OQ-26 |
| Primary assembly | The first and only registered assembly of a product (one assembly record, one responsible assembler). A replacement and the correction of an assembly error are not counted as a new assembly | Proposed | spec §12.2 (ENT-09); BR-05, BR-19 |
| Final-test attempt | A separate record of one run of the final testing of a product (attempt number, result). A negative attempt sends the product to diagnosis but does not establish the cause | Proposed (the case term is "testing of the finished product") | spec §12.2 (ENT-10); BR-16 |
| Diagnostic finding | The result of a physical check of a suspected item or unit by a human, with evidence: "component defect confirmed", "assembly error confirmed", "suspicion not confirmed" or "cause not established" | Proposed (the case term is "identification of the faulty part/unit") | spec §12.2 (ENT-20); BR-17 |
| Confirmed defect | A registered fact that a specific component item is faulty; the basis for RPT-03, a replacement and the transfer to the rejects department. A suspicion and an AI recommendation are not defects | Proposed | spec §12.2 (ENT-11); BR-17 |
| Assembly error | A fault caused by the assembly, not by a component; it is eliminated without replacing a part and is not counted in RPT-03 | Proposed | spec §12.2 (ENT-21); A-11 |
| Component replacement | Three separately registered steps: the replacement request, the receipt of the replacement item with the check of four conditions (BR-08), the physical installation | Case ("replacement with a working part"); the division into steps is proposed | SRC-02 p. 5; spec §12.2 (ENT-12); D-24 |

## Terms of TASK 04 (KPIs, EARS, acceptance, AI evaluation)

| Term | Definition | Origin | Source |
|---|---|---|---|
| KPI (key performance indicator) | A quantitatively measurable parameter that reflects the degree to which a goal is achieved; it links a goal (BG), a process (BP), a formula and a target value | Course | SRC-05 p. 13; spec §5.1 |
| Baseline | The values of a KPI over the first months of operation, against which the management approves the target; until it is obtained a KPI has no AS-IS value ("no baseline measurements") | Proposed | spec §5.1; OQ-11 |
| FPY (first pass yield) | The share of products whose first final-test attempt in the period passed, among all products with a first attempt in the period (KPI-03); repeat attempts are in neither the numerator nor the denominator | Proposed (a common quality term) | spec §5.1 |
| Frequency and share | Frequency is the number of events (RPT-03: the number of defective items); a share is a number divided by the number of cases in which the event could happen (KPI-05: failures / installed items) | Proposed | doc 07 §1.2 |
| Zero denominator | A situation where the period has no case for calculating a share or a mean; the value is shown as "no data", not 0 % | Proposed | spec §5.1, rule 4 |
| EARS | Easy Approach to Requirements Syntax — writing a requirement by a pattern: condition → "the system shall" → response; five patterns and their combination | Course | SRC-06 pp. 11, 27; doc 08 |
| EARS patterns | Ubiquitous ("The system shall …"), event-driven ("When …"), unwanted behaviour ("If …, then …"), state-driven ("While …"), optional ("Where …"), complex (a combination) | Course | SRC-06 p. 11 |
| Acceptance criterion (AC) | A verifiable case with exact initial data, one action and a measurable result in the form Given / When / Then; refines an EARS requirement or an FR | Course | SRC-06 p. 10; spec §15.1; doc 09 |
| Reference model of the rules | An executable model of the business rules (`reference_model.py`) that checks the consistency of the rules of the spec; its result is not acceptance of an implementation | Proposed | D-26; doc 09 §1 |
| AI metric (AIM) | An indicator of the quality of the AI component on a labelled set (top-k accuracy, refusals, invalid responses, time); it is not a KPI of the business process | Proposed | spec §18.1; doc 10 |
| Outcome of an AI evaluation case | Exactly one of: V — a valid response, A — an explicit refusal, I — an invalid response, T — a time-out or unavailability | Proposed | spec §18.1 |
| Fallback ranking | A deterministic ranking of candidates by the frequency of confirmed defects (FR-22); used without AI and serves as the baseline for comparison with the AI (AI-16) | Proposed | spec §16, §18 |
| Suspension of diagnosis | A managed product state "Diagnosis suspended" with a mandatory reason, when the cause of the failure is not established and work cannot continue now; in it a test attempt, a finding and a recommendation are rejected (BR-23) | Proposed | FR-42; D-35 |
| Corrective action | A registered installation of a replacement item or a correction of an assembly error; without it a repeat final test is not performed (BR-21) | Proposed | BR-21; D-35 |
| Internal item identifier | A unique identifier that the system assigns to every received component item, independently of the manufacturer's serial number | Proposed | FR-44; A-24 |
| Import duplicate | A spreadsheet row that describes an event already recorded in the system or loaded earlier (the event key matches); it is excluded from the reports and KPIs, with priority to the system record | Proposed | FR-45; BR-22; A-25 |
| Context flow (CF) | A data flow between the system as a single process and one external entity in one direction; the basis of balancing the level-1 DFD | Course (DFD); the notation is proposed | doc 03 §8.5; D-42 |
| DFD balancing | The rule: the external flows of a decomposition match the flows of the higher-level process; the mapping to IDEF0 arrows is not balancing | Course | doc 03 §8.5, §8.6 |
| Architecture responsibility area (ARCH) | A preliminary group of FRs to which the requirements are traced before the architecture is chosen; it does not set technologies | Proposed | spec §22.1; D-41 |

## Terms of TASK 05 (event time, repeat test, AI evaluation, gates, plan)

| Term | Definition | Origin | Source |
|---|---|---|---|
| Event time (occurred_at) | The moment the event happened in the workshop (assembly completed, test attempt performed, defect confirmed); by it the event is assigned to the period of a report and a KPI | Proposed | BR-24; spec §14.1; A-27; D-49 |
| Quality mark of the event time | "Confirmed" (entered or explicitly confirmed by the user; full date and time in an import row), "incomplete" (an import row with a date only), "estimated" (an estimated date with a mark and a reason); incomplete and estimated times are not included in KPI durations | Proposed | BR-24; spec §12.2; A-27 (TASK 06 FINAL-01) |
| Registration time (recorded_at) | The moment the event is recorded in the system; kept for the audit and to detect late records; it does not affect the report period | Proposed | BR-24; NFR-05 |
| Late record | An event registered after the end of the day (MSK) on which it happened; it is counted in the period of the event and shown in the report as a separate list | Proposed | BR-24; RPT-01; AC-43 |
| Justification for a repeat test (ENT-23) | A registered reason for a new final-test attempt of one of four kinds: installation of a working part, correction of an assembly error, a corrected error of the test bench or of the method, an allowed repeat after an inconclusive result; attempt No. ≥ 2 refers to the justification | Proposed (not established by the case) | BR-21; FR-46; A-26; OQ-28; D-50 |
| The "AI + fallback" loop (AIM-11) | What the inspector actually sees: the AI recommendation if it is valid, otherwise the deterministic fallback ranking; the accuracy of the loop is compared with the fallback on the same cases | Proposed | AI-16; spec §18.1; D-47 |
| Headroom | The share of cases in which the fallback ranking is wrong: h = 1 − fallback accuracy; if the headroom is small, requiring a fixed gain ("+10 p.p.") makes no sense | Proposed | AI-16 (G5); doc 10 §4.4 |
| Relative error reduction (RER) | (fallback errors − loop errors) / fallback errors on the same cases | Proposed | AI-16 (G5) |
| McNemar's test | A statistical test for comparing two methods on the same cases: it uses only the discordant cases (one is right, the other is wrong) | Proposed (a standard statistical method) | AI-16 (G5); D-47 |
| Gate metric / diagnostic metric | A gate metric has a threshold and takes part in the decision to enable the AI (AI-16, G1–G5); a diagnostic metric explains the result without a threshold; a monitoring metric is tracked in operation | Proposed | spec §18.1; D-47 |
| Role of the evidence (role for EARS) | What an AC proves for an EARS requirement: direct (the trigger and all postconditions of the response), boundary / regression (an extreme value, a repetition, an invariant), complementary (a branch of the FR without the trigger) | Proposed | spec §15.1; doc 08 §7; D-48 |
| Internal gate (Specify, Plan) | A check of the transition between SDD stages within the student's work: HG-01b (specification → plan), HG-02 (plan → tasks); approved by the student unless the teacher says otherwise | Course (SDD) / project decision | SRC-01 p. 1; OQ-21; D-51 |
| Official teacher review (TG-S1) | The teacher's review of the Stage 1 specification; only after it does Stage 2 start | Course | SRC-01 pp. 1–2; D-51 |
| Definition of Done (DoD) | A list of verifiable conditions under which a stage is considered technically ready; formal acceptance of the stage is a separate decision of the teacher | Proposed | plan.md §18 |
| Work package (WP) | A group of tasks with one goal, dependencies, a result, acceptance criteria, a role and an effort estimate; the proposed structure of the future tasks.md | Proposed | plan.md §16; D-53 |

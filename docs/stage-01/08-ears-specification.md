# 08. EARS specification of the key requirements

> English translation of the Russian original, which is kept locally (D-76). The teacher's patterns are given in English; IDs and meaning are unchanged.

| Field | Value |
|---|---|
| Version | 0.2-draft (2026-12-05, TASK 05: §7 — compound responses and the role of evidence, D-48). v0.1 — in commit `a34c26d` |
| Status | **Draft for HG-01b.** The direction of TASK 04 was accepted by the student for further work (2026-12-05); the corrected version was not approved by the student and not reviewed by the teacher |
| Canonical source | [`specs/001-stage-one/spec.md`](../../specs/001-stage-one/spec.md) §16.1. The table in §3 is a **copy**; if they differ, the specification is right (copying — `sync_requirements.py`, comparison — validator W1) |
| Basis | TR-06 (SRC-01 p. 1): EARS wording of the key requirements; patterns — SRC-06 p. 11, example of the complex pattern — SRC-06 p. 27; CP-03.R6 — EARS requirements are written after the FRs have been checked against the models |
| Acceptance criteria | [`09-acceptance-criteria.md`](09-acceptance-criteria.md) — AC-01 … AC-57 and AC-72 belong to EARS-01 … EARS-15; the role of each criterion (direct / boundary or regression / complementary) is in the column "Role for EARS" |

## 1. The teacher's conventions

The patterns are taken from lecture SRC-06 (p. 11) and checked against the text layer of the PDF:

| Pattern | Key construction (SRC-06 p. 11) | When to use |
|---|---|---|
| Ubiquitous | "The system shall <…>" | The property always applies, without a condition |
| Event-driven | "When <event>, the system shall …" | Response to a one-off event |
| Unwanted behavior | "If <failure>, then the system shall …" | Reaction to an error, a rule violation, unavailability |
| State-driven | "While <state>, the system shall …" | The behaviour applies all the time the object is in the state |
| Optional | "Where <feature>, the system shall …" | The behaviour exists only when the feature is enabled |
| Complex | A combination of conditions, for example "While a trip is active, when the user rejects an option, the system shall …" (SRC-06 p. 27) | A state and an event are needed at the same time |

**Writing rules adopted** (DESIGN_DECISION, D-38):
- The actor of a requirement is "the system"; the modal verb is "shall" (as in the patterns).
- One requirement — one condition and one response. Several actions in the response are allowed only if they are inseparable (for example, "reject and record the refusal" is one response to one violation).
- For unwanted behaviour the full form "If …, then the system shall …" (p. 11) is used. On p. 27 the teacher also uses a variant without "then"; the project chose one variant for consistency.
- For the optional pattern "Where" is used, as in the teacher's material.
- The names of statuses and reports are taken verbatim from the spec (§12.3, §14).

## 2. How the 15 requirements were selected

The EARS form is needed where **the exact reaction of the system to an event, a state or a failure** matters and where an error distorts the records. Therefore 15 of the 45 FRs of the TASK 04 version were selected (FR-46, added in TASK 05, was not selected for EARS: it is a branch of BR-21 and is checked by AC-73 and AC-74) by these criteria:
1. the FR was checked against the models (doc 05 §3) and has priority Must or is essential for the AI loop;
2. the FR sets a key step of the case (C-02 … C-17) or a key rule (BR);
3. the FR has an unambiguous trigger or condition from which a verifiable criterion follows;
4. together the requirements cover both production types, all steps of the product flow, reporting and all three sides of the AI loop (validation, degradation, human control).

| Topic of TASK 04 §5 | EARS | FR |
|---|---|---|
| Both production types, creation of separate products | EARS-01 | FR-31 |
| Reconciliation | EARS-02 | FR-04 |
| Incoming inspection | EARS-03 | FR-06 |
| Registration of the assembly | EARS-04 | FR-07 |
| Final testing | EARS-05 | FR-09 |
| Handling a negative test | EARS-06 | FR-10 |
| Confirmed defect | EARS-07 | FR-11 |
| Replacement check | EARS-08 | FR-33 |
| Uniqueness of the serial number | EARS-09 | FR-14 |
| Handover | EARS-10 | FR-16 |
| Completion of the warranty | EARS-11 | FR-17 |
| Mandatory reporting | EARS-12 | FR-23 |
| AI validation | EARS-13 | FR-20 |
| AI degradation | EARS-14 | FR-22 |
| Human control over the AI | EARS-15 | FR-19 |

**Not selected** (D-38). RPT-02 — the definition of a "defective computer" awaits the answer to OQ-01 (A-11); writing an EARS requirement on an unconfirmed rule would be premature. RPT-03 (FR-25), suspension of diagnosis and the list of unfinished products (FR-42, FR-43), the item identifier (FR-44), import reconciliation (FR-45), closing of a product (FR-36) and the other FRs stay in the FR form of spec §16 with ACS scenarios and criteria AC-58 … AC-71. This does not make them less mandatory: EARS is a way of writing, not a level of importance.

## 3. EARS requirements (copy of spec §16.1)

<!-- SYNC:EARS:BEGIN -->
| EARS | FR | Pattern | Trigger / condition | Normative text | BR | BP | Model element | Priority | AC | ARCH |
|---|---|---|---|---|---|---|---|---|---|---|
| EARS-01 | FR-31 | Event-driven | Registration of a PT-01 or PT-02 work order for N ≥ 1 computers | When the workshop foreman registers a work order (a sales order, PT-01, or a production job, PT-02) for N ≥ 1 computers, the system shall create N product records with unique internal identifiers, a reference to the work order and the status “Created — awaiting assembly”. | BR-05 | BP-01 | DGM-03: 3.2, 3.3 → 3.4; DGM-06: P1, F07 | Must | AC-01 … AC-04 | ARCH-01 |
| EARS-02 | FR-04 | Unwanted behaviour | Discrepancy found by the check | If the check of the work order, the transfer note and the components actually received finds a discrepancy in item type or quantity, then the system shall block the work order and record a discrepancy record. | BR-01, BR-02 | BP-01 | DGM-03: 3.6 → 3.7; DGM-06: P1, F05 | Must | AC-05 … AC-08 | ARCH-02 |
| EARS-03 | FR-06 | Event-driven | Negative incoming inspection result | When the inspector-tester records a negative incoming inspection result for a component item, the system shall record a confirmed defect of the “incoming inspection” stage with references to the item, the transfer note and the work order, without a reference to a product. | BR-04, BR-20 | BP-02 | DGM-03: 3.9 → 3.10; DGM-06: P2, F10, F12 | Must | AC-09 … AC-11 | ARCH-04 |
| EARS-04 | FR-07 | Event-driven | Completion of the primary assembly | When the assembler records the completion of the primary assembly of a product, the system shall create exactly one primary assembly record for the product with the assembler, the completion date and the items used. | BR-05, BR-19 | BP-03 | DGM-03: 3.14; DGM-06: P3, F17, F19 | Must | AC-12 … AC-14 | ARCH-03 |
| EARS-05 | FR-09 | Ubiquitous | — (always applies) | The system shall record each final test attempt of a product as a separate record with the sequence number of the attempt, the result, the test step, the result code, the inspector, the time of execution and the time of recording. | BR-16 | BP-04 | DGM-03: 3.15; DGM-04: 4.20; DGM-06: P4, F20, F27 | Must | AC-15 … AC-17 | ARCH-04 |
| EARS-06 | FR-10 | Event-driven | Negative final test attempt | When the inspector-tester records a negative final test attempt, the system shall put the product into the status “Under diagnosis” and block the assignment of a serial number to it, without creating a confirmed component defect. | BR-06, BR-16 | BP-04 | DGM-03: 3.15 → 3.16; DGM-04: initial node; DGM-06: P4, F23 | Must | AC-18 … AC-20 | ARCH-04 |
| EARS-07 | FR-11 | Unwanted behaviour | Registering a defect without a finding with evidence | If a user records a confirmed component defect of the “final inspection” stage without a diagnostic finding with the outcome “component defect confirmed” and evidence, then the system shall reject the operation. | BR-17 | BP-05 | DGM-04: 4.7 → 4.8 | Must | AC-21 … AC-24 | ARCH-05 |
| EARS-08 | FR-33 | Unwanted behaviour | The replacement item does not meet BR-08 | If a replacement item fails at least one of the conditions of BR-08 (received under a transfer note; the same item type or an analogue explicitly allowed by the specification; a positive incoming inspection; not assigned to another product), then the system shall reject its receipt under the replacement request and state the unmet condition. | BR-08 | BP-05 | DGM-04: 4.13 → 4.14; DGM-06: P4, F24, F29 | Must | AC-25 … AC-30 | ARCH-05 |
| EARS-09 | FR-14 | Unwanted behaviour | The number is already assigned | If the serial number being assigned to a product is already assigned to this or another product, then the system shall reject the assignment and record the refusal in the audit log. | BR-07 | BP-06 | DGM-03: 3.17 (loop “Number already exists?”); DGM-06: P5, F33 | Must | AC-31 … AC-33 | ARCH-06 |
| EARS-10 | FR-16 | Event-driven | Registration of a handover | When the workshop foreman records the handover of a product with an assigned serial number to a manager of the department named in the work order, the system shall put the product into the status “Handed over — awaiting warranty card”. | BR-10, BR-18 | BP-07 | DGM-03: 3.19, 3.20 → 3.21; DGM-06: P5, F31, F34 | Must | AC-34 … AC-37 | ARCH-06 |
| EARS-11 | FR-17 | State-driven | The product is not in the status “Handed over — awaiting warranty card” | While a product is not in the status “Handed over — awaiting warranty card”, the system shall reject issuing a warranty card for this product. | BR-11, BR-18 | BP-08 | DGM-03: 3.21 → 3.22 | Must | AC-38 … AC-40 | ARCH-06 |
| EARS-12 | FR-23 | Ubiquitous | — (always applies) | The system shall count in the report “Number of computers assembled per period” each product whose primary assembly was completed in the selected period by event time exactly once. | BR-14, BR-19, BR-22 | BP-09 | DGM-05: UC-14; DGM-06: P6, F41, F44 | Must | AC-41 … AC-45 | ARCH-07 |
| EARS-13 | FR-20 | Unwanted behaviour | Invalid AI response | If the response of the AI component does not conform to the response schema, contains a candidate that is not part of the product's composition or a reference to non-existent data, then the system shall reject the recommendation, not show it to the inspector and record the refusal in the log. | BR-13 | BP-05 | DGM-04: 4.1 → decision “Response received in time and passed validation?” → 4.3 | Should | AC-46 … AC-50 | ARCH-10 |
| EARS-14 | FR-22 | Unwanted behaviour | AI unavailable, timeout or response rejected | If the AI component is unavailable, has not responded within the set time (NFR-11) or its response was rejected by validation, then the system shall show the inspector a deterministic fallback ranking of candidates. | BR-13 | BP-05 | DGM-04: 4.3, 4.4 | Must | AC-51 … AC-53, AC-72 | ARCH-10, ARCH-04 |
| EARS-15 | FR-19 | Optional | The AI component is enabled | Where the AI component is enabled, the system shall, at the inspector's request, produce for a product in the status “Under diagnosis” a draft recommendation that does not change the recorded data. | BR-13, BR-17 | BP-05 | DGM-04: 4.1, 4.2; DGM-05: UC-07 «extend» UC-06 | Should | AC-54 … AC-57 | ARCH-10 |
<!-- SYNC:EARS:END -->

## 4. Why this pattern was chosen

| EARS | Pattern | Justification |
|---|---|---|
| EARS-01 | Event-driven | Products are created once, at the moment the work order is registered — this is an event |
| EARS-02 | Unwanted behaviour | A discrepancy is a violation of the expected course; the response is a protective blocking |
| EARS-03 | Event-driven | A negative result of incoming inspection is a normal event of the process (C-05), not a system failure |
| EARS-04 | Event-driven | Completion of the assembly is a one-off event; "exactly one record" defines the response |
| EARS-05 | Ubiquitous | Every attempt is always registered, without conditions; this is a property of the test log |
| EARS-06 | Event-driven | A negative attempt is an event; the response is a status change without creating a defect (BR-16) |
| EARS-07 | Unwanted behaviour | An attempt to register a defect without evidence violates rule BR-17 |
| EARS-08 | Unwanted behaviour | An inadmissible replacement item violates BR-08; the response names the unmet condition |
| EARS-09 | Unwanted behaviour | A number collision violates uniqueness; the normal assignment is described by FR-14 |
| EARS-10 | Event-driven | The handover is an event; the response is the status "Handed over — awaiting warranty card", not "Completed" |
| EARS-11 | State-driven | The prohibition applies all the time the product has not been handed over: it is a property of a state, not of one event |
| EARS-12 | Ubiquitous | The counting rule applies every time a report is produced; the period is set by the user, but the rule does not depend on it |
| EARS-13 | Unwanted behaviour | An invalid AI response is a failure of a component external to the core |
| EARS-14 | Unwanted behaviour | Unavailability and time-out of the AI are failures; the response is a deterministic fallback |
| EARS-15 | Optional | A recommendation exists only when the AI component is enabled (AI-01); without it the process is complete |

**The complex pattern was not used.** None of the selected requirements needs a combination of a state and an event. A candidate — "while diagnosis is suspended, when the inspector registers a finding, the system shall reject the operation" (BR-23) — is a rule of FR-42, which was not selected for EARS (§2); inventing a requirement for the sake of a pattern is not allowed (CP-01).

**Distribution.** Ubiquitous — 2; event-driven — 5; unwanted behaviour — 6; state-driven — 1; optional — 1; complex — 0. The validator (E3) counts the patterns by the keyword at the start of the text.

## 5. FR and EARS requirement — what is the difference

| | FR (spec §16) | EARS requirement (spec §16.1) |
|---|---|---|
| Question | What the system must do (a function, an operation on an object of record) | On which event, state or failure, and how exactly, the system must react |
| Model | CR / OR: operation type, object e, performer u, BP (SRC-04 pp. 27–29) | Pattern: condition → "the system shall" → one response (SRC-06 p. 11) |
| Example | FR-14 "The system shall assign a unique serial number to a product only when the last final test attempt is positive" | EARS-09 "If the serial number being assigned … is already assigned …, then the system shall reject the assignment …" |
| Verification | ACS scenarios (Given / When / Then) | AC criteria with exact data (doc 09) |

An EARS requirement does not replace an FR: it refines **one** side of the FR — the one where the reaction matters. Therefore every EARS requirement has exactly one source FR, and one FR may have several EARS requirements (in this version — at most one).

## 6. Check of atomicity and completeness

| Check | How it was done | Result |
|---|---|---|
| Exactly 15 EARS requirements, numbers without gaps | Validator E1 | see `validation/TASK-04-review-package.md` §7 |
| The text starts with the keyword of its pattern | Validator E3 | same place |
| One "the system shall" in the text | Validator E3 | same place |
| The source FR exists, exactly one | Validator E2 | same place |
| BR, BP, model element, priority, AC, ARCH are given | Validator E4 | same place |
| Every EARS requirement has ≥ 1 direct AC; a Must requirement also has ≥ 1 boundary or regression AC (rule of TASK 05, D-48; before TASK 05 — "positive and negative or boundary") | Validator E5 | `validation/TASK-05-review-package.md` §10 |
| Meaning: the response does not contradict model DGM-03 / DGM-04 and the BR rules | Manual comparison by the agent with the models; the executable model of the rules (Q1 … Q14) reproduces the AC | The manual part is **not checked by the student** |

## 7. Compound responses and the role of evidence (TASK 05, REV-03)

**What was corrected.** In TASK 04 the coverage rule required a "positive" criterion for every Must requirement. For the "Unwanted behaviour" pattern this is wrong: the requirement describes the reaction to an inadmissible input, and **the correct rejection of an inadmissible input is itself direct evidence** that the requirement is met. A normal-path criterion (the input is admissible, the trigger does not occur) checks the parent FR, not the EARS requirement. Therefore the type of a criterion (positive / negative / boundary) and its role for EARS are different fields (D-48).

| Role for EARS | What it checks | Example |
|---|---|---|
| Direct | The trigger or condition of the EARS requirement and **all** postconditions of the response | AC-31: number N1 already belongs to P1, an attempt to assign N1 to product P2 → refusal with a reference to BR-07, P2 has no number, the refusal is in the audit log |
| Boundary / regression | The same trigger at an extreme value or on repetition; the invariant is not broken | AC-33: repeated assignment of N1 to the same P1 → refusal, P1 has one number, the refusal is in the log |
| Complementary | Another branch of the parent FR where the EARS trigger does not occur | AC-32: the number is free, the last attempt is positive → the number is assigned (a branch of FR-14, not EARS-09) |

**Coverage rule (check E5).** Every EARS requirement has ≥ 1 direct criterion; every Must requirement also has ≥ 1 boundary or regression criterion. The coverage table is in [`09`](09-acceptance-criteria.md) §4 (generated).

**Compound responses.** Atomicity (one "the system shall") does not forbid a response of several actions if they are parts of **one** result and lose their meaning separately. Then the direct criterion checks all the postconditions at once:

| EARS | Actions of the response | Why they are inseparable | Direct AC that checks all postconditions |
|---|---|---|---|
| EARS-02 | Block the work order and register a discrepancy record | Blocking without a record does not explain the reason to the foreman; a record without blocking does not stop assembly from an incomplete set | AC-05, AC-06 |
| EARS-06 | Move the product to "Under diagnosis", block the number assignment, do not create a component defect | This is one state "failed the test, cause not established" (BR-06, BR-16); without any of the three postconditions the product either gets a number or gets a false defect | AC-18 |
| EARS-09 | Reject the assignment and record the refusal in the audit log | A refusal without a record does not allow an attempt to duplicate a number to be investigated (NFR-05) | AC-31, AC-33 |
| EARS-13 | Reject the recommendation, do not show it to the inspector, record the refusal | A rejected but shown response misleads the inspector; without a record AIM-03 cannot be calculated | AC-47, AC-48 |

**EARS-14 and AC-72.** EARS-14 describes the switch to the deterministic fallback ranking when the AI is unavailable, times out or its response is rejected. The direct criteria are AC-51 (the AI is unavailable) and AC-53 (the response is rejected by validation), the boundary one is AC-52 (a response after 15.5 s with a limit of 15 s — a time-out at the boundary of NFR-11). AC-72 (the AI is available and answered validly — the fallback does not replace the AI response) checks the branch of FR-22 / FR-20 where the trigger of EARS-14 does not occur, so it is **complementary**. It is kept: it shows that the fallback path does not trigger falsely.

**Why there are still exactly 15 EARS requirements.** The correction concerns the evidence, not the requirements: no EARS requirement was split or added (TASK 05 §2 REV-03).

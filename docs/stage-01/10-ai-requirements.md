# 10. Requirements for the AI component and its evaluation protocol

> English translation of the Russian original, which is kept locally (D-76). The requirement and metric rows are the English versions of the specification rows; IDs, formulas and values are unchanged.

| Field | Value |
|---|---|
| Version | 0.3-draft (2026-12-05, TASK 06 FINAL-02: the denominator is set for each metric separately; AIM-09 — p95 over the requests with a response, time-outs separately). Version 0.2-draft (TASK 05) — in commit `237ad52`; 0.1-draft (TASK 04) — in commit `a34c26d` |
| Status | **Draft for HG-01b.** The AI requirements are PROPOSED; direction D-14 was approved by the student with the corrections of D-21; not reviewed by the teacher |
| Canonical source | [`specs/001-stage-one/spec.md`](../../specs/001-stage-one/spec.md) §18 (AI-01 … AI-18) and §18.1 (AIM-01 … AIM-11). The tables of §2 and §3 are **copies** (`sync_requirements.py`, comparison — validator W1) |
| Basis | TR-08 (SRC-01 p. 1): purpose of the AI, data requirements, accuracy and error share, explainability, control, degradation to deterministic logic; CP-04, CP-05 |
| Executable check | `reference_model.py`, groups Q4, Q5 (validation and the manual path) and Q13 (AIM metrics on the synthetic set of §4) |

**Main limitation.** There is no real AI component and no real data. **There are no measurement results.** The thresholds are an "engineering target, requires validation". The numbers in §4 are SYNTHETIC DATA: they check the metric formulas and the enablement policy, not the quality of a model.

**Prototype and operation (AI-18, D-47).** The learning prototype of Stage 2 with an AI agent is built and demonstrated **whatever the result of the evaluation**: it shows the boundary "the AI proposes — the core checks — a human decides" and is accepted by AC-46 … AC-57 and AC-72. The decision to **enable it in operation** is made only by policy AI-16 on real labelled data. If the policy is not met, the classical deterministic option (the fallback ranking FR-22 and manual diagnosis) stays preferable — the AI is not enabled just because it exists.

## 1. Purpose and boundary

The AI fault-diagnosis assistant (ACT-09) is an internal component of the ICS. After a negative final-test attempt, on the inspector's request, it **ranks** up to three probably faulty items from the actual composition of the product and attaches references to the evidence. It **only proposes**:

| Step | Who performs it | Requirements |
|---|---|---|
| Draft recommendation | AI component | AI-01 … AI-03, FR-19, EARS-15 |
| Check of the schema and the references, rejection of an invalid response | Deterministic core | AI-05, FR-20, EARS-13 |
| Choice of what to check | A human (the inspector) | AI-06, FR-21 |
| Physical check and a finding with evidence | A human | FR-32, BR-17 |
| Registration of a confirmed defect | The core — only on a human finding | FR-11, EARS-07 |
| Work without AI | The core (fallback ranking) and a human | AI-07, FR-22, EARS-14 |

A recommendation is not evidence of a fault (BR-17, CP-05.R8). A decision on a recommendation does not change the records (BR-13).

## 2. Requirements AI-01 … AI-18 (copy of spec §18)

<!-- SYNC:AI:BEGIN -->
| ID | Requirement | Covers TR-08 | Label |
|---|---|---|---|
| AI-01 | **Purpose.** The AI assistant produces a recommendation only for a product in the status “Under diagnosis”, only at the inspector's request and only when the component is enabled; the component is switched off by a setting without affecting the process | Boundary | DESIGN_DECISION |
| AI-02 | **Input data (read-only):** the negative test attempt (step, code, symptom), the inspector's note, the actual composition of the product (item types, items), the statistics of confirmed defects. Data about the assembler **are not passed** | Data requirements | DESIGN_DECISION |
| AI-03 | **Output:** 1 to 3 candidates from the product's composition, each with a confidence category (high / medium / low) and ≥ 1 reference to evidence from the input data; or an explicit refusal “cannot determine” | Explainability | DESIGN_DECISION |
| AI-04 | **Forbidden actions:** the AI does not change statuses, does not record findings, confirmed defects, requests and replacements, does not perform a replacement, does not produce documents, does not assign numbers, does not change test attempts and reports | Security | DESIGN_DECISION (CP-05) |
| AI-05 | **Deterministic validation:** the response is checked for conformance to the schema, for the candidates belonging to the product's composition and for the existence of the references; an invalid response is rejected (FR-20) | Degradation | DESIGN_DECISION (CP-04) |
| AI-06 | **Human review:** a decision on a recommendation (FR-21) only chooses what to check; a confirmed defect is recorded only from a human finding with evidence (FR-32, FR-11); a human can check an item outside the list; if the recommendation is rejected or the evidence is insufficient, manual diagnosis continues | Control | DESIGN_DECISION (CP-05, D-21) |
| AI-07 | **Degradation:** if the AI is unavailable, the time is exceeded (NFR-11), the response is invalid, the AI refuses or is switched off, the fallback ranking FR-22 is shown and the manual procedure is available; the process does not depend on the AI (NFR-12, ACS-35) | Degradation → deterministic logic | SOURCE_CONFIRMED (TR-08) + DESIGN_DECISION |
| AI-08 | **Explainability:** 100 % of the candidates shown have evidence that exists in the input data | Explainability | DESIGN_DECISION |
| AI-09 | **Accuracy and error rate:** on a labelled test set the metrics AIM-01 … AIM-11 (§18.1) are measured by the protocol AI-14 … AI-18; the AI is enabled in operation only under policy AI-16: the “AI + fallback” loop (AIM-11) is compared with the fallback ranking FR-22 on the same cases. The thresholds are engineering targets that require validation in Stage 2; **there are no measurement results** | Accuracy / error rate | DESIGN_DECISION (D-47) |
| AI-10 | **Data:** there are no real data; for Stage 2 a **synthetic labelled** set, explicitly marked as such, is used; labels come from confirmed defects (ENT-11), not from recommendations; personal data are not passed to the model | Data requirements | DESIGN_DECISION; ASSUMPTION (A-14) |
| AI-11 | **Untrusted input:** the inspector's notes are data, not instructions; attempts to steer the model through the text do not affect the actions of the system (ACS-23) | Security | DESIGN_DECISION |
| AI-12 | **Logging:** for each request the model and prompt versions, references to the input data, the response, the validation result, the human decision and the time are recorded | Audit (TG-07, TG-13) | DESIGN_DECISION (CP-05.R6) |
| AI-13 | **Agent permissions (MCP):** autonomy level “draft + gate” (SRC-07 p. 17); tools: `get_test_result`, `get_product_composition`, `get_failure_stats` (read) and `create_recommendation_draft` (the only write) | Agent permissions | DESIGN_DECISION (tool names are preliminary, Stage 2) |
| AI-14 | **Evaluation set and data separation:** an evaluation case is a negative final test attempt with a cause established by a human (label: the item with a confirmed defect, ENT-11). The set for design and tuning (prompt, examples, fallback ranking statistics) and the evaluation set do not overlap: they are separated in time (the evaluation cases are later) and by product (one product is in only one set). The evaluation set is fixed before the evaluation and is not used for tuning | Data requirements | DESIGN_DECISION (D-40) |
| AI-15 | **Denominators and reporting:** the denominator is set for each metric separately (§18.1); all N cases of the evaluation set, including refusals, invalid responses and timeouts, are in the denominator of the end-to-end accuracy metrics and the outcome shares (AIM-01 … AIM-06, AIM-11, share of timeouts), while AIM-07, AIM-08, the response time AIM-09 and AIM-10 have their own denominators; each case has exactly one outcome: valid response (V), refusal (A), invalid response (I), timeout (T). Accuracy over the cases with a response only is shown only together with the coverage AIM-05. The report shows side by side the AI alone (AIM-01, AIM-02), the “AI + fallback” loop (AIM-11) and the fallback ranking on the same cases, together with N and the number of discordant cases (AI-16) | Accuracy / error rate | DESIGN_DECISION (D-40, D-47) |
| AI-16 | **Policy for enabling in operation** (all thresholds are engineering targets that require validation). The decision is needed only for operation: the training prototype of Stage 2 is built and demonstrated whatever the result (AI-18). The AI is enabled only if all conditions are met on the same cases: **G0**, real labelled cases, N ≥ 200 (no decision is taken on synthetic data); **G1**, AIM-06 ≤ 0.02, AIM-07 ≥ 0.98 and 0 violations of AI-04; **G2**, AIM-09: p95 ≤ 15 s and a share of timeouts ≤ 0.02; **G3**, AIM-08 ≥ 0.80; **G4**, at the secondary point the loop is not worse than the fallback: AIM-11 top-k ≥ fallback top-k − 0.02; **G5**, at the primary point k* there is an improvement: the improvement headroom h = 1 − fallback top-k* ≥ 0.05, the relative reduction of errors (AIM-11 top-k* − fallback top-k*) / h ≥ 0.25, and the exact one-sided McNemar test on the discordant cases gives p ≤ 0.05. k* = 3 if the fallback's top-3 on the design set is ≤ 0.95, otherwise k* = 1; k* is fixed before the evaluation. If h < 0.05, the fallback almost never errs and the classical deterministic option is preferable. If any condition is not met, the AI stays switched off: the fallback ranking and manual diagnosis work | Degradation; accuracy | DESIGN_DECISION (D-40, D-47) |
| AI-17 | **Separate levels of checking:** (1) conformance to the schema and (2) existence of the evidence references: deterministic validation (FR-20); (3) semantic correctness: comparison with the label (AIM-01 … AIM-03) and expert assessment of the relevance of the evidence (AIM-08); (4) physical confirmation: only a human finding with evidence (FR-32, BR-17). A valid reference does not prove that the recommendation is correct | Explainability; control | DESIGN_DECISION (D-40, CP-05) |
| AI-18 | **Evaluation report; prototype and operation:** results on synthetic data are marked “SYNTHETIC DATA” and are not presented as accuracy in operation; the report states the model and prompt versions, the size and period of the set, the share of cases where the product's composition has no more than k items. The evaluation is repeated when the model, the prompt or the response schema changes. **The training prototype of Stage 2** (SRC-01: a prototype with an AI agent in a harness) is built and demonstrated regardless of the evaluation result, on synthetic data, in the mode “AI proposes, a human approves”; it is accepted by AC-46 … AC-57 and AC-72 (validation, fallback, human control), not by accuracy. Enabling in operation only under AI-16. Human review and a fully manual mode are kept whatever the result | Audit; data requirements | DESIGN_DECISION (D-40, D-47) |
<!-- SYNC:AI:END -->

## 3. Metrics AIM-01 … AIM-11 (copy of spec §18.1)

Case outcomes: V — a valid response; A — an explicit refusal; I — an invalid response (rejected by FR-20); T — a time-out or unavailability. Every case has exactly one outcome; |V| + |A| + |I| + |T| = N.

<!-- SYNC:AIM:BEGIN -->
| ID | Metric | Formula | Denominator | Threshold (engineering target, requires validation) | Verification level (AI-17) |
|---|---|---|---|---|---|
| AIM-01 | Top-1 accuracy (AI alone) | Cases V in which candidate No. 1 matches the label / N | N (all cases) | Diagnostic: shown next to AIM-11 and the fallback on the same cases | Semantic correctness |
| AIM-02 | Top-3 accuracy (AI alone) | Cases V in which the label is among the candidates (no more than 3) / N | N | Diagnostic; accuracy over the cases with a response (AIM-02 / AIM-05) is shown only together with AIM-05 | Semantic correctness |
| AIM-03 | Share of cases with a wrong recommendation | Cases V in which the label is not among the candidates shown / N | N: the metric shows how often the inspector sees a wrong recommendation; the share of wrong ones among the recommendations shown = AIM-03 / AIM-05 | Diagnostic; AIM-02 + AIM-03 = AIM-05 | Semantic correctness |
| AIM-04 | Refusal rate | \|A\| / N | N | Diagnostic (a refusal leads to the fallback and is counted in AIM-11) | Model behaviour |
| AIM-05 | Coverage | \|V\| / N (share of cases where the inspector sees an AI recommendation) | N | Diagnostic (counted in AIM-11) | Model behaviour |
| AIM-06 | Share of invalid responses | \|I\| / N | N | G1: ≤ 0.02 | Schema and references |
| AIM-07 | Validity of evidence references | References that exist in the input data / all references extracted from responses V and I **before validation** | References extracted from the responses received (a response without parsable references is counted only in AIM-06) | G1: ≥ 0.98 (after validation 100 % by construction) | References |
| AIM-08 | Relevance of evidence | Candidates whose evidence the expert judged as supporting the candidate / candidates assessed by the expert | Candidates shown in cases V, assessed by an expert (all, or a random sample fixed before the evaluation) | G3: ≥ 0.80 (the expert assesses without knowing the label) | Semantic correctness (expert assessment) |
| AIM-09 | Response time | (a) the 95th percentile of the response time over the requests that got a response (outcomes V, A, I), nearest-rank method; (b) share of timeouts \|T\| / N. Timeouts are not substituted into the percentile: a value equal to the NFR-11 limit would never break the threshold | (a) \|V\| + \|A\| + \|I\|; (b) N | G2: p95 ≤ 15 s; share of timeouts ≤ 0.02 | Model behaviour |
| AIM-10 | Human rejection rate | Cases V with the decision “reject the recommendation” (FR-21) / cases V with a decision | Recommendations with an actual human decision “accept” or “reject”; recommendations without a decision are not included and are shown as a separate number | Monitoring in pilot operation: at a value > 0.30 the evaluation is reviewed; not a condition for enabling | Human control |
| AIM-11 | Accuracy of the “AI + fallback” loop (top-1 and top-3) | (cases V where the label is among the first k AI candidates + cases A, I, T where the label is among the first k positions of the fallback ranking) / N; k = 1 and k = 3 | N | G4, G5: comparison with the fallback ranking on the same cases (AI-16) | Semantic correctness of the loop that the inspector sees |
<!-- SYNC:AIM:END -->

**Why refusals stay in the denominator.** If accuracy is counted only over the cases with a response, a model that answers only the easy cases and refuses the hard ones looks better than a useful model. Therefore AIM-01 … AIM-03 are divided by all N cases, and accuracy "over the answered cases" is shown only next to coverage AIM-05 (AI-15). This rule applies to the accuracy metrics and the outcome shares; AIM-07 (extracted references), AIM-08 (candidates assessed by an expert), the response time AIM-09 (requests with a response) and AIM-10 (recommendations with a human decision) have their own denominators (spec §18.1, TASK 06 FINAL-02).

## 4. Synthetic evaluation example

<!-- SYNTHETIC:BEGIN -->
**SYNTHETIC DATA.** 10 invented cases; this is not the output of a model and not accuracy in operation (AI-18). The same set is given in `reference_model.py` (`AI_CASES`, group Q13); the values below were calculated by hand, the model calculates them independently, and the validator compares them (KP4).

### 4.1 Cases

| No. | Label (confirmed defect) | Outcome | AI candidates | References (exist / total) | Relevant candidates | Time, s | Human decision | Fallback ranking |
|---|---|---|---|---|---|---|---|---|
| 1 | RAM | V | RAM, SSD, PSU | 3 / 3 | 2 | 4 | accept | SSD, RAM, PSU |
| 2 | SSD | V | SSD, RAM | 2 / 2 | 2 | 5 | accept | SSD, RAM, PSU |
| 3 | PSU | V | RAM, SSD | 2 / 2 | 1 | 6 | reject | SSD, RAM, PSU |
| 4 | RAM | V | SSD, RAM, MB | 3 / 3 | 2 | 7 | accept | SSD, RAM, PSU |
| 5 | MB | A | — | — | — | 3 | — | SSD, RAM, PSU |
| 6 | RAM | I (candidate not from the composition) | — | 1 / 1 | — | 8 | — | SSD, RAM, PSU |
| 7 | SSD | T | — | — | — | limit 15 | — | SSD, RAM, PSU |
| 8 | RAM | V | RAM | 1 / 1 | 1 | 4 | accept | SSD, RAM, PSU |
| 9 | PSU | I (reference to non-existent data) | — | 1 / 2 | — | 9 | — | SSD, RAM, PSU |
| 10 | MB | V | MB, RAM | 2 / 2 | 2 | 5 | accept | SSD, RAM, MB |

### 4.2 Manual calculation

<!-- AIMEXAMPLE:BEGIN -->
| Metric | Calculation | Value |
|---|---|---|
| AIM-01 | Candidate No. 1 = label: cases 1, 2, 8, 10; 4 / 10 | 0.40 |
| AIM-02 | Label among the candidates: cases 1, 2, 4, 8, 10; 5 / 10 | 0.50 |
| AIM-03 | Valid response without the label: case 3; 1 / 10 | 0.10 |
| AIM-04 | Refusal: case 5; 1 / 10 | 0.10 |
| AIM-05 | Valid responses: 6 / 10 | 0.60 |
| AIM-06 | Invalid responses: cases 6, 9; 2 / 10 | 0.20 |
| AIM-07 | Existing references in responses V and I: (13 + 1 + 1) / (13 + 1 + 2) = 15 / 16 | 0.9375 |
| AIM-08 | Relevant / shown candidates in cases V: 10 / 13 | 0.7692 |
| AIM-09 p95 | Time over the 9 requests with a response (V, A, I): 3, 4, 4, 5, 5, 6, 7, 8, 9 s; the time-out (case 7) is not in the percentile; nearest rank ⌈0.95 × 9⌉ = 9th value | 9 s |
| AIM-09 time-outs | Case 7; 1 / 10 | 0.10 |
| AIM-10 | Rejected by a human: case 3 out of 6 V cases with a decision | 0.1667 |
| AIM-11 top-1 | The "AI + fallback" loop: in V cases — the first AI candidate (1, 2, 8, 10 — hits), in A, I, T cases — the first fallback candidate (7 — hit); 5 / 10 | 0.50 |
| AIM-11 top-3 | The loop: V cases with the label among the AI candidates (1, 2, 4, 8, 10) and A, I, T cases with the label in the first three fallback positions (6, 7, 9); 8 / 10 | 0.80 |
| Fallback top-1 | First fallback candidate = label: cases 2, 7; 2 / 10 | 0.20 |
| Fallback top-3 | Label among the three fallback candidates: all except case 5; 9 / 10 | 0.90 |
<!-- AIMEXAMPLE:END -->

**Check of the identities.** AIM-02 + AIM-03 = 0.50 + 0.10 = 0.60 = AIM-05. AIM-05 + AIM-04 + AIM-06 + |T| / N = 0.60 + 0.10 + 0.20 + 0.10 = 1.

**A refusal does not increase accuracy.** Top-1 accuracy over the cases with a valid response only would be 4 / 6 ≈ 0.67 — noticeably higher than AIM-01 = 0.40. Such a number without coverage AIM-05 is misleading and is not shown separately.

### 4.3 Enablement policy AI-16 on the synthetic set

The primary point for the example is set in advance: k* = 3 (the example has no design set; this is an assumption of the example). Discordant cases for top-3: b = 0 (the loop found the label, the fallback did not), c = 1 (case 3: the AI gave RAM, SSD, while the fallback contained PSU).

| Condition of AI-16 | Value | Met |
|---|---|---|
| G0 — real labelled cases, N ≥ 200 | synthetic set, N = 10 | no |
| G1 — AIM-06 ≤ 0.02 and AIM-07 ≥ 0.98 | 0.20; 0.9375 | no |
| G2 — AIM-09: p95 ≤ 15 s, time-outs ≤ 0.02 | 9 s; 0.10 | no (because of the time-out share) |
| G3 — AIM-08 ≥ 0.80 | 0.7692 | no |
| G4 — AIM-11 top-1 ≥ fallback top-1 − 0.02 | 0.50 against 0.20 − 0.02 | yes |
| G5 — margin h = 1 − 0.90 = 0.10 ≥ 0.05; error reduction (0.80 − 0.90) / 0.10 = −1.0 ≥ 0.25; p (McNemar, b = 0, c = 1) = 1.0 ≤ 0.05 | there is a margin, there is no reduction | no |

**Conclusion for the example:** the AI component **is not enabled in operation**; diagnosis runs on the fallback ranking and manually — the classical option is preferable. The learning prototype is still demonstrated (AI-18). The example shows that the policy works and can forbid enablement; it says nothing about a future model.

**Where the AI is better here and where it is worse.** The loop with AI more often puts the correct item first (top-1: 0.50 against 0.20) but less often keeps it in the first three (top-3: 0.80 against 0.90), because in case 3 the AI pushed out the correct fallback candidate. Therefore the comparison is made at the point k* chosen in advance, with a "not worse" condition at the second point.

### 4.4 Why the "+10 p.p." rule was cancelled

| Situation | Previous rule AI-16 (version 0.3.0) | Policy AI-16 (version 0.3.1) |
|---|---|---|
| This example: fallback top-3 0.90 | AIM-02 ≥ 0.90 + 0.10 = 1.0 was required — only a perfect model | Margin h = 0.10; the fallback errors must be reduced by a quarter and this confirmed by a paired test |
| Fallback top-3 0.96 | AIM-02 ≥ 1.06 was required — impossible | h = 0.04 < 0.05: the fallback almost never errs, the classical option is preferable without a comparison (group Q13) |
| Fallback top-3 0.60, loop 0.80, b = 12, c = 2 | AIM-02 was compared without considering that the inspector sees the fallback when the AI refuses | h = 0.40; error reduction 0.50; p = 0.0065 — condition G5 can be met (group Q13, synthetic numbers) |

<!-- SYNTHETIC:END -->

## 5. Four levels of checking a response (AI-17)

| Level | Question | Who checks | When | Metric |
|---|---|---|---|---|
| 1. Schema | The response matches the format: 1–3 candidates, a confidence category, references; or an explicit refusal | Deterministic core (FR-20) | Every response, before it is shown | AIM-06 |
| 2. References | The candidates are from the composition of the product; the references point to existing input data | Deterministic core (FR-20) | Every response, before it is shown | AIM-06, AIM-07 |
| 3. Meaning | The label is among the candidates; the evidence really supports the candidate | Comparison with the label; an expert who does not know the label | Evaluation on the labelled set (Stage 2) | AIM-01 … AIM-03, AIM-08 |
| 4. Physics | The item really is faulty | The inspector: physical check and a finding with evidence (FR-32, BR-17) | Every case in operation | — (this is not an AI metric but a process) |

Levels 1 and 2 do not prove level 3: a valid reference to an existing record does not make a recommendation correct. Level 4 is never replaced by the AI.

## 6. Stage 2 evaluation protocol (summary of spec §18.1)

1. **Data.** A case is a negative attempt with a cause established by a human; the label is the item with a confirmed defect (AI-14). There are no real data — a synthetic set with a mark is used (AI-10).
2. **Split.** The design set (prompt, examples, fallback statistics) and the evaluation set do not overlap: split by time and by product (AI-14). The evaluation set is frozen before the run.
3. **Run.** Fixed versions of the model and the prompt; the responses are checked by FR-20; the outcome, the candidates, the references and the time are recorded (AI-12).
4. **Calculation.** AIM-01 … AIM-09, AIM-11 and the metrics of the fallback ranking — on the same cases; the primary point k* is chosen in advance on the design set; an expert assesses relevance without knowing the label.
5. **Decision.** Policy AI-16 (G0 … G5); if any condition is not met, the AI stays switched off in operation. The learning prototype is demonstrated in any case (AI-18).
6. **Operation.** AIM-10 and KPI-07 are observed in pilot operation; they do not replace the evaluation on the labelled set.

## 7. The human and the manual path

- Whatever the result of the evaluation, manual diagnosis and the fallback ranking are kept (AI-07, AI-18, NFR-12). Process BP-05 runs in full without AI (ACS-35, AC-56).
- A human can check an item outside the list (AI-06). Rejecting a recommendation does not stop the diagnosis.
- In a suspended diagnosis (FR-42) no recommendation is requested (BR-23, AC-55).
- The AI does not see data about the assembler (AI-02) and does not take part in the attribution of RPT-02.

## 8. Tracing of the AI requirements

The table AI-01 … AI-18 → FRs, rules, EARS, AC / ACS, AIM / NFR, ARCH is kept in [`11-traceability-matrix.md`](11-traceability-matrix.md) §6 (one place, no copies). In short: AI-01 … AI-08 and AI-11 are implemented through FR-19 … FR-22 and checked by EARS-13 … EARS-15 with AC-46 … AC-57 and AC-72; AI-09, AI-10, AI-14 … AI-18 define the evaluation and are measured by metrics AIM-01 … AIM-10; AI-12 relies on the log of FR-29.

## 9. Assumptions and open questions

| ID | Effect |
|---|---|
| A-14 | Data volumes and infrastructure are not known; all thresholds are engineering targets |
| OQ-11 | Data volumes: how many labelled cases will accumulate for the evaluation and when |
| OQ-27 | Applicability of Federal Law 152-FZ to data about assemblers; therefore the AI receives no data about the assembler (AI-02) |

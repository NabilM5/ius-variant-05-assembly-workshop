# 15. Stage 3 readiness: verified inputs for the feasibility study

> **Status: PRELIMINARY (TASK 09C).** TG-S1 has not been passed. Inputs for Stage 3, not a Stage 3 result.

| Field | Value |
|---|---|
| Version | 0.2, 2026-12-12 (final review of Stage 2: deadlines, report template, lecture of 2026-12-07). Previous: 0.1, 2026-12-11 (TASK 09C) |
| Purpose | Collects what Stages 1 and 2 give to Stage 3, and names what is missing. **It contains no estimate of cost, time or benefit.** |
| Authorisation | **Stage 3 is not authorised.** SRC-01 p. 1: “moving to the next stage is possible only after passing the human gate (the teacher's check)”. TG-S1 is SUBMITTED without a recorded answer. The Stage 2 gate (demonstration and defence) has not taken place. Work stops at this document until a teacher approval or a written permission for parallel work is recorded in `logs/human-gates.md` |
| Deadline | Smart LMS, read 2026-12-11: Stage 3 is due **2026-12-17 00:00 MSK** (= end of Wed 2026-12-16); the consolidated assignment 2026-12-17 23:59. Stage 2 is due 2026-12-15 00:00 and its defence has not taken place (`docs/sources/source-register.md` §4.11) |
| Report | Stage 3 is written in the layout of the student's submitted Stage 1 report (D-126): start from `docs/templates/report-template.en.md` and follow `docs/templates/report-format-specification.md` §6 |
| Labels | **M** measured in this project · **S** stated in a course source · **D** design decision · **A** assumption · **?** unknown, must be collected |

## 1. Readiness at a glance

| # | Topic of Stage 3 (SRC-01 pp. 2–3) | What exists | What is missing | State |
|---|---|---|---|---|
| 1 | Resource estimates | Scope: 46 FR, 17 NFR, 14 components, 43 relations, 7 screens (§2) | Roles, rates, working hours | Partly ready |
| 2 | Schedule | Work breakdown by component; order of dependencies (§2) | Team size, available hours, start date | Partly ready |
| 3 | Method and metrics of business effectiveness | KPI-01 … KPI-09 with formulas, checked on synthetic data | Baseline: no measurement of the workshop exists (OQ-11) | Method ready, values missing |
| 4 | Extended TCO | Cost items and formulas (§3) | All prices | Structure ready |
| 5 | Local hardware and infrastructure | Configuration that was used; measured speed (§4) | Purchase price, power draw, electricity price, service life | Partly ready |
| 6 | Cost of human validation | List of human gates (§3) | Minutes per gate, number of cases, rates | Structure ready |
| 7 | Monitoring and maintenance | Stored data of every request; triggers for a new evaluation (§5) | Effort per month | Partly ready |
| 8 | Classical or AI-native development | Both variants of one fragment exist; log of the agent's work and errors (§6) | Hours of the student; a comparable classical project | Partly ready |
| 9 | SLI and SLO | SLIs with measured values (§4) | SLO decisions | Ready for a decision |
| 10 | Cost of one diagnostic operation | Time and tokens per request (§4), formula (§3) | Prices and case volume | Structure ready |
| 11 | Degradation of the model | Fallback tested for each kind of failure (§5) | Real data to detect drift | Ready for the prototype |
| 12 | Risk map, NIST AI RMF | Threat model, 14 threats, measured weaknesses (§7) | Text of the NIST AI RMF as a source | Draft input ready |
| 13 | Productivity paradox, DORA | Observations from this project (§6) | The DORA report as a source | Observations ready |

## 2. Size of the system

| Input | Value | Label | Source |
|---|---|---|---|
| Functional / non-functional requirements | 46 / 17 | D | `specs/001-stage-one/spec.md` |
| EARS requirements / acceptance criteria | 15 / 74 | D | same |
| Functional components | 14 (12 core, 2 AI) | D | doc 05 |
| Relations / views / triggers | 43 / 3 / 32 | M | `schemas/logical-model.sql` |
| Screens | 7, of which 5 in the prototype | M | doc 11 |
| Lines of Python of the prototype | about 3,000, of which about 1,650 in the AI part | M | `src/aw_ics/` |
| Lines of the runtime tests | about 2,100 | M | `tests/runtime/` |

How to use it: the prototype covers one fragment of one process. Its size is **not** a basis for a linear extrapolation to the whole system. Stage 3 should estimate by component (FC-01 … FC-14) with a stated method, for example a three-point estimate, and mark every value as an assumption.

Dependencies that fix the order of work: master data and access rights (FC-10, FC-11) → orders, inspection and assembly (FC-01 … FC-04) → testing and defects (FC-05 … FC-07) → numbering, handover, warranty (FC-08) → reports (FC-09). The AI part (FC-12 … FC-14) can be left out without loss of function.

## 3. Cost structure without prices

**Cost items.** Those marked * are named by the assignment as new items of the TCO.

| Item | Classical system | Addition of the AI | Known now |
|---|---|---|---|
| Development | Yes | Harness, MCP server, checks, evaluation set | Size only (§2) |
| Server and backups | Yes | — | Not sized: the infrastructure of the company is unknown (OQ-10) |
| Model calls or licences* | — | Paid API: 0, not used. Local models with open weights | **M:** 0 paid calls |
| Computer for the model* | — | One computer with a graphics card | Configuration only (§4) |
| Harness: isolation, logs, monitoring* | — | Containers, storage of contexts and tool calls | Design |
| Human validation* | Physical check and confirmation exist without the AI too | Reading the proposal; review of the agent log; labelling of cases | Number of steps only |
| Re-evaluation and monitoring* | — | After every change of model, prompt or contract | Rule AI-14 … AI-18 |

> **Zero paid API charges are not zero cost.** Hardware, electricity, administration and the time of people are costs. None of them has been measured.

**Formulas for Stage 3.** They use quantities that must be collected, not invented.

- Cost of one AI request = (purchase price ÷ service life in requests) + (energy per request × electricity price) + (minutes of the inspector for reading the proposal × rate) + share of monitoring and re-evaluation.
- Cost of one diagnosis with the fallback = minutes of the inspector × rate. The calculation itself takes a few milliseconds.
- Benefit of the AI per case = (checks avoided × minutes per check × rate). **At present this is zero or unknown:** no measurement shows fewer checks (doc 13 §12).

**Human gates to be costed.** Request (H-A), decision on the proposal (H-B), physical check with evidence (H-C), confirmation (H-D), review of the log (H-E). H-C and H-D are needed in the classical variant as well.

## 4. Measured operation of the prototype: candidates for SLI

The values come from doc 13 §12 and `validation/evidence/task09c/summary-task09c.json`. They describe **this** hardware and 22 synthetic cases.

| Candidate SLI | Final version, 0.6B | Final version, 1.7B | Fallback alone | Label |
|---|---|---|---|---|
| Share of requests with a usable list | 22/22 | 22/22 | 66/66 | M |
| Share of requests answered by the AI in time | 18/18 asked | 18/18 asked | — | M |
| Share of AI answers rejected by the checks | 0/18 | 0/18 | — | M |
| Share of correct first proposals (quality of the agent) | 6/12 asked, part at fault | 6/12 asked, part at fault | 30/48 | M, synthetic |
| Response time, median / p95 | 7.8 / 8.5 s | 13.3 / 14.8 s | < 0.01 s | M |
| Time spent on the application computer per request | about 4 s | about 4 s | — | M, TASK 09 and 09B |
| Tokens per model call, prompt / answer | 706 / 40 | 706 / 41 | — | M |
| Requests not asked because of command-like text | 4/22 | 4/22 | — | M, depends on the test set |
| Transport failures | 0 in the final run; 1 in 132 in TASK 09B, plus two closed tunnels | same | — | M |
| Audit chain intact, two logs equal | Yes, all requests | Yes, all requests | Yes | M |
| Paid API charges | 0 | 0 | 0 | M |

An SLO needs a decision. NFR-11 gives 15 seconds as an engineering target. The 1.7B model has almost no reserve on this hardware: in TASK 09B it missed the limit in 22 of 66 requests.

**Hardware used (M).** Application: the student's computer. Model: a second computer with Windows 10, an Intel Core i3-6006U, 8 GB of memory and a GeForce 920MX with 2 GB. The 0.6B model fits into the graphics memory completely, the 1.7B model to about one half. The remaining values needed for the cost (price, power draw, age) were **not** recorded.

## 5. Monitoring, maintenance and degradation

| Question | Input | Label |
|---|---|---|
| What can be observed today? | Outcome, reason, versions, duration, tool calls, hash of the context, human decision for every request; comparison of two independent logs | M |
| What is missing for operation? | Alerts, a metrics store, a dashboard of the SLIs, energy measurement | ? |
| What happens when the model fails? | Timeout, invalid answer, refusal, unreachable server, AI switched off, AI withheld: the fallback is shown in each case (tested) | M |
| When must the model be evaluated again? | Change of model, prompt, contract or response schema (AI-18) | D |
| How would drift be seen? | Share of rejected proposals (AIM-10) and of wrong lists (AIM-03) over time. This needs real labelled cases | ? |
| When may the AI be switched on in operation? | Policy AI-16: at least 200 real labelled cases and six conditions. The prototype allows the AI only in the demonstration profile | D |

## 6. Classical or AI-native development

| Input | Value | Label |
|---|---|---|
| Work log of the AI agent | `logs/ai-activity-log.md`: sessions 1 … 21, 2026-12-04 … 2026-12-12 | M |
| Recorded mistakes of the agent | `logs/ai-errors-and-limitations.md`: E-01 … E-100 | M |
| Review cycles | Each task ended with a review of the student; corrections are logged | M |
| Hours of the student | **Not recorded** | ? |
| The same system built without an agent | Does not exist; any comparison is an estimate | ? |

**Warning for the comparison (productivity paradox).** SRC-01 p. 3 requires the reservation “growth of activity ≠ growth of results, DORA”. This project shows why: the agent produced many documents and tests quickly, but more than 90 recorded mistakes had to be found and corrected, several documents had to be shortened for the report, and the AI fragment itself did not beat a simple rule. The number of files, lines or tests must therefore not be used as a measure of benefit. The DORA report itself is not among the course files; it has to be found, read and cited before it is quoted.

## 7. Input for the risk map (NIST AI RMF)

The four functions are named in SRC-01 p. 3. The framework itself is not among the course files and has to be added as a source. The assignment of the rows to functions is a first proposal.

| Function | Input from Stages 1 and 2 | Open |
|---|---|---|
| Govern | Constitution, human gates, rule “the AI proposes”, policy AI-16, decision log | Owner of the AI component in the company |
| Map | Purpose and limits of the fragment; 14 threats; data contract without people and free text | Real users and volumes |
| Measure | AIM metrics, conditions A … E, targeted security cases | Real cases; assessment by an expert (AIM-08); behaviour of inspectors (AIM-10) |
| Manage | Fallback, switch-off, demonstration lock, isolation, re-evaluation after changes | Plan for incidents; firewall rule for the relay |

Risks with evidence from the measurements: a command in free text is followed by the model (closed for the note and the symptom); a consistent but wrong proposal passes all checks; the larger model often needs longer than 15 seconds; a person may trust the proposal too much (not measured).

## 8. To be collected before Stage 3 starts

1. **Approval:** the teacher's answer on Stage 1 and the result of the Stage 2 defence, or a written permission to work in parallel.
2. **From the teacher or as marked assumptions:** production volume, number of failed tests, working hours, rates (OQ-11), existing infrastructure (OQ-10).
3. **From the student:** own hours per stage; price, age and power draw of the model computer, if they are to be used.
4. **Sources to be added:** NIST AI RMF, DORA report, one source for the estimation method, one for electricity prices and rates. Each is checked before it is cited.
5. **Lecture of 2026-12-07 on the economics of IT and AI projects (SRC-24).** Only the recording exists in the course folder. Its automatic transcript names TCO over five years, ROI, unit economics, the choice between a paid API, an own graphics card and a rented one, cost per request in tokens, an empirical estimate from public cases where data are missing, and at least one risk. The teacher mentions templates and examples of an economic justification attached to the lecture; **they are not in the course folder** and must be obtained before Stage 3 relies on them.
6. **Decision:** whether Stage 3 calculates one scenario with assumptions or a range.

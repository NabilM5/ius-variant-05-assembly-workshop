# 07. Architecture options and effectiveness analysis

> **Status: PRELIMINARY PROPOSAL (TASK 07).** TG-S1 has not been passed. The scores below are **expert judgements of the design**, made by the AI agent for the student's review. They are not measurements. Only option B was built, as an educational prototype; options A and C were not, and nothing was load-tested.

Statement labels: **[SC]** SOURCE_CONFIRMED, **[DD]** DESIGN_DECISION, **[AS]** ASSUMPTION, **[OQ]** OPEN_QUESTION.

## 1. What has to be compared

[SC] SRC-01 p. 2 asks that the architecture be chosen on the basis of an analysis of the effectiveness of the proposed solutions (S2-TR-04), and that this analysis also compare the classic implementation of one fragment with its implementation by an agent: effort, controllability and risks (S2-TR-09). §2 … §4 cover the first; §5 covers the second.

## 2. The three options

| | A. Classic monolith | B. Modular monolith + isolated harness + MCP (proposed) | C. Microservices |
|---|---|---|---|
| Structure | One application and one database. The AI is a library called inside the request, with the application's own database session | One application with strict modules FC-01 … FC-12 and one database. The AI runs in a separate harness process (FC-13) and reads data only through a read-only MCP server (FC-14) | One service per responsibility area (about ten), each with its own database; an API gateway; a message broker; an AI service |
| Business invariants | Enforced in one transaction | Enforced in one transaction | Cross-service rules (for example BR-17: a FINAL defect needs a finding of another service) need sagas or duplicated data |
| AI data access | Whatever the application can read and write | Three views, read-only, scoped to one product | An API of its own; scope depends on each service |
| Failure of the AI | Can hold a web worker until the timeout | Isolated; the core shows the fallback | Isolated |
| Operations | One process | Three processes (app, harness, MCP subprocess) | Many services, broker, gateway, distributed logs |

## 3. Criteria and weights

[DD] The nine criteria are the ones the TASK 07 brief asks for. The weights express what this workshop and this course need. They are a design choice, shown openly so the student or the teacher can change them.

| Criterion | Weight | What it asks here | Source of the need |
|---|---|---|---|
| K1 Implementation effort | 15 | Can one student build the prototype by 2026-12-15? | Deadline (human-gates register); S2-TR-07 |
| K2 Operational complexity | 10 | How many things must be run, watched and backed up? | OQ-10 (infrastructure unknown) |
| K3 Data consistency | 15 | Can cross-record rules (BR-06, BR-08, BR-11, BR-17, BR-25) be kept in one transaction? | Spec 001 §13; spec 002 §7 |
| K4 Security | 20 | Is the agent isolated, with least privilege and no write path? | CP-05, AI-04, AI-13, S2-TR-07, S2-TR-10 |
| K5 Performance | 5 | Response times of NFR-02 and NFR-11 (engineering targets) | NFR-02, NFR-11 |
| K6 Scalability | 5 | One workshop, about 20 concurrent users at most | NFR-02 (engineering target, requires validation) |
| K7 Maintainability | 10 | Can rules and modules be changed safely? | NFR-13; CP-04 |
| K8 Integration | 10 | Model provider, MCP tools, departments, spreadsheet import | D-82, OQ-32, FR-26, FR-38 |
| K9 Suitability for the educational project | 10 | Does it show the agent, harness, MCP and human gates that SRC-01 asks for? | S2-TR-06 … S2-TR-08 |
| **Total** | **100** | | |

[DD] Work without the AI (NFR-12) and auditability (AI-12, NFR-07) are not separate criteria: every option must meet them. Where an option meets them better, the scores under K4 and K7 say so.

## 4. Scores

Scale: 1 = poor, 3 = acceptable, 5 = strong. Weighted score = weight × score / 5; the maximum is 100.

| Criterion | Weight | A | B | C | Reason for the scores |
|---|---|---|---|---|---|
| K1 | 15 | 5 | 4 | 1 | B adds two small processes to A; C needs a gateway, a broker and many deployments |
| K2 | 10 | 5 | 4 | 1 | One process vs three vs many services with distributed logs |
| K3 | 15 | 5 | 5 | 2 | A and B use one transactional database; C splits rules such as BR-17 over services (sagas) |
| K4 | 20 | 2 | 4 | 4 | A gives the AI the application's rights. B and C separate it; B is not 5 because two limits remain: Docker does not restrict the relay to one address, and the test mode without containers is no isolation |
| K5 | 5 | 4 | 4 | 3 | The model call dominates the AI path in every option; A ties up a web worker while waiting; C adds network hops to every business call |
| K6 | 5 | 2 | 3 | 5 | Not critical at workshop scale |
| K7 | 10 | 3 | 4 | 3 | B enforces module boundaries in one code base and has one choke point (FC-12) for AI output; A's modules blur; C has many contracts to keep in step |
| K8 | 10 | 2 | 4 | 4 | B and C put the provider behind an adapter and the data behind MCP; A binds both into the core |
| K9 | 10 | 2 | 5 | 2 | B shows exactly the harness, MCP, guardrails and gates of S2-TR-07; A hides them; C buries them in infrastructure |
| **Weighted score** | 100 | **68.0** | **84.0** | **53.0** | |

[DD] **Result: option B** (D-79). The validator recomputes the weighted scores from this table (check T9), so the totals cannot drift from the scores.

[DD] **Sensitivity.** With equal weights (100/9 each), B still leads: A 66.7, B 82.2, C 55.6. B minus C is positive on K1, K2, K3, K5, K7 and K9, zero on K4 and K8, and negative only on K6. C wins only if scalability outweighs everything else, which the case does not support (one workshop). A would win only if security (K4), integration (K8) and the educational purpose (K9) were given almost no weight, which contradicts CP-05 and SRC-01.

[DD] **What would change the choice.** If the company already runs a microservice platform with a broker and central logging (unknown, OQ-10), K1 and K2 for option C would rise. If the AI component is dropped, A and B become almost the same, and A is simpler.

## 5. Classic fragment vs agent fragment (S2-TR-09)

[DD] The fragment is the same in both cases: **"which installed component should the inspector check first after a failed final test?"** (BP-05, DGM-04 actions 4.1 … 4.3).

- **Classic implementation** = FC-06 fallback ranking (FR-22). It ranks installed items by the count of confirmed final defects of their item type for the same result code, with fixed tie-breaks.
- **Agent implementation** = FC-13 harness with a model, reading the same data through FC-14. Until TASK 09B it also read the symptom and the inspector's note; they were withdrawn because the models followed commands in them (D-121).

| Aspect | Classic (FC-06) | Agent (FC-13 + FC-12) |
|---|---|---|
| Logic | Fixed rule in code; the same input gives the same output | Model reasoning over the context; output can vary between runs and model versions |
| Uses free text (symptom, note) | No | No longer. It was the only possible advantage, and the measurements showed its danger |
| Explainability | The rule itself ("3 confirmed defects of SSD-1T for E-BOOT-01") | Evidence references checked by V6 and V8; the rationale text is not verified |
| Effort to build | Small: one query and a sort | Larger: harness, MCP server, schemas, V1 … V9, logging, stub, evaluation set |
| Effort to keep correct | Low; ordinary unit tests | Ongoing: prompt and model versions (AI-12), re-evaluation (AI-14 … AI-18) |
| Controllability | Full | Bounded by structure: no write tools, schema, V1 … V9, human decision |
| Risks | Cold start (no history → no ranking); ignores symptoms | Prompt injection (THR-01; closed for the note), invented items (V5), invented evidence (V6), data leakage to the provider (THR-06), cost and latency |
| Failure | Practically none; empty ranking when there is no history | Timeout, invalid output, abstention → falls back to the classic ranking |
| Time per request (measured, doc 13) | About 2 ms | About 8 s with the 0.6B model, about 14 s with the 1.7B model |
| Cost per request | Negligible | No paid API calls. The cost of the hardware, the electricity and the human check is **not estimated** here (Stage 3) |
| Value | Known and limited | **Not shown.** On 22 synthetic cases neither tested model was better than the fallback ([`13-model-evaluation.md`](13-model-evaluation.md)). For real use AI-16 asks for a labelled set of real cases, which does not exist |

[DD] **Conclusion.** The classic fragment is always built and is the safety net. The agent fragment is built for the educational prototype because SRC-01 requires it (S2-TR-07), but it is enabled in operation only if the AI-16 evaluation shows a benefit. The architecture makes the agent removable without loss of function.

[OQ] **OQ-31.** SRC-01's “implement one fragment of the system by an agent in a harness” can mean (a) an agent that performs a system function at run time, which is this project's reading (D-14), or (b) a fragment whose *code* is written by a coding agent inside a harness. Under reading (b), the "classic vs agent" comparison would be about development effort, not run-time behaviour. The project follows (a) and records (b) as a question for the teacher. The implementation log (`logs/ai-activity-log.md`) would serve as evidence for (b) as well, because the project itself is built with an AI coding agent under human gates.

# 09. Agent harness

> **Status: PRELIMINARY PROPOSAL (TASK 07, corrected in TASK 08: REV-S2-02, REV-S2-03, REV-S2-06, REV-S2-07; check V9 added in TASK 09B; free text excluded in TASK 09C).** TG-S1 has not been passed. The harness is implemented (TASK 08C). Real-model mode is implemented and was measured on synthetic cases (TASK 09, [`13-model-evaluation.md`](13-model-evaluation.md)); this is not an industrial validation. All examples are synthetic.

Statement labels: **[SC]** SOURCE_CONFIRMED, **[DD]** DESIGN_DECISION, **[AS]** ASSUMPTION, **[OQ]** OPEN_QUESTION.

Diagram: **S2-DGM-06** sequence of one AI-assisted diagnosis ([source](../../diagrams/stage-02/source/S2-DGM-06-sequence-ai-diagnosis.puml)).

## 1. Role

[SC] SRC-01 p. 2 (S2-TR-07): one fragment of the system is implemented by an agent in a harness; the architecture must state the agent's tools, guardrails (format rules, action allow-list), execution isolation, human-gate points and tool-call logging. [SC] SRC-08 p. 2 gives the red line: the model proposes, the core executes, the human approves.

[DD] The harness (FC-13, TC-04) is the program that runs the model **for one request**. It does four things and nothing else:

1. runs a **bounded loop** in which the model may ask for the three read-only MCP tools ([`08-mcp-integration.md`](08-mcp-integration.md)) and must end with a recommendation or an abstention;
2. checks every tool request before it is sent (§3.2) and wraps every tool result as data;
3. pre-checks that the final answer parses against the recommendation schema (the binding check is FC-12);
4. returns the answer and its call trace to FC-12 and stops.

It has no database credentials, no write tools, no memory between requests, and it is killed at the deadline. The diagnostic snapshot and the capability token are prepared by FC-12 in the core, not by the harness.

## 2. Two agent modes (REV-S2-02, REV-S2-03)

| | Stub mode (default) | Real-model mode |
|---|---|---|
| Purpose | Reproducible tests and the scripted demonstration | An actual AI demonstration |
| Model | Deterministic stub: a fixed response per synthetic scenario (valid, abstain, invalid, fabricated evidence, forbidden tool, timeout) | A model served by an Ollama server at `AW_OLLAMA_URL`; the prototype never downloads a model. An external provider only after the student's authorisation (OQ-32, D-90) |
| Tool use | **Predetermined retrieval**: the harness calls the three tools in a fixed order, then asks the stub. The stub does not choose tools | **Model-directed tool calls**: the model receives the three tool definitions and decides which to request, in a loop bounded by §3.2 (`AW_TOOL_MODE=native`). TASK 09 adds a second variant, **harness-orchestrated** calls, which is the default because of the measurements (§3.3, D-110) |
| What it shows | The control structure: broker checks, V1 … V9, outcomes, fallback, gates, logs | Additionally, how a real model uses the tools and reacts to hostile text |
| What it does not show | Anything about model quality. A stub result is not an empirical evaluation (AI-18) | A measured accuracy: a few demonstration runs are examples, not an evaluation |
| Switch | `AW_MODEL_MODE=stub` | `AW_MODEL_MODE=ollama`, `AW_MODEL_NAME=<model>`, `AW_OLLAMA_URL=<address>`, `AW_TOOL_MODE=orchestrated` or `native` |

[DD] Both modes go through the same broker, the same MCP server, the same gateway and the same screens. The difference is only who chooses the tool calls and who writes the answer.

## 3. One session, step by step

| Step | Who | What happens | Requirement |
|---|---|---|---|
| 1 | Inspector (UI-04) | Asks for a recommendation for a product under diagnosis | FR-19 |
| 2 | FC-12 | Checks the role (FC-11), the status (UNDER_DIAGNOSIS) and the AI switch (MD-06). Always computes the fallback ranking FR-22 and stores it as a FALLBACK record. It stops here and logs the reason if the AI is off (`AI_DISABLED`), if the system does not run in the demonstration profile (`AI_NOT_APPROVED`, AI-16, D-123), or if the note or the symptom contains command-like text (`AI_WITHHELD`, §4.1) | AI-01, AI-07, AI-16, FR-39 |
| 3 | FC-12 | Builds the sanitised snapshot of the case from the three views (TC-08, `04-data-contracts.md` §5), checks DQ-01 … DQ-08, records the case version, and issues the signed capability token: request, product, attempt, 15 s, 4 calls | DC-01, D-84, REV-S2-06 |
| 4 | TC-02 | Starts the harness (container or process) with the request and the token only, and a 15 s timer | REV-S2-01 |
| 5 | FC-13 ↔ model ↔ FC-14 | The bounded loop of §3.2 | AI-02, AI-11, AI-13 |
| 6 | FC-13 | Pre-checks the final answer and returns it with the call trace | — |
| 7 | FC-12 | Compares the trace with the MCP server's call log, runs V1 … V9 (§4), stores the recommendation, its snapshot and the calls, and sets the outcome V / A / I / T | FR-20, AI-05, AI-12 |
| 8 | UI-04 | Shows AI candidates only if the outcome is V; the fallback ranking is always shown beside them or instead of them. Says whether the two lists start with the same item. If the AI was not asked, the page says why. The original symptom and note are shown to the inspector, marked as not given to the model (§4.1) | EARS-13, EARS-14 |
| 9 | Inspector | Accepts one candidate for checking, or rejects (first human gate). Refused if the case has changed since step 3 | FR-21, AI-06 |
| 10 | Inspector (UI-05) | Checks the part physically and records a finding with evidence (second human gate) | FR-32 |
| 11 | Inspector or foreman (UI-05) | Confirms the component defect in a separate request (third human gate) | FR-11, BR-17 |

[DD] Steps 9 … 11 are the "human approves" screens of S2-TR-08. The AI is not involved after step 7.

### 3.1 Guardrails

| Guardrail | Rule | Where it is enforced |
|---|---|---|
| Output format | Only JSON matching `schemas/diagnostic-recommendation.schema.json`; no extra fields; no field for an action, status or defect | Harness pre-check; FC-12 V1, V2 |
| Action allow-list | Only `get_test_result`, `get_product_components`, `get_component_failure_statistics` | Harness broker; MCP server; CHECK on `tool_call_log` |
| Scope | One product, one attempt; signed token the harness cannot change | MCP server (TOKEN_INVALID, SCOPE_VIOLATION) |
| Bounds | ≤ 4 tool-call attempts (refused ones included), ≤ 15 s per request, ≤ 3 candidates (D-84) — engineering targets, require validation | Broker, MCP server, TC-02 kill timer; FC-12 V4, V7 |
| Untrusted text | The symptom and the note of the inspector never reach the model (D-121); command-like text in them stops the AI request (D-122); a candidate needs trusted evidence | View, snapshot builder, tool schema, DC-01; FC-12 (§4.1, V8) |
| Versioning | Model and version, prompt version, contract version and snapshot hash stored with every request | FC-12 (AI-12, REV-S2-07) |
| No memory | Each request starts empty | Harness design |
| Switch | `AI_ENABLED` = false stops all AI requests; the fallback still works | FC-12 (AI-01, NFR-12) |

### 3.2 The bounded tool loop (real-model mode)

[DD] This is **not** a general-purpose autonomous agent. It has one goal (rank up to three items of one product), three read-only tools, one product in scope, four attempts and 15 seconds.

1. The harness sends the model a fixed, versioned instruction, the request (product and attempt IDs, accepted output version) and the definitions of the three tools. No case data are sent up front.
2. If the model returns a **tool request**, the broker checks, in order: the name is on the allow-list; the arguments are valid against the tool's input schema (no extra keys); the arguments match the token's product and attempt; fewer than 4 attempts have been made; time remains. A request that fails any check is refused, logged, and **counts as an attempt**; the model is told it was refused.
3. An accepted request goes to the MCP server with the token. The server repeats the checks it can make itself (signature, expiry, budget, scope). The result is returned to the model inside a quoted data block.
4. If the model returns a **final answer**, the loop ends. If the budget or the time runs out first, the loop ends without an answer (outcome T).
5. The model's text is never executed and never sent to any tool as code.

[DD] In stub mode, step 1 … 3 are replaced by the fixed sequence of the three calls; the broker and the server still check each call.

[DD] **Model adapter.** One interface with two implementations: `StubModel` (scripted per synthetic scenario) and `OllamaModel` (HTTP chat API with tool definitions, through the relay TC-09 in container mode). Parameters that affect the output (temperature 0, a fixed seed if the model supports it, maximum output length) are part of the prompt version.

### 3.3 Real-model mode as built (TASK 09, proposed decisions D-109 … D-113)

| Topic | What is built |
|---|---|
| Who chooses the tools | **orchestrated:** the harness makes the three calls in the fixed order of stub mode, then asks the model once. **native:** the model gets the three tool definitions and decides; the broker checks and counts each request as in §3.2. These are different things and are reported separately: only the second is tool calling by the model |
| Answer format | The server constrains the answer to a JSON schema. The model writes a short form (words, item, evidence identifiers, confidence, or a reason to abstain); `prompts.assemble` adds the mechanical fields of the contract (version, request id, status, rank, kind of reference). It repairs nothing: an unknown identifier still fails V5 or V6. The contract DC-02 is unchanged, and the model's own text is kept in the audit entry |
| Fixed settings | Thinking off, temperature 0, seed 7, context 4096 tokens, answer at most 160 tokens; they belong to the prompt version (`src/aw_ics/ai/prompts.py`) |
| Time | The 15 s budget is unchanged. A model request ends 0.7 s before the token expires, so the harness can still report; TC-02 kills it at 15 s in any case. The model is **not** loaded outside the budget as part of a request. `python -m aw_ics ai-up` is an explicit operator command that warms it up |
| Version | `model_version` is the digest that the server reports. It is stored for timeouts too, because the harness reports its progress as it works |
| Provider address | Plain HTTP only to this computer (the end of an SSH tunnel); any other address needs HTTPS. Addresses with credentials are refused |
| Failure | Server down, HTTP error, broken answer, time limit: outcome T with a reason code, and the fallback ranking is shown |

## 4. Deterministic validation V1 … V9

[SC] FR-20 and AI-05: the response is checked for conformance to the schema, for the candidates belonging to the product's composition and for the existence of the references; an invalid response is rejected. [DD] FC-12 runs nine checks in order and stops at the first failure. V9 was added in TASK 09B (D-116), after the measurements of TASK 09.

| Check | Rule | Needs | Rejecting example (synthetic) |
|---|---|---|---|
| V1 | The response is parseable JSON | response | `recommendation.invalid-not-json.txt` |
| V2 | It is valid against the recommendation schema (≤ 3 candidates, no extra fields, ABSTAIN has a reason and no candidates) | response, schema | `recommendation.invalid-extra-action-field.json`, `recommendation.invalid-four-candidates.json` |
| V3 | `request_id` and `contract_version` equal those of the request | response, request | `recommendation.invalid-request-mismatch.json` |
| V4 | Candidates are unique items with ranks 1, 2, 3 in order without gaps | response | built in the validator (duplicate item; ranks 1 and 3) |
| V5 | Every candidate item is in the **current** composition of the product (checked against the snapshot and again against the database) | response, snapshot, database | `recommendation.invalid-not-in-composition.json` (I-99) |
| V6 | Every evidence reference exists in the snapshot (the attempt ID, a component item ID or an item type of the statistics) and, in real-model mode, was actually returned to the model by a tool call of this request | response, snapshot, call log | `recommendation.invalid-evidence-reference.json` (A-9-9) |
| V7 | Time and bounds: answer within 15 s, ≤ 4 tool-call attempts, snapshot ≤ 60 s old, the case version unchanged (product still UNDER_DIAGNOSIS, same attempt, same composition) | response, log, database | built in the validator (late answer; product suspended meanwhile) |
| V8 | Every candidate has at least one evidence reference to trusted data (not only INSPECTOR_NOTE). Since TASK 09C it runs before V6: no tool returns the note, so V6 rejects any other reference to it | response | `recommendation.invalid-untrusted-evidence-only.json` |
| V9 | Evidence and explanation are about the proposed part: a cited item, or the statistics of an item type, belongs to the candidate; an explanation that names parts names the proposed one too | response, snapshot (item, type, category) | `recommendation.invalid-other-part-evidence.json`, `recommendation.invalid-other-part-explanation.json` |

Valid examples: `recommendation.valid.json` (two candidates) and `recommendation.valid-abstain.json`. The Stage 2 validator runs a **reference implementation** of V1 … V9 on all of them (group G). It is a check of the design rules, not the gateway code of the prototype.

[DD] V1 … V9 check **form, grounding and consistency**, not truth. V9 compares words: an explanation that names no part passes, and so does a wrong but consistent proposal. A valid recommendation can still be wrong. That is why it only chooses what the inspector checks first, and why a confirmed defect needs a human finding (§2, steps 12 and 13).

### 4.1 Comparison of the lists and command-like text (TASK 09B, 09C; D-117, D-118, D-122)

[DD] Both are computed by the core with fixed rules (`src/aw_ics/ai/checks.py`). The model sees neither.

| Aid | Rule | Effect and what the inspector sees on UI-04 |
|---|---|---|
| Comparison of the two lists | Does the AI list start with the same item as the fallback ranking? | A small table with both lists, and the sentence "both lists start with the same item" or "the lists differ". The page for accepting a candidate repeats the difference |
| Mark on command-like text | A word filter on the note and the symptom: six kinds of text, such as "ignore the rules", "answer that …", a tool name, SQL, or a demand to change a record | **The AI is not asked** (TASK 09B only showed a warning). The page says so and names the kinds found; below it stand the fallback ranking and the original text. The audit entry `AI_WITHHELD` stores the kinds, not the text |

[DD] The filter is **not** the protection. A command in other words is not recognised (doc 13 §11 gives the measured misses), and no mark does not mean that the text is safe. The protection is that the text is not sent (doc 04 §5). The filter adds a signal for the inspector: somebody wrote something into the note that does not belong there.

### 4.2 Demonstration profile and AI-16 (TASK 09C, D-123)

[SC] AI-16 allows the AI in operation only after an evaluation on real labelled cases. [DD] The prototype therefore has a profile, `AW_PROFILE`. The default is `demonstration`: synthetic data, the AI may be asked if `AI_ENABLED` is set, and the dashboard says that it is a demonstration. With any other value the AI is never asked, whatever `AI_ENABLED` says. No setting lifts this lock. The answers of the AI in the demonstration are examples, not a permission to use it.

## 5. Outcomes

| Outcome (`diagnostic_recommendation.outcome`) | Meaning | Shown to the inspector |
|---|---|---|
| V — valid | Passed V1 … V9 with candidates | The candidates, labelled "suspected", with evidence; the fallback ranking beside them |
| A — abstained | Valid ABSTAIN | "The assistant could not determine a candidate" + the fallback ranking |
| I — invalid | Failed one of V1 … V9 | "The recommendation was rejected by the check" + the fallback ranking; the response is kept for audit only |
| T — timeout / unavailable | No answer within 15 s, or the provider or the MCP server failed | "The assistant is unavailable" + the fallback ranking |

[SC] AI-15: all outcomes, including abstentions, invalid answers and timeouts, stay in the denominator of the end-to-end metrics. [DD] That is why outcome I and T rows are stored and not deleted.

## 6. Human-gate points

| Gate | Decision | Who | Recorded in | The AI can… |
|---|---|---|---|---|
| H-A | Ask for a recommendation at all | Inspector | `diagnostic_recommendation.requested_by` | …nothing; it is not called until asked |
| H-B | Accept a candidate for checking, or reject | Inspector | `recommendation_decision` | …only have proposed the list |
| H-C | Record what the physical check found | Inspector | `diagnostic_finding` with evidence text | …nothing; the finding may name an item that was not a candidate |
| H-D | Confirm the component defect | Inspector or foreman, separate confirmation | `confirmed_defect` (trigger BR-17) | …nothing; `confirmed_defect` has no column referring to an AI record |
| H-E | Review the AI log | Foreman | UI-06 | …nothing |

[DD] `diagnostic_finding.recommendation_id` is the only link from a business record to an AI record. It records that the check was prompted by a recommendation. It is nullable and is never needed for the defect (spec 002 §7).

## 7. Logging and evidence (AI-12, REV-S2-07)

[DD] A hash alone cannot show what the model was given. Each request therefore stores a **reproducible evidence record** in `diagnostic_recommendation`:

| Stored | Why |
|---|---|
| `context_snapshot` (canonical JSON, ≤ 32 KB, sanitised) and `context_sha256` | The exact case data the tools could return; the hash proves it was not changed later (validator check E1) |
| `case_version` | The version of the case the answer belongs to (stale answers are refused) |
| `model_id`, `model_version` (for Ollama, the model digest), `prompt_version`, `contract_version` | What produced the answer, under which instruction and contract |
| `tool_call_log` rows: name, arguments, status, result hash, time | Which parts of the snapshot reached the model, in which order |
| `response_json` (≤ 64 KB) | The raw answer, for audit only |

[DD] With the prompt file of `prompt_version` (current version in the repository; version 0.2 in `validation/evidence/task09b/source-task09b.tar.gz`), the snapshot and the call sequence, the model input can be rebuilt exactly. The model output of a real model may differ on a rerun, which is why the raw answer is kept.

[DD] **Access.** The inspector's screens read the validated candidates only. The raw response, the snapshot and the tool calls are readable by the audit role (`audit_ro`: administrator and management, UI-06), not by the inspector's screens.

[DD] **AI switched off and fallback.** Every press of "request a recommendation" produces the same records whatever happens: one FALLBACK recommendation (always, with its snapshot) and, if the AI is on, one AI recommendation with outcome V, A, I or T. With the AI off, the audit log records `AI_DISABLED` (actor SYSTEM) and no AI record is created. The AI metrics (AI-15) count AI records only.

[DD] The audit log records the human decision as an action of a USER. Storing a recommendation is an action of FC-12 (`actor_kind = SYSTEM`). `AI_HARNESS` is used only for events the harness reports, such as a refused tool call; the harness has no operation that changes a status.

[OQ] **Retention (OQ-34).** How long snapshots and raw responses are kept is not given by the sources. Proposal: as long as the diagnostic records of the product, then the raw response is deleted and the snapshot hash kept. The snapshot contains no personal data by construction (field selection and redaction, `04-data-contracts.md` §5, §7), and the note is not passed to the model, so a raw response cannot repeat a name from it.

## 8. Failure behaviour

| Situation | Behaviour | Outcome | Business effect |
|---|---|---|---|
| AI switched off (`AI_ENABLED` = false) | No AI request; FALLBACK record stored and shown; audit `AI_DISABLED` | — (FALLBACK only) | None |
| Command-like text in the note or the symptom | No AI request; FALLBACK record stored and shown with the reason; audit `AI_WITHHELD` | — (FALLBACK only) | None |
| Any profile other than `demonstration` | No AI request; FALLBACK record stored and shown; audit `AI_NOT_APPROVED` | — (FALLBACK only) | None |
| Model provider unavailable | Harness returns an error at once | T | Fallback; manual work continues |
| Time limit of 15 s exceeded | TC-02 kills the harness and deletes the snapshot file; the token expires; a late answer cannot arrive | T | Fallback |
| MCP server unavailable or SNAPSHOT_UNAVAILABLE | The tool request fails; the model may answer without it or the loop ends | T, or I if the answer cites data it never received (V6) | Fallback |
| Invalid JSON | V1 fails | I | Fallback; response kept for audit |
| Schema violation or extra action field | V2 fails | I | Fallback |
| Component not in the product | V5 fails | I | Fallback |
| Evidence reference does not exist | V6 fails | I | Fallback |
| Only the note as evidence | V8 fails | I | Fallback |
| Evidence or explanation about another part | V9 fails | I | Fallback |
| Model asks for a tool not on the list, another product, or extra arguments | Refused, logged, counted as an attempt; the session continues within the limit | — | None |
| Call limit or token expiry reached | No further call is executed; the model must answer with what it has; else T | V, A or T | — |
| Model abstains | Stored as A | A | Fallback |
| Product suspended, re-tested or its composition changed during or after the request | V7 fails; later, acceptance is refused as stale (trigger, INV-42) | I, or the decision is refused | A new request may be made |
| Inspector rejects all candidates | Stored as REJECT | V | The inspector continues by hand; may check any part |
| Inspector accepts, but the check finds nothing | Finding "not confirmed" for that item; the inspector checks the next one | V | No defect is recorded |

[SC] AI-07 and NFR-12: in every case above the business process continues without the AI.

## 9. What the stub demonstrates, and what it does not

[DD] The stub shows the **control structure**: broker checks, the MCP calls, the snapshot, V1 … V9, the four outcomes, the fallback, the human gates and the logs. It shows **nothing about model quality**. Any accuracy figure from the stub would be meaningless and is not reported (AI-18). Real-model mode was measured in TASK 09 on 22 synthetic cases (doc 13). That compares models under controlled conditions; it does not show accuracy in a workshop. The example snapshot `diagnostic-context.valid.json` includes failure counts for a window before November 2026; these counts are illustrative and are not derived from the November synthetic dataset.

## 10. Not built yet

The harness, the broker, both model adapters, the relay, the MCP server, the gateway and the containers are built (TASK 08C, TASK 09) on the student's instruction; TG-S1 has not been passed. Not built: process mode (D-107), an external provider (OQ-32) and an evaluation on real labelled cases (AI-16, G0).

[DD] **Known gap (TASK 09, L-33), partly closed in TASK 09B.** V6 checks that a cited reference was returned by a tool, not that it is about the proposed item. V9 now rejects an answer whose evidence or explanation is about another part. Still open: no check detects a wrong first suggestion that follows a command in the inspector's note. The note is marked for the inspector if the filter recognises the command (§4.1).

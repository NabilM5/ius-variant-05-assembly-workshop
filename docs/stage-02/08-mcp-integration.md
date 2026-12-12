# 08. MCP integration

> **Status: PRELIMINARY PROPOSAL (TASK 07, corrected in TASK 08, built in TASK 08C, changed in TASK 09C).** TG-S1 has not been passed. The educational MCP server is **implemented** (`src/aw_ics/ai/mcp_server.py`, MCP Python SDK 2.3.0) and tested on synthetic data. It is not a production server.

Statement labels: **[SC]** SOURCE_CONFIRMED, **[DD]** DESIGN_DECISION, **[AS]** ASSUMPTION, **[OQ]** OPEN_QUESTION.

Machine-readable specification: [`schemas/mcp/diagnostic-data-server.manifest.json`](../../schemas/mcp/diagnostic-data-server.manifest.json).

## 1. Why MCP here

[SC] SRC-01 p. 2 asks to describe the tool connection points as MCP servers (educational stubs are allowed) and to justify the N×M → N+M principle (S2-TR-06). [SC] SRC-08 pp. 4, 13, 25 and 28 present MCP as a standard protocol between an agent and its tools and data, and N×M → N+M as its integration argument.

[DD] In this project MCP is the **only** way the agent reaches business data. That gives one place to define what the agent can see, to check the scope of each call and to log it.

## 2. Server card

| Attribute | Value |
|---|---|
| Name | `aw-ics-diagnostic-data`, version 0.3.0 (TASK 09C: no free text in the tool results) |
| Component | FC-14 (TC-05) |
| Transport | Streamable HTTP on the internal AI network (container mode). stdio only in process mode. TASK 07's "subprocess of the harness" is withdrawn: a subprocess would share the harness's sandbox and could read the same files |
| Clients | FC-13 agent harness only |
| Data access (prototype) | **No database connection.** Only the per-request snapshot file (TC-08), mounted read-only, holding the rows of `v_mcp_test_attempt`, `v_mcp_product_components`, `v_mcp_final_defect_facts` for the product, attempt and item types in scope |
| Data access (production) | The same; the snapshot is built by FC-12 with role `snapshot_ro` |
| Tools | 3, all read-only |
| Scope | One capability token per request (§4) |
| Status | Educational server: implemented and tested on synthetic data |

## 3. Tools

All three tools carry the MCP annotations `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`, `openWorldHint: false`. The input and output schemas are in the manifest; every input object has `additionalProperties: false`.

### 3.1 `get_test_result`

| | |
|---|---|
| Purpose | Return the failed final-test attempt being diagnosed: step, result code and its meaning, attempt number. No inspector identity and no free text of the inspector (D-121) |
| Input | `product_id`, `attempt_id` (strings ≤ 40) |
| Output | `attempt_id`, `attempt_no`, `result`, `test_step`, `result_code`, `result_code_description`, `occurred_at` |
| Data source | Per-request snapshot table copied by FC-12 from `v_mcp_test_attempt` joined with `test_result_code` (MD-03) |
| Checks | Arguments match the token; the attempt belongs to the product; the result is FAILED; the output schema has no field for free text, so a result that carried the note would be refused |
| Errors | SCOPE_VIOLATION, NOT_FOUND, NOT_A_FAILED_ATTEMPT, TOKEN_EXPIRED, CALL_LIMIT_REACHED, TOKEN_INVALID, INVALID_ARGUMENTS, SNAPSHOT_UNAVAILABLE |
| Requirements | AI-02, AI-11, AI-13, FR-19 |

### 3.2 `get_product_components`

| | |
|---|---|
| Purpose | Return the **current** composition of the product: physical items and their nomenclature types. This list is the only allowed candidate set |
| Input | `product_id` |
| Output | `product_id`, `components[]` {`item_id`, `item_type_code`, `item_type_name`, `category_code`, `source`, `installed_at`} |
| Data source | Per-request snapshot table copied by FC-12 from `v_mcp_product_components` (entries with `removed_at` null; the view has no assembler column) |
| Checks | Argument matches the token; product status is UNDER_DIAGNOSIS; at least one component |
| Errors | SCOPE_VIOLATION, NOT_FOUND, WRONG_STATUS, EMPTY_COMPOSITION, TOKEN_EXPIRED, CALL_LIMIT_REACHED, TOKEN_INVALID, INVALID_ARGUMENTS, SNAPSHOT_UNAVAILABLE |
| Requirements | AI-02, AI-03, AI-13, FR-20 |

### 3.3 `get_component_failure_statistics`

| | |
|---|---|
| Purpose | For the given item types and result code, return the number of **confirmed** final-inspection defects in a time window that ends before the request (the same basis as the fallback ranking FR-22) |
| Input | `item_type_codes[]` (1 … 40, unique), `result_code`, optional `window_days` (30 … 730, default 365) |
| Output | `result_code`, `window_start`, `window_end`, `basis` = CONFIRMED_FINAL_DEFECTS, `rows[]` {`item_type_code`, `confirmed_defects`} |
| Data source | Per-request snapshot table copied by FC-12 from `v_mcp_final_defect_facts` (stage FINAL, cancelled records excluded); aggregated counts only |
| Checks | Every item type belongs to the scoped product's composition; the code is the code of the scoped attempt; `window_end` ≤ request time, and in evaluation runs ≤ the start of the evaluation period (AI-14) |
| Errors | SCOPE_VIOLATION, UNKNOWN_ITEM_TYPE, TOKEN_EXPIRED, CALL_LIMIT_REACHED, TOKEN_INVALID, INVALID_ARGUMENTS, SNAPSHOT_UNAVAILABLE |
| Requirements | AI-02, AI-10, AI-13, AI-14, FR-22 |

[DD] **Names — a controlled proposed amendment of AI-13 (AM-01, D-81).** Stage 1 AI-13 names the read tools `get_test_result`, `get_product_composition` and `get_failure_stats`, plus a write tool. TASK 07 proposes `get_product_components` and `get_component_failure_statistics` (clearer: components, not a BOM; statistics of component failures) and no write tool. This is recorded as amendment AM-01 in spec 002 §2.1 with status PROPOSED. Spec 001 (baseline 0.3.2) is **not** changed: AI-13 keeps its approved text until the student approves AM-01 and the change goes through the Stage 1 change procedure.

## 4. Permissions and scope binding (REV-S2-06)

[SC] SRC-08 p. 16: agent permissions must be limited and tool calls logged. [DD] The server enforces five rules:

1. **Nothing to write to.** The server has no database connection and its only data volume is mounted read-only. Even a bug in the server cannot change business data.
2. **Only the data in scope exist.** The per-request snapshot holds the one product, its failed attempt, its current composition and the statistics of its item types. Data of other products are not in the server's reach at all.
3. **Signed capability token.** FC-12 issues one token per request:

   | Field | Meaning |
   |---|---|
   | `request_id` | The recommendation request; names the snapshot file |
   | `product_id`, `attempt_id` | The scope |
   | `exp` | Request start + 15 s (NFR-11, D-84) |
   | `max_calls` | 4 (D-84; engineering target, requires validation) |
   | `sig` | HMAC-SHA256 over the fields, with a key held by TC-02 and TC-05 only |

   The harness passes the token unchanged with every call; it does not hold the key. The server verifies the signature (TOKEN_INVALID), the expiry (TOKEN_EXPIRED) and the budget (CALL_LIMIT_REACHED), then the arguments (INVALID_ARGUMENTS, SCOPE_VIOLATION).
4. **The server, not the model, counts the budget.** The server keeps a counter per `request_id` and counts **every** attempt, including invalid and refused ones. The harness keeps its own counter as well; the lower one wins. A fifth attempt is refused even if the model insists.
5. **Allow-list and deadline.** The harness forwards only the three tool names; any other name is refused before it reaches the server and still counts as an attempt (`tool_call_log.allowed = 0`). At the 15 s deadline TC-02 kills the harness container and deletes the snapshot file, so any late call fails with SNAPSHOT_UNAVAILABLE.

[DD] Validator group G-CAP runs these rules as a reference model (a specification by example, not the server): a valid call; an edited token; an expired token; a budget used up by three executed calls and one refused call; another product; item types outside the product; an unknown tool; an extra argument. The logical model repeats the budget rule (trigger `trg_tool_budget`, INV-47).

## 5. What is deliberately not exposed

| Not exposed | Reason |
|---|---|
| Symptom and note of the inspector | Both tested models followed commands written in the note (doc 13 §5). The text is not in the view, the snapshot or any tool result (D-121) |
| `get_evidence_record` (generic record fetch) | Evidence references are resolved by FC-12 against the context snapshot (check V6). A generic fetch would let the model read any record (D-81) |
| `create_recommendation_draft` | The only write tool of Stage 1 AI-13. Not needed: the model returns the draft to the harness, and FC-12 validates and stores it. The agent needs no write tool (D-81, proposed amendment of AI-13) |
| `run_sql` / `execute_query` | Unrestricted SQL is never offered |
| Shell, file system, HTTP fetch | No code execution, files or network for the agent |
| Any status-changing operation | Status changes, findings, defects, requests, serial numbers and documents are human-authorised operations of the core (AI-04, CP-05) |

[DD] The synthetic dataset contains one denied call on purpose: the model asks for `run_sql`, the harness denies it, and `tool_call_log` records it with status DENIED (`validation/stage2/synthetic-dataset.sql`, call TC-4).

## 6. N×M → N+M

[SC] SRC-08: without a common protocol, every agent client needs its own adapter to every data source, so N clients and M sources need N×M integrations. With MCP, each client implements the protocol once and each source is wrapped by one server once: N+M components.

**Hypothetical example (not measured for this workshop).** Suppose the company later had 3 agent clients (the diagnostic assistant, a report assistant for management, a developer assistant) and 4 data sources (the AW ICS database, a warehouse system, the old spreadsheets, a document store). Point-to-point: 3 × 4 = 12 adapters. With MCP: 3 client integrations + 4 servers = 7 components. All of these clients and sources except the first of each are **invented for the example**; the case names none of them (OQ-10).

[DD] **Honest note for this project.** The educational prototype has N = 1 client and M = 1 server. 1 × 1 = 1 and 1 + 1 = 2, so MCP gives **no reduction in count** here. It is chosen for three other reasons: (1) a standard, machine-readable tool contract with input and output schemas; (2) one boundary at which permissions are enforced and calls are logged; (3) the model provider and the harness can change without touching the data side.

## 7. Logging of tool calls

| Field (`tool_call_log`) | Meaning |
|---|---|
| `recommendation_id`, `seq_no` | Which session, which call in order |
| `tool_name`, `allowed` | What the model asked for, and whether it was on the allow-list |
| `arguments_json` | Arguments after scope binding |
| `status`, `error_code` | OK, DENIED, ERROR or TIMEOUT, with the error code |
| `result_sha256` | Hash of the returned data (the data itself are not stored twice) |
| `started_at`, `duration_ms` | Timing |

[DD] The calls are recorded from **two independent sources**: the harness reports its call trace with the result, and the MCP server writes one log line per call to its own append-only log. FC-12 compares them before storing `tool_call_log`; if they differ, the outcome is I (invalid). The harness itself cannot write to the database. Screen UI-06 shows the log to the foreman ([`11-ui-design.md`](11-ui-design.md)).

## 8. Status

| Item | State |
|---|---|
| Manifest with three tool schemas | Written; checked by the validator (group P: all tools read-only, allow-list matches the CHECK in the model) |
| Views `v_mcp_*` | Written in `schemas/logical-model.sql`; load and return the synthetic data (group M) |
| Server code | Implemented: `src/aw_ics/ai/mcp_server.py`; tests in `tests/runtime/test_mcp_server.py` and, from inside the containers, `tests/runtime/test_isolation_docker.py` |
| MCP Python SDK | 2.3.0, pinned in `requirements.lock` and in the AI image; installed with the student's authorisation (TASK 08C) |

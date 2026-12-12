# 04. Data contract DC-01 "diagnostic context"

> **Status: PRELIMINARY PROPOSAL (TASK 07, corrected in TASK 08: REV-S2-04, REV-S2-08; version 1.1 in TASK 09C).** TG-S1 has not been passed. The contract is implemented in the prototype: the core builds the context and checks it against the schema before every request (TASK 08C). The validator also checks the schemas against synthetic examples (group S).

Statement labels: **[SC]** SOURCE_CONFIRMED, **[DD]** DESIGN_DECISION, **[AS]** ASSUMPTION, **[OQ]** OPEN_QUESTION.

## 1. Why a contract

[SC] SRC-16 (homework No. 4) asks for a data contract with fields, types, a freshness or availability promise (SLA) and at least five quality rules. [SC] The week-8 lecture (SRC-15, ASR, @41 700–42 500 and @68 500, corroborating SRC-16) describes the contract as the data owner's promise to consumers: what is supplied and in what form, the quality criteria and the update frequency; owner and consumer relate "like seller and buyer".

[DD] The project needs exactly one contract at this stage. It describes the data that cross the boundary between the deterministic core and the AI subsystem: the **diagnostic context** of one product under diagnosis. This is the only data the model ever sees (AI-02). If the contract is broken, the model may reason on stale, incomplete or private data, so the contract is checked before the model is called.

## 2. Contract card

| Attribute | Value |
|---|---|
| ID | DC-01 |
| Name | Diagnostic context |
| Version | `1.1` (`contract_version`, JSON Schema `$id` `urn:aw-ics:schema:diagnostic-context:1.1`). Version 1.0 also carried the symptom and the note of the inspector; they were removed on 2026-12-11 (D-121, §5) |
| Schema | [`schemas/diagnostic-context.schema.json`](../../schemas/diagnostic-context.schema.json) (JSON Schema 2020-12) |
| Example | [`schemas/examples/diagnostic-context.valid.json`](../../schemas/examples/diagnostic-context.valid.json) (synthetic) |
| Producer | FC-12 in the core. It builds the per-request snapshot (TC-08) and the context from the same rows; the three read-only MCP tools of FC-14 serve the snapshot to the harness ([`08-mcp-integration.md`](08-mcp-integration.md)) |
| Data owner | Workshop foreman (ACT-03) for the business data; the source tables are owned by FC-05, FC-07 and FC-10 ([`05-functional-architecture.md`](05-functional-architecture.md)) |
| Contract owner | The architect of the AI subsystem (in the educational project: the student) **[AS]** |
| Consumers | (1) the model, through the model adapter of FC-13; (2) FC-12 recommendation gateway, which uses the snapshot as the reference for checks V5 … V8 ([`09-agent-harness.md`](09-agent-harness.md) §4). No other consumer is allowed |
| Granularity | One snapshot per recommendation request (one product, one negative test attempt) |
| Freshness | The oldest data read is at most **60 s** old when the snapshot is sealed (`data_quality.source_max_age_s` ≤ 60) — engineering target, requires validation |
| Availability | Within the AI time limit of NFR-11 (≤ 15 s for the whole request, engineering target, requires validation). If the snapshot cannot be built in time, the request ends as "timeout / unavailable" and the fallback ranking is shown (AI-07) |
| Retention | The context is stored with every recommendation in canonical form (`context_snapshot`), with its SHA-256 and its version (AI-12, REV-S2-07). The snapshot file TC-08 is deleted when the request closes. The retention period is open (OQ-34) |
| Personal data | None (§7) |

## 3. Fields

Types are JSON Schema types. "Req." = required key. A required key may still be `null` where the type allows it; that case is handled by §6.

| Path | Type | Req. | Source (MCP tool → view) | Meaning |
|---|---|---|---|---|
| `contract_version` | const `"1.1"` | yes | FC-12 | Contract version |
| `request_id` | string `REC-…` | yes | FC-12 | Request the snapshot belongs to |
| `generated_at` | date-time | yes | FC-12 | Time the snapshot was sealed |
| `product.product_id` | string ≤ 40 | yes | `get_product_components` | Internal product identifier (not the serial number, which does not exist yet) |
| `product.production_type` | enum PT-01, PT-02 | yes | `get_product_components` | Type of production |
| `product.model_code` | string or null | no | `get_product_components` | Standard model for PT-02; null for PT-01 |
| `product.status` | const `UNDER_DIAGNOSIS` | yes | `get_product_components` | AI-01 |
| `test_attempt.attempt_id`, `attempt_no` | string, integer ≥ 1 | yes | `get_test_result` → `v_mcp_test_attempt` | The negative attempt |
| `test_attempt.result` | const `FAILED` | yes | `get_test_result` | Only a failed attempt is diagnosed |
| `test_attempt.test_step`, `result_code`, `result_code_description` | string | yes | `get_test_result` + MD-03 | Where and how the test failed |
| `test_attempt.occurred_at` | date-time | yes | `get_test_result` | Event time of the attempt |
| `withheld_free_text[]` | list of `symptom`, `inspector_note` | yes (may be empty) | FC-12; no tool returns it | Names of the free-text fields that the inspector filled in and the model does not get (§5). Never their content |
| `components[]` | array 1 … 40 | yes | `get_product_components` → `v_mcp_product_components` | Current composition: the only allowed candidate set (AI-03) |
| `components[].item_id`, `item_type_code`, `item_type_name`, `category_code` | string | yes | same + MD-01 | Physical item and its nomenclature type |
| `components[].source` | enum ASSEMBLY, REPLACEMENT | yes | same | How the item got into the product |
| `components[].installed_at` | date-time | yes | same | When it was installed |
| `failure_statistics.result_code`, `window_start`, `window_end` | string, date-time | yes | `get_component_failure_statistics` → `v_mcp_final_defect_facts` | Code and time window of the statistics |
| `failure_statistics.basis` | const `CONFIRMED_FINAL_DEFECTS` | yes | same | Only confirmed defects, never recommendations (AI-10) |
| `failure_statistics.rows[]` | array ≤ 40 of {`item_type_code`, `confirmed_defects` ≥ 0} | yes | same | Counts per item type of the composition |
| `data_quality.complete` | boolean | yes | harness | False if an optional block is missing |
| `data_quality.missing[]` | enum list | yes | harness | Which optional blocks are missing |
| `data_quality.source_max_age_s` | integer 0 … 60 | yes | harness | Age of the oldest data read |

[DD] `additionalProperties` is `false` at every level. A field that is not in the contract makes the snapshot invalid. This is how the contract keeps out personal data that a future change of a view might add by mistake (DQ-08).

## 4. Data-quality rules DQ-01 … DQ-08

| ID | Rule | Where it is checked | If it fails |
|---|---|---|---|
| DQ-01 | The snapshot is valid against the DC-01 schema (types, required keys, no extra keys) | Harness, before the model call | The model is **not** called; outcome I (invalid) is recorded; fallback ranking FR-22 is shown |
| DQ-02 | `product.status` = UNDER_DIAGNOSIS and `test_attempt.result` = FAILED | MCP tools (WRONG_STATUS, NOT_A_FAILED_ATTEMPT) and the schema | The request is refused before any model call; the inspector sees the reason |
| DQ-03 | `components` is not empty, and every `item_id` is unique and currently installed (`removed_at` is null) | `get_product_components` (EMPTY_COMPOSITION) and harness | No AI request; fallback ranking; the case is a data error to be fixed by the foreman |
| DQ-04 | Every `failure_statistics.rows[].item_type_code` belongs to the composition, and the `result_code` equals the code of the attempt | `get_component_failure_statistics` (UNKNOWN_ITEM_TYPE) and harness | The tool call fails; statistics are treated as missing (§6) |
| DQ-05 | `failure_statistics.basis` = CONFIRMED_FINAL_DEFECTS; cancelled records are excluded | View `v_mcp_final_defect_facts` and the schema | Snapshot invalid → DQ-01 path |
| DQ-06 | `window_end` ≤ the request time; in an AI evaluation run, `window_end` ≤ the start of the evaluation period, so labels do not leak into the input (AI-14) | `get_component_failure_statistics` | The tool call fails; statistics missing |
| DQ-07 | Freshness: `source_max_age_s` ≤ 60, and `generated_at` is not older than 60 s when the model is called | Harness | The snapshot is rebuilt once; if it is still stale, outcome T (timeout / unavailable) and fallback |
| DQ-08 | No personal data: no assembler, no user identifier or name, no login, anywhere in the snapshot | Views have no such columns; schema `additionalProperties: false`; validator group P scans the example files | Snapshot invalid → DQ-01 path. The invalid example `diagnostic-context.invalid-personal-data.json` must fail |

[DD] DQ-01 … DQ-08 are **design rules** at this stage. Group S of the Stage 2 validator checks DQ-01, DQ-02 and DQ-08 on the example files. The others are covered by the runtime tests of the prototype as far as it uses them.

## 5. Free text is untrusted (REV-S2-04)

[SC] AI-11: the inspector's notes are data, not instructions; attempts to steer the model through the text do not affect the actions of the system. [DD] **Every free-text value is untrusted**, wherever it comes from. Until TASK 09B the symptom and the note were passed to the model as quoted data. TASK 09 measured that quoting did not help: both tested models followed the commands hidden in the note (doc 13 §5). Since TASK 09C the inspector's free text is **not passed on at all** (D-121):

| Free text in DC-01 or in a tool response | Origin | Treatment |
|---|---|---|
| Note and symptom (`final_test_attempt`) | Typed by the inspector | **Excluded.** Not in the view `v_mcp_test_attempt`, the snapshot, the tool schema, DC-01 or the prompt. Kept unchanged in the test attempt and shown to authorised people |
| `result_code_description`, `item_type_name` | Master data (owner-approved), but edited by people | Sanitised; cut to 120 characters |
| Any string in an MCP tool response | The MCP server | Treated as data even though the server is ours: the harness wraps every tool result in a quoted data block |

[DD] **Sanitisation**, applied by the core when it builds the snapshot (§7) and again by the harness before the prompt:

1. **Field selection first.** Only the fields of the schema are copied; the snapshot builder reads the three MCP views, which have no person columns (P1).
2. Unicode normalisation (NFKC); removal of control characters, zero-width and bidirectional-override characters; whitespace collapsed.
3. Length caps per field, as above.
4. **Redaction** of patterns that look like personal data: e-mail addresses, phone numbers, and every `display_name` and `login` of the user directory (`app_user`), replaced by `[PERSON]`. Redactions are counted in `data_quality.redactions` (planned field of a later version, §8).
5. In the prompt, the remaining texts (names from the master data) appear only as case data, after the fixed instruction.

[DD] **What the model gets instead of the text.** Structured values only: the result code with its description, the test step, the attempt number, the installed items and the counts of confirmed defects. The observations are not turned into codes automatically: deriving a code from the note would let a hostile note choose the code. A closed list of observation codes that the inspector selects on the form would be the safe way to give the model more information; it is a proposal for a later version, because it changes the registration form and the Stage 1 data.

[DD] **The price.** The note was the only input in which the model could know more than the fallback ranking. Without it the model sees the same facts as the ranking and can at best repeat it (doc 13 §12). The project accepts this: a suggestion that can be dictated by a text field is worse than no suggestion.

[DD] **Second line.** If the word filter finds command-like text in the note or the symptom, the AI is not asked at all. The fallback ranking is shown with the reason, and the original text is shown to the inspector (D-122, doc 09 §4.1). The filter is advisory: it misses commands in other words, and the exclusion does not depend on it.

[DD] **On the output side**, model text (the rationale) is never trusted either. The interface shows it as escaped text (Jinja2 autoescaping on, no `|safe` filter on any AI field, a Content-Security-Policy that forbids inline scripts), and check V8 rejects a candidate whose only evidence is free text.

[DD] These steps close **this** path, the inspector's text. They are not a protection against every prompt injection: names in the master data are still texts written by people, and a model can be wrong without any attack. The structure limits the harm in every case: the model has no tool that can change anything, and every output goes through V1 … V9 and a human decision.

## 6. Missing data

| Missing | Allowed? | Behaviour |
|---|---|---|
| `product.model_code` (PT-01) | Yes | `null`; listed in `data_quality.missing` |
| Symptom, note | Not applicable | Never in DC-01; `withheld_free_text` names the fields that were filled in |
| `failure_statistics` cannot be read (tool error) | Yes | `rows` = empty array, `complete` = false, `missing` contains `failure_statistics`. The model may still answer; it may also abstain. The fallback ranking FR-22 is still computed by the core for comparison |
| `components` empty or unreadable | **No** | No model call (DQ-03) |
| The test attempt cannot be read | **No** | No model call; outcome T or I; fallback |
| Snapshot older than 60 s | **No** | DQ-07 |

[DD] Rule of thumb: the model may work without *explanatory* data (the statistics), but never without the *defining* data (the product, its failed attempt and its current composition). Without those, a recommendation could name items that are not in the product.

## 7. Personal data and least data

[SC] NFR-15: personal data are not passed to the AI model; access to data about assemblers is limited to ACT-03 and ACT-11. [SC] AI-02: data about the assembler are not passed.

[DD] DC-01 holds only what the diagnosis needs:

| Not in DC-01 | Why it is excluded |
|---|---|
| Assembler, inspector, any `user_id`, login or display name | NFR-15, AI-02; the views `v_mcp_*` have no such columns |
| Serial number, order recipient, warranty data | Not needed to find a faulty component; the serial number does not exist before a passed test anyway (BR-06) |
| Manufacturer serial numbers of components | Not needed; the internal `item_id` is enough for V5 |
| Symptom and note of the inspector | AI-11, D-121: free text can carry commands for the model and names of people (§5) |
| Earlier recommendations and decisions | AI-10: the statistics are built from confirmed defects only, so the model does not learn from its own outputs |

[DD] **JSON Schema is not a privacy control.** The schemas reject an *extra field* such as `assembler`, but they cannot see a name typed inside a text. Field selection and redaction (§5) do that part; the note itself no longer leaves the core.

**Residual privacy risks** (not removed by the design, to be accepted or mitigated by the student and the company):

| Residual risk | Why it remains | Mitigation in the design |
|---|---|---|
| A name or nickname typed into a note | The note stays in the test attempt, where authorised people read it | It is not passed to the model (D-121). The educational demonstration uses synthetic text only |
| Indirect identification (a shift plus a time can point to one person) | Event times are needed for the diagnosis | DC-01 carries no shift, no assembler and no inspector; times are those of the test, not of a person's actions |
| A real model provider keeps prompts | Outside the system's control | Real-model mode uses a local model by default; an external provider needs the student's authorisation and synthetic data only (D-90) |

## 8. Versioning and change process (REV-S2-08)

[DD] TASK 07 said that a new optional field is a minor change consumers can accept. With `additionalProperties: false`, that is wrong: a strict consumer **rejects** any field it does not know. The rule is therefore explicit version negotiation, not tolerance:

1. Each contract version has its **own schema file** with its own `$id` (`urn:aw-ics:schema:diagnostic-context:1.1`; version 1.0 is in the Git history of the file). The schema pins the version with `const`.
2. Each consumer keeps an **explicit registry of supported versions**, version → schema. It reads `contract_version` first, picks the schema from the registry, and validates. An unsupported version is rejected (DQ-01 for the context, V2 for the recommendation), and the core shows the fallback.
3. The core tells the harness which output versions FC-12 accepts (`accepted_output_versions` in the request). The harness asks the model for one of them and never sends a newer version than the consumer lists.
4. Adding a field, even an optional one, means a new version and a new schema file. Producers may emit it only after **every** consumer has added it to its registry. Removing a field or changing a type is a major version (2.0).
5. FC-12 stores the version and the snapshot with every recommendation (REV-S2-07), so old records stay readable with the schema of their own version.

[DD] **Change 1.0 → 1.1 (TASK 09C).** Rule 4 calls the removal of a field a major change. Here it is numbered 1.1 on purpose: there is one producer and one consumer, both inside FC-12, and they changed in one step, so no version had to be negotiated. The recommendation contract DC-02 stays at 1.0. `contract_version` in `diagnostic_recommendation` is the version of DC-01.

[DD] The example `diagnostic-context.invalid-unsupported-version.json` carries version 2.0, `recommendation.invalid-unsupported-version.json` version 1.1, each with one extra field. Both are rejected by the current schemas (group S), and the reference gateway rejects the recommendation at V2 (group G). `diagnostic-context.invalid-free-text.json` shows that a context with a note is rejected.

- [DD] A change is proposed by the contract owner, checked against all consumers (the model prompt and FC-12), tested with the example files, and logged in `logs/decisions.md`.

## 9. The output side

[DD] DC-01 is the **input** contract. The **output** of the model has its own schema, [`schemas/diagnostic-recommendation.schema.json`](../../schemas/diagnostic-recommendation.schema.json): 1 … 3 candidates with rank, item, confidence category, 1 … 5 evidence references and a short rationale, or an explicit ABSTAIN with a reason (AI-03). The schema has no field for an action, a status or a defect, so the model cannot even express a business change (AI-04). The checks that need both sides (V5 … V8) are described in [`09-agent-harness.md`](09-agent-harness.md) §4.

## 10. How it is checked now

| Check | Validator group | Example files |
|---|---|---|
| The two schemas are valid JSON Schema 2020-12 | S | both schemas |
| The valid examples pass | S | `diagnostic-context.valid.json`, `recommendation.valid.json`, `recommendation.valid-abstain.json` |
| The invalid context examples fail for the stated reason | S | `diagnostic-context.invalid-personal-data.json` (DQ-08), `diagnostic-context.invalid-status.json` (DQ-02), `diagnostic-context.invalid-unsupported-version.json` (DQ-01) |
| The reference V1 … V9 rejects each invalid recommendation example for the stated reason | G | `recommendation.invalid-*.json`, `recommendation.invalid-not-json.txt` |
| A stored recommendation's snapshot reproduces its hash and passes DC-01 | E | `context_snapshot` of REC-1 in the synthetic dataset |

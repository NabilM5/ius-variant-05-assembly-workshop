# 06. Software and technical architecture

> **Status: PRELIMINARY PROPOSAL (TASK 07, corrected in TASK 08: REV-S2-01, REV-S2-02, REV-S2-10; status updated in TASK 09C).** TG-S1 has not been passed. **Built in the prototype:** TC-01 … TC-05 and TC-08 (TASK 08C), the model relay TC-09 and real-model mode (TASK 09). **Not built:** process mode (§6, D-107), PostgreSQL and the production deployment (§8).

Statement labels: **[SC]** SOURCE_CONFIRMED, **[DD]** DESIGN_DECISION, **[AS]** ASSUMPTION, **[OQ]** OPEN_QUESTION.

Diagrams:
- **S2-DGM-01** system context, C4 level 1 ([source](../../diagrams/stage-02/source/S2-DGM-01-c4-system-context.puml)).
- **S2-DGM-02** containers, C4 level 2 ([source](../../diagrams/stage-02/source/S2-DGM-02-c4-containers.puml)).
- **S2-DGM-07a** deployment of the educational prototype, UML deployment diagram ([source](../../diagrams/stage-02/source/S2-DGM-07a-deployment-prototype.puml)).
- **S2-DGM-07b** proposed production deployment, UML deployment diagram ([source](../../diagrams/stage-02/source/S2-DGM-07b-deployment-production.puml)).

## 1. Approach

[SC] SRC-01 p. 2 asks for the software and technical architecture in Stage 2. [SC] SRC-07 pp. 19–22 present the C4 model (context, containers, components, code). [DD] The project uses C4 levels 1 and 2 for the structure, the functional architecture ([`05-functional-architecture.md`](05-functional-architecture.md)) instead of C4 level 3, and a UML deployment diagram for isolation. C4 level 4 (code) is not drawn: the prototype is small, and its modules follow the component names.

[DD] The chosen option is **B: a modular monolith with an isolated agent harness and an MCP server** (D-79). The comparison with the other options is in [`07-architecture-comparison.md`](07-architecture-comparison.md).

## 2. Containers and components TC-01 … TC-09

[DD] In C4, a *container* is something deployed and run on its own. TASK 07 drew the web UI and the document output as containers, although both run inside the FastAPI process. They are now **components of TC-02** (REV-S2-10). Their IDs stay, so the traceability does not change.

| TC | Name | Kind | Technology: prototype · production | Hosts | Interfaces | Trust zone | Proto. |
|---|---|---|---|---|---|---|---|
| TC-01 | Web UI | **Component of TC-02** | Jinja2 templates rendered by FastAPI, minimal CSS and JavaScript · the same behind a reverse proxy with TLS | Screens UI-01 … UI-07 | HTML over HTTP(S); session cookie | TB-1 | yes |
| TC-02 | Application (modular monolith) | Container | Python 3, FastAPI, SQLAlchemy 2, Pydantic 2 under uvicorn · the same in a container, non-root, read-only root file system | FC-01 … FC-12, TC-01, TC-07 | SQL to TC-03; writes the request snapshot to TC-08; starts TC-04 per request and kills it at the deadline | Core | yes |
| TC-03 | Business database | Container (data store) | SQLite file · PostgreSQL | 43 tables, 3 views, 32 triggers | SQL from TC-02 only | TB-2 | yes |
| TC-04 | Agent harness | Container (one run per request) | Docker container if Docker is running and authorised, otherwise a separate process (§6) · the same container image | FC-13 | Request and result through stdin and stdout from TC-02; MCP client to TC-05; model requests to TC-09 | TB-3 | yes |
| TC-05 | MCP diagnostic data server | Container | Official MCP Python SDK, Streamable HTTP transport inside the internal network (stdio only in process mode) · the same | FC-14 | MCP from TC-04 only; reads TC-08 read-only; **no database connection** | TB-3 | yes |
| TC-06 | Model provider | External system | Deterministic stub (default, tests) or local Ollama model (real mode) · contracted provider **[OQ] OQ-32** | — | Chat API with tool definitions, reached only through TC-09 | TB-4 | stub (default); Ollama since TASK 09 (D-113): `qwen3` models on a second computer, reached through an SSH tunnel |
| TC-07 | Document and notification output | **Component of TC-02** | Python module rendering forms; notification outbox · plus the delivery channel chosen for the warehouse **[OQ] OQ-10** | Parts of FC-08 (DOC-03, DOC-04) and FC-02 (FR-38) | Called inside TC-02 | TB-5 | no |
| TC-08 | Diagnostic snapshot store | Container (data store) | One small JSON file per request, written by TC-02, mounted read-only into TC-05; deleted when the request closes · the same on a tmpfs volume | Copies of the three views, filtered to the product in scope | Written by TC-02; read by TC-05 | TB-3 | yes |
| TC-09 | Model relay | Container (process mode: function of TC-02) | `src/aw_ics/ai/relay.py`, standard library: only `POST /api/chat`, for one allow-listed model, to one configured upstream; allow-list of body keys; size, length and time limits; stops the generation when the harness is gone; holds the provider key, if any (none today) · the same | — | From TC-04 on the internal network; to TC-06 | TB-3 / TB-4 | real mode only |

[DD] **Why a per-request snapshot (TC-08) instead of a read-only connection (REV-S2-01).** A read-only connection to the business database still lets the reader see every product, every view and, in SQLite, the whole file. The snapshot holds only the rows of the three views for the one product, attempt and item types in scope, already sanitised (`04-data-contracts.md` §5). Even if the scope check failed, other products' data would not be there to read. The same snapshot, in canonical JSON form, is stored with the recommendation as evidence (REV-S2-07).

[DD] **Why a relay (TC-09).** In real-model mode the harness must reach the model. Docker Desktop cannot restrict a container's egress to one destination, and an `internal` network blocks the host as well. The harness therefore sits only on the internal network; the relay is the single route out, forwards one endpoint, and keeps any provider key away from the harness.

## 3. Technology stack evaluation

"Local" = what the prototype runs on (student's computer, 2026-12-11). The packages were installed into a project-local virtual environment with the student's authorisation (TASK 08C).

| Need | Proposed choice | Alternatives considered | Why this choice | Local |
|---|---|---|---|---|
| Language | Python 3 | Java / Spring, Node.js | One language for core, harness, MCP server and the existing validators; MCP has an official Python SDK | Python 3.13.1 ✔ |
| Web framework | FastAPI | Django, Flask | Pydantic models double as API and validation schemas; small; OpenAPI for free | fastapi 0.135.3 ✔ |
| Data access | SQLAlchemy 2 | Django ORM, raw SQL | Works with SQLite and PostgreSQL; explicit transactions | sqlalchemy 2.0.48 ✔ |
| Validation | Pydantic 2 + jsonschema | marshmallow | Pydantic for internal models; jsonschema for the published contracts DC-01 and the recommendation schema | pydantic 2.12.5 ✔, jsonschema 4.26.0 ✔ |
| HTML | Jinja2 server-side templates | React SPA | No build chain; Russian labels in templates; fewer moving parts for a workshop tool | jinja2 3.1.6 ✔ |
| Database (prototype) | SQLite | PostgreSQL locally | No server, enforces CHECK, FK and triggers, read-only open mode for the MCP server | sqlite 3.45.3 ✔ |
| Database (production) | PostgreSQL | MS SQL, MySQL | Roles and view-level grants for least privilege, row-level security if needed, mature backup | `psql` not found ✘ (not needed for the prototype) |
| MCP server | Official MCP Python SDK; Streamable HTTP between containers, stdio in process mode | Custom JSON-RPC | Standard protocol, tool discovery, schemas, annotations | mcp 2.3.0 ✔ |
| Model adapter | Own thin interface: deterministic stub, or a local Ollama model through its HTTP chat API with tool definitions | Agent frameworks | The harness loop is small and must be fully visible for the guardrails; a framework would hide it | TASK 09: the adapter uses `httpx2` 2.18.1, the HTTP client of the MCP SDK that is already in the image (`httpx` is not in it). Ollama 0.40.21 runs on a second computer; the two models were installed there by the student |
| Tests | pytest | unittest | Already used style of assertions; fixtures for the synthetic dataset | pytest 8.4.2 ✔ |
| Diagrams | PlantUML (C4, Salt, ER) | draw.io | Text sources in Git (NFR-13); renders locally | PlantUML 1.2026.10 ✔, Graphviz ✔ |
| Containers | Docker Desktop | Podman, macOS `sandbox-exec` (deprecated) | Enforceable limits: user, file system, network, CPU, memory | Docker Desktop 29.5.3 ✔; image `aw-ics-ai:0.3` built from `python:3.13-slim` ✔ |

[DD] The setup steps are in `README.md`: the virtual environment with pinned packages, the AI image, and, for real-model mode, an Ollama server with one of the tested models. TASK 07 proposed a hand-written JSON-RPC stub as an alternative to the SDK; it is withdrawn, because TASK 08 asks for genuine MCP protocol communication.

## 4. Physical data model: SQLite and PostgreSQL

[DD] One logical model ([`schemas/logical-model.sql`](../../schemas/logical-model.sql)), two physical targets (D-80).

| Feature | SQLite (prototype) | PostgreSQL (production) |
|---|---|---|
| Keys, CHECK, UNIQUE, FK | Supported; `PRAGMA foreign_keys = ON` per connection | Supported |
| Partial unique index (one active composition entry per item) | Supported | Supported |
| Business triggers (32) | `BEFORE` / `AFTER` triggers with `RAISE(ABORT, …)` | PL/pgSQL trigger functions |
| Immutability of attempts, findings, defects, audit | Triggers block UPDATE and DELETE; only the one-time cancellation marker may be set | Triggers **and** column-level UPDATE privilege for `app_rw` on `cancellation_id` only |
| Time | ISO 8601 text with offset; event time and registration time kept apart (`01-information-architecture.md` §7) | `timestamptz` |
| MCP access | None: the MCP server reads only the per-request snapshot (TC-08) | None; the snapshot builder in TC-02 uses role `snapshot_ro` |
| Concurrency | One writer at a time; enough for a single-workshop prototype **[AS]** | MVCC; NFR-02 target of 20 concurrent users |
| Backup (NFR-05) | File copy | Nightly backup and a practised restore; RPO ≤ 24 h, RTO ≤ 4 h (engineering target, requires validation) |

[DD] The SQLite model is the one the validator loads and attacks (group I). The PostgreSQL version is a proposal; it is not tested here.

## 5. Database roles

| Role | Used by | Privileges | Not allowed |
|---|---|---|---|
| `app_rw` | TC-02 core | SELECT, INSERT on business tables; UPDATE of status columns and of `cancellation_id` only | UPDATE of the content or DELETE of `final_test_attempt`, `diagnostic_finding`, `confirmed_defect`, `audit_log` |
| `snapshot_ro` | Snapshot builder of FC-12 in TC-02 | SELECT on `v_mcp_test_attempt`, `v_mcp_product_components`, `v_mcp_final_defect_facts` | Any table; any write |
| `audit_ro` | Administrator and management screens for the AI log | SELECT on `diagnostic_recommendation` (including `response_json` and `context_snapshot`), `tool_call_log`, `audit_log` | Any write. The inspector's screens read only the validated candidates, not the raw response (REV-S2-07) |
| `report_ro` | FC-09 queries | SELECT on business tables | Any write |
| `migrator` | Deployment only | DDL | Use by the running application |
| (none) | TC-04 harness, TC-05 MCP server, TC-09 relay | — | **No database credentials at all** |

[DD] TASK 07 gave the MCP server a role `mcp_ro`. It is withdrawn: the MCP server has no database connection (REV-S2-01). In the SQLite prototype there are no roles; the separation is that only TC-02 opens the database file, and the file is never mounted into TC-04 or TC-05.

## 6. Execution isolation (REV-S2-01)

[SC] SRC-01 p. 2 asks that the architecture state the agent's execution isolation (sandbox). [SC] SRC-08 p. 16 asks for limited agent permissions and logging of tool calls. [DD] TASK 07 relied on separate processes and a read-only SQLite connection. **That is not a sandbox**: a process of the same user can read any file the user can, open the database itself and reach any network address. The corrected design has two modes, and only the first is called isolation.

**Container mode** (requires Docker Desktop running):

| Control | Harness TC-04 | MCP server TC-05 | Relay TC-09 |
|---|---|---|---|
| User | Non-root (UID 10001) | Non-root | Non-root |
| File system | Read-only root; `tmpfs` /tmp 16 MB; **no volume at all** | Read-only root; snapshot directory mounted **read-only** | Read-only root |
| Business database | Not mounted, no path, no credentials | Not mounted | Not mounted |
| Docker socket | Not mounted | Not mounted | Not mounted |
| Privileges | `cap_drop: ALL`, `no-new-privileges` | Same | Same |
| Network | Internal network only (no route out): reaches TC-05 and TC-09 | Internal network only | Internal network plus one egress network; no published port; forwards only to the configured model endpoint. **Limit:** Docker does not restrict the egress network to one address; the relay program does |
| Resources | 0.5 CPU, 256 MB memory, 64 processes; started per request and **killed by TC-02 at the 15 s deadline** | 0.5 CPU, 256 MB, 64 processes | 0.25 CPU, 128 MB |
| Tools | Only the MCP client for three tools and the model client; no shell, file, fetch or code-execution tool | Three read-only tools | — |
| Secrets | Only the per-request capability token (useless after 15 s) | The capability verification key (read-only secret file) | The provider key, if a provider is authorised |

**Process mode** (fallback while Docker is not running): the harness and the MCP server are separate processes started by TC-02 with an empty working directory, an environment without the database path or any secret except the token, CPU-time limits (`resource.setrlimit`) and the 15 s kill. [DD] **Honest limitation:** in process mode nothing stops the harness process from reading the user's files or using the network. Its protection is logical only (no credentials, no tools, broker checks, gateway checks). It is **not** described as a sandbox anywhere in the project.

[DD] **State.** Container mode is built for all three components and checked from inside the containers (`tests/runtime/test_isolation_docker.py`). In a container, `127.0.0.1` is the container itself, so the relay addresses a provider on this computer as `host.docker.internal`. The harness cannot reach that address: its only peers are TC-05 and TC-09.

## 7. Interface of the core: proposed REST API (prototype scope)

[DD] For the production version TC-02 would offer a small JSON-over-HTTP (REST) interface. The endpoints below are **proposed, not implemented**: the prototype has server-rendered pages and form requests with the same operations (`src/aw_ics/web/app.py`). Every call carries the user's session; FC-11 checks the role before any change (FR-39).

| Method and path | Purpose | Step | Requirement | Typical refusals |
|---|---|---|---|---|
| `POST /api/products/{id}/test-attempts` | Record a final-test attempt | P-01 | FR-09, FR-10 | 403 role; 409 attempt No. ≥ 2 without justification (BR-21) |
| `GET /api/diagnoses?state=open` | Unfinished diagnoses | P-02 | FR-43 | — |
| `POST /api/products/{id}/recommendations` | Ask for a recommendation; the answer always comes back with an outcome V, A, I or T and the fallback ranking | P-03 … P-06 | FR-19, FR-20, FR-22 | 403 role; 409 product not under diagnosis (AI-01); 503 never — an AI failure is outcome T, not an HTTP error |
| `GET /api/products/{id}/fallback-ranking` | Deterministic ranking | P-06 | FR-22 | — |
| `POST /api/recommendations/{id}/decision` | Accept a candidate for checking, or reject | P-07 | FR-21 | 409 already decided |
| `POST /api/products/{id}/findings` | Record a finding with evidence | P-08 | FR-32 | 409 diagnosis suspended (BR-23); 422 no evidence |
| `POST /api/findings/{id}/defect` | Confirm the component defect from a finding (separate confirmation) | P-09 | FR-11 | 409 finding is not "component defect confirmed" (BR-17) |
| `GET /api/recommendations?from=&to=` | Decision log with tool calls | UI-06 | AI-12 | 403 role |

[DD] The harness is **not** reachable through this API. TC-02 calls it on an internal channel with a capability token. The model can never call the business API, because it has no HTTP tool.

## 8. Deployment

[DD] **Educational prototype** (S2-DGM-07a): one macOS computer. TC-02 runs in a project-local virtual environment; TC-03 and TC-08 are files in `var/`. In container mode, TC-04, TC-05 and TC-09 run in Docker Desktop on an internal network; in process mode they are local processes. The model is the stub by default, or the local Ollama server in real mode. Only synthetic data are used.

[DD] **Proposed production** (S2-DGM-07b): one Linux server or virtual machine in the workshop's network, with a reverse proxy (TLS), the application container, PostgreSQL with encrypted backups and the roles of §5, the AI sandbox network with TC-04, TC-05 and TC-09, and central log collection. **[OQ]** The company's existing infrastructure is unknown (OQ-10), so this is a minimal proposal, not a sizing. Costs and resources belong to Stage 3.

# Variant 5. Automation system for the assembly workshop — Stages 1 and 2

Individual project for the course "Management Information System Design" (HSE University, MIEM, 2026/2027).
Topic: "Variant 5. Design of an automation system for the assembly workshop of a manufacturing company" (AW ICS — assembly workshop information and control system).
Student: Nabil Mouhamech, group MPMII251.

| Stage | Contents | Report |
|---|---|---|
| 1. Process model and requirements | Constitution, specification, plan and tasks, six process models, requirements, traceability matrix | [`submission/Variant_05_Stage_1_Mouhamech_Nabil.pdf`](submission/Variant_05_Stage_1_Mouhamech_Nabil.pdf) |
| 2. Solution architecture and prototype | Information, functional, software and technical architecture; user interface; MCP server and agent harness; threat model; prototype with tests; measured comparison of the classical and the AI-assisted implementation | [`submission/Variant_05_Stage_2_Mouhamech_Nabil.pdf`](submission/Variant_05_Stage_2_Mouhamech_Nabil.pdf), [`.docx`](submission/Variant_05_Stage_2_Mouhamech_Nabil.docx) |

All data in this repository are **synthetic**. No data of a real workshop were available, and nothing here is validated in industrial conditions.

## Where to start

1. The two reports in [`submission/`](submission/): Stage 1 as submitted (PDF), Stage 2 as PDF and DOCX.
2. [`specs/001-stage-one/spec.md`](specs/001-stage-one/spec.md): the specification, the single source of truth for every ID and requirement text. [`specs/002-stage-two/spec.md`](specs/002-stage-two/spec.md) extends it for Stage 2.
3. [`docs/stage-02/`](docs/stage-02/): the Stage 2 documents, from the information architecture (01) to the model evaluation (13).
4. [`src/aw_ics/`](src/aw_ics/) and [`tests/runtime/`](tests/runtime/): the prototype and its tests.

## Structure

| Path | Contents |
|---|---|
| [`.specify/memory/constitution.md`](.specify/memory/constitution.md) | Constitution: 7 architectural principles and constraints CP-01 … CP-07 |
| [`specs/`](specs/) | Stage 1 specification, plan and tasks; Stage 2 specification |
| [`docs/stage-01/`](docs/stage-01/) | Process models (03), notations and tools (04), 46 FR (05), 17 NFR (06), 9 KPI (07), 15 EARS (08), 74 acceptance criteria (09), AI component requirements (10), traceability matrix (11), assumptions and open questions (12) |
| [`docs/stage-02/`](docs/stage-02/) | Information architecture (01), data dictionary (02), master data (03), data contracts (04), functional architecture (05), technical architecture (06), comparison of the options (07), MCP integration (08), agent harness (09), threat model (10), user interface (11), traceability (12), model evaluation (13), inputs for Stage 3 (15), demonstration guide (16), shortcomings of the AI agents (17). Number 14 is the Stage 2 report itself, published in [`submission/`](submission/) |
| [`docs/glossary.md`](docs/glossary.md) | Glossary |
| [`diagrams/`](diagrams/) | Editable sources (draw.io, PlantUML) and rendered PNG and SVG images of both stages |
| [`schemas/`](schemas/) | Logical model (SQL), report and KPI queries, data contracts (JSON Schema) with valid and invalid examples, MCP tool manifest |
| [`src/aw_ics/`](src/aw_ics/) | Prototype: core services, audit, AI gateway, checks of the AI answer, MCP server, harness, model relay, web interface, command line |
| [`tests/runtime/`](tests/runtime/) | Runtime tests of the prototype, including the isolation tests in Docker |
| [`docker/ai/`](docker/ai/) | Image of the isolated AI containers |
| [`validation/`](validation/) | Compliance checklists of both stages (the only record of requirement status), synthetic data set and evaluation cases, the measurement script, and the recorded evidence of the measurements and checks |
| [`logs/`](logs/) | Human-gate log, AI agent activity log, AI agent errors and limitations, design decisions |
| [`submission/`](submission/) | Stage 1 report (PDF, as submitted); Stage 2 report (PDF and DOCX) |

**Language.** All documents and diagrams are in English. The project was written in Russian; the Russian originals of Stage 1 are kept locally, and the English texts were translated from them by the AI agent with the same IDs, structure and meaning. The **working interface of the prototype is in Russian**, because the specification requires it for the users of the workshop (NFR-14). Russian text therefore appears in the interface code, in two Russian mock-ups (UI-04, UI-05), in the screenshots, in the synthetic test texts of the inspector and where the documents quote an interface label. The course materials are not published.

## Models

| Model | Notation | State |
|---|---|---|
| [DGM-01](diagrams/stage-01/rendered/DGM-01.png), [DGM-02](diagrams/stage-01/rendered/DGM-02.png) | IDEF0 context diagram A-0 and decomposition A0 | AS-IS |
| [DGM-03](diagrams/stage-01/rendered/DGM-03.png), [DGM-04](diagrams/stage-01/rendered/DGM-04.png) | UML activity diagrams: main production process; diagnostics, replacement and repeat test | TO-BE |
| [DGM-05](diagrams/stage-01/rendered/DGM-05.png) | UML use case diagram | TO-BE |
| [DGM-06](diagrams/stage-01/rendered/DGM-06.png) | DFD level 1, Gane–Sarson notation | TO-BE |
| [S2-DGM-01](diagrams/stage-02/rendered/S2-DGM-01-c4-system-context.png), [S2-DGM-02](diagrams/stage-02/rendered/S2-DGM-02-c4-containers.png) | C4 model: system context and containers | Stage 2 |
| [S2-DGM-03](diagrams/stage-02/rendered/S2-DGM-03-functional-architecture.png) | UML component diagram: 14 functional components | Stage 2 |
| [S2-DGM-04](diagrams/stage-02/rendered/S2-DGM-04-conceptual-er.png) | Conceptual ER model, crow's-foot notation | Stage 2 |
| S2-DGM-05a … 05d | Logical ER model in four parts: [production](diagrams/stage-02/rendered/S2-DGM-05a-logical-er-production.png), [quality](diagrams/stage-02/rendered/S2-DGM-05b-logical-er-quality.png), [AI and audit](diagrams/stage-02/rendered/S2-DGM-05c-logical-er-ai-audit.png), [master data](diagrams/stage-02/rendered/S2-DGM-05d-logical-er-master.png) | Stage 2 |
| [S2-DGM-06](diagrams/stage-02/rendered/S2-DGM-06-sequence-ai-diagnosis.png) | UML sequence diagram: AI-assisted diagnosis | Stage 2 |
| [S2-DGM-07a](diagrams/stage-02/rendered/S2-DGM-07a-deployment-prototype.png), [S2-DGM-07b](diagrams/stage-02/rendered/S2-DGM-07b-deployment-production.png) | UML deployment diagrams: prototype (built) and production (proposed) | Stage 2 |
| [UI-01 … UI-07](diagrams/stage-02/rendered/ui/) | Low-fidelity mock-ups of the seven screens | Stage 2 |

Tools: diagrams.net (IDEF0, DFD) and PlantUML (UML, C4, ER, mock-ups). The reasons are in [`docs/stage-01/04-modeling-methodology.md`](docs/stage-01/04-modeling-methodology.md).

## Running the prototype

Requirements: Python 3.13 and a running Docker. Commands from the repository root:

```sh
python3 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements.lock
export PYTHONPATH=src
.venv/bin/python -m aw_ics build-image   # once: image of the isolated AI containers
.venv/bin/python -m aw_ics reset-db      # synthetic data; prints a new local password
.venv/bin/python -m aw_ics ai-up
AW_DEMO=1 .venv/bin/python -m aw_ics serve
```

Open <http://127.0.0.1:8000> and sign in as `ins1` (inspector). By default a deterministic stand-in replaces the language model, so the demonstration needs no model server. The steps of the demonstration are in [`docs/stage-02/16-demonstration-guide.md`](docs/stage-02/16-demonstration-guide.md). Afterwards: `.venv/bin/python -m aw_ics ai-down`.

Tests: `.venv/bin/python -m pytest tests/runtime -v` (the isolation tests need Docker).

## Mapping to the assignment

| Assignment item | Where in the repository |
|---|---|
| **Stage 1.** Process models in the chosen notation and CASE tool, including UML | [`diagrams/stage-01/`](diagrams/stage-01/), [`docs/stage-01/03-business-processes.md`](docs/stage-01/03-business-processes.md) |
| Justification of the method, notation and tool | [`docs/stage-01/04-modeling-methodology.md`](docs/stage-01/04-modeling-methodology.md) |
| Functional and non-functional requirements; business KPIs | [`docs/stage-01/05-functional-requirements.md`](docs/stage-01/05-functional-requirements.md), [`06`](docs/stage-01/06-nonfunctional-requirements.md), [`07`](docs/stage-01/07-business-kpis.md) |
| 10–15 key requirements in EARS, each with an acceptance criterion | [`docs/stage-01/08-ears-specification.md`](docs/stage-01/08-ears-specification.md), [`09`](docs/stage-01/09-acceptance-criteria.md) |
| AI component requirements | [`docs/stage-01/10-ai-requirements.md`](docs/stage-01/10-ai-requirements.md) |
| Constitution; SDD: Specify → gate → Plan → gate → Tasks | [`.specify/memory/constitution.md`](.specify/memory/constitution.md), [`specs/001-stage-one/`](specs/001-stage-one/), [`logs/human-gates.md`](logs/human-gates.md) |
| Traceability matrix EARS → model element → architecture element | [`docs/stage-01/11-traceability-matrix.md`](docs/stage-01/11-traceability-matrix.md), extended in [`docs/stage-02/12-traceability-extension.md`](docs/stage-02/12-traceability-extension.md) |
| **Stage 2.** Information, functional, software and technical architecture | [`docs/stage-02/01`](docs/stage-02/01-information-architecture.md) … [`06`](docs/stage-02/06-technical-architecture.md), [`schemas/`](schemas/), [`diagrams/stage-02/`](diagrams/stage-02/) |
| Justification of the architecture by an analysis of effectiveness | [`docs/stage-02/07-architecture-comparison.md`](docs/stage-02/07-architecture-comparison.md) |
| Examples of the user interface; screens "the agent proposes, the human approves" | [`docs/stage-02/11-ui-design.md`](docs/stage-02/11-ui-design.md), [`src/aw_ics/web/`](src/aw_ics/web/) |
| Connection points as MCP servers, manifest, N×M → N+M | [`docs/stage-02/08-mcp-integration.md`](docs/stage-02/08-mcp-integration.md), [`schemas/mcp/`](schemas/mcp/), [`src/aw_ics/ai/mcp_server.py`](src/aw_ics/ai/mcp_server.py) |
| One fragment performed by an agent in a harness: tools, guardrails, isolation, human gates, logging | [`docs/stage-02/09-agent-harness.md`](docs/stage-02/09-agent-harness.md), [`src/aw_ics/ai/`](src/aw_ics/ai/), [`docker/ai/`](docker/ai/) |
| Classical and AI-assisted implementation compared | [`docs/stage-02/13-model-evaluation.md`](docs/stage-02/13-model-evaluation.md), [`validation/evidence/`](validation/evidence/) |
| Threat model: prompt injection, excessive rights; Zero Trust | [`docs/stage-02/10-threat-model.md`](docs/stage-02/10-threat-model.md) |
| Implementation log with human gates | [`logs/ai-activity-log.md`](logs/ai-activity-log.md), [`logs/human-gates.md`](logs/human-gates.md) |
| What the AI agent did badly and why | [`logs/ai-errors-and-limitations.md`](logs/ai-errors-and-limitations.md), [`docs/stage-02/17-agent-shortcomings-material.md`](docs/stage-02/17-agent-shortcomings-material.md) |

## Status (as of 2026-12-12)

- Stage 1 was submitted on 2026-12-09. The teacher's review (TG-S1) has not been received yet.
- Stage 2 was done before that review, on the student's decision, so all its results are a proposal for the defence. The student accepted the technical results conditionally on 2026-12-11. Most Stage 2 decisions and the amendments AM-01 and AM-02 of the Stage 1 specification are proposed and not yet approved; the Stage 1 specification is not edited.
- Internal gates are the student's decisions, not the teacher's. Passing tests are not an approval.
- The prototype implements only the diagnosis after a failed final test. The other processes are designed, not built.
- Two small local language models were **not** better than a simple ranking by earlier confirmed defects on the synthetic cases. For operation the simple ranking is recommended; the AI part is an educational demonstration and is locked to the demonstration setting.
- Stage 3 will cover the technical and economic justification, TCO, implementation resources, operational metrics and risks.

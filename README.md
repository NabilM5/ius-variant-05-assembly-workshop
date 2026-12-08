# Variant 5. Automation system for the assembly workshop — Stage 1

Individual project for the course "Management Information System Design" (HSE University, MIEM, 2026/2027).
Topic: "Variant 5. Design of an automation system for the assembly workshop of a manufacturing company" (AW ICS — assembly workshop information and control system).
Student: Nabil Mouhamech, group MPMII251.

This repository holds the results of Stage 1 "Process model and requirements": the constitution, the specification, the plan and tasks, six process models, the requirements and the traceability matrix.

**Stage 1 report:** [`submission/Variant_05_Stage_1_Short_Report_EN.pdf`](submission/Variant_05_Stage_1_Short_Report_EN.pdf)

## Where to start

1. [`specs/001-stage-one/spec.md`](specs/001-stage-one/spec.md) — the specification, the single source of truth for every ID and requirement text.
2. [`diagrams/stage-01/rendered/`](diagrams/stage-01/rendered/) — the six process models (PNG and scalable SVG).
3. [`docs/stage-01/11-traceability-matrix.md`](docs/stage-01/11-traceability-matrix.md) — tracing of the requirements to the models and to the future architecture.

## Structure

| Path | Contents |
|---|---|
| [`.specify/memory/constitution.md`](.specify/memory/constitution.md) | Constitution: 7 architectural principles and constraints CP-01 … CP-07 |
| [`specs/001-stage-one/`](specs/001-stage-one/) | Specification `spec.md`; plan `plan.md`; tasks `tasks.md` |
| [`docs/stage-01/`](docs/stage-01/) | Process models (03), choice of notations and tools (04), 46 FR (05), 17 NFR (06), 9 KPI (07), 15 EARS (08), 74 acceptance criteria (09), AI component requirements (10), traceability matrix (11), assumptions and open questions (12) |
| [`docs/glossary.md`](docs/glossary.md) | Glossary |
| [`diagrams/stage-01/`](diagrams/stage-01/) | The six models: editable sources in `source/` (draw.io `.drawio`, PlantUML `.puml`), PNG and SVG images in `rendered/` |
| [`logs/`](logs/) | Human-gate log, AI agent activity log, AI agent errors and limitations, design decisions |
| [`validation/`](validation/) | Compliance checklist — the only record of requirement status |
| `src/`, `tests/` | Prototype code and tests — developed during Stage 2 |
| [`submission/`](submission/) | Stage 1 report (PDF) |

All documents and diagrams in this repository are in English. The project was written in Russian; the Russian originals are kept locally, and the English texts were translated from them by the AI agent with the same IDs, structure and meaning. Quotations from the course materials and the case are given in English translation; the course materials themselves are not published.

## Process models

| Model | Notation | State |
|---|---|---|
| [DGM-01](diagrams/stage-01/rendered/DGM-01.png) | IDEF0 context diagram A-0 | AS-IS |
| [DGM-02](diagrams/stage-01/rendered/DGM-02.png) | IDEF0 decomposition A0 | AS-IS |
| [DGM-03](diagrams/stage-01/rendered/DGM-03.png) | UML activity diagram: main production process | TO-BE |
| [DGM-04](diagrams/stage-01/rendered/DGM-04.png) | UML activity diagram: diagnostics, component replacement and repeat test | TO-BE |
| [DGM-05](diagrams/stage-01/rendered/DGM-05.png) | UML use case diagram | TO-BE |
| [DGM-06](diagrams/stage-01/rendered/DGM-06.png) | DFD level 1, Gane–Sarson notation | TO-BE |

Tools: diagrams.net (IDEF0, DFD) and PlantUML (UML); the reasons are in [`docs/stage-01/04-modeling-methodology.md`](docs/stage-01/04-modeling-methodology.md).

## Mapping to the Stage 1 assignment

| Assignment item | Where in the repository |
|---|---|
| Model of the processes to be automated in the chosen notation and CASE tool, including UML models | [`diagrams/stage-01/`](diagrams/stage-01/), [`docs/stage-01/03-business-processes.md`](docs/stage-01/03-business-processes.md) |
| Justification of the method, notation and CASE tool | [`docs/stage-01/04-modeling-methodology.md`](docs/stage-01/04-modeling-methodology.md) |
| Functional requirements derived from the model | [`docs/stage-01/05-functional-requirements.md`](docs/stage-01/05-functional-requirements.md) |
| Business-process KPIs | [`docs/stage-01/07-business-kpis.md`](docs/stage-01/07-business-kpis.md) |
| Non-functional requirements | [`docs/stage-01/06-nonfunctional-requirements.md`](docs/stage-01/06-nonfunctional-requirements.md) |
| 10–15 key requirements in EARS | [`docs/stage-01/08-ears-specification.md`](docs/stage-01/08-ears-specification.md) |
| An acceptance criterion for every EARS requirement | [`docs/stage-01/09-acceptance-criteria.md`](docs/stage-01/09-acceptance-criteria.md) |
| AI component requirements | [`docs/stage-01/10-ai-requirements.md`](docs/stage-01/10-ai-requirements.md) |
| Constitution: 5–7 principles in Spec Kit style | [`.specify/memory/constitution.md`](.specify/memory/constitution.md) |
| SDD: Specify → gate → Plan → gate → Tasks | [`specs/001-stage-one/`](specs/001-stage-one/), [`logs/human-gates.md`](logs/human-gates.md) |
| Traceability matrix EARS → model element → architecture element | [`docs/stage-01/11-traceability-matrix.md`](docs/stage-01/11-traceability-matrix.md) |
| AI agent activity log with the approving gate | [`logs/ai-activity-log.md`](logs/ai-activity-log.md) |
| What the AI agent did badly and why | [`logs/ai-errors-and-limitations.md`](logs/ai-errors-and-limitations.md) |

## Status (as of 2026-12-08)

- Specification version 0.3.3-draft. Version 0.3.2-draft was approved by the student at the internal gate HG-01b; amendment 0.3.3 awaits the student's confirmation.
- The plan was approved by the student at the internal gate HG-02; the tasks were submitted to gate HG-03 and are not yet approved. The constitution (0.3.0-draft) is not ratified.
- Internal gates are the student's decisions, not the teacher's. The teacher's review (TG-S1) has not been received yet; Stage 2 has not started.
- Stage 2 delivers the working AI agent prototype, the MCP integration and their demonstration; the prototype code and tests go to `src/` and `tests/`. Stage 3 focuses on technical and economic justification, TCO, implementation resources, operational metrics and risk assessment.
- Neither the system nor the AI component has been implemented, and the AI component has not been evaluated.

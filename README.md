# Вариант 5. Система автоматизации сборочного цеха — этап 1

**Русский** · [English](#english)

## Русский

Индивидуальный проект по дисциплине «Проектирование информационно-управляющих систем» (НИУ ВШЭ, МИЭМ, 2026/2027).
Тема: «Вариант 5. Проектирование системы автоматизации сборочного цеха производственной компании».
Студент: Мухамеш Набиль (Nabil Mouhamech), группа МПМИИ251.

В репозитории — результаты этапа 1 «Модель процессов и требования»: конституция, спецификация, план и задачи, модели процессов, требования и матрица трассируемости. Отчёт по этапу 1: [`submission/Variant_05_Stage_1_Short_Report_EN.pdf`](submission/Variant_05_Stage_1_Short_Report_EN.pdf) (английская версия).

### Структура

| Путь | Содержание |
|---|---|
| [`.specify/memory/constitution.md`](.specify/memory/constitution.md) | Конституция: 7 архитектурных принципов и ограничений CP-01 … CP-07 |
| [`specs/001-stage-one/`](specs/001-stage-one/) | Спецификация `spec.md` — единый источник истины; план `plan.md`; задачи `tasks.md` |
| [`docs/stage-01/`](docs/stage-01/) | Модели процессов (03), обоснование нотаций (04), 46 FR (05), 17 NFR (06), 9 KPI (07), 15 EARS (08), 74 критерия приёмки (09), требования к ИИ (10), матрица трассируемости (11), допущения и открытые вопросы (12) |
| [`docs/glossary.md`](docs/glossary.md) | Глоссарий |
| [`diagrams/stage-01/`](diagrams/stage-01/) | Шесть моделей: редактируемые исходники в `source/` (draw.io, PlantUML), изображения PNG и SVG в `rendered/`; английские версии — в подпапках `en/` |
| [`logs/`](logs/) | Журналы контрольных точек (human-gate), действий и ошибок ИИ-агента, проектных решений |
| [`validation/`](validation/) | Чек-лист соответствия заданию — статус требований |
| `src/`, `tests/` | Код и тесты прототипа — появятся на этапе 3 |
| [`submission/`](submission/) | Отчёт по этапу 1 (PDF) |

Анализ и требования написаны на русском языке; журналы и чек-лист ведутся на английском, цитаты в них — на русском.

### Модели процессов

| Модель | Нотация | Состояние |
|---|---|---|
| [DGM-01](diagrams/stage-01/rendered/DGM-01.png) | IDEF0, контекстная диаграмма A-0 | AS-IS |
| [DGM-02](diagrams/stage-01/rendered/DGM-02.png) | IDEF0, декомпозиция A0 | AS-IS |
| [DGM-03](diagrams/stage-01/rendered/DGM-03.png) | UML-диаграмма деятельности: основной процесс производства | TO-BE |
| [DGM-04](diagrams/stage-01/rendered/DGM-04.png) | UML-диаграмма деятельности: диагностика, замена комплектующего и повторный тест | TO-BE |
| [DGM-05](diagrams/stage-01/rendered/DGM-05.png) | UML-диаграмма вариантов использования | TO-BE |
| [DGM-06](diagrams/stage-01/rendered/DGM-06.png) | DFD уровня 1, нотация Гейна — Сарсона | TO-BE |

### Соответствие заданию этапа 1

| Пункт задания | Где в репозитории |
|---|---|
| Модель автоматизируемых процессов в выбранной нотации и CASE-средстве, включая UML-модели | `diagrams/stage-01/`, `docs/stage-01/03-business-processes.md` |
| Обоснование методологии, нотации и CASE-средства | `docs/stage-01/04-modeling-methodology.md` |
| Функциональные требования по построенной модели | `docs/stage-01/05-functional-requirements.md` |
| KPI бизнес-процессов | `docs/stage-01/07-business-kpis.md` |
| Нефункциональные требования | `docs/stage-01/06-nonfunctional-requirements.md` |
| 10–15 ключевых требований в нотации EARS | `docs/stage-01/08-ears-specification.md` |
| Критерий приёмки для каждого EARS-требования | `docs/stage-01/09-acceptance-criteria.md` |
| Требования к ИИ-компоненту | `docs/stage-01/10-ai-requirements.md` |
| Конституция: 5–7 принципов в стиле Spec Kit | `.specify/memory/constitution.md` |
| SDD: Specify → контрольная точка → Plan → контрольная точка → Tasks | `specs/001-stage-one/`, `logs/human-gates.md` |
| Матрица трассируемости EARS → элемент модели → элемент архитектуры | `docs/stage-01/11-traceability-matrix.md` |
| Журнал действий ИИ-агента с указанием контрольной точки | `logs/ai-activity-log.md` |
| Что ИИ-агент сделал плохо и почему | `logs/ai-errors-and-limitations.md` |

### Статус (на 2026-12-08)

- Спецификация — версия 0.3.3-draft. Версия 0.3.2-draft утверждена студентом на внутренней контрольной точке HG-01b; поправка 0.3.3 ждёт подтверждения студента.
- План утверждён студентом на внутренней контрольной точке HG-02; задачи переданы на контрольную точку HG-03 и пока не утверждены. Конституция (0.3.0-draft) не ратифицирована.
- Внутренние контрольные точки — решения студента, а не преподавателя. Рецензия преподавателя (TG-S1) ещё не получена; этап 2 не начат.
- Система и ИИ-компонент не реализованы, ИИ-компонент не оценивался.

---

## English

Individual project for the course «Design of Information Management Systems» (HSE University, MIEM, 2026/2027).
Topic: «Variant 5. Design of an automation system for the assembly workshop of a manufacturing company».
Student: Nabil Mouhamech (Мухамеш Набиль), group МПМИИ251.

This repository holds the results of Stage 1 «Process model and requirements»: constitution, specification, plan and tasks, process models, requirements and the traceability matrix. Stage 1 report: [`submission/Variant_05_Stage_1_Short_Report_EN.pdf`](submission/Variant_05_Stage_1_Short_Report_EN.pdf).

### Structure

| Path | Contents |
|---|---|
| [`.specify/memory/constitution.md`](.specify/memory/constitution.md) | Constitution: 7 architectural principles and constraints CP-01 … CP-07 |
| [`specs/001-stage-one/`](specs/001-stage-one/) | Specification `spec.md`, the single source of truth; plan `plan.md`; tasks `tasks.md` |
| [`docs/stage-01/`](docs/stage-01/) | Process models (03), choice of notations (04), 46 FR (05), 17 NFR (06), 9 KPI (07), 15 EARS (08), 74 acceptance criteria (09), AI requirements (10), traceability matrix (11), assumptions and open questions (12) |
| [`docs/glossary.md`](docs/glossary.md) | Glossary |
| [`diagrams/stage-01/`](diagrams/stage-01/) | The six models: editable sources in `source/` (draw.io, PlantUML), PNG and SVG images in `rendered/`; English versions in the `en/` subfolders |
| [`logs/`](logs/) | Logs of human gates, AI agent actions and errors, design decisions |
| [`validation/`](validation/) | Compliance checklist — requirement status |
| `src/`, `tests/` | Prototype code and tests — added in Stage 3 |
| [`submission/`](submission/) | Stage 1 report (PDF) |

The analysis and requirement documents are in Russian (the original); the logs and the checklist are in English with Russian quotes; the diagrams are provided in both languages.

### Process models

| Model | Notation | State |
|---|---|---|
| [DGM-01](diagrams/stage-01/rendered/en/DGM-01.png) | IDEF0 context diagram A-0 | AS-IS |
| [DGM-02](diagrams/stage-01/rendered/en/DGM-02.png) | IDEF0 decomposition A0 | AS-IS |
| [DGM-03](diagrams/stage-01/rendered/en/DGM-03.png) | UML activity diagram: main production process | TO-BE |
| [DGM-04](diagrams/stage-01/rendered/en/DGM-04.png) | UML activity diagram: diagnostics, component replacement and retest | TO-BE |
| [DGM-05](diagrams/stage-01/rendered/en/DGM-05.png) | UML use case diagram | TO-BE |
| [DGM-06](diagrams/stage-01/rendered/en/DGM-06.png) | DFD level 1, Gane–Sarson notation | TO-BE |

### Mapping to the Stage 1 assignment

| Assignment item | Where in the repository |
|---|---|
| Model of the processes to be automated in the chosen notation and CASE tool, including UML models | `diagrams/stage-01/`, `docs/stage-01/03-business-processes.md` |
| Justification of the method, notation and CASE tool | `docs/stage-01/04-modeling-methodology.md` |
| Functional requirements derived from the model | `docs/stage-01/05-functional-requirements.md` |
| Business-process KPIs | `docs/stage-01/07-business-kpis.md` |
| Non-functional requirements | `docs/stage-01/06-nonfunctional-requirements.md` |
| 10–15 key requirements in EARS | `docs/stage-01/08-ears-specification.md` |
| An acceptance criterion for every EARS requirement | `docs/stage-01/09-acceptance-criteria.md` |
| AI component requirements | `docs/stage-01/10-ai-requirements.md` |
| Constitution: 5–7 principles in Spec Kit style | `.specify/memory/constitution.md` |
| SDD: Specify → gate → Plan → gate → Tasks | `specs/001-stage-one/`, `logs/human-gates.md` |
| Traceability matrix EARS → model element → architecture element | `docs/stage-01/11-traceability-matrix.md` |
| AI agent activity log with the approving gate | `logs/ai-activity-log.md` |
| What the AI agent did badly and why | `logs/ai-errors-and-limitations.md` |

### Status (as of 2026-12-08)

- Specification version 0.3.3-draft. Version 0.3.2-draft was approved by the student at internal gate HG-01b; amendment 0.3.3 awaits the student's confirmation.
- The plan was approved by the student at internal gate HG-02; the tasks were submitted to gate HG-03 and are not yet approved. The constitution (0.3.0-draft) is not ratified.
- Internal gates are the student's decisions, not the teacher's. The teacher's review (TG-S1) has not been received yet; Stage 2 has not started.
- Neither the system nor the AI component has been implemented, and the AI component has not been evaluated.

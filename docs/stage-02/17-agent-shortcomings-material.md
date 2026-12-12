# 17. Material for the section “What the AI agent did badly and why”

> **Status: PRELIMINARY (TASK 09C).** TG-S1 has not been passed. Working material for the final combined report.

| Field | Value |
|---|---|
| Version | 0.1, 2026-12-11 (TASK 09C) |
| Purpose | SRC-01 p. 3 requires this section (1–2 pages) in the **final combined report**. The Stage 1 part is section 12.1 of the Stage 1 report. This file holds the Stage 2 part, so that nothing has to be reconstructed later |
| Source | `logs/ai-errors-and-limitations.md`. The E-numbers refer to it |

Two different agents are meant: the **development agent**, which wrote documents and code, and the **diagnostic agent**, the small language model inside the prototype.

## 1. The development agent

| What went wrong | Why | Found by | What was changed |
|---|---|---|---|
| Separate processes with a shared user and file system were called “isolation” (E-69) | The text described the intention, not the mechanism | Independent review | Containers with enforced limits; for every security claim the mechanism is named |
| The isolation tests could have been skipped while the run looked green (E-76) | One command was trusted without a cross-check | The agent | Skipped tests are counted and reported |
| It was assumed that the MCP library refuses unknown arguments. It dropped them silently (E-74) | A property of a library was assumed, not measured | The agent | Own check of the raw arguments, with tests |
| With the AI off, only the first request worked (E-82) | The test asked once only | First run with a benchmark | Tests repeat every fallback path |
| The first adapter for the model could not have run in the container (E-87) | Code was written for a server that was not there, without a stand-in | The agent, before first use | Scripted provider for tests |
| A function was reported as missing although it was on the screen; numbers were written from memory (E-90) | Text was written without looking at the running system | The agent | Numbers are calculated by scripts; the screen is checked first |
| Documents and diagrams fell behind the code: “not implemented”, an old number of triggers, the model server inside the wrong computer (E-92) | The code changed in several steps, the documents in fewer | The agent, final audit | Counts are checked by the validator; a control marked “implemented” must name its test |
| The measurement of the larger model started while the smaller one was still in memory (E-93) | The resume function unloaded only its own model | The agent, from its own console output | The run was stopped before a counted result existed; the check is now automatic |

**Pattern.** The agent was reliable in form and speed and unreliable in statements about things it had not looked at: properties of libraries, the state of the running system, numbers. The most serious errors in meaning came from outside review.

## 2. The diagnostic agent

| What went wrong | Why | What was changed |
|---|---|---|
| It followed commands hidden in the inspector's note (6 of 6 and 5 of 5 completed answers in TASK 09) | A language model does not separate data from instructions | The free text is no longer sent to it |
| It copied the example from the prompt word for word (E-84) | Small model, example with concrete identifiers | Examples in separate turns with invented parts |
| It explained one part and proposed another (6 of 66 answers of the 0.6B model) | Text generation without a link between fields | Check V9 |
| It almost never declined, although no part was at fault | It is trained to answer | Fallback and human check; not solved |
| It was slower than the limit (1.7B) or never finished when it had to call the tools itself | Hardware, number of model turns | Fixed tool order, 15-second limit, fallback |

## 3. Compromises that were accepted

1. **Safety before information.** Without the note the model cannot know more than the fallback rule. A wrong but convincing suggestion was judged worse than a missing one.
2. **Harness-made tool calls.** They are faster and easier to control, but they show less autonomy of the agent.
3. **Small local models.** No data leave the computers of the project and nothing is paid per call, but quality and speed are low.
4. **Synthetic data.** They make the prototype testable; they prove nothing about the workshop.

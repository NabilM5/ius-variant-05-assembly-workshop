# 04. Modelling method and tools

> English translation of the Russian original, which is kept locally (D-76). Quotations from the course materials are given in English translation.

| Field | Value |
|---|---|
| Version | 0.1.1-draft (2026-12-06) — the wording about DFD balancing in §3 (row DGM-06) and in the table of limitations in §4 was corrected: DFD balancing is the correspondence of the context flows CF-01 … CF-13 to the external flows of level 1; the link with A-0 is a cross-model mapping, not balancing (doc 03 §8.5, §8.6). The models and the requirements did not change; the correction was submitted to the student for review. 0.1-draft (2026-12-04) |
| Status | **Draft for HG-01b.** The set of tools (D-13) was approved by the student **on condition that the teacher accepts it** (OQ-20 is open) |
| Requirements of the assignment | TR-01: "Build a model of the processes to be automated using the chosen business-process modelling methodology/notation and the corresponding CASE tool"; TR-02: "Justify the choice of the modelling methodology/notation and of the CASE tool" (SRC-01 p. 1). The result of the stage is a "process model (UML/ARIS)" (SRC-01 p. 2) |
| Models | [`03-business-processes.md`](03-business-processes.md) |

## 1. What is required of the models

1. Show the processes of the workshop in two states — "as is" (AS-IS) and "to be" (TO-BE) — by successive decomposition (SRC-05 p. 3).
2. Derive the functional requirements from the models: "the business-process model defines the functional requirements for the corporate information system" (SRC-05 p. 23).
3. Define the boundary of the system and its users (Use Case, SRC-05 p. 59).
4. Show the data that the system receives, stores and outputs, including for the three reports (C-14 … C-17).
5. Make the "red line" of the AI component visible: the model proposes, the deterministic core executes, a human confirms (CP-05, D-14).

## 2. Comparison of notations

| Criterion | IDEF0 | UML Activity | ARIS eEPC | DFD |
|---|---|---|---|---|
| Purpose | Functional model: what a system or an organisation does and what controls it | Control and object flow: order of actions, decisions, loops, concurrency, performers (partitions) | Event-driven process chain: events → functions → events, with performers, documents and information systems | Data flows between processes, data stores and external entities |
| What it shows well | Inputs, controls, outputs, mechanisms (ICOM); boundary and context; hierarchy of functions | Branches and loops (repeat test, replacement check); who performs an action; call of a subprocess; signals | On one diagram — departments, documents, information systems and devices (SRC-14, T07@40 600); clear to a business customer | Which data come from where, where they are stored and where they go; a basis for the data model and the interfaces |
| What it does not show | Sequence and time (SRC-05 pp. 33–34) | Data structure; ICOM roles | Data structure (a separate ERM model is needed); strict execution semantics | Order of actions and conditions; physical flows |
| Standard | R 50.1.028-2001 (SRC-05 p. 40) | UML 2.5 (OMG) | ARIS methodology; no GOST/ISO standard | Yourdon — DeMarco and Gane — Sarson notations; balancing rule (SRC-05 pp. 64–67) |
| Place in the course | "For serious modelling of production the IDEF methodology has proved itself well" (SRC-05 p. 30); customers value IDEF0 as a top-level picture (SRC-14, T07@42 500) | "process model (UML/ARIS)" (SRC-01 p. 2); UML skills are a learning outcome (SRC-21 pp. 3, 6) | ARIS Express is a tool of the course (SRC-20 p. 2; SRC-14, T07@39 400); EPC is "the most frequently used model" (T07@40 600) | "Most often … as a supplement to a business-process model made in IDEF0" (SRC-05 pp. 64–67) |
| Use in the project | DGM-01, DGM-02 (AS-IS) | DGM-03, DGM-04 (TO-BE) | Not used; conditional DGM-07 (OQ-20) | DGM-06 (TO-BE) |

**UML Use Case** (DGM-05) is used in addition — for the system boundary, the actors and the general functional requirements (SRC-05 p. 59). **BPMN 2.0** (SRC-05 pp. 43–50) was considered and not chosen: it solves the same task as UML Activity, and the assignment names "UML/ARIS".

## 3. Choice of notation for each model

| Model | Notation | Why this one | Why not another |
|---|---|---|---|
| DGM-01, DGM-02 (AS-IS) | IDEF0 | A production workshop with strict inputs, controls and outputs; the boundary of automation is visible through ICOM; there is a Russian standard; the course recommends IDEF for production | UML Activity and eEPC in AS-IS would impose a sequence that the case does not give (the place of incoming inspection is assumption A-06) |
| DGM-03, DGM-04 (TO-BE) | UML Activity | In TO-BE the order, the conditions and the loops matter (reconciliation with a repeat, loop over N products, repeat test, replacement check). Partitions make it visible that the AI partition contains only the draft recommendation. Satisfies "UML/ARIS" | eEPC is the notation the teacher calls convenient for detailing (T07@42 500). But ARIS Express is officially supported only on Windows (EXT-01), and the project is done on macOS. Therefore eEPC is kept as the conditional DGM-07 — on the teacher's request (OQ-20) |
| DGM-05 (TO-BE) | UML Use Case | System boundary, user roles, link UR → system functions | Other notations do not show the system boundary and the users |
| DGM-06 (TO-BE) | DFD (Gane — Sarson), level 1 | Supplements IDEF0 (SRC-05 pp. 64–67); shows the data stores needed for the three reports. DFD balancing is checked against the context flows CF-01 … CF-13 (doc 03 §8.5); the link with A-0 is a cross-model mapping (§8.6), not balancing: IDEF0 arrows, including physical [P] ones, are not data flows | A TO-BE IDEF0 would repeat DGM-02; UML Activity does not show data stores. Gane — Sarson was chosen for the distinct symbols of a process, a data store and an entity (D-23) |

## 4. Tools

| Tool | Version | Purpose | Source format |
|---|---|---|---|
| PlantUML | 1.2026.10 (Homebrew) | UML Activity and Use Case (DGM-03 … DGM-05) | `.puml` — text |
| Graphviz | 16.1.2 (Homebrew) | Use Case layout in PlantUML (EXT-02) | — |
| OpenJDK | 27.0.1.1 (Homebrew; updated when PlantUML was installed, E-14) | Runtime for PlantUML | — |
| diagrams.net (draw.io desktop) | 32.7.4 (Homebrew cask) | IDEF0 and DFD (DGM-01, DGM-02, DGM-06); export to SVG and PNG from the command line | `.drawio` — uncompressed XML |
| Python 3 | system | Generator of `.drawio` (`diagrams/stage-01/tools/gen_drawio.py`), validator, executable model of the rules | `.py` |

Installation was done on 2026-12-04 with the student's permission ("I authorize installation of PlantUML, Graphviz if required, and diagrams.net through Homebrew, after verifying package names and availability."). Public rendering servers are not used.

### 4.1 This is not an integrated CASE tool

A CASE tool is "hardware and software that implement the chosen methodology, models and notations" (SRC-05 p. 29). The chosen set implements the **notations** (it draws diagrams by the rules), but it **is not an integrated CASE tool with a shared repository**:

| Capability of an integrated CASE tool (ARIS, Business Studio, Enterprise Architect) | In our set | How it is compensated |
|---|---|---|
| A single object repository: a function, a document, a role is one object on all diagrams | No. Each diagram is a separate file; the same object is drawn again | Common IDs from the specification (BP, ACT, ENT, FR, DGM; ICOM codes, P, D, E, F, UC) and semantic attributes in `.drawio` (`kind`, `code`, `from`, `to`, `icom`) |
| Automatic consistency between diagrams (renaming, balancing) | No | Script checks: ICOM balancing DGM-01 ↔ DGM-02 (M2d), DFD balancing: context flows ↔ external flows of level 1 (M3h); cross-model mapping of the A-0 arrows to TO-BE (M3i), FR references to model elements (Y4), synchronisation of the FR/NFR tables (Y1, Y2) |
| Checking the notation rules while drawing | No | Structural checks M1 … M5 of the validator on the sources |
| Model reports, process simulation, cost analysis (ABC) | No | Executable model of the counting and life-cycle rules (`reference_model.py`) — only for rules, not for process simulation |
| Collaboration and version control inside the tool | No | Git (text sources; line-by-line comparison of versions) |

**Conclusion.** The set is suitable if the teacher accepts a "CASE tool" as a bundle of modelling tools with consistency checked by scripts. If an integrated CASE tool is required (ARIS Express or another), models DGM-03/DGM-04 can be moved to eEPC (the conditional DGM-07), and the other models redrawn in the chosen tool. The decision is the teacher's (OQ-20); decision D-13 was approved by the student **on condition that the teacher accepts it**.

## 5. Reproducible procedure

| Step | Command (from the repository root) | Result |
|---|---|---|
| 1. Generate `.drawio` for IDEF0 and DFD (only if the source has not yet been edited by hand) | `python3 diagrams/stage-01/tools/gen_drawio.py` (without `--force` existing files are not overwritten) | `diagrams/stage-01/source/DGM-01-…`, `DGM-02-…`, `DGM-06-….drawio` |
| 2. Render all models locally | `sh diagrams/stage-01/render.sh` | `diagrams/stage-01/rendered/DGM-0x.svg` and `.png` |
| 3. Copy the FR/NFR tables and the traceability matrix from the specification | `python3 validation/scripts/sync_requirements.py` | Blocks between the markers in documents 05, 06, 11 |
| 4. Check the models and the requirements | `python3 validation/scripts/validate_hg01.py` | PASS/FAIL report by groups C, S, I, T, V, N, X, K, M, Q, Y |
| 5. Check the sensitivity of the executable model | `python3 validation/scripts/reference_model_mutations.py` | Every deliberately broken rule must be detected |
| 6. Inspect the PNG visually | by hand | A mark in `03-business-processes.md` §9 |

**Source-of-truth rule for `.drawio` (D-28).** While a file is produced by the generator, the generator is the source of truth. After any manual edit in diagrams.net the `.drawio` file becomes the source of truth, and the generator must not be run with `--force`, otherwise the edit is lost. As of 2026-12-04 there were no manual edits: the changes of DGM-06 (symbol E5, labels F12 and F27) were made in the generator, after which DGM-01 and DGM-02 were regenerated byte-identical.

**The reference render is PNG.** An SVG exported by diagrams.net stores labels as HTML inside `foreignObject`. Browsers show it, but some viewers and converters (for example, when inserting into a report) do not display the text. Therefore PNG (scale 1.5) is used for the report and for viewing; SVG is kept as a vector copy.

## 6. Deviations from the notations and limitations

| Model | Deviation or limitation | Why it is acceptable | Label |
|---|---|---|---|
| DGM-01, DGM-02 | The marks [P]/[I] and the line thickness for physical and information arrows | R 50.1.028-2001 does not distinguish them; the convention is stated in the legend as a convention of the project | DESIGN_DECISION |
| DGM-01, DGM-02 | Simplified frame: "Node — Title — Number"; the author, date, status and reader fields of the standard form are not reproduced | The version and the date are given in the title; the author — in the document metadata | DESIGN_DECISION |
| DGM-02 | High density: 6 boxes, 34 arrows, about 30 crossings (shown as arcs) | Six functions are needed to cover BP-01 … BP-09; further decomposition (A4) is in the TO-BE model DGM-04 | — |
| DGM-03, DGM-04 | The "call behaviour" symbol (the rake) is missing in PlantUML — the text "call behaviour → DGM-04" is used instead | The meaning is conveyed; a limitation of the tool | Tool limitation |
| DGM-03 | The loop "for each of the N products" is shown as a `while` loop, not as an expansion region | PlantUML does not support expansion regions | Tool limitation |
| DGM-04 | Sending and accepting a signal (4.10, 4.12) are given by the stereotypes `<<sendSignal>>`, `<<acceptEvent>>`, not by the short syntax `>`/`<` | In PlantUML 1.2026.10 `>`/`<` are not recognised as shapes (syntax error in the first render); the stereotypes give the standard UML shapes for sending and accepting a signal. This is not a deviation from the notation — it is a feature of how it is written | Tool feature |
| DGM-04 | The diamond "Is the item admissible?" is drawn in the "Workshop foreman" partition | PlantUML puts the loop diamond into the partition of the return action; the check is performed by the core (4.13) | Tool limitation |
| DGM-03, DGM-04 | The decision condition is written as a question in the diamond, the branches as guard conditions in brackets | A common PlantUML convention; the guard conditions are mutually exclusive | — |
| DGM-05 | The «extend» label partly lies on its line; two associations on the right cross | Readability is not affected; automatic Graphviz layout | Tool limitation |
| DGM-06 | The Gane — Sarson symbols are built from basic diagrams.net shapes; duplicate marks are separate strokes | diagrams.net has no special Gane — Sarson DFD library | Tool limitation |
| DGM-06 | The context DFD (level 0) is replaced by a boundary table with a balancing check | The context is already shown in DGM-01 and DGM-05; the table is checked by a script (D-23) | DESIGN_DECISION |
| All | The visual check was done by the AI agent on the PNG; the student has not yet looked at the renders | Layout errors that the agent did not notice are possible | Verification limitation |

## 7. How the models define the requirements

1. Every action, function, flow and use case of the TO-BE models is mapped to an FR (`05-functional-requirements.md` §3). The validator checks that every FR has a model element (Y3) and that every named element exists (Y4).
2. Model elements without an FR are analysed separately: they are physical actions of people (A-15, A-23) or physical flows that the system only records (05, §3).
3. Checking the FRs against the models revealed discrepancies that were corrected in TASK 03: the record of the transfer to the rejects department was missing in the DFD data stores (FR-13); double CR types (FR-27, FR-28); a rule mixed with a request (FR-36); missing scenarios for two specified behaviours (ACS-46, ACS-47).
4. The rules that the models only depict (report counting, life cycle, replacement conditions) were checked by execution on reference scenarios (`reference_model.py`, groups Q of the validator).

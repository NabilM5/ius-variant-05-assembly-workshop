# 11. Traceability matrix (preliminary)

> English translation of the Russian original, which is kept locally (D-76). IDs and links are unchanged; the generated tables are given in English.

| Field | Value |
|---|---|
| Version | 0.3.1-draft (2026-12-05, TASK 05). Versions 0.1, 0.2 and 0.3 — in commits `d6f63df`, `5aa076b` and `a34c26d` |
| Status | **Preliminary, for HG-01b.** Not approved by the student, not reviewed by the teacher |
| Basis | TR-11 (SRC-01 p. 1): "requirement (EARS) → element of the process model → future element of the architecture"; CP-03.R1 (constitution 0.3.0-draft): source → BG → BP → element of the process model → UR → FR → EARS (for the selected FRs) → AC / ACS → ARCH |
| How it is updated | Sections §1 … §5 and §8 are **generated** by `python3 validation/scripts/sync_requirements.py` from the spec (§5.1, §14, §15, §15.1, §16, §16.1, §17, §22.1) and from `05-functional-requirements.md` §3 (BP, model elements). They are not edited by hand. §6, §7, §9, §10 are maintained by hand; the validator checks their completeness |

**What changed in version 0.3.1 (TASK 05).**
- FR-46 (justification for a repeat test, BR-21), ENT-23, BR-24 (event time), ACS-55, AC-73, AC-74, AIM-11 were added; the generated sections were updated by the script.
- In §6 the rows AI-09, AI-10, AI-14 … AI-16, AI-18 refer to AIM-01 … AIM-11; AI-16 — to the "gate" metrics G1–G5 (D-47).
- The role of each AC for EARS (direct / boundary or regression / complementary) is in doc 09 §4; the coverage rule is D-48.

**What changed in version 0.3.**
- The chain was extended with the links EARS, AC and ARCH (previously `PENDING`); FR-42 … FR-45 were added.
- Separate tables for NFRs (§3), KPIs (§4), reports (§5) and AI requirements (§6).
- Forward and backward checks are calculated by the script (§8), not written by hand.

**Warning about ARCH.** ARCH-01 … ARCH-10 are **preliminary responsibility areas** (spec §22.1, D-41) to which the requirements are traced. This is not an architecture: infrastructure, DBMS, deployment, the implementation of an MCP server and the interface are not chosen and will be chosen at Stage 2 after HG-01b and TG-S1.

## 1. Forward tracing of the FRs

Source → BG → BP → model elements → UR → FR → EARS → AC → ACS → ARCH. "—" in the EARS column means that the FR was not selected for EARS wording (doc 08 §2); it is checked by AC and ACS.

<!-- TRACE:BEGIN -->
| Source | BG | BP | Model elements (DGM) | UR | FR | EARS | AC | ACS | ARCH (prelim.) |
|---|---|---|---|---|---|---|---|---|---|
| C-02, C-07; A-03, A-05 | BG-01 | BP-01 | DGM-01: C1; DGM-02: A1; DGM-03: 3.1, 3.2, 3.4; DGM-05: UC-01; DGM-06: P1, F01, F02, F07 | UR-01 | FR-01 | — | AC-02, AC-03, AC-04 | ACS-38, ACS-01 | ARCH-01 |
| C-02; A-03 | BG-01 | BP-01 | DGM-01: C1, C2; DGM-02: A1; DGM-03: 3.3, 3.4; DGM-05: UC-01; DGM-06: P1, F03, F07 | UR-01 | FR-02 | — | AC-01, AC-04 | ACS-27, ACS-25 | ARCH-01 |
| C-07 | BG-01, BG-03 | BP-01 | DGM-01: I2; DGM-02: A1; DGM-03: 3.5, 3.12; DGM-05: UC-02; DGM-06: P1, F04, F08 | UR-02 | FR-03 | — | — | ACS-01, ACS-02 | ARCH-02 |
| C-07; A-20; BR-01, BR-02 | BG-01, BG-03 | BP-01 | DGM-02: A1; DGM-03: 3.6, 3.7, 3.8; DGM-05: UC-02; DGM-06: P1, F05, F06 | UR-02 | FR-04 | EARS-02 | AC-05, AC-06, AC-07, AC-08 | ACS-01, ACS-02 | ARCH-02 |
| C-05; A-06 | BG-02 | BP-02 | DGM-02: A2; DGM-03: 3.9; DGM-05: UC-03; DGM-06: P2, F09, F10 | UR-03 | FR-05 | — | AC-10 | ACS-39, ACS-03 | ARCH-04 |
| C-05; A-21; BR-04, BR-20 | BG-02, BG-03 | BP-02 | DGM-03: 3.10; DGM-05: UC-03; DGM-06: P2, F11, F12 | UR-03 | FR-06 | EARS-03 | AC-09, AC-11 | ACS-03, ACS-26 | ARCH-04 |
| C-08, C-16; A-05; BR-05, BR-19 | BG-01, BG-02 | BP-03 | DGM-02: A3; DGM-03: 3.14; DGM-05: UC-04; DGM-06: P3, F16, F17, F18, F19 | UR-04 | FR-07 | EARS-04 | AC-12, AC-13, AC-14 | ACS-04, ACS-36 | ARCH-03 |
| BR-01, BR-03, BR-15 | BG-02 | BP-03 | DGM-03: 3.13, 3.14; DGM-05: UC-04; DGM-06: P3, F15 | UR-04 | FR-08 | — | AC-58 | ACS-04, ACS-05 | ARCH-03 |
| C-09; BR-21 | BG-02 | BP-04 | DGM-02: A4; DGM-03: 3.15; DGM-04: 4.20; DGM-05: UC-05; DGM-06: P4, F20, F22, F27 | UR-05 | FR-09 | EARS-05 | AC-15, AC-16, AC-17, AC-59, AC-73 | ACS-43, ACS-06, ACS-36, ACS-49 | ARCH-04 |
| C-09, C-10; BR-06, BR-16 | BG-02 | BP-04 | DGM-03: 3.16; DGM-05: UC-05; DGM-06: P4, F23 | UR-05 | FR-10 | EARS-06 | AC-18, AC-19, AC-20 | ACS-06, ACS-10 | ARCH-04 |
| C-10; BR-17; D-21 | BG-02 | BP-05 | DGM-04: 4.8; DGM-05: UC-06; DGM-06: P4, F27 | UR-06 | FR-11 | EARS-07 | AC-21, AC-22, AC-23, AC-24 | ACS-16, ACS-30 | ARCH-05 |
| C-10; A-07 | BG-02, BG-03 | BP-05, BP-02 | DGM-03: 3.11; DGM-04: 4.9, 4.11; DGM-05: UC-08; DGM-06: P2, P4, F14, F27, F28 | UR-15 | FR-12 | — | — | ACS-07 | ARCH-05 |
| C-10; A-08; BR-09 | BG-02, BG-03 | BP-02, BP-05 | DGM-01: O4; DGM-02: A2, A4; DGM-03: 3.11; DGM-04: 4.17; DGM-05: UC-09; DGM-06: F12, F13, F27, F30 | UR-15 | FR-13 | — | — | ACS-42, ACS-46 | ARCH-05 |
| C-11; A-09; BR-06, BR-07 | BG-01 | BP-06 | DGM-02: A5; DGM-03: 3.17, 3.18; DGM-05: UC-10; DGM-06: P5, F32, F33 | UR-08 | FR-14 | EARS-09 | AC-19, AC-31, AC-32, AC-33 | ACS-24, ACS-09, ACS-10 | ARCH-06 |
| C-11; A-04 | BG-01 | BP-06 | DGM-01: O2; DGM-03: 3.18; DGM-05: UC-10; DGM-06: P5, F33, F36, F37 | UR-08 | FR-15 | — | AC-32 | ACS-24 | ARCH-06 |
| C-12; BR-10, BR-18 | BG-03 | BP-07 | DGM-03: 3.19, 3.20, 3.21; DGM-05: UC-11; DGM-06: P5, F31, F34 | UR-09 | FR-16 | EARS-10 | AC-34, AC-35, AC-36, AC-37 | ACS-13, ACS-44 | ARCH-06 |
| C-13; A-10; BR-11 | BG-03 | BP-08 | DGM-01: O3; DGM-03: 3.22, 3.23; DGM-05: UC-12; DGM-06: P5, F34, F35 | UR-10 | FR-17 | EARS-11 | AC-38, AC-39, AC-40, AC-66 | ACS-37, ACS-12, ACS-21 | ARCH-06 |
| TG-11 | BG-02 | BP-04, BP-05 | DGM-05: UC-18; DGM-06: D1, D3, D4 | UR-14 | FR-18 | — | — | ACS-22 | ARCH-01 |
| D-14; §18 | BG-05 | BP-05 | DGM-04: 4.1; DGM-05: UC-07; DGM-06: P4, F21 | UR-07 | FR-19 | EARS-15 | AC-49, AC-54, AC-55, AC-56, AC-57 | ACS-16 | ARCH-10 |
| CP-04, CP-05 | BG-05 | BP-05 | DGM-04: 4.2, 4.3; DGM-05: UC-07; DGM-06: P4 | UR-07 | FR-20 | EARS-13 | AC-46, AC-47, AC-48, AC-49, AC-50, AC-53, AC-72 | ACS-16, ACS-17, ACS-23 | ARCH-10 |
| CP-05; BR-13, BR-17; D-21 | BG-05 | BP-05 | DGM-04: 4.5; DGM-05: UC-06; DGM-06: F20 | UR-07 | FR-21 | — | AC-24, AC-54 | ACS-16, ACS-29 | ARCH-10 |
| CP-04; TR-08 | BG-05 | BP-05 | DGM-04: 4.3, 4.4; DGM-05: UC-06; DGM-06: P4, F21, F26 | UR-07 | FR-22 | EARS-14 | AC-51, AC-52, AC-53, AC-56, AC-72 | ACS-18, ACS-35 | ARCH-04 |
| C-15; A-18; BR-14, BR-19 | BG-01, BG-04 | BP-09 | DGM-01: O5; DGM-02: A6; DGM-05: UC-14; DGM-06: P6, F40, F41, F43, F44 | UR-11 | FR-23 | EARS-12 | AC-41, AC-42, AC-43, AC-44, AC-45 | ACS-20, ACS-28 | ARCH-07 |
| C-16; A-11, A-18 | BG-02, BG-04 | BP-09 | DGM-05: UC-15; DGM-06: P6, F41, F42, F45 | UR-11 | FR-24 | — | AC-11, AC-68 | ACS-14, ACS-26 | ARCH-07 |
| C-17; A-12, A-18 | BG-02, BG-04 | BP-09 | DGM-05: UC-16; DGM-06: P6, F42, F46 | UR-11 | FR-25 | — | AC-11, AC-69, AC-70 | ACS-15, ACS-26, ACS-29 | ARCH-07 |
| C-14; A-13 | BG-04 | BP-09 | DGM-01: M4; DGM-02: A6; DGM-05: UC-17; DGM-06: P6, E7, F38, F39 | UR-12 | FR-26 | — | AC-45, AC-71 | ACS-40, ACS-19 | ARCH-07 |
| CP-06 | — (supporting, CP-06) | BP-10 | DGM-05: UC-19 | UR-13 | FR-27 | — | — | ACS-45 | ARCH-09 |
| SRC-11 pp. 5–6; CP-06 | BG-01 | BP-10 | DGM-01: C2; DGM-05: UC-19; DGM-06: D2 | UR-13 | FR-28 | — | — | ACS-25 | ARCH-08 |
| CP-07; BR-12 | BG-02 (supporting, CP-07) | BP-10 | DGM-05: UC-19 | UR-13, UR-14 | FR-29 | — | AC-65 | ACS-11, ACS-22, ACS-41 | ARCH-09 |
| C-11, C-13; BG-03; D-22 | BG-03 | BP-06, BP-08 | DGM-01: O2, O3; DGM-03: 3.18, 3.22; DGM-05: UC-10, UC-12; DGM-06: F36, F37 | UR-08, UR-10 | FR-30 | — | — | ACS-24, ACS-37 | ARCH-06 |
| C-02; A-03, A-05; D-21 | BG-01 | BP-01 | DGM-03: 3.4, 3.25, 3.26; DGM-05: UC-01; DGM-06: P1, F07 | UR-01 | FR-31 | EARS-01 | AC-01, AC-02, AC-03, AC-04 | ACS-27, ACS-38 | ARCH-01 |
| C-10; BR-17; D-21 | BG-02 | BP-05 | DGM-04: 4.6, 4.7; DGM-05: UC-06; DGM-06: P4, F20, F27 | UR-06 | FR-32 | — | AC-21, AC-22, AC-23 | ACS-16, ACS-29, ACS-30, ACS-34 | ARCH-04 |
| C-10; A-19; BR-08; D-24 | BG-02 | BP-05 | DGM-04: 4.12, 4.13, 4.14; DGM-05: UC-08; DGM-06: P4, F24, F29 | UR-15 | FR-33 | EARS-08 | AC-25, AC-26, AC-27, AC-28, AC-29, AC-30 | ACS-07, ACS-08, ACS-31, ACS-32, ACS-47 | ARCH-05 |
| C-10; A-23; BR-09, BR-19 | BG-02 | BP-05 | DGM-04: 4.15, 4.16; DGM-05: UC-08; DGM-06: P4, F23, F25 | UR-15 | FR-34 | — | AC-14, AC-25 | ACS-07, ACS-36 | ARCH-05 |
| C-10; A-23; BR-19 | BG-02 | BP-05 | DGM-04: 4.18, 4.19; DGM-05: UC-08; DGM-06: P4, F20, F23 | UR-06 | FR-35 | — | — | ACS-34 | ARCH-05 |
| C-13; BR-18; D-21 | BG-01, BG-03 | BP-08 | DGM-03: 3.24; DGM-05: UC-12; DGM-06: P5, F33, F35 | UR-10 | FR-36 | — | AC-39, AC-67 | ACS-37, ACS-33 | ARCH-06 |
| A-18; D-21 | BG-01, BG-04 | BP-09 | DGM-05: UC-14; DGM-06: P6, F41, F44 | UR-11 | FR-37 | — | AC-42 | ACS-28 | ARCH-07 |
| C-06; A-07, A-20; D-22 | BG-03 | BP-01, BP-05 | DGM-03: 3.7, 3.11; DGM-04: 4.10; DGM-05: UC-02, UC-08; DGM-06: E1, F06, F14, F28 | UR-02 | FR-38 | — | — | ACS-02, ACS-07 | ARCH-02 |
| CP-06; BR-12 | — (supporting, CP-06) | BP-10 | DGM-05: UC-19 | UR-13 | FR-39 | — | AC-65 | ACS-41, ACS-11 | ARCH-09 |
| CP-06 | — (supporting, CP-06) | BP-10 | DGM-05: UC-19 | UR-13 | FR-40 | — | — | ACS-41 | ARCH-09 |
| C-13; BR-18; D-21 | BG-03 | BP-08 | DGM-03: 3.21; DGM-05: UC-12; DGM-06: P5, F35 | UR-10 | FR-41 | — | — | ACS-13, ACS-33 | ARCH-06 |
| C-10; BR-23; D-35 | BG-02 | BP-05 | DGM-02: A4; DGM-04: 4.22, 4.23, 4.24; DGM-05: UC-06; DGM-06: P4, F20, F23 | UR-06 | FR-42 | — | AC-55, AC-60, AC-61, AC-62, AC-63 | ACS-48, ACS-50, ACS-52 | ARCH-04 |
| C-10; D-35 | BG-02, BG-05 | BP-05 | DGM-03: 3.16; DGM-04: 4.11, 4.22; DGM-05: UC-06, UC-08; DGM-06: P4, F21, F22, F26 | UR-06, UR-15 | FR-43 | — | AC-64 | ACS-51, ACS-48 | ARCH-04 |
| C-07, C-17; A-24; D-36 | BG-02 | BP-01 | DGM-01: I2; DGM-02: A1; DGM-03: 3.5, 3.12; DGM-05: UC-02; DGM-06: P1, F08 | UR-02 | FR-44 | — | AC-70 | ACS-54 | ARCH-02 |
| C-14; A-25; BR-22; D-36 | BG-04 | BP-09 | DGM-01: M4; DGM-02: A6; DGM-05: UC-17; DGM-06: P6, F38, F39 | UR-12 | FR-45 | — | AC-44, AC-70 | ACS-53 | ARCH-07 |
| C-09, C-10; A-26; BR-21; D-50 | BG-02 | BP-05 | DGM-04: 4.25, 4.26; DGM-05: UC-06; DGM-06: P4, F20, F23 | UR-06 | FR-46 | — | AC-73, AC-74 | ACS-55, ACS-49 | ARCH-04 |
<!-- TRACE:END -->

## 2. EARS requirements: FR → EARS → AC → ARCH

<!-- TRACE:EARS:BEGIN -->
| EARS | Pattern | FR | BR | BP | Model element | AC | ARCH (prelim.) |
|---|---|---|---|---|---|---|---|
| EARS-01 | Event-driven | FR-31 | BR-05 | BP-01 | DGM-03: 3.2, 3.3 → 3.4; DGM-06: P1, F07 | AC-01 … AC-04 | ARCH-01 |
| EARS-02 | Unwanted behaviour | FR-04 | BR-01, BR-02 | BP-01 | DGM-03: 3.6 → 3.7; DGM-06: P1, F05 | AC-05 … AC-08 | ARCH-02 |
| EARS-03 | Event-driven | FR-06 | BR-04, BR-20 | BP-02 | DGM-03: 3.9 → 3.10; DGM-06: P2, F10, F12 | AC-09 … AC-11 | ARCH-04 |
| EARS-04 | Event-driven | FR-07 | BR-05, BR-19 | BP-03 | DGM-03: 3.14; DGM-06: P3, F17, F19 | AC-12 … AC-14 | ARCH-03 |
| EARS-05 | Ubiquitous | FR-09 | BR-16 | BP-04 | DGM-03: 3.15; DGM-04: 4.20; DGM-06: P4, F20, F27 | AC-15 … AC-17 | ARCH-04 |
| EARS-06 | Event-driven | FR-10 | BR-06, BR-16 | BP-04 | DGM-03: 3.15 → 3.16; DGM-04: initial node; DGM-06: P4, F23 | AC-18 … AC-20 | ARCH-04 |
| EARS-07 | Unwanted behaviour | FR-11 | BR-17 | BP-05 | DGM-04: 4.7 → 4.8 | AC-21 … AC-24 | ARCH-05 |
| EARS-08 | Unwanted behaviour | FR-33 | BR-08 | BP-05 | DGM-04: 4.13 → 4.14; DGM-06: P4, F24, F29 | AC-25 … AC-30 | ARCH-05 |
| EARS-09 | Unwanted behaviour | FR-14 | BR-07 | BP-06 | DGM-03: 3.17 (loop "Number already exists?"); DGM-06: P5, F33 | AC-31 … AC-33 | ARCH-06 |
| EARS-10 | Event-driven | FR-16 | BR-10, BR-18 | BP-07 | DGM-03: 3.19, 3.20 → 3.21; DGM-06: P5, F31, F34 | AC-34 … AC-37 | ARCH-06 |
| EARS-11 | State-driven | FR-17 | BR-11, BR-18 | BP-08 | DGM-03: 3.21 → 3.22 | AC-38 … AC-40 | ARCH-06 |
| EARS-12 | Ubiquitous | FR-23 | BR-14, BR-19, BR-22 | BP-09 | DGM-05: UC-14; DGM-06: P6, F41, F44 | AC-41 … AC-45 | ARCH-07 |
| EARS-13 | Unwanted behaviour | FR-20 | BR-13 | BP-05 | DGM-04: 4.1 → decision "Response received in time and passed validation?" → 4.3 | AC-46 … AC-50 | ARCH-10 |
| EARS-14 | Unwanted behaviour | FR-22 | BR-13 | BP-05 | DGM-04: 4.3, 4.4 | AC-51 … AC-53, AC-72 | ARCH-10, ARCH-04 |
| EARS-15 | Optional | FR-19 | BR-13, BR-17 | BP-05 | DGM-04: 4.1, 4.2; DGM-05: UC-07 «extend» UC-06 | AC-54 … AC-57 | ARCH-10 |
<!-- TRACE:EARS:END -->

## 3. Non-functional requirements

The ARCH column is derived through the FRs that the NFR refers to; an NFR without a reference to an FR is a cross-cutting property of all areas.

<!-- TRACE:NFR:BEGIN -->
| NFR | Attribute | Criticality class | Tracing (spec §17) | KPI | ARCH (prelim.) |
|---|---|---|---|---|---|
| NFR-01 | Ease of input | Business operational | BP-04; FR-09 | — | ARCH-04 |
| NFR-02 | Response time | Business operational | BP-01 … BP-08 | — | cross-cutting (all areas) |
| NFR-03 | Report generation time | Office productivity (reporting — example of SRC-06 p. 12) | BP-09; FR-23 … FR-25 | KPI-01 | ARCH-07 |
| NFR-04 | Availability | Business operational ("hours + planned windows", SRC-08 p. 26) | BG-01 | — | cross-cutting (all areas) |
| NFR-05 | Recovery | Business operational | CP-06 | — | cross-cutting (all areas) |
| NFR-06 | Least privilege | Business operational | BR-12; FR-39; ACS-11 | — | ARCH-09 |
| NFR-07 | Auditability | Business operational | CP-07; FR-29 | — | ARCH-09 |
| NFR-08 | Uniqueness | Business operational | BR-07; FR-14; ACS-09 | — | ARCH-06 |
| NFR-09 | Spreadsheet import | Office productivity | FR-26; ACS-19, ACS-40 | — | ARCH-07 |
| NFR-10 | Exchange with departments | Business operational | BG-03; FR-30, FR-38 | — | ARCH-02, ARCH-06 |
| NFR-11 | AI response time | Business operational | FR-19, FR-22; ACS-18 | — | ARCH-04, ARCH-10 |
| NFR-12 | Degradation | Business operational | CP-04; SC-05 | — | cross-cutting (all areas) |
| NFR-13 | Reproducibility of models | — (design constraint) | CP-07; TR-02 | — | cross-cutting (all areas) |
| NFR-14 | Language | Business operational | BG-03 | — | cross-cutting (all areas) |
| NFR-15 | Personal data protection | Business operational | RPT-02; CP-06 | — | cross-cutting (all areas) |
| NFR-16 | Reproducibility of reports | Business operational | CP-04; FR-23 … FR-25 | KPI-01, KPI-02, KPI-03 | ARCH-07 |
| NFR-17 | Immutability of evidence | Business operational | CP-06, CP-07; FR-09, FR-11, FR-32 | KPI-03 | ARCH-04, ARCH-05 |
<!-- TRACE:NFR:END -->

## 4. KPI

<!-- TRACE:KPI:BEGIN -->
| KPI | Name | Class | Goal and process | FR | NFR | Related reports (named in the KPI definition) | ARCH (prelim.) |
|---|---|---|---|---|---|---|---|
| KPI-01 | Output of assembled computers per period | Process effectiveness | BG-01; BP-03 (as part of BP-00) | FR-07, FR-23, FR-45 | NFR-03, NFR-16 | RPT-01 | ARCH-03, ARCH-07 |
| KPI-02 | Mean lead time of a product from assembly to handover | Process efficiency (time) | BG-01; BP-03 … BP-07 | FR-07, FR-16 | NFR-16 | — | ARCH-03, ARCH-06 |
| KPI-03 | Share of products that passed the final test at the first attempt (FPY) | Quality of the products and the assembly process | BG-02; BP-04 | FR-09, FR-10 | NFR-16, NFR-17 | RPT-02, RPT-03 | ARCH-04 |
| KPI-04 | Defect rate at incoming inspection | Quality of the incoming components | BG-02; BP-02 | FR-05, FR-06, FR-44 | — | — | ARCH-02, ARCH-04 |
| KPI-05 | Failure rate of an item type at final inspection | Quality of the components in the products | BG-02; BP-05 | FR-07, FR-11, FR-25, FR-34, FR-44 | — | RPT-03 | ARCH-02, ARCH-03, ARCH-05, ARCH-07 |
| KPI-06 | Share of assembly errors among the established causes of failures | Assembly quality | BG-02; BP-05 | FR-24, FR-32, FR-35 | — | RPT-02 | ARCH-04, ARCH-05, ARCH-07 |
| KPI-07 | Mean diagnosis time | Process efficiency (time); linked to BG-05 | BG-05; BP-05 | FR-09, FR-32, FR-42, FR-43 | — | — | ARCH-04 |
| KPI-08 | Mean time from handover to issuing the warranty card | Process efficiency (completeness of documents) | BG-03; BP-07, BP-08 | FR-16, FR-17, FR-36, FR-41 | — | — | ARCH-06 |
| KPI-09 | Mean waiting time for a replacement item | Process efficiency (interaction with the warehouse) | BG-01, BG-03; BP-05 | FR-12, FR-33, FR-38, FR-43 | — | — | ARCH-02, ARCH-04, ARCH-05 |
<!-- TRACE:KPI:END -->

## 5. Mandatory reports

<!-- TRACE:RPT:BEGIN -->
| RPT | Name (verbatim) | FR | UC (DGM-05) | DGM-06 flows | EARS | AC | Related KPIs (that name the report) | ARCH (prelim.) |
|---|---|---|---|---|---|---|---|---|
| RPT-01 | “Number of computers assembled per period” | FR-23, FR-37 | UC-14 | F40, F41, F43, F44 | EARS-12 | AC-41, AC-42, AC-43, AC-44, AC-45 | KPI-01 | ARCH-07 |
| RPT-02 | “Number of defective computers per period, by assembler” | FR-24 | UC-15 | F41, F42, F45 | — | AC-11, AC-68 | KPI-03, KPI-06 | ARCH-07 |
| RPT-03 | “List of the components that fail most often, per period” | FR-25 | UC-16 | F42, F46 | — | AC-11, AC-69, AC-70 | KPI-03, KPI-05 | ARCH-07 |
<!-- TRACE:RPT:END -->

## 6. Requirements for the AI component

Maintained by hand; the validator checks that all AI-01 … AI-18 are listed and that the given identifiers exist (KP6, I3).

| AI | FR | BR / CP | EARS | AC / ACS | AIM / NFR | ARCH (prelim.) |
|---|---|---|---|---|---|---|
| AI-01 | FR-19 | CP-05 | EARS-15 | AC-54 … AC-57 | NFR-12 | ARCH-10 |
| AI-02 | FR-19 | CP-06 | — | ACS-16 | NFR-15 | ARCH-10 |
| AI-03 | FR-19, FR-20 | — | EARS-13 | AC-46 … AC-50 | AIM-06 | ARCH-10 |
| AI-04 | FR-21 | BR-13, CP-05 | EARS-15 | AC-54 | — | ARCH-10 |
| AI-05 | FR-20 | CP-04 | EARS-13 | AC-46 … AC-50, ACS-17 | AIM-06, AIM-07 | ARCH-10 |
| AI-06 | FR-21, FR-32, FR-11 | BR-17 | EARS-07 | AC-21 … AC-24 | AIM-10 | ARCH-10, ARCH-04, ARCH-05 |
| AI-07 | FR-22 | CP-04 | EARS-14 | AC-51 … AC-53, AC-72, ACS-35 | NFR-11, NFR-12 | ARCH-04, ARCH-10 |
| AI-08 | FR-20 | — | EARS-13 | AC-48, AC-50 | AIM-07, AIM-08 | ARCH-10 |
| AI-09 | FR-19, FR-22 | — | — | — | AIM-01 … AIM-11 | ARCH-10 |
| AI-10 | FR-19 | — | — | — | AIM-01 … AIM-11 (evaluation data) | ARCH-10 |
| AI-11 | FR-20 | — | EARS-13 | AC-49, ACS-23 | — | ARCH-10 |
| AI-12 | FR-29 | CP-05 | — | ACS-17 | NFR-07 | ARCH-09, ARCH-10 |
| AI-13 | FR-19 | CP-05 | — | — | — | ARCH-10 |
| AI-14 | FR-19 | CP-05 | — | — | AIM-01 … AIM-11 | ARCH-10 |
| AI-15 | FR-19, FR-20 | — | — | — | AIM-01 … AIM-06, AIM-09, AIM-11 | ARCH-10 |
| AI-16 | FR-19, FR-22 | CP-04 | — | — | G1–G5: AIM-06 … AIM-09, AIM-11 (D-47) | ARCH-10, ARCH-04 |
| AI-17 | FR-20, FR-32 | BR-17 | EARS-13, EARS-07 | AC-46 … AC-50 | AIM-01 … AIM-03, AIM-06 … AIM-08 | ARCH-10 |
| AI-18 | FR-19, FR-22 | CP-05 | — | — | AIM-01 … AIM-11 | ARCH-10 |

## 7. Architecture areas (preliminary)

The set of areas ARCH-01 … ARCH-10 and their FRs is in spec §22.1; the assignment of each FR is visible in the ARCH column of §1. The deterministic rules (CP-04) are in ARCH-01 … ARCH-09; ARCH-10 (AI assistance) only proposes (CP-05). The areas correspond to the processes of DGM-06 (P1 … P6) and to the supporting process BP-10; no area chooses a technology.

## 8. Checks of forward and backward tracing

<!-- TRACE:CHECK:BEGIN -->
| Direction | Check | Result | Violations |
|---|---|---|---|
| Forward | Every BG has ≥ 1 FR | PASS | — |
| Forward | Every BP-01 … BP-10 has ≥ 1 FR | PASS | — |
| Forward | Every UR is mapped to ≥ 1 FR | PASS | — |
| Forward | Every FR has a model element (doc 05 §3) | PASS | — |
| Forward | Every FR has ≥ 1 ACS | PASS | — |
| Forward | Every FR is assigned to an ARCH area | PASS | — |
| Forward | Every EARS requirement has ≥ 1 AC | PASS | — |
| Backward | Every FR has a source | PASS | — |
| Backward | Every EARS requirement refers to exactly one existing FR | PASS | — |
| Backward | Every AC refers to an EARS requirement or an FR | PASS | — |
| Backward | Every ACS is used by at least one FR | PASS | — |
| Backward | Every ARCH area has ≥ 1 FR | PASS | — |
| Backward | Every FR referenced in ARCH, EARS, AC exists | PASS | — |
<!-- TRACE:CHECK:END -->

**Orphans.** According to §8 there is no FR without a source, BP, model element, ACS or ARCH; no EARS requirement without an FR or AC; no AC without an EARS requirement or FR; no ARCH without an FR; no BG or BP without an FR. The ACS scenarios not refined by an AC are listed in doc 09 §4 — they are not orphans: each of them checks its FR.

## 9. Model elements without an FR — and why no FR is needed

| Element | Why there is no FR | What covers the information side |
|---|---|---|
| DGM-04 4.6 "Physically check the item or the unit" | A physical action of a person; the system does not perform it | FR-32 (registration of a finding with evidence) |
| DGM-04 4.15 "Install the replacement item, remove the faulty one" | A physical action of the assembler (A-23) | FR-34 (registration of the installation) |
| DGM-04 4.18 "Eliminate the assembly error" | A physical action of the assembler (A-23) | FR-35 (registration of the elimination) |
| DGM-04 4.23 "The resumption condition is met" | An external event (a specialist arrived, equipment became free) | FR-42 (resumption, 4.24) |
| DGM-01 I1, O1, O4 | Physical flows of components and computers | FR-03, FR-16, FR-13 (transfer note, handover, transfer to the rejects department) |
| DGM-01 C3, M3 | The test methods and the test equipment stay outside the ICS (A-15) | FR-05, FR-09 (the inspector enters the results) |
| DGM-03 3.9, 3.14 (physical part) | Incoming inspection and assembly are performed by people | FR-05, FR-07 record the result |

A physical action does not turn into an FR: an FR describes what the **system** does (SRC-04 p. 27: an operation on an object of record). The system records the result of a physical action and checks the rules, but does not perform the action itself.

## 10. Backward tracing: elements of the case → requirements

| Element of the case | ID | FR | Scenarios | Models | Covered? |
|---|---|---|---|---|---|
| Assembly to order | PT-01 | FR-01, FR-31 | ACS-38, ACS-20; AC-02, AC-03 | DGM-03 3.2; DGM-06 F01, F02 | Yes |
| Serial production | PT-02 | FR-02, FR-31 | ACS-27, ACS-25, ACS-20; AC-01 | DGM-03 3.3; DGM-06 F03 | Yes |
| Receipt and reconciliation | BP-01 | FR-01 … FR-04, FR-31, FR-38, FR-44 | ACS-01, ACS-02, ACS-27, ACS-38, ACS-54; AC-05 … AC-08 | DGM-02 A1; DGM-03 3.1 … 3.8; DGM-06 P1 | Yes |
| Incoming inspection | BP-02 | FR-05, FR-06, FR-12, FR-13 | ACS-39, ACS-03, ACS-26, ACS-46; AC-09 … AC-11 | DGM-02 A2; DGM-03 3.9 … 3.13; DGM-06 P2 | Yes |
| Assembly | BP-03 | FR-07, FR-08 | ACS-04, ACS-05; AC-12 … AC-14, AC-58 | DGM-02 A3; DGM-03 3.14; DGM-06 P3 | Yes |
| Testing of the finished product | BP-04 | FR-09, FR-10 | ACS-43, ACS-06, ACS-36, ACS-49; AC-15 … AC-20, AC-59 | DGM-02 A4; DGM-03 3.15; DGM-04 4.20 | Yes |
| Identification of the faulty part, replacement, transfer to the rejects department | BP-05 | FR-11 … FR-13, FR-19 … FR-22, FR-32 … FR-35, FR-38, FR-42, FR-43 | ACS-07, ACS-08, ACS-16 … ACS-18, ACS-23, ACS-29 … ACS-32, ACS-34, ACS-35, ACS-42, ACS-46 … ACS-48, ACS-50 … ACS-52; AC-21 … AC-30, AC-46 … AC-57, AC-60 … AC-64, AC-72 | DGM-02 A4; DGM-04 4.1 … 4.24; DGM-06 P4 | Yes |
| Serial number, order form | BP-06 | FR-14, FR-15, FR-30 | ACS-09, ACS-10, ACS-24; AC-31 … AC-33 | DGM-02 A5; DGM-03 3.17, 3.18 | Yes |
| Handover to the sales manager | BP-07 | FR-16 | ACS-13, ACS-44; AC-34 … AC-37 | DGM-03 3.19 … 3.21 | Yes |
| Warranty card | BP-08 | FR-17, FR-30, FR-36, FR-41 | ACS-37, ACS-12, ACS-21, ACS-33; AC-38 … AC-40, AC-66, AC-67 | DGM-03 3.22 … 3.24 | Yes |
| Reporting | BP-09 | FR-23 … FR-26, FR-37, FR-45 | ACS-14, ACS-15, ACS-19, ACS-20, ACS-26, ACS-28, ACS-40, ACS-53; AC-41 … AC-45, AC-68 … AC-71 | DGM-02 A6; DGM-06 P6 | Yes |
| Master data, users, roles, audit (supporting) | BP-10 | FR-27 … FR-29, FR-39, FR-40 | ACS-11, ACS-25, ACS-41, ACS-45; AC-65 | DGM-05 UC-19 | Yes |
| “Number of computers assembled per period” | RPT-01 | FR-23, FR-37 | ACS-20, ACS-28; AC-41 … AC-45 | DGM-06 F44; DGM-05 UC-14 | Yes |
| “Number of defective computers per period, by assembler” | RPT-02 | FR-24 | ACS-14, ACS-26; AC-68 | DGM-06 F45; DGM-05 UC-15 | Yes (the rule is preliminary, A-11) |
| “List of the components that fail most often, per period” | RPT-03 | FR-25, FR-44 | ACS-15, ACS-26, ACS-29, ACS-54; AC-69, AC-70 | DGM-06 F46; DGM-05 UC-16 | Yes |
| Warehouse | ACT-04 | FR-03, FR-04, FR-12, FR-33, FR-38 | ACS-02, ACS-07, ACS-47 | DGM-06 E1 (CF-01, CF-02); DGM-05 (secondary actor) | Yes |
| Rejects department | ACT-05 | FR-06, FR-13 | ACS-03, ACS-42, ACS-46 | DGM-06 E2 (CF-03) | Yes |
| Retail sales department | ACT-06 | FR-01, FR-16, FR-30 | ACS-13; AC-34 | DGM-06 E3 (CF-04, CF-05) | Yes |
| Wholesale and dealer department | ACT-07 | FR-01, FR-16, FR-30 | ACS-38, ACS-13 (the "wholesale and dealer" variant); AC-02, AC-36 | DGM-06 E4 (CF-06, CF-07) | Yes |
| Order / order form | DOC-01, DOC-03 | FR-01, FR-02, FR-15, FR-30 | ACS-01, ACS-24; AC-32 | DGM-01 C1, O2 | Yes |
| Transfer note | DOC-02 | FR-03, FR-33, FR-44 | ACS-01, ACS-47, ACS-54; AC-26 | DGM-01 I2; DGM-06 F04, F29 | Yes |
| Warranty card | DOC-04 | FR-17, FR-30 | ACS-37, ACS-12; AC-38 … AC-40 | DGM-01 O3 | Yes |
| Spreadsheets | DOC-08 | FR-26, FR-45 | ACS-40, ACS-19, ACS-53; AC-44, AC-45, AC-71 | DGM-01 M4; DGM-06 E7 (CF-13) | Yes |

## 11. What is next

| Step | Result | State |
|---|---|---|
| Build and check DGM-01 … DGM-06 | The models are built, rendered, checked structurally and visually by the agent | Done; **awaits the student's review** (HG-01b) |
| Check the FRs against the models | `05-functional-requirements.md`; FR-42 … FR-45 added in TASK 04 | Done; awaits review |
| Write the 15 EARS requirements and AC | `08-ears-specification.md`, `09-acceptance-criteria.md`; the EARS and AC columns are filled | Done; awaits review (HG-01b) |
| Preliminary ARCH areas | spec §22.1; the ARCH column is filled | Done as preliminary; architecture — Stage 2 |
| Plan, tasks, architecture | Not started | NOT_STARTED — only after HG-01b and TG-S1 |

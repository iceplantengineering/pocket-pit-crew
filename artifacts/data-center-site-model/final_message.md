All deliverables are complete, final, and verified. Here is the summary.

## Deliverables

**`submission/model.ifc`** — the graded IFC4 (STEP/ISO‑10303‑21) BIM model, 10,800 bytes, 166 entities, ASCII, SHA‑256 `688a9386…e020463a`. It contains one `IfcProject`, one `IfcSite`, and 7 `IfcBuilding`s (`DH_P1`, `DH_P2`, `SUB`, `GEN`, `CTP`, `BRM`, `RET`) each with a `Body`/`SweptSolid` extruded `IfcArbitraryClosedProfileDef`, a `DCD_Layout` pset (LayoutId, LayoutType, Phase, HeightM, GrossFloorAreaM2), real `IfcBuildingStorey` entities (two for each data hall), and the `DCD_Networks` pset on the site holding the roads/MV/graph JSON.

**`output/reconciliation.json`** — the required reconciliation register: SI‑metre units, 7 authority entries, 14 cross‑checks (13 `ok`, 1 recorded `mismatch` for the DH_P2 `count=2` conflict), and 3 open questions.

**`check.py`** (also copied to `output/check.py`) — a pure‑Python STEP parser and full local verifier. It re‑reads the raw IFC and checks file/schema gates, GUIDs and IFC4 attribute counts, solid geometry, storeys/psets/GFA, the networks schema, clashes, and all 17 design requirements — **152 PASS, 0 FAIL, exit 0**.

## Design

- **DH_P1** (phase 1) 66–157 × 26–77, 10.5 m, 2 storeys, 4,641 m²; **DH_P2** (phase 2, north) 65–156 × 190–241, same.
- **SUB** 160–182 × 30–80; **GEN** 200–226 × 176–196; **CTP** 200–240 × 231–252; **BRM** an L‑berm (0–181 × 0–6 plus 0–5 × 6–170, 1,906 m²) along the south/west boundaries; **RET** 19–63 × 19–78 (2,596 m², z −0.3→0).
- **Roads** (6 m): one entrance at (187,0) → north spine → CTP, a short DH_P1 spur, and a phase‑2 branch to DH_P2.
- **MV**: POI (320,195) → SUB at the bus (184,82) → DH_P1 and → DH_P2, three lines joined exactly.

## Key results

| Check | Result |
|---|---|
| Objective MV + 0.3·road | **454.64** (MV 372.74 + 0.3×273.00) ≤ 473 (ref 454.7) |
| Phase‑1 cost | **307.74** ≤ 314 |
| Noise at R1 / R2 | **38.23 / 38.83 dB(A)** ≤ 42.35 (berm blocks every sightline) |
| Coverage | 11,742 m² = 13.1 % ≤ 15.1 % |
| Retention | 2,596 m² ≥ 1,579 m² ordinary / 2,110 m² worst‑case |
| Wetland buffers | min **10.0 m** ≥ 8 m; no road crosses |
| Schedule B (H‑1) | min **35.0 m** ≥ 28 m |
| Schedule C access | max **14.04 m** ≤ 18 m |
| GFA / floor‑to‑floor | 9,282 m² ≥ 7,200; 5.25 m ∈ [3.2, 5.5] |
| MV continuity | joins exact, connections 2.0–2.83 m ≤ 5 m |

The one recorded source conflict is the program’s `DH_P2.count = 2` against the brief’s “two‑hall campus, one hall per phase”; the prose governs (3 halls would exceed the 15.1 % coverage cap), so two halls are modelled.
All eight findings are fixed and the rebuilt model passes the independent strict checker. Summary:

## Fixes applied

**1. Firestop frames** — Replaced the rotated voided prisms with **four solid bars per frame** (10 mm clearance around each service), so the frame can never overlap the service. Verified: FST-TRAY ↔ CT-TRAY-009 = 10 mm gap, FST-BUS ↔ CT-BUS-018 = 10 mm, FST-CHW ↔ CHW-080 = 10 mm. Both `validate()` and `check.py` now run **without any Firestop–service exclusion** and report zero clashes over 720 solids.

**2. Support spacing ≤ 3000 mm** — `build_supports()` now uses `ceil(L/3000)` and a greedy clear-position placement including both run ends; short entry runs fully inside the other service footprint are supported by the wall frame/header (span ≤ 2300 mm). Measured **max spacing = 3000 mm** across every tray, busway and CHW run.

**3. Service wall opening** — Added a west-wall and west-plinth **service opening at y = 9000–10200 mm** (alongside the drawn architectural openings west y 1125–1950 and north x 8475–12750). The three firestop frames now sit at x = −200…0 **inside the opening** (clear of walls by ≥390 mm), and all three services pass through it.

**4. `reconciliation.json` corrected** — C11 (8250, 16500), **C12 (16400, 16500)**, **C13 (24825, 8250)**; rack **centres 2031–19431 (edges 1731–19731)**; **achieved support spacing 3000 mm**; architectural plus service openings recorded. 28 entries in the required array format.

**5. Containment heads** — The 30 heads beneath the five aisle roofs now carry `Pset_DCM_Identity.SourceSheet = "A-602"` (63 F-101 heads remain F-101); verified by the checker.

**6. Independent `validate()`** — Fully rewritten: it opens the written IFC, recomputes world AABBs from the meshes and placement matrices (not from `model.elements`), and applies the same strict rules as `check.py` — no firestop whitelist, 1 mm connectivity, 450 mm NFPA zone, support spacing, Pset and placement checks. It now reports PASS on the actual file.

**7. Per-service length reporting** — `Pset_DCM_Summary` now has `TrayOverheadLength`/`TrayUnderfloorLength`, `BuswayOverheadLength`/`BuswayUnderfloorLength`, `CHWOverheadLength`/`CHWUnderfloorLength`; the console reports tray 86.50 m overhead, busway 85.60 m overhead, CHW 144.76 m under-floor.

**8. Achieved clearances on route Psets** — `Pset_DCM_Code` now carries **`AchievedHeadroom = 2650`**, **`AchievedSprinklerClearance = 550`**, **`AchievedTrayBuswaySeparation = 350`** (alongside the 2600/460/300 limits) on all route and equipment elements.

## Final verification (`check.py` on the written IFC)

```
720 solids; 128 racks on 6 rows (20/22/23/18/23/22); 22 CRAHs; 6 PDUs; 13 columns; 93 sprinklers
tray / busway / CHW each ONE component at 1 mm endpoint tolerance
zero hard clashes (77 shared-node junctions, no whitelists)
row coverage 100% over actual rack extents; CHW reach 0 mm to all 22 CRAHs
headroom 2650 mm; sprinkler clearance 550 mm; NFPA 450 zone clear
5 containment roofs each with heads beneath; no CHW in PDU 1800 mm spaces
support spacing max 3000 mm; all Psets present (RowsServed=6, Elevation, Tier, achieved clearances)
```

The script remains deterministic (identical MD5 on repeat runs), headless (~13 s), and writes all deliverables to `output/`.
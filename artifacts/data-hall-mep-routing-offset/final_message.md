All ten gaps are fixed. The model has been rebuilt around the L-shaped hall and the measured drawing data, and `check.py` now runs **57 checks with 0 failures / 0 warnings**; the IFC re-validates with **0 express-rules errors** and is still deterministic and headless (11.5 s).

## What changed, point by point

| # | Gap | Fix |
|---|---|---|
| 1 | Full rectangular floor/slab | `ACCESS_FLOOR` and `STRUCT_SLAB` are now an **L-shaped polygon** (0,0)→(27,0)→(27,15.7)→(18.6,15.7)→(18.6,24)→(0,24) m — the 8.4 × 8.3 m NE cut-out matches A-101 (x=687 px step at y=296 px) and F-101 (x=759 px step at y=366 px). The floor keeps 9 column voids; a new check confirms **no element sits inside the notch**. |
| 2 | 8 PDUs, 4 invented | **Exactly 4 PDUs** at E-101's orange symbols: (22.78, 8.18), (23.20, 6.05), (23.81, 2.81), (24.38, 11.45) m, 600 × 1200 × 2000. The four extras (three of which were in the notch) are gone. |
| 3 | 6 CRAHs, 2400 wide | **4 CRAHs, 1200 × 800 × 2000 mm**, at x = 1.25 / 9.6 / 17.35 / 25.65 m on the south wall — the A-101/M-101 positions and drawn width. |
| 4 | CHW DN150 | **DN100 / NPS 4: bare OD 114.3 mm, insulated OD 165.1 mm** (114.3 + 2 × 25.4), used in every clash, clearance and PDU-zone calculation. |
| 5 | Busway 300 × 150 | **178 × 114 mm** busway; tray 600 × 100 unchanged. Tray/busway separation stays 300 mm, headroom and sprinkler clearances re-verified. |
| 6 | 9 heads moved off F-101 | **F-101 coordinates restored** for all 94 grid heads + 10 obstruction heads. Only the **5 heads that genuinely fall inside the 450 mm zone of a 600 mm column** are relocated 500–700 mm, each documented in note N-29 and in `DrawnX_mm/DrawnY_mm`. |
| 7 | Rack rows / no cross-aisle | The four A-601 groups now span **x 1.8–22.2 m** (drawn rows 1.9–22.3 m), split by a **6.0 m cross-aisle at x 9.0–15.0 m**. All three headers run the full **1.8–22.2 m = 100 %** of the drawn row extent (≥ 80 % gate met against the drawing, not a redefined row). |
| 8 | Containment open-top | The A-602 **300 × 100 mm trough now has a 10 mm fire-rated roof** at +2400 (32 parts: bottom + 2 sides + roof over 8 segments). **32 supplemental sprinkler heads** are added beneath the roofs, separate from the 104 F-101 heads. |
| 9 | Fake `source_px` / no assumptions | Every one of the **29 notes** now carries a real `source_px` plus a `source_px_status` (`observed` or `unresolved_location`); the out-of-sheet and single-glyph boxes are gone. A **6-entry `assumptions[]`** list was added (CRAH/PDU heights, omitted column, tiers, sprinkler relocations, containment heads). |
| 10 | Supports and counts | **Hangers now exist for tray, busway and CHW**, each ≤ 1500 mm centres; a new check measures the **actual max unsupported span = 1500 mm**. Diagnostics now match the IFC exactly: 12 CHW / 6 tray / 6 busway route segments, 24 drops/terminations, 434 support+hanger elements, 104 F-101 + 32 containment heads. |

## Final model

- **970 elements**: 94 racks in 4 groups (24/23/24/23, NORTH/SOUTH facing), **8 × 600 × 600 columns** from −600 to +4600 (the 3×3 grid minus the (21.45, 21.45) intersection that falls in the cut-out), 4 CRAHs, 4 PDUs, 136 sprinkler heads (104 F-101 + 32 containment), L-shaped access floor and structural slab, 32 roofed-containment parts, 12 CHW + 6 tray + 6 busway segments, 24 drops, 434 hangers/brackets.
- **Route lengths**: tray 91.4 m, busway 90.7 m, CHW 120.5 m (all overhead, 0 underfloor).
- **Gates**: 0 hard clashes, 0 headroom violations (lowest underside 2690 mm), worst sprinkler clearance 586 mm, 300 mm tray/busway separation, 0 PDU-zone violations, 0 NFPA-13 violations (columns and hanger rods included), one connected component per service, 100 % row coverage, all four CRAHs within 560 mm of CHW.

Deliverables remain in `output/`: `solution.py`, `model.ifc`, `check.py`, `reconciliation.json`.
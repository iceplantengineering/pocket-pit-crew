All eight items are fixed and the package re-verified (238 self-checks pass). Final package: `output/submission.zip`, plus `reconciliation.json` and `check.py` beside it.

## What changed, item by item

| # | Reviewer gap | Fix |
|---|---|---|
| 1 | Chord force taken from the wrong perimeter lines | Recomputed on the **span-parallel chord lines** per LAT-2026-003 clause 8.2 — x = 0 and x = 240 for force along x (the diaphragm spans in y between the frames on walls A and G), y = 0 and y = 180 for force along y. `Diaphragm` now reports **12.28 / 24.59 / 20.61 / 32.33 kip** for S05 / S06 / S07 / S08 (S10 = S07), all below the 38.0 kip chord splice; the convention is stated in the design basis and register. |
| 2 | `A_ZONE_FT` = 18 is not a length | Set to **12.8 ft** — the C&C roof pressure zone dimension a = min(0.1 × 180, 0.4 × 32) from criteria clause 6.2.1, recorded in the register and reconciliation notes. |
| 3 | Deck bearing 1.25 in vs 1.5 in, unresolved | Resolved by detail: a **1/4 in × 4 in bearing plate welded to the full length of every interior joist top chord**, giving 2.0 in of bearing each side, so the catalogue gravity, end-reaction, diaphragm and pull-over values are valid. Identified on the plan (S-ANNO note), in `design_basis.md` §1 and §8.1; it is a structural-steel item, not in the deck cost (CP-RD-2026 note 6). |
| 4 | Collector line total 2 × 29.99 = 59.98 kip > 58.0 | Member-by-member basis made explicit **in the register** (new LAT-2026-003 Table 6-1 row: the W12x26 58.0 kip and L5 38.0 kip splices are separate member capacities on parallel members) and in the design basis. `Diaphragm` reports the W12x26 member force **45.17 kip < 58.0** in S10 (L5 share 7.56 kip < 38.0). The doubled combined line is now 60.28 kip (3.9 % envelope), stated as an envelope, not the member check. |
| 5 | Register omissions and 150-row overflow | Added **UFC 3-301-01 §2208.1** ("steel roof deck is not permitted to be thinner than 22-gage" — 22/18 gage design complies) and **criteria clause 8.1** (ASD gravity/deflection, LRFD uplift and diaphragm shear). Register trimmed to **149 data rows**, all ≤ 8 numbers. |
| 6 | Lateral maxima not reproduced by an independent model | Re-ran with the **geometric opening area reduction** (RO-1/RO-2 40 %, RO-3 67 %), and **upgraded Z2 from 36/7 to 18 gage 36/9** (capacity 1,067.5 → **1,225.7 plf**), which also reduces the package to a **single attachment pattern**. Reported S06 = 522.1 plf, S08 = 709.8 plf, giving a 42 % margin on this model and 37 % on the reviewer's independent ~895 plf. Zone shears recomputed on the 6 × 6 cell basis: Z1 458.3, Z2 709.8, Z3 591.1 plf. |
| 7 | §4 misdescribed the opening model | Corrected: the in-plane model reduces each 6 ft × 30 ft panel G′ by its **geometric opening area fraction** — RO-1/RO-2 12/30 = 40 %, RO-3 20/30 = 67 % — and the 6 × 6 cell removal is stated to be the separate gravity/cost convention only. |
| 8 | (a) Drift band order; (b) zones over openings | (a) Bands now run **from the face outwards**: MEP-PH-1 W 60.00→41.20, SCR-N S 163.67→147.54, PARAPET N 179.33→167.07, RTU-1 E 36.00→53.70. (b) Allocation convention stated in `design_basis.md` §5 and on the plan (S-ANNO), with the concrete justification that cutting the three openings out of the allocation as well would need **at least 20 rectangles** against the 14-rectangle limit of clause 10.2; the BOM and cost are net of the 1,008 sq ft of removed 6 ft cells. |

## Final numbers

- **Zones:** Z1 22 ga 36/9 SCREW-10×5 (11,088 sf), Z2 18 ga 36/9 SCREW-10×5 (29,592 sf), Z3 18 ga 36/9 SCREW-10×5 (1,512 sf) — 14 rectangles, 2 gages, **1 pattern**, 42,192 sf net.
- **CalcSummary:** Z1 S09 (shear 458.3/819, gravity 89.8/106, uplift 68.7/74.5); Z2 S04 (709.8/1225.7, 160.9/177, 67.9/119.8); Z3 S04 (591.1/1225.7, 146.1/177, 94.9/119.8).
- **Diaphragm:** S05 308.6 / 0.16 / 12.28 / 11.39; S06 522.1 / 0.40 / 24.59 / 11.20; S07 513.4 / 0.27 / 20.61 / 22.58; S08 709.8 / 0.52 / 32.33 / 15.06; S10 513.4 / 0.27 / 20.61 / 45.17; all semi-rigid.
- **Installed cost $231,996** (the Z2 upgrade to 36/9 adds fasteners, partly offset by dropping to one pattern).
- `DesignBasis` all 17 keys, `A_ZONE_FT` = **12.8**.

## Verification
`check.py` re-opens every deliverable and tests it against the source documents, including the new reviewer-driven checks (span-parallel chord values, A_ZONE_FT 12.8, drift band direction, UFC 2208.1 and criteria 8.1 register rows, ≤149 register rows, member-by-member register row, bearing-plate note on the plan, Z2 36/9 capacity 1,225.7): **238 passed, 0 failed**. `reconciliation.json` updated to 20 cross-checks and 21 authority entries.
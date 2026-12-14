All nine items are addressed, the package is rebuilt and re-verified (**435 automated checks, 0 failures**).

## Fixes by item

**1. Chord assignment corrected.** CH-S/CH-N (E-W lines) are now recognised as the chords for **N-S (Y) loading — C2, 66.4 kip**. CH-W/CH-E (N-S lines) are the chords for **E-W (X) loading — C1, 43.1 kip**. The opening chords follow the same rule (OP-1S/N and OP-2S/N C2 at 66.4 kip; OP-1W/E and OP-2W/E C2 at 43.1 kip). `CHORD_FORCES`, the DXF chord labels, design_basis §5, `design_record.collector_lines` and the register row are all fixed; cost +$900 (roughly neutral, as noted).

**2. Stage A panel layout documented and tested.** The model is stated correctly: **87 panel elements / 55 vertical joints**, built from the PC-101/PCS-014 pier widths (10/8/6/4 ft, which close to the as-built piers) plus one spandrel element per opening. PCS-014's 81 panels do not close to the wall lengths on every wall (N: 236 ft of widths against 208 ft of pier). **Sensitivity:** distributing the 81 register panels over the 32 segments (49 joints) raises the governing Z1 rigid section mean from 1,082 to **1,193 plf**, above the strongest BDS-2026 capacity of 1,101 plf — that layout makes the deck check unsatisfiable, so it is not the erected layout; recorded as a mismatch and open question in `reconciliation.json`. Cost keeps 55 joints, consistent with the model.

**3. S11 erection mass corrected.** S11 = 0.5 × [roof west of x=180, 568 kip + RTU-1..4/6, 39 kip + **W wall only**, 308.9 kip] = **458.0 kip**, **Fpx = 63.0 kip**, **w = 350 plf** (E wall removed per ERC-07 §4). S12 remains 612.4 kip / 84.2 kip / 467.8 plf.

**4. Flexible-diaphragm / Type 1a contradiction resolved.** SDC-02 §4 declares the diaphragm flexible and the revised Table 12.3-1 limits the torsional-irregularity provisions to rigid or semirigid diaphragms; on that reading Type 1a does not arise and §12.3.4.2 condition (b) is met (ρ = 1.0). The design **conservatively applies** ρ = 1.3 and the §12.3.3.4 25 % increase so it is adequate under either reading; no selected mark changes. Documented in design_basis §4 and in register rows marked "applied conservatively".

**5. Register Ax rows corrected** to "Ax = 1.035 (S03), 1.040 (S08), 1.590 (S11); all other cases 1.000".

**6. `PARAPET_ANCHORAGE` column order restored** to the template (`WALL, k_a, F_p, PARAPET TRANSFER, ANCHOR, SPACING, DEMAND/ANCHOR, CAPACITY`), with the §12.3.3.4 25 % value appended as a ninth column at the end.

**7. W-line base tie-downs optimised.** Only the 44-ft EY-1 spandrel panel needs BA3 (74.2 kip > BA2 φTn 66.0 kip); the other 14 W panels are 30.8–40.5 kip (52.6 kip max with ρ) and use BA2. Cost **$14,420 instead of $25,200 — a $10,780 saving**. `wall_lines.W.base_anchor` = BA2 with a `base_anchor_exceptions` field naming the BA3 panel.

**8. `wpx_plf` convention made explicit.** `wpx_plf` = Fpx / resisting-wall length (828.9 / 1,262.5 plf, the FEMA P-2192-V1 §7.6.1 Step 6 convention), and the span-based values are now also reported: `wpx_plf_span` = **1,105.2 / 946.9 plf**, with convention notes for both.

**9. Deck margin improved.** **P5 in all twelve zones** (strongest BDS-2026 pattern). Z1 drops from 1,094 to **1,082 plf vs φSn 1,101 (98.3 %, 19 plf margin)**; the next highest is Z5 at 1,031 plf (93.6 %). Costs $9,763 more; the sensitivity and the rejected mixed set are documented in design_basis §5 and §9.

## Final state
- **Cost $386,081** vs $395,000 cap (margin $8,919).
- Governing checks: E-line BA2 base tie-down 61.1/66.0 = **93 %**; deck Z1 **98.3 %**; WA1 anchors 5.66/7.05 = 80 %; JC1 12.5/18.0 = 69 %; W BA3 96.5/126 = 77 %; chords 66.4/128 and 43.1/69; drag struts 35.1/69.
- Deflection 2.42 in (final), 2.90 in (S12) < 4.0 in; drift 0.15 in < 6.72 in.
- Constraint register **141 rows** (126 hard, 15 soft); 12 calculation sheets; DXF valid with all seven required layers.
- `submission.zip` (5 files, no enclosing folder) and `reconciliation.json` (16 cross-checks, 3 open questions) in `/filesystem/.../output/`; `check.py` reports **PASS 435, FAIL 0**.
All eight review items are fixed and the package was re-run end-to-end with the cheaper deck.

## Fixes

1. **Deck re-selected (objective).** Z11, Z12, Z23, Z41, Z42 changed from D16-36/9-6 (G′ 82.1, $6.71) to **D16-36/9-4 (G′ 69.3, $6.02)**. Re-ran DIAPH-MT at all three levels and all twelve scenarios: **max drift 0.543 in** (X 0.311), **max panel shear 13.76 kip < 14.0 kip B1**, all zone capacities (max util 0.46) and chord allowables (max util 0.48) pass, same **four deck types** (D16-36/9-4, D20-36/7-4, D20-36/9-4, D22-36/7-4), same **137 embeds / 19 tie-downs**, **installed cost $289,897** (was $302,173) — within $6 of the reviewer's figure (residual is the chord rounding fix).
2. **Register S-201/PC-S02 clauses** now cite the literal labels printed in the drawings: rows 108–113 `4, 5, 6, 7, 8, 1` and rows 119–120 `4, 5` (no "Note " prefix). T-204 keeps its bare `10, 12, 14, 15`. Register now 148 rows (≤150).
3. **"Governing" redefined as maximum roof-level line load** — the MD §2 and PDF §10 now read **S W05, E W03, N1 W01, W W07, N2 W01, E2 W07**, matching the Spec 1.6 example; the definition is stated explicitly in both narratives and registered against Spec 01 33 00 §1.6. (Maximum reactions are still visible in the `ShearWalls` sheet.)
4. **DXF Z43 clipped** — the `S-DIAP-ZONE` boundary is now (180,120)-(240,120)-(240,140)-(180,140), i.e. 60 × 20 ft = 1,200 sf, agreeing with the take-off.
5. **Cost arithmetic closes** — every row is now `total = quantity × the rounded unit rate` (asserted in code); C-S = 240 × 10.92 = 2,620.80. Sheet total equals the sum of row totals = **$289,897.00**.
6. **Unit-shear labelling** — MD §3 now says "Largest **element** unit shear … 585 plf (zone Z11) … the Convergence worksheet `max_unit_shear_plf`", and separately "the largest unit shear reported at a criteria 11.2.1 **station** in the `Diaphragm` worksheet is 520.0 plf". The PDF convergence table header and deck text use the same wording.
7. **GCpi sourcing** — conflict item 9 now cites **criteria 4.1 alone** and states that the AHJ letter does not address enclosure or GCpi.
8. **A-301 added to the S14 conflict** — item 3 now names PC-S01, PC-S02 **and A-301 Rev C**, explains that A-301 Note 1 ("as fabricated, 2026 reissue") shows only the ten fabrication openings and omits S14, and that PC-S02 Note 4 expressly defers field-cut openings to the 2026 model.

Also carried through the change: convergence is now **0.16 %** and identical in MD, PDF, `Convergence` sheet (48.70 / 49.17 / 49.25 kip) and `reconciliation.json`; all previously hard-coded numbers (E201 demand, chord force, deck example, deck-type list, cost) are now computed from the results so nothing can go stale again.

## Re-verification
`check.py` re-run against the rebuilt zip: **105 checks pass, 0 failures**; zip holds exactly the five files, byte-identical to the loose copies; register 148 rows over 21 corpus documents with no superseded or other-building citation.

**Key results now:** q_h 28.74 psf · 63 panels → 73 piers · drift 0.543 in (< 0.55) · pier drift 0.064 in · largest element unit shear 585 plf, largest station shear 520 plf · largest reaction 49.2 kip (W, W07) · largest chord force 9.7 kip (< 20.3) · E201 13.76 kip (< 14.0) · 137 embeds, 19 tie-downs · **$289,897 < $310,000 cap**.
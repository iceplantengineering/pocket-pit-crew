All six review gaps are fixed. Updated package: `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` (5 files, ~106 KB).

**Fixes**

1. **ZIP rebuilt from `output/package`** — all five files are now byte-identical to the working copies. The ZIP’s register now shows **CR‑121: 16.0 % (F‑09, 300 kcmil Al + #4 EGC in 3 in)** and **CR‑123: 9.9 % (F‑05, 3 × 300 kcmil Al + 1/0 EGC in 4 in)**.
2. **F‑05 two-set comparison corrected.** `design_basis.md` §4 now uses the price-list figures: 3 × 300 kcmil Al line = $14,818.14; 2 × 500 kcmil Al line = $13,767.40; local saving **$1,050.74**. With the final F‑10 2 × 500 kcmil Al selection the 6 % break loss is **$5,395.18** (the earlier $5,629.25 applied to the 2 × 350 kcmil Cu F‑10 selection), so the package cost rises **$4,344.44**; 3 × 300 kcmil Al retained. The same reconciliation is in `reconciliation.json`.
3. **Service-entrance 125 % check registered and stated.** Added **NFPA 70‑2023 230.42(A)**: 1.25 × 1732 = **2165 A**; selected 6 × 500 kcmil Cu gives **2201 A**. Added to `design_basis.md` §5, `calc_book` front sheet (`service_entrance_125pct_continuous_a = 2165 A`) and the register. Also added the F‑07 **240.4(B)/450.3(B)** basis: 3 × 500 kcmil Al = 789 A on an 800 A device with 780.7 A load, permitted by the next-standard-rating rules; registered and stated in §5 and the calc book.
4. **F‑10 changed to 2 × 500 kcmil Al** at **300.1 A/set = 600.3 A**, saving **$3,634.62** versus 2 × 350 kcmil Cu. The duct assignment is **SE‑1 D1,D2,D3,D5,D9,D10; F‑10 D4,D8** (not the reviewer’s D1,D2,D5,D6,D9,D10), because that alternative lowers SE‑1 to 348.0 A/set (2088 A), below the 2165 A 230.42(A) requirement. The selected layout gives **SE‑1 366.9 A/set = 2201 A** (above 2000 A bus and 2165 A continuous) and **F‑10 300.1 A/set = 600.3 A**. Mutual heating is **27.59 K at SE‑1 / 24.05 K at F‑10**; distinct large sizes fall to **four** (1/0, 3/0, 300, 500 kcmil). Duct assignment, calc book, design basis, CSV/DXF and register updated.
5. **Register citations cleaned up.** CMP‑1’s #6 maximum lug is now cited to the **P‑4210 Equipment Schedule**; the #6 60 °C 54 A value is a separate **Cascadia** row. The design-evaluation rows for 5 × 600 kcmil and 2 × 500 kcmil were removed from the register (the reconciliation is in `reconciliation.json` and §4/§5).
6. **Rounding harmonised.** Fire-pump values are now **FLA 1.338 %; LRA 1.670 % own / 2.713 % cumulative** in the register, calc book and design basis. Branch maximum is stated as **2.094 % (B‑06) and 2.085 % (B‑09)**.

**Updated key results**
- 32 circuits; standardised sizes **1/0, 3/0, 300 and 500 kcmil** (four, within the five-size limit).
- SE‑1: 6 × 500 kcmil Cu, EGC 4/0, 366.9 A/set = **2201 A** (2000 A bus and 2165 A continuous).
- F‑10: 2 × 500 kcmil Al, EGC #1, **300.1 A/set = 600.3 A**.
- F‑05: 3 × 300 kcmil Al, EGC 1/0; F‑06: 1 × 500 kcmil Cu, EGC #3; B‑15: #3 Al; B‑08 EGC #6.
- Voltage drop: max main-run cumulative **4.851 % at B‑18**; **4.963 % at B‑17** including its 10 ft #6 tail; all own drops ≤ 3 %.
- Ducts: SE‑1 D1,D2,D3,D5,D9,D10; F‑10 D4,D8; F‑05 E1,E2,E3; D6/D7 spare; D11/D12/E4 empty.
- Cost: **$141,647.18** = conductor $84,577.56 + terminations $8,796.22 + raceway $48,273.40; material $91,368.41, labour $50,278.77. The 6 % campus break is applied (38,352 ft ≥ 38,000 ft).
- Register: 243 one-requirement rows (225 HARD / 18 SOFT).
- `check.py`: **0 failures, 0 warnings**; `reconciliation.json` updated with 14 cross-checks.
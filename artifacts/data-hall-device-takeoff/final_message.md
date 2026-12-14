The corrected submission is at `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip` (5 files), with `check.py` and `reconciliation.json` beside it. `check.py` passes against the unzipped archive.

**Corrections applied**

1. **R1 count restored to 57**
   - Added the E-201 south-wall R1 at (x,y) = (916,2530); E-201 drawn R1 = 15.
   - ADD-02 deletes the two bay-A1 duplexes at (916,2530) and (1069,2310), leaving E-201 R1 = 13.
   - Takeoff R1 = 57; `locations.csv` E-201 R1 = 13; BOM `R1/DRY-STUD` = 54, `R1/DRY-MASONRY` = 3.

2. **P1/P2/P3 wall types corrected**
   - **P1 = gypsum** (west/east exterior; tags at (435,1580) and (3175,1580)).
   - **P2 = concrete masonry** (north/south walls; tags at (1804,368) and (1805,2793)).
   - **P3 = steel-stud two-hour rated** (west interior wall x≈541–579; tag at (529,1580); Div 07 84 00 identifies P3 as the two-hour partition).
   - New condition split: **DRY-STUD 140, DRY-MASONRY 15, RATED-2HR 9, DAMP 4, IG 6, EMERGENCY 4, ACCESS-FLOOR 8, CEILING 33**.
   - DRY-MASONRY 15 = R1 3 + J1 6 + F1 6; RATED-2HR 9 = R5 4 + J1 4 + F3 1.
   - Firestop pads now **9** (4 R5 + 4 J1 + 1 F3); `BOX-MAS-4KO` now **15**.

3. **Register citations corrected**
   - E-05 → device-plan **general note 2** (match line).
   - E-08 → device-plan **general note 4** (enlarged plans).
   - E-06 → now cites **general note 3** plus K1/K2/K3.
   - E-21 → **section 4 item 4**.

4. **Basis tag coordinates replaced**
   - Removed the fabricated (1510,218)/(1510,2644)/(2880,1431) tags.
   - Basis §6 now states the actual P1/P2/P3 tags and their coordinates.

5. **BOM and totals rebuilt**
   - Required quantities: `BOX-4SQ-15` 189, `RING-1G-58` 119, `DEV-DUP-20` 77, `ACC-FIRESTOP-PAD` 9, `BOX-MAS-4KO` 15, `CVR-4SQ-BLANK` 43, plus the unchanged items.
   - Purchases include `BOX-4SQ-15` 200, `RING-1G-58` 125, `ACC-FIRESTOP-PAD` 10, `DEV-DUP-20` 90, `CVR-4SQ-BLANK` 50.
   - **Basket total = $9,990.77.**

**Deliverable contents**
- `takeoff.csv`: 14 type marks, 219 devices: R1 57, R2 8, R3 8, R4 6, R5 32, R6 4, R7 8, J1 43, P1 7, F1 6, F2 4, F3 3, F4 6, D1 27.
- `locations.csv`: 147 bay rows (bays A1…E4), no `ALL` rows; per-sheet/type totals reconcile to takeoff.
- `bom.csv`: 53 attribution rows + 16 purchase rows; basket $9,990.77.
- `register.csv`: 23 clauses with corrected citations.
- `basis.md`: corrected condition derivation, tag coordinates, K1/K2/K3, unresolved symbols (E-201 D4, E-202 C4, E-203 D2), assemblies with BOX-MAS-4KO/ACC-FIRESTOP-PAD, R2/F2 clauses, spare/carton method and basket total.
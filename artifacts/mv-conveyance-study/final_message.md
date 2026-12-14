All six gaps are fixed, the workbook and report regenerated, and `submission.zip` rebuilt and verified (check.py: 0 failures / 0 warnings; zip contents md5-identical to the files on disk).

## Fixes made

1. **C02 no longer routed under MB‑1.** New route `(280,520) → (600,492) → (1050,410) → (1290,380) → (1330,380) → (1330,420)` stays south of the south wall (y < 420) until the final 40-ft northward approach into the MSG‑B entry zone. Mission Drive is crossed by a 60-ft bore and telecom T‑2 by a 60-in-deep segment; manhole MH‑1 at (869,443). Re-taken-off and re-priced: CEDB alternative = **$327,433** at 1,100.5 ft. `check.py` now tests every site route against all five building footprints.

2. **OH admissibility re-tested on compliant routes** (overhead at y = 290, outside the C‑101 industrial area, with concrete-encased risers):
   - C01: OH 815 ft of 1,610 ft (50.6 %) → **admissible**; $362,135 > CEDB $260,440 → CEDB remains recommended.
   - C02: OH 1,050 ft of 1,410 ft (74.5 %) → **admissible**; $279,996 < CEDB $327,433 → **C02 recommendation changed to OH** (two 336.4 kcmil ACSR circuits, 856 A; two 500 kcmil riser sets).
   - C03/C04/C07: OH only 17.6 % / 42.0 % / 25.2 % of any compliant route → inadmissible (cannot be the predominant method), priced on compliant routes with the reason stated.
   - C06 unchanged.

3. **Report pull tables regenerated from the workbook** — same `pull_full` parameters and length formula (8-ft equipment risers, 40-ft riser-pole tails, 7-ft C05 rises, 3-ft building elbows). Verified programmatically: **23/23 pull rows match the `Pulls` sheet exactly, 0 mismatches**. C03 narrative now 2,411 lb.

4. **Bore pulls report the governing HDPE SDR‑11 conduit** — C01 P2 fill/jam now **39.0 % / 2.775** (was 29.1/3.209); C04 P1/P3 and C07 P1 now **28.0 % / 3.274** (was 20.9/3.786). All fills ≤ 40 % and all jam ratios outside 2.8–3.2.

5. **C05 pull point replaced by a handhole** — single listed flush handhole HH‑1 at (1200,708), no 8-ft excavation, no H‑20 manhole, no separate structure cost (included in the RMC installation); the pull point remains justified by IEDS 5.3 (360° > 270°). C05 reduced from $246,114 to **$216,004** (−$21k direct, matching the reviewer’s estimate).

6. **Smaller errors corrected** — C07 manhole at (1030,1090); F‑18 bore end at x = 1685; tree clearance 24.7 ft; §7 populated with the geometry and reference-point description; added **F‑20** (GEO‑24‑0117 cover 2025‑05‑16 vs Transmittal 2026‑03‑27) and **F‑21** (SUE field dates 2025‑03‑10/12 vs Transmittal 2026‑04‑18). Register 56 rows, findings 21.

## Updated results

| Item | Type | Cable / OH conductor | Sets | Amp/set | Route (ft) | Total cost | $/LF |
|---|---|---|---|---|---|---|---|
| C01 | CEDB | 500 kcmil | 2 | 331.5 A | 825.7 | $260,440 | 315.41 |
| C02 | **OH** | 500 kcmil riser / 2 × 336.4 ACSR | 2 | 360.4 A | 1,410.0 | $279,996 | 198.58 |
| C03 | CEDB | 500 kcmil | 1 | 466.1 A | 357.1 | $74,814 | 209.53 |
| C04 | CEDB | 250 kcmil | 1 | 330.5 A | 1,206.3 | $290,094 | 240.49 |
| C05 | RMC | 250 kcmil | 2 | 160.0 A | 400.0 | $216,004 | 540.01 |
| C06 | OH | 250 kcmil riser / 1/0 ACSR | 1 | 196 A | 1,925.6 | $184,409 | 95.77 |
| C07 | CEDB | 250 kcmil | 1 | 330.5 A | 680.0 | $140,115 | 206.05 |

## Deliverables
- `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip` — `conveyance_study.xlsx` (11 sheets; Alternatives K–U and LaborRates G live formulas) and `conveyance_study_report.md` at the root.
- Beside it: `check.py` (passes), `reconciliation.json` (36 cross-checks, 4 recorded mismatches with resolution, 3 open questions).
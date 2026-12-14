All three corrections are applied, the memo rebuilds cleanly at 17 pages, and `check.py` now runs **196 checks with 196 passing**.

## Fixes made

1. **Finding 2 — interpolation value corrected.** The text now reads that linear interpolation between 3.8 in at 600 psf and 5.9 in at 1,000 psf would give **5.38 in** (3.8 + (300/400)(5.9 − 3.8)), close to the exact 5.42 in over that narrow interval, with the exact GIR equation governing because the relationship scales with log₁₀ of the stress ratio. The erroneous 4.85 in has been removed everywhere (verified: 0 occurrences).

2. **Finding 6 — C₁ water table corrected.** El. 746.0 is 4 ft below grade and **4 ft above** the design water table El. 742.0, so no pore-pressure deduction applies: σ′₀ = 4 × 118 = **472 psf**, C₁ = 1 − 0.5(472/3,730) = **0.94**, and the immediate settlement rises by about **9% to ≈0.98 in** — still below the 1.0 in tolerance. The unsupported “already above 1.0 in” statement has been removed. I added the reviewer-suggested combination: applying C₂ = 1.146 to the current-geometry C₁ gives **≈1.12 in**. The erroneous 222 psf / 0.97 / 1.01 in text no longer appears. `check.py` lines for C₁ were corrected to the same assumption (4 × 118, no deduction; 0.94; ≈0.98 in; 1.12 in with C₂).

3. **Table 3-2 differential row — citation corrected.** It now cites **Cover B24–B25 and Sheet 3 row 67** for the 0.5 in / 1/500 criteria, with a parenthetical noting that Sheet 3 F61 records the calculated 1/2,150 distortion, not the criteria.

## Updated deliverables

- **`/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx`** — 17 pages, 14 tables, template and Sections 1–5 retained; determination unchanged: **NOT VERIFIED (design review), Item 051 remains Open**.
- **`/filesystem/check.py`** — 196 checks, all pass (includes new checks for the 5.38 in interpolation, C₁ = 0.94 / 0.98 in, and the 1.12 in C₂ combination).
- **`/filesystem/output/reconciliation.json`** — now 20 cross-checks (14 ok, 6 recorded mismatches) plus 23 authority entries and 2 open questions; a new check records the corrected C₁ calculation and one records the linear-interpolation value.
- **`/filesystem/output/qa/Thelbridge_Verification_Memo_Item051_BlockC.pdf`** — refreshed 17-page QA rendering, no text overflow, signature block on the last page.

All other results are unchanged: 5.42 in consolidation (5.12 in two-stage), 6.32 in combined, 140 psf threshold, 0.61 in at MP-7, 78 days / 09/12/2026, and t₅₀/t₉₀ ≈ 390/1,679 days.
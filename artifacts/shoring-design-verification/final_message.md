All five corrections are applied, rebuilt, and re-verified.

## Corrections made

1. **R2.6 flexure — designer's check vs reviewer's re-run.** Section 5.1 and the Section 5.5 register response now state that **Kesterline did not re-run R2.6** for the governing GIR su and 132 pcf minimum-acceptance fill, and that **Thelbridge's re-run** (Finding 4.6, Table 4-6) gives Mmax **83.4–193.2 kip-ft/ft** and FS **0.63–1.45**, failing every corrected case. "Not re-run at all" is now reserved for **Rev.1 §8 global stability** and the **full GIR §8.2(3) differential-head/seepage check**.

2. **Fill unit weight basis and conservatism direction.** Corrected throughout to:
   - Proctor total at optimum = 128.4 × 1.092 = **140.2 pcf**;
   - minimum acceptance dry density = 95% × 128.4 = **122.0 pcf**;
   - at optimum moisture = 122.0 × 1.092 = **133.2 pcf**; at the −1% moisture bound = 122.0 × 1.082 = **132.0 pcf**;
   - the fill records report acceptance but **no measured densities**, so 132 pcf is a **derived minimum acceptance value, not an as-placed measurement**;
   - because lower fill unit weight reduces lateral load and increases passive resistance, 132 pcf is **slightly unconservative** for the toe, anchor and flexure checks — denser as-placed fill would make those failures worse.
   
   Corrected in Table 2-1, Table 3-3 items 3 and 4, Findings 4.1.4/4.3.2/4.3.5, the Table 4-3/4-4/4-5b/4-6 labels, Section 5.1, the register response, and the reconciliation notes.

3. **Section citations.** "No adjacent structures" is now cited to **Rev.1 §12.3** in Table 3-3 item 9, Finding 4.7.3 and Finding 4.9(c) item 4 (all §12.2 references removed). Finding 4.6.3(c) now attributes the "Sheet-Pile Structural Bending & Shear Design" label to **Rev.2 Table 1**, and correctly identifies **Rev.1 §9 as the toe-embedment check** and **Rev.1 §11 as the sheet-pile structural section check**.

4. **Flexure case ranges.** Finding 4.6.3(b) now gives consistent ranges: **138.4 kip-ft/ft** (GIR high su, 118 pcf), **161.8–193.2 kip-ft/ft** (GIR su, 132 pcf fill), and **83.4–114.6 kip-ft/ft** (su = 1,400 psf, 132 pcf fill); FS < 1.0 in the GIR-based cases and below 1.50 in every corrected case.

5. **Rev.1 §5.3 "17%" criticism.** Reworded to state that the blended 950 psf is **14.7% below** the layered 1,114 psf, **within the 15% tolerance Rev.1 adopted**, so it is not treated as an error; the "adopted the lower of two computed values" criticism is removed, and the 17% statement is removed from Table 4-7.

## Deliverables (updated)

- **`/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`** — 22 pages, 17 tables. Determination unchanged: **NOT VERIFIED; Item 048 remains Open; verification date blank; 08/10/2026 excavation NOT RELEASED.** Register response under A. Vance dated 07/20/2026.
- **`/filesystem/check.py`** — now **200 checks, 200 passed, 0 failed**, including new assertions for all five corrections (R2.6 re-run distinction, 140.2/133.2/132.0 pcf fill basis and conservatism direction, §12.3 citations, Rev.2 Table 1 label, consistent flexure ranges, 14.7% not 17%).
- **`/filesystem/output/reconciliation.json`** — 20 cross-checks (fill basis and R2.6 re-run notes corrected; 132 pcf identified as a derived minimum acceptance value, slightly unconservative), 22 authority entries, 5 open questions.
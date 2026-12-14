Deliverables are in `/app/files/output/`:

- **`CFDME-2025-041_E119_validation_memo_revA.docx`** — the Word memo (23 pages), including the proposed Phase 1 §7 insert and the client-ready paragraph for Bianca.
- **`CFDME-2025-041_E119_validation_memo_revA.pdf`** — read-only PDF copy.
- **`check.py`** — verification script; **313 checks, 0 failures, 0 warnings**.
- **`reconciliation.json`** — 38-file authority register, 21 cross-checks, 8 open questions.

**Key results**

- **Not validated.** S = 131 min, D = 118 min, E = +13 min, u_val = ±9 min, acceptance criterion = 11.8 min. |E| = 13 min exceeds both 11.8 min and 9 min; this is a resolved model error, not measurement scatter.
- **§7 stub:** S = 131 min stands as the prediction; it does not stand as a validation.
- **Largest prediction that would have cleared the criterion:** 129.8 min. At whole-minute reporting, 129 min clears and 130 min fails.
- **Assembly:** revC matches every Ironwood-certified build-up parameter (50 mm leaves, 205 mm open-air cavity, 305 mm overall, 9-gauge 3.8 mm ties at 600 mm o.c., 25 mm embedment). It is not the full 3.05 m × 3.05 m test specimen (revC is 1830 mm × 2745 mm), and file-level provenance is unresolved: the only mesh log’s SHA-256 and edgeMesh extents do not match revC. RevD, with its 610 mm parapet and 3355 mm total height, is outside the certification and SOW.
- **Bianca’s 129 min:** inadmissible under Validation Procedure rev 2 §6 — no reissued Red Butte report with amendment sequence, no correction calibration certificate, no supersession statement. D remains 118 min. If ever substantiated, 129 min would clear the 2 h (120 min) rung by 9 min, but only Red Butte can reissue the test report and only Ironwood (Marla Kettering, PE, AZ PE #45106) may certify or restate the rating.
- **Diagnostics:** test criteria separated by 45 min (163 − 118); run criteria separated by 45 min (176 − 131). At governance, the governing point sits 85 °C above the nine-point mean in the test and 91 °C above it in the run. The model captures the tie-driven mechanism; it has a +13 min common-mode thermal lag and a local tie contrast about 6 °C too strong. Rework belongs in the through-wall conjugate-heat-transfer model, not the wildfire LES. No E119 companion rework has started; CO-002 is wildfire-matrix mesh refinement only.
- **Wildfire claim:** not established by E119. A certified wildfire-exposure test of the same assembly, a companion prediction reported as E = S − D with u_val against |E| ≤ 10 % of D, and a comparable wood-frame benchmark would be required.
- **Checklist:** item 6 can be closed; items 2, 3, 4, 5, 7, 9, and 10 remain open.
- **Stamp language:** “CFD thermal analysis only. Fire-resistance rating certified separately by others.”
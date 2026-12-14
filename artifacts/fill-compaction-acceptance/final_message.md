**Deliverable**

`/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx` — a 16-page Word materials acceptance record in the Thelbridge house format (company header, To/From/Date/Subject block, Sections 1–5, signature block, page footer). The template and all source files are unchanged.

**Determination: REJECTED — Lift 6 is not accepted as submitted.**

**Acceptance basis and limits**
- Governing document: Specification Section 31 20 00 — Earth Moving, Rev.3 (03/06/2026), superseding Rev.2 (11/14/2025).
- Basis: Article 3.4.B — ASTM D1557 Method C on the material actually placed; minimum 95% of the D1557 maximum dry density; moisture within −1% to +2% of the D1557 optimum; both criteria at each test location; no averaging.
- Limits from the only D1557 Method C report on file, VMT-25-0918-P04 (Larchwood Pit): γd,max = 128.4 pcf, wopt = 9.2%, giving **122.0 pcf minimum dry density** and **8.2%–11.2% allowable moisture**.
- These values are applied provisionally: the Contractor’s placement record puts the fill from the on-site stockpile north of Block C, not the off-site Larchwood Pit, and RFI 079’s letter TPM-25-079 and the stockpile gradation retest are absent. No stockpile-specific D1557 is in the record.

**Results**
| Test | Density (D1557) | Moisture | Deviation | Result |
|---|---:|---:|---:|---|
| FD-14 | 124.8 pcf / 97.2% — PASS | 6.1% | −3.1 pp | **FAIL moisture → REJECT** |
| FD-15 | 123.5 pcf / 96.2% — PASS | 9.8% | +0.6 pp | PASS |
| FD-16 | 122.9 pcf / 95.7% — PASS | 10.4% | +1.2 pp | PASS |
| FD-17 | 126.1 pcf / 98.2% — PASS | 5.8% | −3.4 pp | **FAIL moisture → REJECT** |

Density passes all four; moisture fails two of four, so Lift 6 fails Article 3.4.B. The report’s original percentages (105.2/104.1/103.6/106.3) are against the wrong D698 basis (118.6 pcf / 12.1%); against the governing D1557 they are 97.2/96.2/95.7/98.2%. Even on its own D698 basis, all four moisture values are below the D698 window of 11.1%–14.1%, so the report’s density-only “PASS” cannot stand.

**Testing vs. record adequacy**
- Adequate on their face: ASTM D6938 direct transmission, 6-in probe, 60-second counts, calibrated Troxler 3440 s/n 34-047162, four tests over 11,400 sf (1 per 2,850 sf, exceeding the 5,000-sf rate and three-test minimum), report issued the day after testing.
- Not established: gauge calibration certificate and standard-count record; operator radiation-safety/competency documentation; proof-roll memo TPM-26-063 dated 06/18/2026 and Vantree witness record; 06/19/2026 test-strip results and production authorization; FDR-BA-01 through FDR-BA-05 for Lifts 1–5; RFI 125 closure; protection/final-grade record.

**What must be in hand before anything is built on the fill** — the record’s Table 8 lists all ten items, principally: a valid D1557 Method C basis for the stockpile (or proof it is the same Larchwood Pit material), a corrected/reissued Lift 6 report with all Article 3.7.B data, rework and passing retests at FD-14/FD-17 and any other dry area, accepted Lifts 1–5 reports, proof-roll and test-strip records, gauge/operator records, written RFI 125 closure, final grade/protection record, and **Thelbridge written acceptance** before the capillary break, vapor barrier or slab-on-grade. This record’s REJECTED determination is not a release.

**Supporting files**
- `/filesystem/output/reconciliation.json` — units, authority determinations, 13 cross-checks (density/moisture calculations, D698 vs D1557, frequency, source mismatch, submittal date, test totals) and open questions.
- `/filesystem/output/check.py` — 339 checks, all passed: file validity, page size/margins, no template placeholders, source correspondence, calculations, table completeness, PDF rendering/layout, and unchanged source files.
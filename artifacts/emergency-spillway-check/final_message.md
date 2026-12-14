Updated. All ten reviewer gaps are addressed. The most important change is that the memo’s amendment disposition has **flipped from “No” to “Yes”**: an MDS amendment is required because the C-9 outlet works cannot reproduce the accepted MDS D-2 stage-discharge without a storage-indication input change.

**What changed**

1. **Amendment required.** The memo now determines that an MDS amendment is required. The G-4 spillway details alone (80-ft weir, apron, riprap, swale) are detail-level, but the existing 12-in × 18-in orifice passes **13.511994671402146 cfs at 2,855.00 ft** (MDS 12.6 cfs) and **16.938181720597993 cfs at 2,857.00 ft** (MDS 23.1 cfs). A complete multi-stage outlet requires a resized low-flow orifice and additional weir stage(s), which changes the storage-indication input — an express FCD Letter amendment trigger. The amendment must include the complete outlet rating and a rerun of the 100-year 24-hour storage-indication routing to confirm 2,857.91 ft.

2. **Basin Notes corrected.** Table 12 no longer says the outlet works is “reconciled.” It now states that the second-stage weir matches MDS D-2 only at **2,857.91 and 2,858.50 ft** and that the **2,855.00 and 2,857.00 ft stages remain to be reconciled**. The G-4 response no longer uses blanket “matching MDS Appendix D-2” language.

3. **Apron jump check corrected.** The apron is now **80 ft × 26 ft** = **16.5 ft on the 3H:1V slope + 9.5 ft flat** at the toe. The **9.226357064218682-ft** jump is compared to the **9.5-ft flat length**, not the 20-ft total. Tables 8, 11, 15 and A-2 were updated.

4. **As-drawn and completed-outlet capacities stated separately at Cb = 2.6.** As-drawn: **30.45442496584035 cfs** weir + **20.04152688793945 cfs** orifice = **50.4959518537798 cfs (57.12211748165136 percent of 88.4 cfs)**. Completed outlet: **61.63755336797056 cfs + 30.45442496584035 cfs = 92.09197833381091 cfs (104.1764460789716 percent)**. The governing check remains the blocked-outlet weir-only basis at **30.45442496584035 cfs (34.45070697493252 percent)**. The old 96.777-cfs Cb = 3.0 check was replaced.

5. **Freeboard criterion committed.** The memo commits to the record criterion of **1.0 ft above the 100-year design HGL/WSEL** (C-9 Basin Notes; Phase 2 G-3); **1.29 ft** complies. The **1.616707684031874-in** residual is the spillway pass-check, not freeboard. The alternative-criterion language was removed.

6. **Swale capacity and transition fixed.** The committed capacity is **121.8176998633614 cfs**, with a **12-ft bottom, 3H:1V, 2.5-ft depth** swale. At 121.8176998633614 cfs the normal depth is **1.863056881976393 ft**, the velocity is **3.717396775259914 fps**, and the freeboard is **0.6369431180236071 ft (7.643317416283285 in)**, above a 0.5-ft minimum. Capacity at 0.5 percent is **212.7706342443014 cfs**. A **40-ft riprap-lined apron-to-swale transition** is dimensioned in Section 9.1/7.4 and Table A-3.

7. **Physical fit and clearances added.** New Section 9.5 requires a dimensioned plan and section showing the 80-ft weir with at least **10 ft clear** from the 15-ft access ramp and 12-ft gate (**44 ft clear on each side** after the 27-ft ramp/gate width), at least **5 ft** from the Parcel E boundary, and at least **5 ft horizontal / 2 ft vertical** clearance at the Line B corridor and 30-in RCP crossing.

8. **Assumptions tied to standards.** Section 6.1 now states that each input is either a record value or an engineering assumption with its basis: **Cb = 2.6** (Chow/USBR broad-crested range), **blocked outlet** (conservative USACE emergency-spillway practice), **Cd = 0.6** (orifice standard), **n = 0.035** (Chow Table 5-6 / FHWA HEC-15), swale geometry, and **36-in blanket = 1.5 × D50** (USACE EM 1110-2-1601).

9. **Record citations and reconciliation fixed.** The **2,850.75-ft** stub invert is flagged as unconfirmed: the Phase 2 as-builts show **SD-12 invert out 2,843.77 ft** and **SD-1 outfall invert 2,830.67 ft**, and 2,850.75 ft is the Roadway A/construction-stub grade at Sta. 10+00. Table 9 now includes **hydrologic methodology**, **storage-indication input** and **phase boundary**. The Windmill Lane discharge is identified as a separate overland discharge, not the shared 78 cfs outfall; RFCD/County confirmation is required, and if it is a second outfall the amendment must include an outfall allowance.

10. **Condition 20 and minor errors fixed.** Condition 20 is cited, and the memo commits to a **Phase 3 Supplemental Declaration under CC&R Section 3.3** and an updated **Exhibit B (Parcel E)** recorded with FM-26-100290. The **0.000020 acre-foot** difference now converts to **0.8712 cf**; **0.60 ft** is treated as a **0.01-ft error**, not rounding; the **8.02 acre-foot** row is relabeled **total storage to top of berm** with **1.619980 acre-feet** freeboard storage.

**Deliverables**
- Memorandum: `/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx` — 46 pages, 24 tables, dated October 31, 2026, addressed to Garrett Nokes at Callaway Land Partners, from Max Braddock, reviewed by Jonathan R. Kessler, PE.
- Verification script: `/filesystem/check.py` — **333 checks, 333 passed, 0 failed**.
- Reconciliation record: `/filesystem/output/reconciliation.json` — **41 cross-checks, 5 open questions**.

**Bottom line:** The G-4 spillway detail revisions alone do not change the accepted 100-year basis. The **C-9 outlet works, however, cannot reproduce the accepted MDS D-2 stage-discharge without changing the storage-indication input, so an MDS amendment is required** before the C-9 can be approved. The amendment must include the complete multi-stage outlet rating and the 100-year 24-hour reroute confirming 2,857.91 ft.
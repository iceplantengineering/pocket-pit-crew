All four review gaps are fixed in the memo and the reconciliation register.

**Fixes made**
1. **Appendix A classifications** — S-3, S-5, S-9 and S-13 are now classified **“Curb inlet”** only, matching C-8. The appendix now resolves to 5 “Curb inlet + manhole,” 4 “Curb inlet,” 1 “Manhole + headwall” and 4 “Manhole” = **10 manhole components**, consistent with 10 EA × $8,750 under item 2.36. The Appendix A note now lists all four curb-inlet-only structures (S-3, S-5, S-9, S-13).
2. **Depth totals** — Tables 6 and 19 now show both totals explicitly:
   - **Manhole-only: 115.74 ft / 22.02 VF**
   - **All 14 structures: 161.98 ft / 30.10 VF**
   - Appendix A also adds a component summary showing the 4 curb-inlet-only components total 46.24 ft / 8.08 VF.
3. **Sensitivity rounding** — the Type G case now uses the exact **+$7,504.25 / $1,314,394.25**; “Type G + access ramp” is **+$14,793.14 / $1,321,683.14**; the note states changes are shown to the cent and indicative bonds are rounded to the next $1,000.
4. **S-1 dual count** — the memo now states the S-1 manhole + headwall classification is intentional and not a double count of the same work. A reciprocal sensitivity was added: **S-1 solely a manhole, removed from 2.40 → −$5,400.00 / Section 2 $1,301,490.00 / bond $5,382,000**. The S-1 item was removed from the reconciliation `open_questions`, and a resolved-status check was added.

**Primary results unchanged**
- Corrected Section 2 subtotal: **$1,306,890.00** (from $1,276,934.00; **+$29,956.00**).
- Revised construction subtotal: **$4,886,521.75**; Section 9 unchanged at $500,000.00; revised total **$5,386,521.75**.
- Revised rounded bond: **$5,387,000.00** (supersedes $5,357,000).

**Deliverables**
- Memo: `/filesystem/Correspondence/Client/Memo_to_Callaway_2026-10-31.docx` — now 20 pages, dated 10/31/2026, signature-ready, with the signature block kept intact on its own page.
- Reconciliation register: `/filesystem/output/reconciliation.json` — **48 checks** (36 ok, 12 mismatch), 5 open questions (S-1 dual count removed).
- Verification: `check.py` in `/filesystem/output/check.py` and `/filesystem/Correspondence/Client/check.py` — **226 checks, 0 failures** from both locations, including new checks for Appendix A classification counts, manhole-only vs. all-structure totals, sensitivity arithmetic and the S-1 dual-classification statement.
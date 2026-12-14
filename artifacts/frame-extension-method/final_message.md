The method package is complete and verified.

## Deliverables — all in `/filesystem/field_eng__constructability_4d__blind/output/`, packaged in `submission.zip`

| File | Content |
|---|---|
| `construction_sequence.csv` | All **294** issued activities (42 zone-lifts × 7), issued ids/durations/crane hours/predecessors preserved, whole-day starts from day 0, `finish = start + duration`, gangs G1–G8, workspace volumes per the geometry rule |
| `stability_check.csv` | **42** rows, one per zone-lift, keyed on level+zone; `temporary_bracing` everywhere, demand = max(12 psf × exposed area, 2% × vertical), XB‑1 capacity, verdict `pass` |
| `occupancy_report.csv` | **42** rows recomputed from my own sequence (occupied/shored windows, crane totals, laydown) |
| `temporary_works.json` | 42 zone-lifts × {shoring, reshore, scaffold, bracing, crane} with every field the verifier reads |
| `constraint_register.csv` | **151** genuine rows — all **31** TWP‑09 parameters at their own clauses plus TWP clauses, ~60 CFR paragraphs of the five adopted parts, and catalogue values. No citation to rev B, the superseded baseline, MS‑14 or the IFCs |
| `method_note.md` | 2 018 words: authority (rev C vs rev B, issued list vs baseline rev A, schedules vs IFC), striking & reshoring method, governing constraint per zone, margins, LivingBIM/CC BY 4.0 attribution |

## Key results
- **Programme:** 42 zone-lifts, all 294 activities, finishes **day 212** (38 days inside the day‑250 contract date).
- **Site-wide peaks:** crane 9.29 h/shift (≤10), 7 gangs (≤8), soffit **3 581.5 sf** (≤3 600), scaffold face **103.8 ft** (≤120), laydown 15 units (≤16), 1 stair core shored. All caps also hold with every stock window extended by one day.
- **Design:** SP‑16 posts (required extension 13.83 ft rules out SP‑13) at 3.5 ft grid (medium/heavy) and 4.0 ft (light, 5 962 lb ≤ 6 000); reshores RS‑16 at 8 ft; SF‑5 heavy / SF‑3 otherwise, planked to 4× the duty load; ties at frame members per 1926.451(c)(1)(ii); guardrail 42 in; bearing ≤1 636 psf; crane Option (3), Table A 10 ft, demarcated 140 ft ≤ 145 ft.
- **Total temporary-works cost** 23 155 units; total price (TW + 4/day) 40 315 units.

`check.py` (beside the deliverables) re-derives everything from the corpus: **0 failures, 0 warnings**. `reconciliation.json` records the authority chain, 14 cross-checks (including the three real source disagreements — SHOR 4 d vs 2 d, completion 310 vs 250, IFC metric storeys vs the schedules — resolved to the governing source) and the open questions.
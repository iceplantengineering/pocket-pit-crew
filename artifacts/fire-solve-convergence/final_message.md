Created **`/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`** — a 21-page Word technical note on The CFD ME letterhead, dated **10/10/2025**, signed by Marguerite Falk, PE (AZ PE #42798) and Gordon Selby, PE (AZ PE #48213), with the PE stamp block and the exact stamp-boundary sentence.

**Key results**
- **Attempt 3 plateau:** U residuals **3 × 10⁻⁴ to 8 × 10⁻⁴ [-]**, p residuals **2 × 10⁻⁵ to 3 × 10⁻⁵ [-]**, periodic from about iteration 400 to 800 — a limit cycle, not convergence.
- **Expected plume:** **0.87 Hz / 1.15 s** for D = 3.0 m.
- **Run showed:** operator reports **1.15 s / 0.87 Hz**, a **0.41 %** difference from the correlation. The note flags the log’s “~1150 iterations = 1.15 s” statement: 1150 × 0.01 s = **11.50 s**, a factor-of-ten inconsistency, so the 0.41 % is a reported value, not an independently verified measurement.
- **Steady solution:** none exists; Fire rev 4 §4 and §3.6 prohibit a steady RANS substitute. A fourth steady attempt is **not authorized**.
- **Delivered setup:** only mesh quality and the specific 240°/8 m/s inlet are conforming. A 20-item compliance matrix gives each non-conforming item and its required disposition.
- **Authorized run:** one transient fireFoam LES case **3.1-B** (240° at 8 m/s), with `endTime 31.09 s`, `writeInterval 0.0462 s`, `deltaT 0.001 s`, `adjustTimeStep yes`, `maxCo 0.9 [-]`, `maxDeltaT 0.01 s` from the firm reference dictionary, `writeControl adjustableRunTime`, `writePrecision 8`.
- **Mesh:** production **11,214,862 cells**, 5 cell zones, 6 face zones, 13 patches. Verification covers only the fluid-only three-grid **D*/dx = 7.52 [-] / 7.48 [-] recomputed** and **Pope 84 %**, not the production mesh.
- **Cost:** **4 h 28 min** solver wall clock for one case and **26 h 49 min** for the six-case matrix. The projection basis is **not met on every condition** — no production-mesh transient rate, core count not fixed in the source study, and queue/provisioning exclusion not demonstrated — so the figures are indicative only. Mean Δt **2.2 ms**, max Co **0.90 [-]** at the 0.9 [-] limit (zero margin), implying about **14,132 steps** versus 3,109 at 10 ms.
- **Attempt 3:** **6 h 41 min**, **1.50×** one authorized case (2 h 13 min more). The flow field and cycle-averaged field are not usable downstream; only mesh, geometry, inlet definition and diagnostic evidence carry forward.
- **Recorded arithmetic discrepancy:** D* is **3.76 m** in the project record but **3.742 m** on recomputation from the QA rev 3 definition; D*/dx is **7.52** versus **7.48**, both inside the 5–10 [-] band. The project-record value is retained for traceability and the arithmetic correction is flagged.

**Verification artifacts**
- **`/filesystem/check.py`** — 297 checks pass, covering source cross-checks, units, arithmetic totals, geometry size/clearance, layout/overflow and signature-page integrity.
- **`/filesystem/output/reconciliation.json`** — 29 checks, 25 authority entries, 5 open items, including the D* arithmetic discrepancy and the need for a production-mesh pilot rate before the cost projection becomes basis-compliant.
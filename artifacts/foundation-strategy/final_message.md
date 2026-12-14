All reviewer items are fixed, the design has been re-optimized with the Meyerhof general equation, and the package re-verified. `check.py` reports **0 errors**; the reported campus total reprices to the cent.

## Fixes applied

| # | Issue | Resolution |
|---|---|---|
| 1 | Thick-footing distribution | The six footings over 3 ft (CR-P1 F2/F3 39/42 in, CR-P2 F2/F3 39/45 in, CR-P6 F2/F3 39/42 in) now carry **two-thirds of the total steel in the bottom mat and one-third in a top mat**; reported ρ is the two-face total (≈0.0050 = 1.5 × the 0.00334 bottom requirement). Registered in R057 and R085 |
| 2 | UFC 3-301-01 not cited | R085 replaced with **UFC 3-301-01 §2-6.1 / 1808.8.2.1** (thick-footing ratio, distribution, #4 min, 12-in max) |
| 3 | CR-P5 depth 42 in in §2 | §2 now generates depths from the model: **CR-P1 48, CR-P2 42, CR-P3 48, CR-P4 48, CR-P5 48, CR-P6 48 in** |
| 4 | R057 stale ratios | Corrected to "reported total (both-face) ratios about 0.0050 (1.5 × the 0.00334 bottom-mat requirement)" |
| 5 | R079 non-existent clause | Corrected to **EM 1110-1-1905 §1-4.d, Figure 1-6** |
| 6 | P2/P6 F1 near the 1-in limit | Re-optimized with the **gross-pressure upper zone (GEC 13 Eq. 5-12)** and a 0.90-in cap: **P2 F1 0.779 in, P6 F1 0.894 in** gross (0.73 / 0.85 net) |
| 7 | Optimisation scope misstated | §6 now states **42–96 in for every pad plus 144–186 in deep alternatives**; §2 states the 144–186 in deep alternative for every pad, with the Stratum II explanation per pad |
| 8 | Matrix vs design basis angular | Both generated from the delivered settlements: **1/583, CR-P1 F5-W1** |
| 9 | D+L+W governs four W1s | Corrected: the D+L+W edge pressure **is at the limit at all six W1 footings** and co-governs every wall width |
| 10 | CR-P5 fs_bearing 2.5 vs FS 3.0 | `fs_bearing` now reports the **adopted 3.0**; the design basis notes that the Table 2-3 warehouse minimum of 2.5 is also satisfied |
| 11 | 6 % above cost optimum | Adopted the **Meyerhof general bearing-capacity equation** (Eq. 5-15, Table 5-6) with the **Figure 5-6 interpolated unit weight** instead of Terzaghi with a fully submerged γ; campus falls from $503,319 to **$481,250** (the remaining ~2 % vs the $471,599 exact-limit optimum is the deliberate 0.90-in settlement margin) |

## Final deliverables — `output/submission.zip` (6 files at root, 44 KB)

| File | Content |
|---|---|
| foundation_geometry.json | 36 foundations; bearing depths 42–48 in; all Stratum I; f'c 4000/4500/4000/4000/5000/4500; w/cm 0.50/0.45/0.50/0.50/0.40/0.45; sulfate S1/S2/S0/S1/S0/S2; campus **$481,249.77** |
| ground_improvement_plan.json | n_s = 10, 30-in piers, **2 rigs / $80,000** (RIG-1 CR-P1+CR-P2, RIG-2 CR-P4+CR-P6), 1 modulus test/pad, k_g 165/140/195/155 pci, treatment 8/10/8/8 ft, pier LF 696/940/416/720 |
| foundation_schedule.xlsx | 36 rows × 19 template columns, agrees one-for-one with the parameter file |
| foundation_feasibility_matrix.md | Per pad/foundation demand, q_net vs q_allow (Meyerhof), settlement, W1 sliding/eccentricity/uplift + D+L+W edge pressure, governing constraint, both alternative costs |
| constraint_register.xlsx | 96 rows; cites UFC 3-220-01, UFC 3-220-20, **UFC 3-301-01**, UFGS 03 30 00, EM 1110-2-2000/2104/2502, FHWA GEC 13, GDR Rev. 2, RFI log, AHJ letter, Kettleridge; superseded/cancelled volumes flagged set aside |
| design_basis.md | Fenced JSON first, then 9 sections including thick-footing distribution, gross-pressure settlement reading, corrected GEC 6 quote (<0.005/<0.004, 25 mm), D+L/D+L+W reading, pier-dewatering reading and the optimisation scope |

## Key results
- **Bearing:** Meyerhof general equation (Eq. 5-15) with Figure 5-6 groundwater interpolation; Terzaghi/Hansen also evaluated; FS 3.5 / 3.0 / 3.0 (P5, Table 2-3 minimum 2.5 also satisfied); all q_net ≤ q_allow, max utilisation ≈1.00.
- **Settlement:** max **0.898 in** < 1.0 (gross-pressure reading; lower net reading); max angular **1/583** < 1/500.
- **Shear-wall:** sliding 2.92–3.07 ≥ 2.0, e = 6.40 in ≤ B/6, uplift 3.17–3.27 ≥ 1.5, D+L+W edge pressure ≤ q_allow at all six.
- **Reinforcement:** flexure (independent ×12 000 check) plus ACI 0.0018 and EM 1110-2-2104 0.00333–0.00354 minima; bars provide ≥ required (min ratio 1.00).
- **Programme:** P1, P2, P4, P6 improved; P3, P5 spread; **2 rigs** ($80,000); campus **$481,249.77**.
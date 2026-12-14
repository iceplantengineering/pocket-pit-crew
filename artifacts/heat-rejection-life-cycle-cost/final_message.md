All seven findings are fixed, the three plants were re-optimised under the corrected model, and the package was regenerated and re-verified: **501 checks, 0 failures**.

## Fixes

1. **Fan power per cell in service** — `fan_power_kw()` now returns `bhp × air³ × cells_on` (each cell in service draws its own VD-02 design shaft power), matching `HighSpeedFanPower × air³ × NumCellOn/NumCell` with the whole-tower design power. Reproduces the reviewer's figures exactly (e.g. CUP 4 × 76 091 = 304 363 kWh on the old schedule).
2. **Evaporation per cell in service** — `evaporation_gpm()` now uses the air mass flow of all cells in service (`airFlowRateRatio × cfm × ρ × cells_on`); also corrected `rho_air` to the exact `PsyRhoAirFnPbTdbW` (287.0, 1.6077687, no `(1+W)` factor) and the specific-humidity form `W/(1+W)`.
3. **LCC/net savings** rebuilt on the corrected energy and water; all three plants now show positive net savings.
4. **Governing constraints** recomputed from the corrected quantities (all margins now positive).
5. **Stale design-basis numbers** corrected (flows, per-cell flows, WFRR, COC allowance).
6. **Two-cell justification** corrected: 2 × CTX-1800-S fails the design-point WFRR (915/1 800 = 0.508 < 0.75); the 1800-H fails structurally (170.5 psf) and on fit.
7. **Marginals**: flows set a float epsilon above the WFRR minimum (0.7502); `RedundancyWetBulb_F` = 80.0 °F (the clamped evaluation temperature).

## Re-optimised designs (corrected model)

| Plant | Selection | CWSMIN / offset | COC | Fan kWh | Peak / spare | Makeup / allocation | NS |
|---|---|---|---|---|---|---|---|
| CUP | 4 × CTX-0600-S, 1 800.5 gpm | 65 °F / 11 °F | 4.08 | 118 381 | 513.1 / 528 kW | 9 781 / 10 300 kgal | **$237 407** |
| ANNEX | 4 × CTX-0600-S, 1 800.5 gpm | 80 °F / 12 °F | 3.95 | 59 038 | 572.7 / 590 kW | 12 555 / 12 600 kgal | **$239 405** |
| LAB | 3 × CTX-0900-**H**, 2 025.5 gpm | 58 °F / 8.5 °F | 3.83 | 257 726 | 633.1 / 641.1 kW | 17 102 / 17 400 kgal | **$286 810** |

Peak-day makeup/blowdown: 50 018/12 230, 52 682/13 308, 74 737/19 469 gal/day — all inside the PW-LTR-014 limits. Redundancy capacities 909.64/940.40/1 205.19 tons at 80.0 °F.

**Governing constraints:** CUP structural capacity (0.0250), ANNEX water allocation (0.0036), LAB electrical capacity (0.0125). The LAB was switched to the CTX-0900-H (18.4 bhp per cell instead of 27.6) to stay inside the MCC-R3 spare capacity, with its 12 × 32 ft layout inside LAB-S1.

Deliverables unchanged in location: `output/submission.zip` (8 files), `output/check.py`, `output/reconciliation.json` (16 cross-checks, 45 authority entries).
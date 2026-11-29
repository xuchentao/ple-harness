All three review items are fixed and the package is re-issued in place.

## What changed

**1. ANNEX reset re-optimised (NS hard family recovered).** `CWSMIN` 82 → **80 °F**, `CWSOFFSET` 12 unchanged, same cells (4 × CTX‑0600‑S), flow (1800 gpm) and COC (3.97). Regenerated `CT_SCHEDULE_ANNEX.dxf` and all five sheets of `CT_CALC_ANNEX.xlsx`:

| ANNEX | before | after |
|---|---|---|
| Annual makeup | 12,335 kgal | **12,523 kgal** (≤ 12,600) |
| Peak coincident demand | 572.7 kW | 572.7 kW (≤ 590) |
| Design point / redundancy / PSI | — | unchanged (85.69 °F CWS, 936 t, PSI 5.606) |
| **Net savings** | $223,188 | **$251,958** (+13 %) |

The `GOVERNING CONSTRAINT ANNEX` line now reads `water allocation (relative margin 0.0061)` — still the smallest of the six (electrical 0.0293, structural 0.0565, roof 0.2531, flow 0.2000, tower 0.1239).

**2. `design_basis.md` §7 support load corrected.** The two cells in CUP‑S2 now read **117.0 psf** (23,400 lb ÷ 10 × 20 ft) against the 120 psf the zone allows; the margin quoted and named (0.0250) is unchanged.

**3. Title-block sheet numbers fixed in all three DXFs.** `G-TBLK` now reads `SHEET M-604-CUP`, `M-604-ANNEX`, `M-604-LAB` (with `COOLING TOWER SCHEDULE` against each), so the heat-rejection sheets are no longer identified with the library's M‑603 plant load profile. Revision D is retained.

**Documented judgement strengthened (not a gap, but the item flagged).** §5 of `design_basis.md` now records explicitly that the CAPFT/EIRFT curves are evaluated at the **entering** condenser water temperature, citing DC‑02 6.5 ("at the operating leaving chilled water and entering condenser water temperatures") and VD‑03 2 (the limits are of the "entering" condenser water temperature), and notes that DC‑02 2 adopts the model, the curve objects and their clamping but not the plant-loop `AvgCondSinkTemp` averaging; it also records the sensitivity (≈ +7 % chiller power, and CUP would exceed MCC‑R1 if the averaging convention were used).

## Final state of the package (`output/submission.zip`, 8 files)
- `CT_SCHEDULE_{CUP,ANNEX,LAB}.dxf` — 58/58/47 schedule fields, 4/4/3 closed cell polylines, REVISION D, M‑604 sheet numbers.
- `CT_CALC_{CUP,ANNEX,LAB}.xlsx` — five sheets, 180 bins summing to exactly 8760 h, all numeric; LCC/NS identities close to the cent.
- `constraint_register.csv` — 111 rows, 28 adopted documents, no superseded/cancelled authority cited.
- `design_basis.md` — six required lines: CUP structural 0.0250, ANNEX water allocation 0.0061, LAB electrical 0.0079, plus the three CONFLICT lines.
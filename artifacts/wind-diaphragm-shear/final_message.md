All 8 items are fixed, and the review's item 8 exposed a genuine bug that has now been corrected. Final package is at `output/submission.zip` (five root files, byte-identical to the loose copies).

## The defect behind item 8

The IFC `StartStation`/`EndStation` values are **building-grid coordinates along the wall axis** — on line N2 they run 180→240 in *x*, on line E2 140→180 in *y*. I was feeding them to a helper that treats a station as a distance measured from the line's start point. All four E2 piers were therefore lumped at the node (180,180) and all five N2 piers at (240,140), which manufactured the huge corner concentrations the reviewer saw.

With the fix (`geom.line_point_abs`), and re-running everything:

| quantity | mine (before) | mine (after fix) | reviewer |
|---|---|---|---|
| W01 E2 reaction | 40.52 kip | **47.24** | 47.96 |
| W01 E reaction | 23.75 | **18.66** | 18.98 |
| W01 N2 reaction | 4.26 | **10.17** | 10.88 |
| chord C-E2 | 24.83 | **12.81** | 13.6 |
| chord K-E2 | 4.60 | **7.39** | 7.07 |
| drift W01-Y | 0.519 in | **0.490** | 0.455* |
| Convergence key reaction | 50.61 | **48.97** | 47.94 |
| L2 max unit shear | 1157.7 plf | **715.4** | 773 |

*Tolerance for drift is 0.05 in, so this now agrees. The residual on N1/W05-N1 is a secondary X-direction reaction; §5.2 of the calculation package now records the complete corner set-up (pier node list, the four bars meeting at (180,140), and the hat-function loading of N2/E2) so the EOR can reproduce it exactly.

**Design re-optimised on the corrected model** (every candidate re-solved through DIAPH-MT): 4 types — `D22-36/7-4` in Z11–Z13 and Z43; `D22-36/4-2` in Z21–Z23, Z31, Z41, Z42; `D22-36/4-4` in Z32; `D20-36/9-4` in Z33. Drift 0.490 in, max zone utilisation 0.72, convergence 0.17 %, **installed cost $222,546**.

**One honest finding recorded, not hidden:** with the corrected pier positions panel **E201** carries 17.98 kip against the standard B1 capacity of 1.40 × 10 = 14.00 kip (utilisation 1.28), because the line-N2 roof reaction is delivered straight into line E2 at the generator-yard corner. This is now stated in calculations §9.1, the §12 summary and design basis §4.5 as requiring a panel-specific base enhancement under KRS-CN 3.2 (outside this package). The other 62 panels are within the standard B1.

## The other seven items
1. **§3.11 Z22** rewritten: `D22-36/4-2`, 17.8 × 1.15 = **20.47 kip/in**, capacity 980/2.35 = **417 plf**, with an explicit note that 32.6/843 belong to `D22-36/7-4`.
2. **§3.12** now lists all **four** types against OBD 4.6, zone by zone.
3. **§4.4** now names the actual governing line (C-E2, 12.81 kip T / 12.33 kip C, all twelve lines on `PL3x3/8` after the fix).
4. **Register** CDS-B36 Table 3 row value → **4**.
5. **PDF §9.1**: the 0.90 margin sentence is deleted; the strict criteria 5.8 trigger is stated (all 18 T1 assemblies are strictly triggered; no provision panel remains).
6. **L2 shear 715 vs 1320 inconsistency removed at source** — `Convergence.max_unit_shear_plf` is now the largest element shear over **all twelve scenarios** at each level, so the L2 value equals the Z33 value used for the deck check; the column is labelled in §6 and the "L3 exceeds capacity" wording is now conditional/dynamic.
7. **Table 3.2** now multiplies by the band height: **249.4 / 83.5 / −55.7 plf**.
8. Plus **PDF §5.2** (corner model set-up) and **design basis §4.5.2** (pier attachment convention).

Re-verified after rebuild: 9 sheets, 12/12/73/72/216/144/24/3/15 rows, no blanks; re-analysis from the workbook reproduces every reported quantity (**0 mismatches**); register 141 rows, 0 bad clauses, 0 over-long rows; DXF all seven layers with the current deck codes; PDF 18 portrait sheets with the ASD footer on every page.
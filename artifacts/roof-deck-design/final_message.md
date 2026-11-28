All seven gaps are addressed. Final package verified at `output/submission.zip`.

## What changed

**1. Deck bearing (1.25 in < 1.5 in) — now reported as a non-compliance.** `design_basis.md` §2 no longer claims 2.5 in of bearing. It states that joist schedule note N2 shares the 2.5 in top-chord width between the two lapping sheets, so **only 1.25 in is available per sheet** — below EOR cl 10.6, joist note N1 and Nordeck cl 7.4, and therefore outside the scope of the load and diaphragm tables. The remedy (bearing plate or profile change) is referred to the framing designer; the deck end-reaction check itself passes (1168 vs 2310 lb/ft). The register now carries the N2 2.5 in / 1.25 in row plus the cl 10.6 and Nordeck cl 7.4 bearing rows (131 rows total).

**2. Shear units fixed.** The `G'·γ` product (kip/in) was being multiplied by 1000 instead of 12 000. All `max_shear_plf` and `CalcSummary` shear demands are recomputed: **338 / 715 / 575 / 951 plf** (S05/S06/S07/S08) instead of 10/19/49/73. The equilibrium check now closes (S08 frames at x = 240 react 111 kip over 180 ft ≈ 615 plf average, so a 951 plf peak is sensible). The design passes: worst zone 951 vs 1226 plf (18 gage), 575 vs 819 plf (22 gage).

**3. Chord forces separated from collectors.** The chord is the largest axial force in the chord lines **outside** the collector bays, the collector is the largest **within** one bay of a frame — no more double-reporting and no deep-beam value. Chords are now **8.4 / 5.5 / 14.6 / 5.9 kip** (all far below the 38.0 kip splice); S05 and S06 no longer share identical chord and collector values.

**4. S10 collector is now internally consistent and still logged as a miss.** With the extraction corrected, the collector is 29.7 kip → **59.5 kip amplified against 58.0 kip** (3 % overrun). §4.5 shows the cl 7.4 relief does not apply — over the 90-ft collector length the diaphragm delivers 819 × 90 = 73.7 kip (22 gage) and 1226 × 90 = 110.3 kip (18 gage), both above 59.5 kip — so the constraint is logged as unsatisfied and a W12x26 splice upgrade at BF-X1/BF-X2 is requested, consistent with LAT 6.2.1.

**5. Invented "independent reviewer run" removed.** §4.4 is now a genuine two-formulation sensitivity table (2 × 2 Gauss, reported, vs 1 × 1 constant-shear) with the real numbers and the reason the 2 × 2 values are reported (the 1 × 1 reduced integration violates edge equilibrium — its 295 plf S08 peak cannot integrate to the 110 kip the frames react). The unsupported "agree within 2–5 per cent" claim is gone.

**6. Zoning and cost tightened.** 18 gage reduced from 32 544 to **31 392 sf** (872 cells), 22 gage 10 800 sf (300 cells), **12 rectangles / 2 zones**, cost **$230,090** (was $231,668). The narrative now states the cell-by-cell minimum (16 416 sf), quantifies the over-coverage ($20.5k), and explains it as the unavoidable consequence of the 14-rectangle limit on a highly scattered drift requirement — no unsupported "optimisation" claim.

**7. Deck self weight added to gravity.** Demands now include the deck weight (1.6 / 2.5 psf): **160.94 psf (Z-18, ratio 0.909)** and **89.76 psf (Z-22, ratio 0.847)**; a full cell sweep returns zero failing cells for gravity, deflection or uplift.

## Also picked up while fixing
The wind line loads were being applied to the walls **parallel** to the force. They are now applied per LAT cl 4.2 to the two walls perpendicular to the force (59 kip on each of x = 0/240 for wind x; 76 kip on each of y = 0/180 for wind y), which is why the wind shears and deflections rose.

## Current state
- Diaphragm: S05 338 plf / 1.34 in / 8.4 / 15.1; S06 715 / 1.86 / 5.5 / 16.4; S07 575 / 2.22 / 14.6 / 29.7; S08 951 / 2.45 / 5.9 / 20.7; S10 collector 59.5. All semi-rigid.
- Remaining documented misses: bearing (1.25 in), in-plane deflection (S06 1.86, S07 2.22, S08 2.45 against 1.60 — best case all-18-gage 2.19 in, rigid-diaphragm floor 1.91 in), and the S10 collector splice.
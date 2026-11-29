All six items are fixed, the workbook rebuilt, and both formula and cached-value paths verified.

## `output/submission.zip` — `conveyance_study.xlsx` + `conveyance_study_report.md`

| Item | Recommended | Admissible types | Design current / ampacity | Total project cost | $/LF |
|---|---|---|---|---|---|
| C01 | CEDB | CEDB | 640 A / 332 A × 2 = 663 A | $357,148 | 377.53 |
| C02 | CEDB | CEDB | 560 A / 322 A × 2 = 644 A | $465,488 | 370.61 |
| C03 | CEDB | CEDB | 400 A / 490 A | $145,582 | 276.77 |
| C04 | CEDB | CEDB | 60 A / 330 A | $378,069 | 281.30 |
| C05 | RMC | RMC | 200 A / 160 A × 2 = 320 A | $210,457 | 526.14 |
| C06 | OH | CEDB, OH | 40 A / 1/0 ACSR 196 A (330 A in duct) | $198,874 | 100.85 |
| C07 | CEDB | CEDB | 120 A / 330 A | $234,430 | 353.06 |
| **Total** | | | | **$1,990,047** | |

### Fixes made
1. **C06 / CEDB admissibility** – new `ADMISSIBLE` map: CEDB is `Y` for C01–C04, C06, C07; OH is `Y` only for C06; RMC only for C05. Row 26 and report §3.06 now read CEDB `Y / N (recommended)`, OH `Y / Y`.
2. **C02 / T-2 conflict** – segment (860,495)–(860,360) lowered to **48 in cover** (envelope 48–59.6 in, 18 in below the T-2 ductbank top at 30 in). Depth correction 0.971 applied through a new `depth_factor()` used by `amp_report`, giving 345 × 0.961 × 0.971 = **321.9 A/set → 643.8 A**, still ≥ 560 A; the deeper 5.2 ft trench is sloped (1:1) and re-priced, and the Segments row now shows cover 48 / protection “slope”.
3. **Sidewall pressure** – the 4.8 formula is now applied only where deflection > 0. C01-P2 and C02-P2 read **7.3 lb/ft** (T = 301 lb at the 90°, R = 25 ft bend), C04-P2 and C04-P5 read **0**; max tensions unchanged.
4. **C05 seismic** – `ceil(400/40)+ceil(400/80)` = **15 EA** per run instead of 30: −37.5 MH, −$2,710 material → direct $148,797, **C05 $210,457 (−4.3 %)**.
5. **C04 dewatering** – confirmed and documented: C04/CEDB carries **two** 25 LF DEWATER lines (MH-1, nearest B-7 with water at 4.0 ft, and the Mission Drive bore pit); C07 carries three. Report §2.4 and the dewatering registers updated.
6. **Items totals** – `Items!I2:J8` are now `=SUMIFS(Alternatives!$T$2:$T$35, Alternatives!$A$2:$A$35, $A2, Alternatives!$V$2:$V$35, "Y")` (and the `$U` equivalent), so changing Markups or a take-off line flows through to the graded summary. In addition, every formula cell in Alternatives/Items/LaborRates now carries a cached value, so the workbook reads correctly whether or not the reviewer recalculates.

Re-verified after the changes: sheet names and headers match the template, all 54 segments are continuous and sum exactly to the Items route lengths, every structure lies on its route, all 28 pulls are inside their tension/SWBP/jam/fill limits, no manhole in or within 50 ft of paving and none within 200 ft of FP-1, no excavation inside a tree protection zone, 25 ft bend tangents throughout, and the 34 alternatives all roll up from the Takeoff with the Markups inputs.
All seven items are fixed, rebuilt and re-validated. Final package on disk at `output/submission.zip`.

## 1. Torsional moment — bug fixed
`run.py` was projecting the resultant onto the **wall-line** direction instead of the **wind** direction, so `M_T` collapsed to ~47 / ~70 kip·ft. Now `|F| = |Fy|` for 000°/180° winds and `|Fx|` for 090°/270°, B = 240 / 180 ft, giving `M_T` = **5,169.6 kip·ft** (W09/W10) and **1,972.6 kip·ft** (W11/W12). Re-ran W09–W12 and every dependent sheet and PDF table. On the design as reviewed the corrected model reproduces the reviewer's figures exactly — W09 W 50.51, E 13.64, S 0.83; W10 W 30.44, S 9.46, N1 6.45, E2 28.77; W11 E 4.13, W 3.80; W12 W 3.86; stations W09 W@0.50 326 plf, W10 W@0.50 171 plf, W09 E@0.75 85 plf, W10 E@0.75 214 plf.

## 2. `Piers` embed column
The panel count is now carried on the **first leg row only** (0 on the remaining legs); the column sums to **137**, matching the `Cost` quantity of 137 × $185 = $25,345.

## 3. Register
Six rows swapped in: **criteria 2, 3.1, 6.2; Spec 1.4; KRS‑CN 4.1; WT 4** (out: OBD 4.2, criteria 1, WT 6.4, AHJ 4, TS 5, criteria 4.1 exposure, criteria 4.2 Kz exponent). Still exactly **150 rows**, every clause machine‑verified to appear in its document, no row over eight numbers.

## 4. DXF zone clipping
Every deck-zone rectangle is now clipped at the notch (x > 180, y > 140). **Z43 is drawn only over its 1,200 sf footprint (y 120–140)**, and no zone vertex falls inside the generator yard.

## 5. PDF §5 empty columns
Removed; replaced with a populated **“governing zone unit shear vs ASD capacity”** table (all 12 zones, demand, capacity, ratio).

## 6. Design basis — ALTA benchmark
New §5 item 18 records the choice: BM‑2 = 3,941.02 ft vs FF‑A2 = 3,940.0 ft; zg = 3,940.0 ft used because every structural elevation (including h = 28.00 ft) is referenced to FF‑A2 and it is the conservative value — Ke 0.86708 vs 0.86704, q_h 28.746 vs 28.745 psf, no reported quantity affected. The design basis now carries **18** resolved conflicts.

## 7. Deck re-optimisation
Re-ran the constrained search (E201 ≤ 1.40 kip/ft, deflection ≤ 0.55 in, zone capacities, ≤ 4 types, $310k cap). The assignment now uses **D22‑36/4‑2, D22‑36/4‑4, D18‑36/7‑4 and D18‑36/9‑4** (Z42 moved to 9‑4), and installed cost fell to **$233,605** (deck $159,770 + chords $14,190 + 137 embeds $25,345 + 14 tie‑downs $34,300). §5 item 13 now explains why the stiff west/north zones show low demand/capacity (0.43, 0.25, 0.19, 0.34, 0.17) — they are what sheds shear away from the E2 corner; the capacity table in §5 makes that visible rather than hidden.

**Final checks on the submitted design:** E201 = **13.64 kip = 1.36 kip/ft ≤ 1.40** (all 63 panels within B1, E202 next at 0.85); deflection 0.487 in ≤ 0.55 (absolute 0.495); worst zone ratio 0.91; max chord 10.57 kip ≤ 20.3; 4 deck types; convergence 515.6 / 602.6 / 645.8 plf and line W 53.78 / 53.99 / 54.05 kip → **0.11 %**. All 216 station shears, 144 reaction cells and 12 chord rows in the PDF reproduce the workbook exactly; all 7 DXF layers populated with both directions and the ASD statement.
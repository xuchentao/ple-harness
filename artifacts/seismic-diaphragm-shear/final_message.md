All eight items are fixed, re-analysed and re-packaged.

## Fixes

**1. Chord / opening-framing orientation swapped.** A member running E‑W carries the chord force of the **N‑S** loading case (beam spanning E‑W, extreme fibres at y = 0/180) and vice‑versa. Corrected: **CH‑S/CH‑N C1 @ 56.7 kip**, **CH‑W/CH‑E C1 @ 24.0 kip**; **OP‑1S/N and OP‑2S/N → C2 @ 113.5 kip** (Ω₀‑amplified), **OP‑1W/E and OP‑2W/E → C1 @ 47.9 kip**. Drag struts keep the shear of their own wall line. Cost +$1,200 → **$377,745**. `CHORD_FORCES`, `collector_lines` and the DXF `CHORD`/`COLLECTOR` labels all swapped.

**2. Anchor spacing** now reads 10 ft on S/N and 8 ft on W/E (93 anchors) in the DXF `TITLE` and `WALL_FORCE` labels, register row 63 and the workbook check rows.

**3. Orthogonal combination** is now **|A| + 0.30·|B|** per wall line and per idealisation, with the companion always a raw single‑direction response: S05's semi‑rigid S is now 101.8 kip (was 99.4, below S01's 100.6) and S06's W 117.0 kip (was 114.6); S05/S06/S09/S10 and their zone shears re‑enveloped.

**4. Unit shears reconciled.** The DXF zone labels now show **both** the direction‑specific value and the all‑case design value, e.g. "Z4 P5 v_u = 757 plf (E‑W) / design v_u = 915 plf (all cases)"; the per‑case maxima in the record (largest 914.8 plf, S10) are stated in §5 as the case figures and can no longer exceed the zone design values.

**5. Panel subdivision published.** `as_built_piers` now carries `panels`, `panel_width_ft` and `kseg_kip_in` per segment; `conflicts_resolved.panel_subdivision` and a new §3 table in `design_basis.md` list all 21 segments (e.g. N3 1 × 12.0 ft → 210 kip/in, N4 10 × 8.2 ft → 1,380 kip/in) and the resulting line stiffnesses S 2935 / N 3921 / W 2574 / E 3286 kip/in, plus the 60 joint / 81 panel basis of every quantity.

**6.** N‑wall ticket overshoot now reads "236 + 28 = 264 ft **against 240 ft**".

**7.** Workbook "max line force" row no longer has the stray 171.2; the SUMMARY anchor label reads "WA2 S @ 10 ft"; the §7 text now prints "6.02 kip" (placeholder collision fixed).

**8.** Every `WALL_FORCE` label now states its governing case — e.g. "S WALL F_x = 161.2 k [S09] (JC1 ×1, BA2, WA2 @ 10 ft)" in the E‑W view and "S WALL F_x = 51.5 k [S12]" in the N‑S view — so the erection‑governed values are identified.

## Final state

Deck P5 in Z1/Z4/Z5/Z6/Z9/Z10, P4 in Z2/Z3/Z8/Z12, P3 in Z11, P2 in Z7 (max D/C 0.89, deflection‑governed on the N‑S path, max C_dδ/I_e = 3.73 in ≤ 4.0 in); JC1 ×1 (D/C 0.33); BA2 (max 59.8 ≤ 66.0 kip); WA2 10 ft/8 ft (12.01/11.67 ≤ 13.95 kip); subdiaphragm L/d = 1.0. **Installed cost $377,745 vs the $395,000 cap (4.4 % headroom)**, VP‑1 and the S/W Stage‑A stiffnesses reproducing exactly as you verified.
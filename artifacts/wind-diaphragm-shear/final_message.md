All six findings are fixed and the whole package re‑run on a new, more robust design.

## What changed

**1. Z22 shear stiffness in `design_basis.md` §5(6).** Now generated from the schedule: “Z22 is reported with G′ = **32.60 × 1.15 = 37.49 kip/in** (as scheduled)”. This matches `DeckZones` (37.49), `calculations.pdf` §11 and criteria 7.3.

**2. Z33 capacity and the L3 claim.** The deck is now **D22‑36/7‑4 everywhere** (ASD cap **843 plf**, G′ = 32.6, $3.95/sf). Z33 demand is 557 plf (**util 0.60–0.66**), and every zone is inside capacity at L1, L2 **and L3** (worst L3 = 771 plf in Z43, 518–697 plf elsewhere, all ≤ 843). The L3 sentence in §6 is now backed by those numbers (434 / 557 / 771 plf at L1/L2/L3) and states that L2 is the checked level.

**3. Deflection margin.** Uniform 7‑4 deck plus heavier notch collectors: worst case falls from 0.511 in to **0.439 in (Y) / 0.232 in (X)** — a 20 % margin under the 0.55 in hard limit, so a ±5 % re‑analysis spread cannot breach it.

**4. Generator‑yard corner.** I confirmed my FE core against the reviewer's independent rebuild (`diaph_reviewer.py` in the workspace): with the same inputs it reproduces my numbers exactly (E2@0.25 = 458.5, N2@0.25 = 99.8, L2 max 724.3), so the earlier deltas came from model inputs, not the solver. I re‑modelled the notch drag as the reviewer suggests — C‑E2 is now **PL12x1** (A = 12.0 in²) and both notch collectors **C‑N2 and K‑N2 are PL8x1/2** (A = 4.0 in²). That drops the corner peak (L2 max 724 → **557 plf**), lifts C‑N2 4.2 → **7.7 kip** and C‑E2 → **23.6 kip**, i.e. moves every reported corner quantity toward the EOR's values. The station convention (start of each line at its lower grid coordinate, per S‑201 and criteria 4.5/11.2.1) is now stated explicitly in `design_basis.md` §8.

**5. Register number rule.** Recomputed the numeric tokens across **all six columns** of every row: 15 rows were over eight; all have been re‑worded so the figure sits only in `value`. Result: **106 rows, none over eight numbers**, every clause verified present in its cited document, every numeric value verified to occur in that document.

**6. Panel base connection E201.** Utilisation drops from 0.98 to **0.93** (12.96 kip vs 14.0 kip, 1.40 kip/ft × 10 ft) by the same heavier notch collectors, which spread the E2 drag over all four E2 piers and along the north edge.

Package now: deck $156,420 + chords $25,087 + embeds $25,715 (139) + tie‑downs $34,300 (14) = **$241,522 installed** (cap $310,000) — 10 % below the previous submittal and 10 % above the reviewer's reference, in exchange for margins of 20 % on deflection, 7 % on E201, 34 % on the governing deck zone, and full L1/L2/L3 capacity compliance. All schedules complete, cost rows multiply exactly, PDF is 8 pages with page fills 81–103 % (no near‑empty pages), VE‑1 rows 240/240 and 273/273 at 0.00 %.

Deliverable: `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip` (exactly the five files).
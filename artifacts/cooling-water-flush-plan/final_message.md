All 14 findings are fixed and the package is re-issued.

## Updated summary

`output/submission.zip` — 7 files, re-validated: no placeholder tokens, 8 `GOVERNING CONSTRAINT` lines, archive integrity OK, all CSVs/JSON parse.

| # | Finding | Fix |
|---|---|---|
| 1 | PS-330 ignored makeup silica | Product re-dosed to **34 ppm product SiO₂** (45 ppm total with the 11 mg/L SW-02 background) and maintenance to 100 ppm total net of background: **C6 1.369 / 2.564 gal, C8 1.396 / 2.259 gal**; `target_ppm` records the absolute total; PASSIVATION upper limits 50 (PS) / 60 (Mo) and TURNOVER upper limits 100 (PS) / 125 (Mo) added to the matrix. |
| 2 | Rinse duration double-counted | fl **and** schedule now agree exactly (0 mismatches across all 52 stage rows). |
| 3 | Two rinse rows per circuit | Back to **one row per circuit and stage**: `passes` = n_r (8/8/8/8/6), full stage volume and effluent on the row. The metal-bearing circuits C4–C8 route the whole rinse to **HAUL** so a single route is unambiguous and no metal-bearing displacement is sewered. |
| 4 | SW-02 figures missing | Every extracted value recorded (pH 7.6, 615 µS/cm, 288 mg/L, **Cl 505, SO₄ 355, SiO₂ 11, Fe 0.09, TSS < 1 mg/L, 68 °F, 0.3 NTU**) with the "read from scanned sheet" note in MOP §8.1 and register R073; new register rows for **Cl+SO₄ = 860 > 800 mg/L** (UFC 6-2.2.2 nitrite exclusion) and **SiO₂ 11 < 150 mg/L** (Table 5-11 note 3). |
| 5 | pH form of the rinse margin | pH_n = 7.6 + (pH₀−7.6)e^(−ηn): endpoint **7.619 / 7.614 / 7.612** → margins **0.0159 (C1–C3), 0.0152 (C6), 0.0149 (C8)**, now the governing form on those five; conductivity still governs C4/C5/C7 (0.0107). All three forms tabulated in §7. |
| 6 | Hardness deviation | Rewritten: Table 6‑1 is a **makeup**-water requirement; the operating makeup (SV-2, < 20 mg/L) complies, the construction fill is not makeup. No self-declared deviation. |
| 7 | 1 h vs 2 h recirculation | FINAL_FILL recirculation raised to **2 h** (durations 2.00–2.14 h), consistent with §1.1 step 8 and R037. |
| 8 | Descriptive register values | R004–R007, R041, R046, R047, R073, R105, R114, R125, R138 now carry **numeric values** (676.5 µS/cm; 7.5/8.5; Mo 40/100, PS 40/80, TTA 10, 1000 CFU/mL; V_f/V_s/n_f/n_r/c; $7.4784 blended; $9.40 and $168; 2 600/2 150 µS/cm and 3.4/5.5 mg/L; Mo 0.5; 250 mg/L; 88 000 grains/5 238 gal; lead 10/14/21/18/12/7/5). |
| 9 | Missing hard requirements | Added **UFC Table 6-2, Para 6-2.2.2, M-602 Note 5, M-601 Note 5, SW-03 Rev B general conditions 1 & 2**. |
| 10 | VD-07 hazards | CL-210 and SA-100 corrected to **Skin Corr. 1B / Eye Dam. 1 / DANGER**, with gloves to EN 374, goggles + face shield, apron, dust mask (SA-100) and eyewash within 10 s at the decant station. |
| 11 | C5 on two FS-600s | Now **one FS-600-A** (129.9 ft required vs 134.9 ft available, 3.7 % margin, inside the 700 gpm curve end); the choice and its margin are documented in §3/§7. |
| 12 | Rev A conflict record | Corrected to "**4033 ×2 (Rev A) vs ×3 (Rev C)**, both with 4034 ×4". |
| 13 | Missing acceptance parameters | Added **RINSE clarity and suspended solids (≤ 1 mg/L vs makeup TSS < 1)**, **CHEM_CLEAN circulation ≥ 24 h**, **strainer 380 µm** and **removal at TM-4**, **DISCHARGE volume/route (≤ 500 000 gal to sewer)** — matrix now 208 rows. |
| 14 | Daily discharge profile | Rebuilt activity-by-activity with the last rinse displacement retained and the donor volume subtracted: **daily sums now equal the totals exactly** (354 460 sewer / 191 836 haul). |

## Key results
- **Cost $82,998** — skids $11,480 · 27 crew-shifts $22,140 · water $4,717 · sewer $3,332 · **haul $32,228** · chemicals $9,100.
- **Discharge**: 354,460 gal to MH-14 (cap 500,000, **29.1 % headroom**); 191,836 gal hauled (spent cleaner + whole rinse of the copper/galvanized circuits).
- **Water**: 630,805 gal, max day 77,812 (limit 92,000), no draw on day 6.
- **Governing constraint**: rinse endpoint on all eight — **0.0159** (C1–C3, pH), **0.0107** (C4/C5/C7, conductivity), **0.0152** (C6, pH), **0.0149** (C8, pH).
- **Schedule**: hydros by hour 8 (TM‑1), cleaning 331 h (TM‑2), holds 840 h (TM‑3), all work 894 h (TM‑4); 2 crews, no unit double-booked.
The submission is complete and verified on disk.

## Summary

**Deliverable:** `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip` — five members at the zip root: `takeoff.csv`, `locations.csv`, `bom.csv`, `register.csv`, `basis.md`.

**How the set was read.** The drawing PNGs carry no text layer and no OCR was installed, so I built a template OCR (DejaVu glyph bank + connected-component line assembly) and a symbol census: the 17 swatches were lifted from the E-001 legend (R1–R8, J1, P1, F1–F6, D1) and template-matched against E-201…E-204, E-211 and E-231…E-233, each match cross-checked against the mark's connected-component geometry (R1 = 34×27 circle-with-bar-and-slots, R6 = 27×27 without slots, F3 = 29×29 solid square, D1 = 37×20 box-with-diagonal, etc.). Notes, keynotes and title blocks were OCR'd per sheet.

**Key results**

- **takeoff.csv** (14 type marks, 220 devices): R1 52, R2 7, R3 8, R4 6, R5 32, R6 4, R7 8, J1 38, P1 7, F1 18, F2 4, F3 3, F4 6, D1 27. R8, F5, F6 have no instance → zero (omitted, as E-03 allows).
- **Keyed notes** (C5/E-06, counted once): `<1>` 9 structural column bays × north and south walls = **18 F1** (grid taken from E-211's ten labelled column lines); `<2>` one WR receptacle per CRAH = **28** (A-101: 6 rows × 4 + 4 perimeter); `<3>` one floor box per PDU = **6** (A-601 PDU-01…06).
- **ADD-02** (2026-08-07 > sheet rev 2026-07-27) governs: on E-201 (SOUTH WEST plan, bay A1) 2 duplex deleted, 2 quadraplex added → R1 54→52, R2 5→7.
- **bom.csv**: 35 attribution rows + 14 purchase rows, **basket total USD 12,198.75**; every unit price is the per-line band rate for that item's *required* quantity, every purchase is ≥1.05× required and a whole number of cartons.
- **register.csv**: exactly 23 rows, E-01…E-22 plus E-04b.
- **basis.md**: conventions C1–C9 with clauses, per-sheet counts, governing issue and why, unresolved marks with sheet/bay, condition split (EMERGENCY 4, IG 6, CEILING 33, ACCESS-FLOOR 8, DAMP 32, DRY-STUD 137), the assembly and permitting clause per pair, catalogue gaps (while-in-use hood, quadraplex, 50 A single, projected beam), spare-stock/carton method and the basket total.

**Self-checks run:** takeoff Σ = locations Σ = 220 per type mark; per-(type mark, condition) agreement between locations and BOM; every `quantity × unit_price = extended_price`; purchase ≥1.05× required and whole cartons; zip contains exactly the five names with the exact headers. Note: bay-level distribution in `locations.csv` is approximate (the manual states it is scored by nothing); the per-(sheet, type mark) totals are the census totals.
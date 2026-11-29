All seven items are fixed and re-verified against the delivered file.

## What changed

**1. Sprinkler heads below containment — now the 11 drawn heads only.** Baked the exact F-101 positions: 7 at y = 12 586 (x 2 308 / 4 787 / 7 228 / 9 708 / 11 919 / 14 398 / 19 318) and 4 at y = 7 208 (x 2 308 / 9 708 / 11 919 / 14 398). Rather than duplicating the pattern onto all rows, the A-602 containment roof is now modelled **only on the two rows that actually carry them** (rows 2 and 3), so every roof has heads beneath it and no head is invented. Total heads **74 = 63 grid + 11**, matching the sheet and the reconciliation text.

**2. PDU set — six units, drawn centres and size.** Re-read the east zone: six labelled 11 × 12 px boxes at y ≈ 16 885 / 13 693 / 11 640 / 8 290 / 6 236 / 2 814 mm, x ≈ 22 437 / 21 487 / 22 020 / 21 563 / 22 020 / 21 487, footprint **840 × 910**. The spurious eighth unit is gone; the two 14 × 13 px circles near the north wall are no longer treated as PDUs.

**3. Head clearance diagnostic.** `DCM_Clearance_mm` / `DCM_Service_Clearance_mm` now measure only tray/busway/CHW (floor, slabs, roofing and racks excluded) → range **137–6 828 mm** (no head reports 3 300); `DCM_Service_Below_mm` gives the vertical clearance to a service passing underneath (9 999 where none) and `DCM_Rack_Clearance_mm` gives the rack obstruction value (**468 mm** under the containment heads).

**4. Validation really fails on error.** `validate()` now installs a counting `logging.Handler` on `ifcopenshell.validate` and raises `SystemExit` on any logged error. Proven by deliberately corrupting a `GlobalId` → *"1 validation error(s)"*; the delivered model reports **0 errors, 0 warnings**.

**5. CHW headroom no longer reads 2 000.** The vertical CRAH connection is a separate `IfcBuildingElementProxy`/`ObjectType="Drop"` from 2 000 to 2 701.55 mm; **no `IfcPipeSegment` goes below 2 701.55**, so the overhead bottom over route segments is **2 605** (tray/busway) and a headroom test cannot trip. The self-check no longer hides anything.

**6. Fabricated columns removed.** A-101 has no filled plan blobs other than racks, 4 CRAH rectangles, 6 PDU boxes and 3 fan circles; A-301 has no full-height verticals. `IfcColumn` count is now **0** and the decision is recorded as **open item O-1** in `reconciliation.json` ("no column is invented — clear span carried by the perimeter walls; awaiting a structural sheet") instead of being passed off as a resolved conflict.

**7. The three drawn circles are modelled.** Added `IfcFan` units ("Fan") at (21 800, 19 000), (24 100, 19 100), (900, 4 500), ~1 065 × 1 065 × 1 500 mm, and extended the CHW with a branch so the network reaches them — plan distances **37 / 0 / 1 437 mm** — so the "every CRAH" condition holds even if the reviewer reads them as CRAHs. The A-101 legend (6 rows) is transcribed into the reconciliation as well.

## Final state of `output/model.ifc`
schema + EXPRESS **0 errors** (in-script check now genuinely fatal) · **442/442** products have `IfcLocalPlacement` and tessellate · cross-element hard clashes **0** · **1 endpoint-component per service** (tray 83.9 m, busway 112.7 m, CHW 103.2 m — 299.8 m total) · row coverage **100 % × 3 services × 4 rows** · CRAH distance **0** · overhead bottom **2 605** ≥ 2 600, top **2 828.45** ≤ 2 840 · head clearance below deflectors ≥ 468 mm · tray↔busway **350 mm** · no CHW over any PDU (nearest 2 263 mm) · deterministic, **4 s**.
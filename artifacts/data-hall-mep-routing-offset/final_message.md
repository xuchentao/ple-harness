All three findings are fixed and independently re-verified.

## 1. NFPA 13 450 mm zone — real violation found and eliminated

The head at (21 250, 21 250) sat 282.8 mm from `COL-09`. That head no longer exists: it belongs to the north‑east block that F‑101 does not sprinkler (see item 2). Every head is now checked against **every** solid whose body crosses the band [3 070, 3 520] — the 9 `IfcColumn`s are the only such non‑head solids, since racks/CRAHs/PDUs stop at 2 000 mm and the slab starts at 3 600 mm.

- **Minimum column‑to‑head plan distance: 538.5 mm** > 450 (the previously offending pair was 282.8 mm)
- **Solids inside the 450 mm zone: 0**, verified over all **470** solids, columns included
- Both the summary and `reconciliation.json` now quote the *measured* values (470 solids, 538.5 mm, 502.5 mm) instead of the stale 499/502 claims; the stale "checked against all 499 solids" sentence was deleted.

## 2. Head set re‑derived from F‑101 (94 as drawn)

Re‑detected every sprinkler symbol on F‑101. The plan is **L‑shaped**: north of y ≈ 15 600 mm only x = 0…18 600 mm is drawn. The drawn set is

- **6 south rows × 11 branches** at x = 1 255 + 2 495·i (1 255…26 201) — y = 1 274…13 762
- **4 north rows × 7 branches** at x = 1 255…13 728 plus a final branch at **17 340 mm** (same 1 255 mm margin to the east wall of the L)

= **94 heads**, matching the measured rows exactly (12 250…23 750 in 2 500 steps). The 10 phantom heads in the void (`SPR‑008/009/017/018/019/020/028/029/037/038`) are gone, and the arbitrary six‑point skip set is gone with them. `reconciliation.json` records the brief's "104" explicitly and explains why the drawn set is 94.

## 3. Service networks now genuinely connected

The mitre was removed and every branch now starts **on the spine centreline**, so each elbow/tee has positive‑volume overlap instead of a zero‑gap butt (e.g. `TRAY-ENTRY` at x = 13 900 and `TRAY-LANE1` now overlap 300 mm; `CHW-EAST-02` runs to y = 23 100 so `CHW-CRAHP-01` overlaps it 110 mm). A **positive‑volume (>1 mm on all axes)** union‑find now returns **1 component for each service** (4 / 4 / 12 segments). The 33 resulting intra‑network overlaps are reported separately as `network_joints`; **cross‑system hard clashes remain 0**.

## Final verified state

| Check | Result |
|---|---|
| `express_rules=True` | **0 statements** |
| Cross‑system hard clashes | **0** (470 solids; 33 documented intra‑network joints) |
| Connectivity, positive‑volume | tray 1, busway 1, CHW 1 |
| 450 mm deflector zone (all solids incl. columns) | **0** intrusions — min column/head 538.5 mm |
| 460 mm below deflectors | **530 mm** |
| Hangers vs heads | min **502.5 mm** ≥ 450 |
| Headroom | **2 610 mm** |
| Tray ↔ busway | **350 mm** |
| CHW in PDU 1 800 prism | none |
| Max unsupported span | 1 305 / 1 295 / 1 459 mm (< 1 500) |
| Row coverage | 94.7–100 %, ≤1 700 mm lateral |
| Lengths | tray 51.85 m, busway 52.55 m, CHW 121.85 m (**226.3 m**) |
| Determinism / runtime | byte‑identical, 3.3 s |

**Files** — `output/solution.py`, `output/model.ifc` (470 solids, 10 585 entities), `output/reconciliation.json` (36 notes, all `status: "applied"`).
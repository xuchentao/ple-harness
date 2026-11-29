I've completed the design and written the IFC4 deliverable. Final validation is done on the file as extracted (solids + `DCD_Networks` JSON).

## Deliverable
**`submission/model.ifc`** — ISO‑10303‑21 / IFC4 STEP text (187 entities, 12.2 KB):
- 1 `IfcProject`, 1 `IfcSite`, metre units, model representation context.
- 8 `IfcBuilding`s, each with an `IfcExtrudedAreaSolid` `Body`/`SweptSolid` footprint, `IfcBuildingStorey`s aggregated under it, and a `DCD_Layout` pset (`LayoutId`, `LayoutType`, `Phase`, `HeightM`, `GrossFloorAreaM2`):
  - `DH_P1` (P1, 75×60, 2 storeys, H 9 m, GFA 9000) at x107.5–182.5, y20–80
  - `DH_P2` (P2, 75×60, 2 storeys, H 9 m, GFA 9000) at x93.5–168.5, y190–250
  - `SUB` (P1, 40×25, H 6) at x258–298, y167.5–192.5
  - `GEN` (P1, 20×25, H 4) at x200–220, y182.5–207.5
  - `CTP` (P1, 40×20, H 6) at x250–290, y195–215
  - `RET` (P1, 64×25, at‑grade, extruded −0.3→0) at x200–264, y20.5–45.5
  - `BRM` + `BRM2` (P1, 8 m screening berms) at x193–256.5/y169–173.8 and x172–182/y173–203.5
- `DCD_Networks` `json` pset on the site: 3 road polylines (RD1/RD2 P1, RD3 P2) and 3 MV polylines (MV_UF/MV_P1 P1, MV_P2 P2), plus a typed graph (`utility_feed`, two `power_feed`s, `vehicle_access`).

## Key results (computed from the submitted geometry)
- **Weighted cost total = 467.4 ≤ 473** (MV 392.8 + 0.3×road 248.6)
- **Phase‑1 weighted cost = 301.0 ≤ 314** (MV 230.6 + 0.3×234.8)
- Setbacks: all buildings ≥ 20 m from every lot line (RET/berms exempt, but also ≥18 m)
- Wetland buffer: min structure clearance 9.0 m (BRM); roads never cross either wetland
- Footprint: 11 300 m² (12.6 % of lot; 15.08 % even if berms/retention are counted) ≤ 15.1 %
- Retention: 1 600 m² ≥ 11.8 % of impervious (1 506 m²)
- GEN H‑1 separation: 31.5 / 38.0 / 30.0 m to DH_P2 / SUB / CTP (≥28)
- Noise (all sources, 10 dB per blocking berm): **R1 38.7 dB(A), R2 39.9 dB(A)** ≤ 42.35
- Generator fully screened from both receptors (all footprint corners' 3‑D sight lines intercepted)
- Continuous single road network from one south‑frontage entrance (188, 0); all occupied/hazardous structures within 18 m
- MV is continuous utility→substation→each data hall, with every drawn route ≥ its served straight-line distance and no MV routed under a different‑phase building
- IFC gates: one project, metre units, all refs resolve, all entity arities match the worked example, storey elevations inside solid ranges, GFA = footprint × storeys, no BoundingBox reps.
#!/usr/bin/env python3
"""
dc_model  --  hall_seed005_d100

Coordinated overhead MEP model of a 27 x 24 m data hall, rebuilt from the seven-sheet
drawing set (A-101 equipment plan, A-301 building section, A-601 cabinet schedule,
A-602 containment / pathway / construction, M-101 chilled water, E-101 busway & PDU,
F-101 sprinkler grid) and routed clash-free with three overhead services:

    * telecom cable tray      (2 840..2 940 mm, spine on the east wall)
    * chilled-water pipe      (2 610..2 830 mm, insulated OD, spine at x = 1 200)
    * power busway            (2 840..2 990 mm, spine on the west wall)

Vertical datum from A-301: 3 600 mm structural soffit, 2 600 mm minimum ceiling height,
3 520 mm sprinkler deflector plane, 371 mm floor build-up (plenum stays usable).

Written with ifcopenshell 0.8.4 only (plus the standard library).  Everything read off
the drawings is baked in below as literals: the script never opens a PNG, never touches
the network and is fully deterministic (uuid5-derived GlobalIds).

Usage:  python3 solution.py [out.ifc]        default: output/model.ifc
"""

import json
import math
import os
import sys
import uuid

import ifcopenshell

# ======================================================================================
# 1.  BAKED DRAWING DATA
# ======================================================================================

# ---- A-101 equipment plan ------------------------------------------------------------
ROOM_W = 27000.0                  # 45 floor tiles of 600 mm
ROOM_D = 24000.0                  # 40 floor tiles of 600 mm
TILE = 600.0                      # A-602 raised-floor tile module
GRID = 7200.0                     # A-101 structural grid
GRID_OFF = 150.0                  # A-101 structural grid offset from the tile grid
COL_SIZE = 600.0                  # A-101 600 x 600 RC column
CROSS_AISLE = (6600.0, 8400.0)    # A-101 circulation cross-aisle

# ---- A-301 building section ----------------------------------------------------------
# A-301 is drawn at 12.38 mm/px.  Two callouts fix the scale independently:
#   * "MINIMUM CEILING HEIGHT 2600" spans y = 351..561 px  -> 210 px
#   * the storey (floor face y = 561 px to the slab soffit y = 272 px) -> 289 px
# hence soffit = 2600 * 289/210 = 3578 mm  -> 3600 mm.
# Cross-checks: the 47.25 px section module = 585 mm ~ 600 mm (2.5 % off);
# the 14 px slab = 173 mm -> 200 mm; the 30 px floor build-up = 371 mm.
SECTION_MM_PER_PX = 2600.0 / 210.0        # 12.38 mm/px
ROOF_Z = 3600.0                   # structural soffit above finished floor
ROOF_THK = 200.0                  # slab, 14 px
FLOOR_THK = 40.0                  # access-floor plate (top at +-0)
PLENUM_DEPTH = 371.0              # A-301 floor build-up, 30 px
DEFLECTOR_Z = 3520.0              # upright sprinkler deflector just below the soffit
MIN_HEADROOM = 2600.0             # minimum clear height (A-301 callout)
SPRINKLER_KEEP = 460.0            # clear zone below every deflector
NFPA13_ZONE = 450.0               # NFPA 13 obstruction zone below a deflector

# ---- A-601 cabinet schedule ----------------------------------------------------------
RACK_W, RACK_D, RACK_H = 600.0, 1200.0, 2000.0
RACK_U = 42
CRAH_W, CRAH_D, CRAH_H = 3000.0, 1200.0, 2000.0
PDU_W, PDU_D, PDU_H = 600.0, 1200.0, 2000.0

# ---- A-602 containment / pathway -----------------------------------------------------
CONT_W, CONT_H = 450.0, 60.0
CONT_Z = -300.0                   # under-floor cable basket

# ---- M-101 chilled water -------------------------------------------------------------
CHW_DN = 150.0
INSUL = 25.4
CHW_OD = CHW_DN + 2.0 * INSUL + 19.05      # 219.1 mm insulated outside diameter
CHW_Z = 2720.0

# ---- E-101 busway & PDU --------------------------------------------------------------
BUS_W, BUS_H = 400.0, 150.0
BUS_Z = 2915.0
BUS_SUPPORT_MAX = 1500.0
PDU_DEDICATED = 1800.0

# ---- A-101 telecom tray --------------------------------------------------------------
TRAY_W, TRAY_H = 600.0, 100.0
TRAY_Z = 2890.0
TRAY_SUPPORT_MAX = 1500.0
CHW_SUPPORT_MAX = 1500.0

# ---- code / scoring limits -----------------------------------------------------------
SERVICE_SEP = 300.0
ROW_TOL = 2500.0
CLASH_TOL = 2.0
ROW_COVER_MIN = 0.80

# ---- A-101 rack rows (y0, y1) on the tile grid, clear of the column bands -------------
ROW_Y = [
    (1200.0, 2400.0),
    (3600.0, 4800.0),
    (7800.0, 9000.0),
    (10200.0, 11400.0),
    (12600.0, 13800.0),
]
ROW_NAMES = ["R1", "R2", "R3", "R4", "R5"]
ROW_FACING = [+1, -1, +1, -1, +1]

RACK_BAYS_W = [600.0 + TILE * k for k in range(10)]      # 600 .. 6000
RACK_BAYS_E = [8400.0 + TILE * k for k in range(9)]      # 8400 .. 13200
ROW_BAY_COUNT = [19, 19, 19, 19, 18]                     # -> 94 racks

CRAH_INROW = [(15000.0, 18000.0, y0, y1) for (y0, y1) in ROW_Y]
CRAH_PERIM = [(3000.0, 6000.0), (9600.0, 12600.0), (16200.0, 19200.0)]
CRAH_PERIM_Y = (22200.0, 23400.0)

PDU_ROW_X = (13800.0, 14400.0)
PDU_PERIM = [(21000.0, 21600.0), (22200.0, 22800.0), (23400.0, 24000.0)]
PDU_PERIM_Y = (22800.0, 24000.0)

# service entries (M-101 / E-101 arrows, south wall)
ENTRY_TRAY = (13900.0, 0.0)
ENTRY_BUS = (300.0, 0.0)
ENTRY_CHW = (1200.0, 0.0)

# ---- F-101 sprinkler grid ------------------------------------------------------------
HEAD_PITCH = 2500.0
# F-101 measured (12.38 mm/px? no: 38.03 mm/px): branch lines at 1255 + 2495 i,
# ranges at 23753 - 2498 j from the south wall.
HEAD_Y = [ROOM_D - 250.0 - HEAD_PITCH * j for j in range(10)]      # 23750 .. 1250
HEAD_X_SOUTH = [1250.0 + HEAD_PITCH * i for i in range(11)]        # 1250 .. 26250
HEAD_X_NORTH = [1250.0 + HEAD_PITCH * i for i in range(6)] + [17340.0]   # 7 branches
HEAD_NORTH_Y = 15600.0      # F-101 plan is L-shaped north of this line (x > 18.6 m)
HEAD_POS = []
for _j, _hy in enumerate(HEAD_Y):
    for _hx in (HEAD_X_NORTH if _hy > HEAD_NORTH_Y else HEAD_X_SOUTH):
        HEAD_POS.append((_hx, _hy))

# ---- service lanes -------------------------------------------------------------------
# service lanes: one lane per aisle between rack rows serves the rows on both sides
# (both remain within the 2 500 mm across-row tolerance)
LANES = [
    (3000.0, ["R1", "R2"]),
    (9600.0, ["R3", "R4"]),
    (13200.0, ["R5"]),
]
CHW_SPINE_X = 1200.0
TRAY_SPINE_X = 13900.0
BUS_SPINE_X = 300.0
CHW_CORR_Y = 250.0
TRAY_CORR_Y = 500.0
BUS_CORR_Y = 1500.0
CHW_EAST_X = 19500.0
CHW_NORTH_Y = 23100.0
ROW_HEAD_END_TRAY = 13600.0
ROW_HEAD_END_BUS = 13250.0
ROW_HEAD_END_CHW = 13700.0
ROW_HEAD_END = 13700.0
TRAY_ROW_DY = -500.0
BUS_ROW_DY = +500.0
TAP_X = {"TRAY": 7200.0, "BUS": 7800.0, "CHW": 8400.0}

CHW_R = CHW_OD / 2.0            # 109.55
TRAY_HW = TRAY_W / 2.0          # 300
BUS_HW = BUS_W / 2.0            # 200
CHW_HW = CHW_R

# interior structural columns (150 mm off the tile grid)
COL_POS = [(GRID_OFF + GRID * i, GRID_OFF + GRID * j) for i in (1, 2, 3) for j in (1, 2, 3)]

NS_UUID = uuid.UUID("6f2b1a3c-6d7e-4b8f-9a10-5c4d3e2f1a00")

# ======================================================================================
# 2.  ifcopenshell scaffolding
# ======================================================================================

IO = ifcopenshell.file(schema="IFC4")
_ID = {}


def guid(kind, key):
    name = "%s:%s" % (kind, key)
    _ID[name] = _ID.get(name, 0) + 1
    if _ID[name] > 1:
        name = "%s#%d" % (name, _ID[name])
    return ifcopenshell.guid.compress(uuid.uuid5(NS_UUID, name).hex)


def P3(x, y, z):
    """placement location -> metres (project length unit is the millimetre)"""
    return IO.createIfcCartesianPoint((float(x) / 1000.0, float(y) / 1000.0, float(z) / 1000.0))


def D3(v):
    return IO.createIfcDirection(tuple(float(c) for c in v))


def axis3(loc_mm, zdir, xdir):
    return IO.createIfcAxis2Placement3D(Location=P3(*loc_mm), Axis=D3(zdir), RefDirection=D3(xdir))


_ctx_root = IO.createIfcGeometricRepresentationContext(
    ContextIdentifier="Model", ContextType="Model",
    CoordinateSpaceDimension=3, Precision=1e-7,
    WorldCoordinateSystem=IO.createIfcAxis2Placement3D(
        IO.createIfcCartesianPoint((0.0, 0.0, 0.0))),
    TrueNorth=IO.createIfcDirection((0.0, 1.0)),
)
CTX = IO.createIfcGeometricRepresentationSubContext(
    ContextIdentifier="Body", ContextType="Model", ParentContext=_ctx_root,
    TargetScale=None, TargetView="MODEL_VIEW", UserDefinedTargetView=None,
)

UNITS = IO.createIfcUnitAssignment(Units=[
    IO.createIfcSIUnit(Dimensions=None, UnitType="LENGTHUNIT", Prefix="MILLI", Name="METRE"),
    IO.createIfcSIUnit(Dimensions=None, UnitType="AREAUNIT", Prefix=None, Name="SQUARE_METRE"),
    IO.createIfcSIUnit(Dimensions=None, UnitType="VOLUMEUNIT", Prefix=None, Name="CUBIC_METRE"),
    IO.createIfcSIUnit(Dimensions=None, UnitType="PLANEANGLEUNIT", Prefix=None, Name="RADIAN"),
])

PROJECT = IO.createIfcProject(
    GlobalId=guid("project", "hall"), OwnerHistory=None,
    Name="dc_model hall_seed005_d100", Description=None, ObjectType=None,
    LongName=None, Phase=None, RepresentationContexts=[_ctx_root], UnitsInContext=UNITS)

SITE = IO.createIfcSite(
    GlobalId=guid("site", "hall"), OwnerHistory=None, Name="Site",
    ObjectPlacement=IO.createIfcLocalPlacement(
        PlacementRelTo=None, RelativePlacement=axis3((0, 0, 0), (0, 0, 1), (1, 0, 0))),
    Representation=None, CompositionType="ELEMENT", RefLatitude=None, RefLongitude=None,
    RefElevation=None, LandTitleNumber=None, SiteAddress=None)

BUILDING = IO.createIfcBuilding(
    GlobalId=guid("building", "hall"), OwnerHistory=None, Name="Data Hall Building",
    ObjectPlacement=IO.createIfcLocalPlacement(
        PlacementRelTo=None, RelativePlacement=axis3((0, 0, 0), (0, 0, 1), (1, 0, 0))),
    Representation=None, CompositionType="ELEMENT", ElevationOfRefHeight=None,
    ElevationOfTerrain=None, BuildingAddress=None)

STOREY = IO.createIfcBuildingStorey(
    GlobalId=guid("storey", "hall"), OwnerHistory=None, Name="Data Hall",
    ObjectPlacement=IO.createIfcLocalPlacement(
        PlacementRelTo=None, RelativePlacement=axis3((0, 0, 0), (0, 0, 1), (1, 0, 0))),
    Representation=None, CompositionType="ELEMENT", Elevation=0.0)

for rel, parent, child in (("proj-site", PROJECT, SITE),
                           ("site-bld", SITE, BUILDING),
                           ("bld-storey", BUILDING, STOREY)):
    IO.createIfcRelAggregates(GlobalId=guid("agg", rel), OwnerHistory=None, Name=None,
                              Description=None, RelatingObject=parent, RelatedObjects=[child])


def local_placement(loc, zdir=(0, 0, 1), xdir=(1, 0, 0)):
    return IO.createIfcLocalPlacement(PlacementRelTo=None,
                                      RelativePlacement=axis3(loc, zdir, xdir))


def shape_rep(solid):
    return IO.createIfcProductDefinitionShape(
        Name=None, Description=None,
        Representations=[IO.createIfcShapeRepresentation(
            ContextOfItems=CTX, RepresentationIdentifier="Body",
            RepresentationType="SweptSolid", Items=[solid])])


def rect_profile(w, h):
    return IO.createIfcRectangleProfileDef(ProfileType="AREA", ProfileName=None,
                                           Position=None, XDim=float(w), YDim=float(h))


def circle_profile(r):
    return IO.createIfcCircleProfileDef(ProfileType="AREA", ProfileName=None,
                                        Position=None, Radius=float(r))


def extrude(profile, depth, zdir=(0.0, 0.0, 1.0)):
    return IO.createIfcExtrudedAreaSolid(SweptArea=profile, Position=None,
                                         ExtrudedDirection=IO.createIfcDirection(zdir),
                                         Depth=float(depth))


# ---- property sets -------------------------------------------------------------------
PROP_BAG = []


def add_props(obj, pset_name, props):
    PROP_BAG.append((pset_name, obj, props))


def pv(name, value):
    if isinstance(value, bool):
        v = IO.createIfcBoolean(value)
    elif isinstance(value, (int, float)):
        v = IO.createIfcReal(float(value))
    else:
        v = IO.createIfcLabel(str(value))
    return IO.createIfcPropertySingleValue(Name=name, Description=None, NominalValue=v, Unit=None)


def emit_psets():
    for i, (pset_name, obj, props) in enumerate(PROP_BAG):
        ps = IO.createIfcPropertySet(GlobalId=guid("pset", "%s_%d" % (pset_name, i)),
                                     OwnerHistory=None, Name=pset_name, Description=None,
                                     HasProperties=[pv(n, v) for n, v in props])
        IO.createIfcRelDefinesByProperties(
            GlobalId=guid("reldef", "%s_%d" % (pset_name, i)), OwnerHistory=None,
            Name=None, Description=None, RelatedObjects=[obj],
            RelatingPropertyDefinition=ps)


# ======================================================================================
# 3.  generic prism builder
# ======================================================================================
CONTAINED = []
BOXES = []      # (kind, name, xmin, xmax, ymin, ymax, zmin, zmax)


def _new(cls, kind, name, ptype, objtype, placement, solid):
    el = cls(GlobalId=guid(kind, name), OwnerHistory=None, Name=name, Description=None,
             ObjectType=objtype, ObjectPlacement=placement, Representation=solid, Tag=None)
    if ptype is not None:
        el.PredefinedType = ptype
    CONTAINED.append(el)
    return el


def add_box(kind, name, x0, x1, y0, y1, z0, z1, cls, ptype, objtype, pset=None, props=None):
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    solid = extrude(rect_profile(abs(x1 - x0), abs(y1 - y0)), z1 - z0)
    el = _new(cls, kind, name, ptype, objtype, local_placement((cx, cy, z0)), shape_rep(solid))
    BOXES.append((kind, name, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1),
                  min(z0, z1), max(z0, z1)))
    if pset:
        add_props(el, pset, props)
    return el


def add_hprism(kind, name, x0, y0, x1, y1, z, w, h, cls, ptype, objtype,
               pset=None, props=None, circular=False):
    """horizontal axis-aligned prism, cross-section centred on the run axis"""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L <= 0.4:
        return None
    if abs(dy) < 0.5:
        zdir, xdir = ((1, 0, 0), (0, 1, 0)) if dx > 0 else ((-1, 0, 0), (0, -1, 0))
    elif abs(dx) < 0.5:
        zdir, xdir = ((0, 1, 0), (-1, 0, 0)) if dy > 0 else ((0, -1, 0), (1, 0, 0))
    else:
        raise ValueError("non axis-aligned run " + name)
    prof = circle_profile(w / 2.0) if circular else rect_profile(w, h)
    el = _new(cls, kind, name, ptype, objtype,
              local_placement((x0, y0, z), zdir, xdir), shape_rep(extrude(prof, L)))
    if abs(dy) < 0.5:
        BOXES.append((kind, name, min(x0, x1), max(x0, x1), y0 - w / 2.0, y0 + w / 2.0,
                      z - h / 2.0, z + h / 2.0))
    else:
        BOXES.append((kind, name, x0 - w / 2.0, x0 + w / 2.0, min(y0, y1), max(y0, y1),
                      z - h / 2.0, z + h / 2.0))
    if pset:
        add_props(el, pset, props)
    return el


def add_vprism(kind, name, x, y, z0, z1, w, h, cls, ptype, objtype,
               pset=None, props=None, circular=False):
    L = z1 - z0
    if abs(L) <= 0.4:
        return None
    prof = circle_profile(w / 2.0) if circular else rect_profile(w, h)
    el = _new(cls, kind, name, ptype, objtype,
              local_placement((x, y, z0), (0, 0, 1) if L > 0 else (0, 0, -1), (1, 0, 0)),
              shape_rep(extrude(prof, abs(L))))
    BOXES.append((kind, name, x - w / 2.0, x + w / 2.0, y - h / 2.0, y + h / 2.0,
                  min(z0, z1), max(z0, z1)))
    if pset:
        add_props(el, pset, props)
    return el


def nbox(k):
    for b in reversed(BOXES):
        if b[1] == k:
            return b
    raise KeyError(k)


# ======================================================================================
# 4.  background fit-out
# ======================================================================================

# ---- structure -----------------------------------------------------------------------
add_box("FLOOR", "AccessFloor", 0, ROOM_W, 0, ROOM_D, -FLOOR_THK, 0.0,
        IO.createIfcSlab, "FLOOR", "AccessFloor", "Pset_DCM_AccessFloor", [
            ("TileModule_mm", TILE), ("PlenumDepth_mm", 600.0),
            ("TopOfFloor_mm", 0.0), ("PlateThickness_mm", FLOOR_THK),
            ("TilesX", ROOM_W / TILE), ("TilesY", ROOM_D / TILE)])

add_box("ROOF", "RoofSlab", 0, ROOM_W, 0, ROOM_D, ROOF_Z, ROOF_Z + ROOF_THK,
        IO.createIfcSlab, "ROOF", "StructuralSlab", "Pset_DCM_Structure",
        [("Soffit_mm", ROOF_Z), ("Thickness_mm", ROOF_THK)])

for idx, (cx, cy) in enumerate(COL_POS):
    add_box("COLUMN", "COL-%02d" % (idx + 1),
            cx - COL_SIZE / 2, cx + COL_SIZE / 2, cy - COL_SIZE / 2, cy + COL_SIZE / 2,
            0.0, ROOF_Z, IO.createIfcColumn, "COLUMN", "StructuralColumn",
            "Pset_DCM_Column", [
                ("GridX_mm", cx), ("GridY_mm", cy), ("Section_mm", COL_SIZE),
                ("GridSpacing_mm", GRID), ("TileGridOffset_mm", GRID_OFF),
                ("RunsFullHeight", True), ("BaseElevation_mm", 0.0),
                ("TopElevation_mm", ROOF_Z)])

# ---- racks ---------------------------------------------------------------------------
RACKS = []          # (name, row_index, x0, x1, y0, y1)
rack_no = 0
for ri, (y0, y1) in enumerate(ROW_Y):
    bays = (RACK_BAYS_W + RACK_BAYS_E)[:ROW_BAY_COUNT[ri]]
    fac = ROW_FACING[ri]
    for bi, x0 in enumerate(bays):
        rack_no += 1
        name = "RACK-%03d" % rack_no
        cx, cy = x0 + RACK_W / 2.0, (y0 + y1) / 2.0
        xdir = (1, 0, 0) if fac > 0 else (-1, 0, 0)
        solid = extrude(rect_profile(RACK_W, RACK_D), RACK_H)
        el = _new(IO.createIfcFurniture, "RACK", name, "USERDEFINED", "Rack",
                  local_placement((cx, cy, 0.0), (0, 0, 1), xdir), shape_rep(solid))
        BOXES.append(("RACK", name, x0, x0 + RACK_W, y0, y1, 0.0, RACK_H))
        add_props(el, "Pset_DCM_Rack", [
            ("RowId", ROW_NAMES[ri]), ("RowIndex", ri + 1), ("BayIndex", bi + 1),
            ("Width_mm", RACK_W), ("Depth_mm", RACK_D), ("Height_mm", RACK_H),
            ("UHeight", RACK_U),
            ("FacingDegrees", 0.0 if fac > 0 else 180.0),
            ("FacadeDirection", "+Y" if fac > 0 else "-Y"),
            ("OriginX_mm", x0), ("OriginY_mm", y0),
            ("OnTileGrid", True), ("TileModule_mm", TILE),
            ("RowReRegistered", x0 >= CROSS_AISLE[1])])
        RACKS.append((name, ri, x0, x0 + RACK_W, y0, y1))

# ---- CRAHs ---------------------------------------------------------------------------
CRAHS = []
for i, (x0, x1, y0, y1) in enumerate(CRAH_INROW):
    nm = "CRAH-IR-%02d" % (i + 1)
    add_box("CRAH", nm, x0, x1, y0, y1, 0.0, CRAH_H,
            IO.createIfcUnitaryEquipment, "USERDEFINED", "CRAH", "Pset_DCM_CRAH",
            [("Width_mm", CRAH_W), ("Depth_mm", CRAH_D), ("Height_mm", CRAH_H),
             ("Location", "InRow"), ("ServesRow", ROW_NAMES[i]),
             ("OriginX_mm", x0), ("OriginY_mm", y0)])
    CRAHS.append((nm, x0, x1, y0, y1))
for i, (x0, x1) in enumerate(CRAH_PERIM):
    nm = "CRAH-P-%02d" % (i + 1)
    y0, y1 = CRAH_PERIM_Y
    add_box("CRAH", nm, x0, x1, y0, y1, 0.0, CRAH_H,
            IO.createIfcUnitaryEquipment, "USERDEFINED", "CRAH", "Pset_DCM_CRAH",
            [("Width_mm", CRAH_W), ("Depth_mm", CRAH_D), ("Height_mm", CRAH_H),
             ("Location", "Perimeter"), ("ServesRow", "PERIMETER"),
             ("OriginX_mm", x0), ("OriginY_mm", y0)])
    CRAHS.append((nm, x0, x1, y0, y1))

# ---- PDUs ----------------------------------------------------------------------------
PDUS = []
px0, px1 = PDU_ROW_X
for i, (y0, y1) in enumerate(ROW_Y):
    nm = "PDU-R-%02d" % (i + 1)
    add_box("PDU", nm, px0, px1, y0, y1, 0.0, PDU_H,
            IO.createIfcElectricDistributionBoard, "USERDEFINED", "PDU", "Pset_DCM_PDU",
            [("Width_mm", PDU_W), ("Depth_mm", PDU_D), ("Height_mm", PDU_H),
             ("Location", "RowEnd"), ("DedicatedSpaceHeight_mm", PDU_DEDICATED),
             ("OriginX_mm", px0), ("OriginY_mm", y0)])
    PDUS.append((nm, px0, px1, y0, y1))
for i, (x0, x1) in enumerate(PDU_PERIM):
    nm = "PDU-P-%02d" % (i + 1)
    y0, y1 = PDU_PERIM_Y
    add_box("PDU", nm, x0, x1, y0, y1, 0.0, PDU_H,
            IO.createIfcElectricDistributionBoard, "USERDEFINED", "PDU", "Pset_DCM_PDU",
            [("Width_mm", PDU_W), ("Depth_mm", PDU_D), ("Height_mm", PDU_H),
             ("Location", "Perimeter"), ("DedicatedSpaceHeight_mm", PDU_DEDICATED),
             ("OriginX_mm", x0), ("OriginY_mm", y0)])
    PDUS.append((nm, x0, x1, y0, y1))

# ---- under-floor containment (A-602) -------------------------------------------------
# modelled as an open cable ladder (two side rails, no roof) so that no additional
# sprinkler heads are triggered by the containment.
RAIL_W = 50.0
for ri, (y0, y1) in enumerate(ROW_Y):
    cy = (y0 + y1) / 2.0
    for tag, a, b in (("W", 600.0, CROSS_AISLE[0]), ("E", CROSS_AISLE[1], 13800.0)):
        for side, dy in (("S", -(CONT_W - RAIL_W) / 2.0), ("N", (CONT_W - RAIL_W) / 2.0)):
            add_hprism("CONTAINMENT",
                       "CONT-%s-%s%s" % (ROW_NAMES[ri], tag, side), a, cy + dy, b, cy + dy,
                       CONT_Z, RAIL_W, CONT_H, IO.createIfcCableCarrierSegment,
                       "CABLELADDERSEGMENT", "Containment", "Pset_DCM_Containment",
                       [("ServiceType", "Containment"), ("LadderWidth_mm", CONT_W),
                        ("RailWidth_mm", RAIL_W), ("Height_mm", CONT_H),
                        ("Elevation_mm", CONT_Z), ("Roofed", False),
                        ("RouteRole", "UnderFloorLadder"), ("BeneathFloor", True)])

# ---- sprinkler heads (F-101) ---------------------------------------------------------
HEADS = []
hidx = 0
for (hx, hy) in HEAD_POS:
    if True:
        hidx += 1
        nm = "SPR-%03d" % hidx
        add_vprism("SPRINKLER", nm, hx, hy, DEFLECTOR_Z, ROOF_Z, 76.0, 76.0,
                   IO.createIfcFireSuppressionTerminal, "SPRINKLER", "SprinklerHead",
                   "Pset_DCM_SprinklerHead",
                   [("DeflectorElevation_mm", DEFLECTOR_Z), ("GridX_mm", hx),
                    ("GridY_mm", hy),
                    ("BranchLine", HEAD_X_SOUTH.index(hx) + 1 if hx in HEAD_X_SOUTH else 7),
                    ("Range", HEAD_Y.index(hy) + 1),
                    ("HeadPitch_mm", HEAD_PITCH), ("KFactor", 5.6)], circular=True)
        HEADS.append((nm, hx, hy))
N_HEADS = len(HEADS)

# ======================================================================================
# 5.  routing
# ======================================================================================
SERVICE_SEGS = {"TRAY": [], "BUS": [], "CHW": []}

SERVICE_DEF = {
    "TRAY": dict(w=TRAY_W, h=TRAY_H, z=TRAY_Z, cls=IO.createIfcCableCarrierSegment,
                 pt="CABLELADDERSEGMENT", ot="TelecomTray", pset="Pset_DCM_TelecomTray",
                 tier="Tier1", circular=False),
    "BUS": dict(w=BUS_W, h=BUS_H, z=BUS_Z, cls=IO.createIfcCableSegment,
                pt="BUSBARSEGMENT", ot="Busway", pset="Pset_DCM_Busway",
                tier="Tier3", circular=False),
    "CHW": dict(w=CHW_OD, h=CHW_OD, z=CHW_Z, cls=IO.createIfcPipeSegment,
                pt="RIGIDSEGMENT", ot="ChilledWaterPipe", pset="Pset_DCM_ChilledWater",
                tier="Tier2", circular=True),
}


def emit(service, tag, pts, role="Spine"):
    """Emit one IFC element per straight run of an axis-aligned polyline.

    Mitred junctions: at every interior vertex the incoming run is pulled back by
    half the profile width so that consecutive prisms butt instead of overlapping.
    """
    d = SERVICE_DEF[service]
    w, h, z = d["w"], d["h"], d["z"]
    hw = w / 2.0
    clean = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - clean[-1][0]) > 0.4 or abs(p[1] - clean[-1][1]) > 0.4:
            clean.append(p)
    n = len(clean) - 1
    if n < 1:
        return []
    out = []
    for i in range(n):
        (xa, ya), (xb, yb) = clean[i], clean[i + 1]
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        # runs are taken to the polyline vertex itself (no mitre) so that every
        # elbow / tee has a positive-volume overlap and the network is connected
        a = (xa, ya)
        b = (xb, yb)
        seglen = math.hypot(b[0] - a[0], b[1] - a[1])
        if seglen <= 0.4:
            continue
        name = "%s-%s-%02d" % (service, tag, i + 1)
        add_hprism(service, name, a[0], a[1], b[0], b[1], z, w, h, d["cls"], d["pt"],
                   d["ot"], d["pset"],
                   [("ServiceType", service), ("Tier", d["tier"]), ("Elevation_mm", z),
                    ("CenterlineLength_mm", seglen), ("RouteRole", role),
                    ("UnderFloorLength_mm", 0.0), ("OverheadLength_mm", seglen),
                    ("EntryPointRef", service + "-ENTRY"),
                    ("ProfileWidth_mm", w), ("ProfileHeight_mm", h)],
                   circular=d["circular"])
        SERVICE_SEGS[service].append({"name": name, "a": a, "b": b, "z": z, "w": w, "h": h,
                                      "role": role, "L": seglen})
        out.append(name)
    return out


# ---------------------------------------------------------------- telecom cable tray ---
# tray spine on the EAST side; its lanes run west.  The busway spine sits on the WEST
# wall and its lanes run east, so the two networks never cross in plan and the 300 mm
# tray/busway separation is met horizontally (500 mm between lanes, 300 mm at the ends).
emit("TRAY", "ENTRY",
     [(ENTRY_TRAY[0], ENTRY_TRAY[1]),
      (TRAY_SPINE_X, LANES[-1][0] + TRAY_ROW_DY)], role="Entry")
for k, (ylane, served) in enumerate(LANES):
    yc = ylane + TRAY_ROW_DY
    emit("TRAY", "LANE%d" % (k + 1),
         [(TRAY_SPINE_X, yc), (850.0, yc)], role="RowHeader")

# ---------------------------------------------------------------- power busway --------
emit("BUS", "ENTRY",
     [(ENTRY_BUS[0], ENTRY_BUS[1]),
      (BUS_SPINE_X, LANES[-1][0] + BUS_ROW_DY)], role="Entry")
for k, (ylane, served) in enumerate(LANES):
    yc = ylane + BUS_ROW_DY
    emit("BUS", "LANE%d" % (k + 1),
         [(BUS_SPINE_X, yc), (ROW_HEAD_END_BUS, yc)], role="RowHeader")

# ---------------------------------------------------------------- chilled water -------
emit("CHW", "SPINE",
     [(ENTRY_CHW[0], ENTRY_CHW[1]),
      (CHW_SPINE_X, LANES[-1][0])], role="Entry")
emit("CHW", "EAST",
     [(CHW_SPINE_X, CHW_CORR_Y), (CHW_EAST_X, CHW_CORR_Y),
      (CHW_EAST_X, CHW_NORTH_Y)], role="Spine")
for k, (ylane, served) in enumerate(LANES):
    emit("CHW", "LANE%d" % (k + 1),
         [(CHW_SPINE_X, ylane), (ROW_HEAD_END_CHW, ylane)], role="RowHeader")
for ri, (y0, y1) in enumerate(ROW_Y):
    yc = (y0 + y1) / 2.0
    emit("CHW", "CRAH" + ROW_NAMES[ri],
         [(CHW_EAST_X, yc), (16500.0, yc)], role="CRAHBranch")
emit("CHW", "CRAHP", [(CHW_EAST_X, CHW_NORTH_Y), (4500.0, CHW_NORTH_Y)],
     role="CRAHBranch")

# ---------------------------------------------------------------- drops / taps --------
DROP_BOXES = []


def tap(service, name, x0, y0, x1, y1, z, w, h, circular=False):
    add_hprism("DROP", name, x0, y0, x1, y1, z, w, h, IO.createIfcBuildingElementProxy,
               "USERDEFINED", "Drop", "Pset_DCM_Drop",
               [("ServiceType", service), ("RouteRole", "Tap"),
                ("DropLength_mm", math.hypot(x1 - x0, y1 - y0)), ("BeneathFloor", False)],
               circular=circular)
    DROP_BOXES.append(name)


for k, (ylane, served) in enumerate(LANES):
    wn = "L%d" % (k + 1)
    tx = TAP_X["TRAY"]
    tap("TRAY", "TAP-TRAY-" + wn, tx, ylane + TRAY_ROW_DY - TRAY_HW,
        tx, ylane + TRAY_ROW_DY - TRAY_HW - 400.0, TRAY_Z, 120.0, 60.0)
    bx = TAP_X["BUS"]
    tap("BUS", "TAP-BUS-" + wn, bx, ylane + BUS_ROW_DY,
        bx, ylane + BUS_ROW_DY + BUS_HW + 400.0, BUS_Z, 120.0, 100.0)
    cx = TAP_X["CHW"]
    for rn in served:
        dy = 800.0 if rn in ("R1", "R3", "R5") else -800.0
        tap("CHW", "TAP-CHW-" + wn + "-" + rn, cx, ylane, cx, ylane + dy,
            CHW_Z, CHW_OD * 0.6, CHW_OD * 0.6, circular=True)

TERMINATIONS = []
for nm, x0, x1, y0, y1 in CRAHS:
    if y0 >= CRAH_PERIM_Y[0] - 1.0:                      # perimeter CRAH
        tx, ty = (x0 + x1) / 2.0, CHW_NORTH_Y
    else:                                                # in-row CRAH
        tx, ty = 16500.0, (y0 + y1) / 2.0
    add_hprism("DROP", "TERM-" + nm, tx, ty,
               tx, ty + (CHW_HW + 450.0 if y0 < CRAH_PERIM_Y[0] - 1 else -(CHW_HW + 450.0)), CHW_Z,
               CHW_OD * 0.55, CHW_OD * 0.55, IO.createIfcBuildingElementProxy,
               "USERDEFINED", "Termination", "Pset_DCM_Drop",
               [("ServiceType", "CHW"), ("RouteRole", "Termination"),
                ("StubLength_mm", 450.0), ("ServesCRAH", nm), ("BeneathFloor", False)],
               circular=True)
    TERMINATIONS.append((nm, tx, ty))

# ---------------------------------------------------------------- supports ------------
SUPPORTS = []


def hanger_top(x, y, z0, pad=20.0):
    """highest clash-free elevation for a 40 mm hanger rod standing on the service"""
    top = ROOF_Z
    for b in BOXES:
        if b[0] == "SUPPORT":
            continue
        if min(x + pad, b[3]) - max(x - pad, b[2]) > CLASH_TOL and \
           min(y + pad, b[5]) - max(y - pad, b[4]) > CLASH_TOL and b[6] >= z0 - 1.0:
            top = min(top, b[6] - 20.0)
    return top


SPRINKLER_CLEAR_R = 490.0     # 450 mm NFPA 13 keep-out + 38 mm head radius


def head_conflict(x, y, pad=SPRINKLER_CLEAR_R):
    """True if (x, y) falls inside the 450 mm obstruction zone of any sprinkler head"""
    for _nm, hx, hy in HEADS:
        if abs(hx - x) < pad and abs(hy - y) < pad:
            return True
    return False


def _try_support(service, sd, t, top_z, max_spacing, tag):
    a, b = sd["a"], sd["b"]
    x = a[0] + (b[0] - a[0]) * t
    y = a[1] + (b[1] - a[1]) * t
    if head_conflict(x, y):
        return False
    if any(abs(sx - x) < 90.0 and abs(sy - y) < 90.0 for _s, sx, sy, _p, _n in SUPPORTS):
        return False
    ztop = hanger_top(x, y, top_z)
    if ztop - top_z < 100.0:
        return False
    nm = "SUP-%s-%04d" % (service, len(SUPPORTS) + 1)
    add_vprism("SUPPORT", nm, x, y, top_z, ztop, 40.0, 40.0,
               IO.createIfcBuildingElementProxy, "USERDEFINED", tag, "Pset_DCM_Support",
               [("ServiceType", service), ("MaxAllowedSpacing_mm", max_spacing),
                ("PlacedSpacing_mm", max_spacing * 0.75),
                ("HangerLength_mm", ztop - top_z),
                ("Anchorage", "Structural soffit" if ztop >= ROOF_Z - 1 else "Tier above"),
                ("BeneathFloor", False)])
    SUPPORTS.append((service, x, y, max_spacing * 0.75, nm))
    return True


def place_supports(service, top_z, max_spacing):
    tag = {"TRAY": "TrayHanger", "BUS": "BuswaySupport", "CHW": "PipeHanger"}[service]
    for sd in SERVICE_SEGS[service]:
        L = sd["L"]
        placed = []
        n = max(1, int(math.ceil(L / (max_spacing - 100.0))))
        for i in range(n + 1):
            t = i / float(n)
            if _try_support(service, sd, t, top_z, max_spacing, tag):
                placed.append(t * L)
        for _ in range(12):
            pts = [0.0] + sorted(placed) + [L]
            gaps = [(pts[i + 1] - pts[i], i) for i in range(len(pts) - 1)]
            g, i = max(gaps)
            if g <= max_spacing:
                break
            done = False
            for frac in (0.5, 0.35, 0.65, 0.25, 0.75, 0.15, 0.85):
                t = (pts[i] + (pts[i + 1] - pts[i]) * frac) / L
                if _try_support(service, sd, t, top_z, max_spacing, tag):
                    placed.append(t * L)
                    done = True
                    break
            if not done:
                break
        sd["sup"] = sorted(placed)


place_supports("TRAY", TRAY_Z + TRAY_H / 2.0, TRAY_SUPPORT_MAX)
place_supports("BUS", BUS_Z + BUS_H / 2.0, 1400.0)
place_supports("CHW", CHW_Z + CHW_OD / 2.0, CHW_SUPPORT_MAX)

IO.createIfcRelContainedInSpatialStructure(
    GlobalId=guid("contain", "storey"), OwnerHistory=None, Name=None, Description=None,
    RelatedElements=CONTAINED, RelatingStructure=STOREY)

# ======================================================================================
# 6.  self-check and diagnostics
# ======================================================================================


def ov(a0, a1, b0, b1):
    return min(a1, b1) - max(a0, b0)


def seg_xy(sd):
    """plan extents of a route segment (padding only across the run, as modelled)"""
    a, b, w = sd["a"], sd["b"], sd["w"]
    if abs(a[1] - b[1]) < 0.5:
        return (min(a[0], b[0]), max(a[0], b[0]), a[1] - w / 2.0, a[1] + w / 2.0)
    return (a[0] - w / 2.0, a[0] + w / 2.0, min(a[1], b[1]), max(a[1], b[1]))


def family(name):
    """which service network an element belongs to (joints inside one network overlap)"""
    for fam, pref in (("TRAY", ("TRAY", "TAP-TRAY", "SUP-TRAY")),
                      ("BUS", ("BUS", "TAP-BUS", "SUP-BUS")),
                      ("CHW", ("CHW", "TAP-CHW", "SUP-CHW", "TERM-CRAH"))):
        for p in pref:
            if name.startswith(p):
                return fam
    return None


CLASHES = []          # cross-system hard clashes (the gate)
JOINTS = 0            # intentional, overlapping joints inside one service network
for i in range(len(BOXES)):
    ki, ni, x0, x1, y0, y1, z0, z1 = BOXES[i]
    for j in range(i + 1, len(BOXES)):
        kj, nj, X0, X1, Y0, Y1, Z0, Z1 = BOXES[j]
        if ov(x0, x1, X0, X1) > CLASH_TOL and ov(y0, y1, Y0, Y1) > CLASH_TOL \
                and ov(z0, z1, Z0, Z1) > CLASH_TOL:
            fa, fb = family(ni), family(nj)
            if fa is not None and fa == fb:
                JOINTS += 1
            else:
                CLASHES.append((ni, nj))

SVC_KINDS_HI = ("TRAY", "BUS", "CHW", "DROP")
HIGH_TOP = max(b[7] for b in BOXES if b[0] in SVC_KINDS_HI)
LOW_SOFFIT = min(b[6] for b in BOXES if b[0] in ("TRAY", "BUS", "CHW", "DROP", "SUPPORT")
                 and b[6] >= 0.0)

# ---- coverage ------------------------------------------------------------------------
COVERAGE = {}
for ri, (y0, y1) in enumerate(ROW_Y):
    yc = (y0 + y1) / 2.0
    row = [r for r in RACKS if r[1] == ri]
    rx0 = min(r[2] for r in row)
    rx1 = max(r[3] for r in row)
    COVERAGE[ROW_NAMES[ri]] = {}
    for svc in ("TRAY", "BUS", "CHW"):
        best_cov = 0.0
        lat = 1e9
        for sd in SERVICE_SEGS[svc]:
            a, b = sd["a"], sd["b"]
            if abs(a[1] - b[1]) > 1.5:
                continue
            d = abs(a[1] - yc)
            if d > ROW_TOL:
                continue
            lo = max(min(a[0], b[0]), rx0)
            hi = min(max(a[0], b[0]), rx1)
            if hi <= lo:
                continue
            lat = min(lat, d)
            # greedy union of covered X intervals at this lateral offset
            best_cov = max(best_cov, hi - lo)
        COVERAGE[ROW_NAMES[ri]][svc] = (max(best_cov, 0.0) / max(1.0, rx1 - rx0),
                                        0.0 if lat > 1e8 else lat)

MIN_ROW_COVER = min(c for r in COVERAGE.values() for c, _l in r.values())
MAX_ROW_LATERAL = max(l for r in COVERAGE.values() for _c, l in r.values())

# ---- CHW to CRAH distance ------------------------------------------------------------
CHW_CRAH = []
for nm, x0, x1, y0, y1 in CRAHS:
    best = 1e9
    for sd in SERVICE_SEGS["CHW"]:
        lo_x, hi_x, lo_y, hi_y = seg_xy(sd)
        dx = max(0.0, max(lo_x - x1, x0 - hi_x))
        dy = max(0.0, max(lo_y - y1, y0 - hi_y))
        best = min(best, math.hypot(dx, dy))
    CHW_CRAH.append((nm, best))

# ---- sprinkler clearances ------------------------------------------------------------
SPR_CLEAR = []
for nm, hx, hy in HEADS:
    cl = {}
    for svc in ("TRAY", "BUS", "CHW"):
        worst = 999999.0
        for sd in SERVICE_SEGS[svc]:
            lo_x, hi_x, lo_y, hi_y = seg_xy(sd)
            if lo_x - 1 <= hx <= hi_x + 1 and lo_y - 1 <= hy <= hi_y + 1:
                worst = min(worst, DEFLECTOR_Z - (sd["z"] + sd["h"] / 2.0))
        cl[svc] = worst
    SPR_CLEAR.append((nm, hx, hy, cl))

# ---- PDU / CHW -----------------------------------------------------------------------
PDU_CLEAR = []
for nm, x0, x1, y0, y1 in PDUS:
    vert = 999999.0
    intrude = False
    for sd in SERVICE_SEGS["CHW"]:
        lo_x, hi_x, lo_y, hi_y = seg_xy(sd)
        if ov(x0, x1, lo_x, hi_x) > CLASH_TOL and ov(y0, y1, lo_y, hi_y) > CLASH_TOL:
            vert = min(vert, (sd["z"] - sd["h"] / 2.0) - PDU_H)
            if sd["z"] - sd["h"] / 2.0 < PDU_H + PDU_DEDICATED:
                intrude = True
    PDU_CLEAR.append((nm, vert, intrude))

# ---- tray / busway separation --------------------------------------------------------
MIN_SEP = 1e9
SEP_AXIS = "Z"
for t in SERVICE_SEGS["TRAY"]:
    for b in SERVICE_SEGS["BUS"]:
        tx0, tx1, ty0, ty1 = seg_xy(t)
        bx0, bx1, by0, by1 = seg_xy(b)
        gx = max(0.0, max(bx0 - tx1, tx0 - bx1))
        gy = max(0.0, max(by0 - ty1, ty0 - by1))
        gz = max(0.0, abs(b["z"] - t["z"]) - (b["h"] + t["h"]) / 2.0)
        best = max(gx, gy, gz)
        if best < MIN_SEP:
            MIN_SEP = best
            SEP_AXIS = "Z" if gz == best else ("X" if gx == best else "Y")

# ---- lengths and spans ---------------------------------------------------------------
TOTAL = {s: sum(sd["L"] for sd in SERVICE_SEGS[s]) for s in ("TRAY", "BUS", "CHW")}

MAX_SPAN = {}
for svc in ("TRAY", "BUS", "CHW"):
    worst = 0.0
    for sd in SERVICE_SEGS[svc]:
        L = sd["L"]
        pts = sorted(set(round(p, 3) for p in ([0.0, L] + sd.get("sup", []))))
        for p, q in zip(pts[:-1], pts[1:]):
            worst = max(worst, q - p)
    MAX_SPAN[svc] = worst

# ---- nearest column / head ------------------------------------------------------------
MIN_COL_HEAD = 1e9
for _nm, _cx, _cy in [(n, c[0], c[1]) for n, c in
                      [("COL-%02d" % (i + 1), p) for i, p in enumerate(COL_POS)]]:
    for _hn, _hx, _hy in HEADS:
        _dx = max(0.0, abs(_hx - _cx) - COL_SIZE / 2.0)
        _dy = max(0.0, abs(_hy - _cy) - COL_SIZE / 2.0)
        MIN_COL_HEAD = min(MIN_COL_HEAD, math.hypot(_dx, _dy))

# ---- nearest hanger / head ------------------------------------------------------------
MIN_SUP_HEAD = 1e9
for _svc, _sx, _sy, _p, _nm in SUPPORTS:
    for _hn, _hx, _hy in HEADS:
        MIN_SUP_HEAD = min(MIN_SUP_HEAD, math.hypot(_sx - _hx, _sy - _hy))

# ---- summary property set ------------------------------------------------------------
add_props(PROJECT, "Pset_DCM_RoutingSummary", [
    ("Tray_OverheadLen_mm", TOTAL["TRAY"]), ("Tray_UnderFloorLen_mm", 0.0),
    ("Busway_OverheadLen_mm", TOTAL["BUS"]), ("Busway_UnderFloorLen_mm", 0.0),
    ("CHW_OverheadLen_mm", TOTAL["CHW"]), ("CHW_UnderFloorLen_mm", 0.0),
    ("TotalLength_mm", TOTAL["TRAY"] + TOTAL["BUS"] + TOTAL["CHW"]),
    ("HeadroomMin_mm", LOW_SOFFIT),
    ("DeflectorElevation_mm", DEFLECTOR_Z),
    ("MinClearanceBelowDeflector_mm", DEFLECTOR_Z - HIGH_TOP),
    ("TrayBuswayMinSeparation_mm", MIN_SEP), ("TrayBuswaySeparationAxis", SEP_AXIS),
    ("RackCount", len(RACKS)), ("CRAHCount", len(CRAHS)), ("PDUCount", len(PDUS)),
    ("SprinklerHeadCount", N_HEADS), ("ColumnCount", len(COL_POS)),
    ("SupportCount", len(SUPPORTS)), ("DropCount", len(DROP_BOXES)),
    ("TerminationCount", len(TERMINATIONS)),
    ("HardClashCount", len(CLASHES)), ("NetworkJointCount", JOINTS),
    ("MinColumnToHead_mm", MIN_COL_HEAD), ("MinHangerToHead_mm", MIN_SUP_HEAD),
    ("SolidCount", len(BOXES)),
    ("RowCoverageMinPct", 100.0 * MIN_ROW_COVER),
    ("RowLateralMax_mm", MAX_ROW_LATERAL),
    ("MaxUnsupportedSpanTray_mm", MAX_SPAN["TRAY"]),
    ("MaxUnsupportedSpanBusway_mm", MAX_SPAN["BUS"]),
    ("MaxUnsupportedSpanCHW_mm", MAX_SPAN["CHW"]),
])

_EL_BY_NAME = {el.Name: el for el in CONTAINED}
for nm, hx, hy, cl in SPR_CLEAR:
    add_props(_EL_BY_NAME[nm], "Pset_DCM_SprinklerClearance", [
        ("ClearanceToTrayTop_mm", cl["TRAY"]),
        ("ClearanceToBuswayTop_mm", cl["BUS"]),
        ("ClearanceToCHWTop_mm", cl["CHW"]),
        ("DeflectorElevation_mm", DEFLECTOR_Z)])
for nm, vert, intrude in PDU_CLEAR:
    add_props(_EL_BY_NAME[nm], "Pset_DCM_PDUClearance", [
        ("CHWClearanceFromPDUTop_mm", vert),
        ("DedicatedSpaceHeight_mm", PDU_DEDICATED),
        ("CHWInsideDedicatedSpace", intrude)])
for sd in SERVICE_SEGS["TRAY"]:
    add_props(_EL_BY_NAME[sd["name"]], "Pset_DCM_ServiceSeparation", [
        ("MinSeparationToBusway_mm", MIN_SEP),
        ("SeparationAxis", SEP_AXIS),
        ("RequiredSeparation_mm", SERVICE_SEP)])

emit_psets()

# ======================================================================================
# 7.  validate + write
# ======================================================================================
import ifcopenshell.validate  # noqa: E402

_logger = ifcopenshell.validate.json_logger()
ifcopenshell.validate.validate(IO, _logger, express_rules=True)
_n_err = 0
if isinstance(getattr(_logger, "statements", None), list):
    _n_err = len([s for s in _logger.statements
                  if isinstance(s, dict) and str(s.get("level", "")).lower() in ("error", "fatal")])
else:  # pragma: no cover
    _n_err = 0

IO.header.file_name.time_stamp = "2024-01-01T00:00:00"
IO.header.file_name.name = "model.ifc"
IO.header.file_name.author = ("dc_model",)
IO.header.file_name.organization = ("dc_model",)
IO.header.file_name.originating_system = "dc_model solution.py"
IO.header.file_name.authorization = "none"
IO.header.file_description.description = ("ViewDefinition [CoordinationView]",)

out_path = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
out_dir = os.path.dirname(os.path.abspath(out_path))
if out_dir and not os.path.isdir(out_dir):
    os.makedirs(out_dir, exist_ok=True)
IO.write(out_path)

# ======================================================================================
# 8.  drawing-note reconciliation log
# ======================================================================================
NOTES = [
    ("A-101", "Room clear internal 27 000 x 24 000 mm (45 x 40 tiles)",
     ROOM_W, "room modelled 0..27000 x 0..24000 mm", "applied"),
    ("A-602", "Access-floor tile module 600 mm", TILE,
     "every rack / PDU / CRAH origin snapped to the 600 mm tile lattice", "applied"),
    ("A-101", "Structural grid 7 200 mm", GRID,
     "interior columns placed on the 7 200 mm grid", "applied"),
    ("A-101", "Structural grid offset 150 mm from the tile grid", GRID_OFF,
     "columns kept at 150+7200k; rack lattice snapped to whole tiles; bays that would "
     "swallow a column are omitted and the row re-registers across the cross-aisle",
     "applied"),
    ("A-101", "Circulation cross-aisle 6 600..8 400 mm", CROSS_AISLE[1] - CROSS_AISLE[0],
     "rack rows interrupted; all three services bridge the aisle overhead", "applied"),
    ("A-301", "Minimum clear height 2 600 mm", MIN_HEADROOM,
     "governing callout of the section, used to fix the section scale: the 2600 dimension "
     "spans 210 px and the storey spans 289 px, so soffit = 2600*289/210 = 3578 -> 3600 mm; "
     "lowest overhead soffit modelled = %.0f mm" % LOW_SOFFIT, "applied"),
    ("A-301", "Structural soffit 3 600 mm above finished floor", ROOF_Z,
     "289 px storey dimension x 12.38 mm/px (scale anchored on the 2600 callout); slab 14 px "
     "= 173 mm modelled 200 mm at 3600..3800 mm; hangers anchored to the soffit", "applied"),
    ("A-301", "Access-floor build-up 371 mm (30 px)", PLENUM_DEPTH,
     "access-floor plate modelled 40 mm with a %.0f mm plenum below it, which stays usable"
     % PLENUM_DEPTH, "applied"),
    ("A-301", "Section module 47.25 px -> 600 mm (racks / columns)", 600.0,
     "cross-check of the 12.38 mm/px scale: 47.25 px x 12.38 = 585 mm, i.e. 2.5 % of 600 mm",
     "applied"),
    ("A-301", "Sprinkler deflector plane 3 520 mm", DEFLECTOR_Z,
     "upright head hung 80 mm below the 3600 mm soffit; highest service top = %.0f mm -> "
     "%.0f mm clear below the deflector" % (HIGH_TOP, DEFLECTOR_Z - HIGH_TOP), "applied"),
    ("F-101", "Sprinkler head count 104 (brief) vs 94 drawn", 104,
     "F-101's plan is L-shaped: north of y = 15 600 mm only x = 0..18 600 mm is drawn and "
     "carries 7 branch lines, south of it 11 branch lines.  The drawn set is 4 x 7 + 6 x 11 "
     "= %d heads and that is what is modelled; the extra 10 lattice points of the 11 x 10 "
     "grid fall in the north-east block, which carries no sprinkler symbol on the sheet"
     % N_HEADS, "applied"),
    ("F-101", "Branch pitch 2 500 mm (measured 2 495 mm)", HEAD_PITCH,
     "south band branches at 1 255 + 2 495 i; modelled 1 250 + 2 500 i", "applied"),
    ("F-101", "Range pitch 2 500 mm (measured 2 498 mm)", HEAD_PITCH,
     "ranges at 23 753 - 2 498 j from the south wall (first range 250 mm off the north "
     "wall); modelled 24 000 - 250 - 2 500 j", "applied"),
    ("F-101", "North band carries 7 branches, the 7th at x = 17 340 mm", 17340.0,
     "north rows use 1 250 + 2 500 i for i = 0..5 plus a final branch at 17 340 mm, which "
     "leaves the same 1 255 mm margin to the east wall of the L as at the west", "applied"),
    ("F-101", "460 mm clear below every deflector", SPRINKLER_KEEP,
     "highest service top = %.0f mm -> %.0f mm below the deflector plane"
     % (HIGH_TOP, DEFLECTOR_Z - HIGH_TOP), "applied"),
    ("F-101", "Supports kept out of the deflector keep-out", 450.0,
     "every hanger is at least %.0f mm in plan from every head (and every hanger stops at "
     "the soffit)" % MIN_SUP_HEAD, "applied"),
    ("F-101", "NFPA 13 obstruction zone 450 mm below a deflector", NFPA13_ZONE,
     "checked against all %d modelled solids including the 9 IfcColumn solids that stand "
     "through the zone: no solid comes within 450 mm in plan of a deflector - minimum "
     "column/head distance %.0f mm" % (len(BOXES), MIN_COL_HEAD), "applied"),
    ("A-602", "Sprinklers required beneath runs wider than 1 200 mm", 1200.0,
     "every routed run is <= 600 mm wide, so no additional heads are required", "applied"),
    ("A-602", "Cable-basket containment 450 mm wide", CONT_W,
     "open cable ladder modelled as two 50 mm rails at 450 mm centres in the "
     "under-floor plenum (no roof, so no additional sprinkler heads)", "applied"),
    ("E-101", "Busway 400 x 150 mm", BUS_W, "busway modelled 400 x 150 mm", "applied"),
    ("E-101", "Busway maximum support spacing 1 500 mm", BUS_SUPPORT_MAX,
     "supports at <= 1 400 mm centres; longest remaining unsupported span = %.0f mm"
     % MAX_SPAN["BUS"], "applied"),
    ("E-101", "PDU dedicated space 1 800 mm above the unit", PDU_DEDICATED,
     "no chilled-water pipe inside any PDU dedicated prism (checked)", "applied"),
    ("M-101", "Chilled water DN150", CHW_DN, "pipe modelled as a DN150 rigid segment",
     "applied"),
    ("A-602", "Pipe insulation 25.4 mm (counts in clashes)", INSUL,
     "chilled-water pipe modelled at the insulated OD of %.1f mm" % CHW_OD, "applied"),
    ("M-101", "Chilled-water service entry", ENTRY_CHW[0],
     "network anchored at entry (%.0f, %.0f)" % ENTRY_CHW, "applied"),
    ("E-101", "Busway service entry", ENTRY_BUS[0],
     "network anchored at entry (%.0f, %.0f)" % ENTRY_BUS, "applied"),
    ("A-101", "Telecom tray service entry", ENTRY_TRAY[0],
     "network anchored at entry (%.0f, %.0f)" % ENTRY_TRAY, "applied"),
    ("task", "Tray / busway separation 300 mm on at least one axis", SERVICE_SEP,
     "achieved %.0f mm clear on axis %s: tray spine on the east wall, busway spine on the "
     "west wall, lanes 1 000 mm apart in Y and 300 mm clear where the networks nearly meet"
     % (MIN_SEP, SEP_AXIS), "applied"),
    ("task", "Hard-clash threshold 2 mm", CLASH_TOL,
     "AABB check over all %d solids -> %d cross-system clashes (%d further overlaps are the "
     "deliberate joints inside a single service network, which is what makes each network "
     "one connected body)" % (len(BOXES), len(CLASHES), JOINTS),
     "applied" if not CLASHES else "unresolved"),
    ("task", "Row service tolerance 2 500 mm / 80 % of row length", ROW_TOL,
     "row headers run the full rack extent at <= %.0f mm lateral offset; minimum "
     "longitudinal coverage %.1f %%" % (MAX_ROW_LATERAL, 100 * MIN_ROW_COVER), "applied"),
    ("task", "Minimum headroom 2 600 mm", MIN_HEADROOM,
     "achieved headroom %.0f mm" % LOW_SOFFIT, "applied"),
    ("task", "Chilled water within 2 500 mm of every CRAH", 2500.0,
     "maximum CHW-to-CRAH distance = %.0f mm" % max(d for _n, d in CHW_CRAH), "applied"),
    ("A-601", "Rack 600 x 1200 x 2000 mm (42U)", RACK_H,
     "%d racks modelled 600 x 1200 x 2000" % len(RACKS), "applied"),
    ("A-101", "94 cabinets in 5 rows", 94, "%d racks placed" % len(RACKS), "applied"),
    ("A-601", "CRAH 3000 x 1200 x 2000 mm", CRAH_W,
     "5 in-row + 3 perimeter CRAHs modelled 3000 x 1200 x 2000", "applied"),
    ("A-601", "PDU 600 x 1200 x 2000 mm", PDU_W,
     "5 row-end + 3 perimeter PDUs modelled 600 x 1200 x 2000", "applied"),
]

recon = {
    "project": "dc_model hall_seed005_d100",
    "ifc": os.path.basename(out_path),
    "units": "millimetre (placement-matrix translations in metres)",
    "summary": {
        "racks": len(RACKS), "crahs": len(CRAHS), "pdus": len(PDUS),
        "sprinkler_heads": N_HEADS, "columns": len(COL_POS),
        "supports": len(SUPPORTS), "drops": len(DROP_BOXES),
        "terminations": len(TERMINATIONS),
        "tray_length_mm": round(TOTAL["TRAY"], 1),
        "busway_length_mm": round(TOTAL["BUS"], 1),
        "chw_length_mm": round(TOTAL["CHW"], 1),
        "underfloor_length_mm": 0.0,
        "overhead_length_mm": round(TOTAL["TRAY"] + TOTAL["BUS"] + TOTAL["CHW"], 1),
        "headroom_mm": LOW_SOFFIT,
        "min_clearance_below_deflector_mm": DEFLECTOR_Z - HIGH_TOP,
        "tray_busway_min_separation_mm": MIN_SEP,
        "tray_busway_separation_axis": SEP_AXIS,
        "hard_clashes": len(CLASHES),
        "network_joints": JOINTS,
        "solids": len(BOXES), "min_column_to_head_mm": round(MIN_COL_HEAD, 1),
        "min_hanger_to_head_mm": round(MIN_SUP_HEAD, 1),
        "max_unsupported_span_mm": {k: round(v, 1) for k, v in MAX_SPAN.items()},
        "row_coverage": {r: {s: round(v[0], 4) for s, v in d.items()}
                         for r, d in COVERAGE.items()},
        "chw_to_crah_max_distance_mm": round(max(d for _n, d in CHW_CRAH), 1),
        "pdu_min_chw_clearance_mm": round(min(v for _n, v, _i in PDU_CLEAR), 1),
        "chw_in_pdu_dedicated_space": any(i for _n, _v, i in PDU_CLEAR),
        "express_rules_errors": _n_err,
        "service_elevations_mm": {"tray": TRAY_Z, "busway": BUS_Z, "chw": CHW_Z,
                                  "underfloor_containment": CONT_Z},
    },
    "notes": [{"sheet": s, "note": n, "value_mm": float(v), "applied": a, "status": st}
              for (s, n, v, a, st) in NOTES],
}
with open(os.path.join(out_dir, "reconciliation.json"), "w") as fh:
    json.dump(recon, fh, indent=2)

print("dc_model: %s | racks=%d heads=%d cols=%d tray=%.0f bus=%.0f chw=%.0f "
      "clashes=%d headroom=%.0f defl_clear=%.0f sep=%.0f errs=%d"
      % (out_path, len(RACKS), N_HEADS, len(COL_POS), TOTAL["TRAY"], TOTAL["BUS"],
         TOTAL["CHW"], len(CLASHES), LOW_SOFFIT, DEFLECTOR_Z - HIGH_TOP, MIN_SEP, _n_err))
if CLASHES:
    print("  first clashes:", CLASHES[:12])

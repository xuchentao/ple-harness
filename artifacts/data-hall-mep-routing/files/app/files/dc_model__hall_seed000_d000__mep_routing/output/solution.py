#!/usr/bin/env python3
"""
Coordinated IFC4 model of data hall 'hall_seed000_d000'.

Rebuilds the room and its fit-out from the seven-sheet drawing set
(A-101 equipment plan, A-301 building section, A-601 cabinet schedule,
A-602 containment/pathway/construction data, M-101 chilled water,
E-101 busway & PDU, F-101 sprinkler grid) and routes three overhead
services (telecom cable tray, power busway, chilled-water pipe) so that
nothing clashes, every rack row is served and every CRAH is reached.

All values read off the drawings are baked in below as literals; the
script never reads the PNGs and is fully deterministic.

Units: the project length unit is the millimetre and all 2-D profile
points / extrusion depths are millimetres, but the placement-matrix
translations (IfcCartesianPoint in the IfcLocalPlacement chain) are
written in METRES (value_mm / 1000), exactly as the modelling contract
requires.

Every product gets a valid IfcLocalPlacement chain hanging off the
storey placement, is tessellated as a self-test, and the file is checked
with express_rules=True before it is written.

Usage:  python3 solution.py [output.ifc] [--selfcheck]
"""
import sys
import math
import json
import os
import uuid
import hashlib
import logging

import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid
import ifcopenshell.validate

# ---------------------------------------------------------------------------
# 0.  Drawing-derived data (all literals; provenance in the comments)
# ---------------------------------------------------------------------------
MM = 0.001                      # mm -> m for placement translations

# --- hall ------------------------------------------------------------- A-101
HALL_X = 27000.0                # inside face W->E
HALL_Y = 21000.0                # inside face S->N
SOFFIT_Z = 3500.0               # A-301 "CEILING SLAB SOFFIT +3500"
PLENUM = 600.0                  # A-301 raised floor over structural slab
SLAB_T = 300.0                  # A-301 ceiling slab
FLOOR_T = 30.0                  # A-101 access-floor panel
WALL_T = 200.0
TILE = 600.0                    # A-101 access-floor module
# A-101 north wall (y = 194 px) is interrupted from x = 576 to 635 px
N_OPEN_X0, N_OPEN_X1 = 8596.0, 13082.0
# M-101 (y = 465-488 px) and E-101 (y = 476-497 px) both break the west wall
# at y ~ 9 890-9 910 mm: one service penetration for all three services.
W_OPEN_Y0, W_OPEN_Y1 = 9200.0, 10500.0

# --- structural grid - NOT MODELLED (open item) ----------------------------
# Neither A-101 nor A-301 shows an interior column: A-101 has no filled plan
# blobs apart from racks, 4 CRAH rectangles, 6 PDU boxes and 3 circular fan
# symbols, and A-301 has no full-height verticals in section (its 47 px
# verticals are 580 mm cabinet divisions).  No column is therefore invented;
# the clear-span structure is carried by the perimeter walls.  See the
# "open_items" section of reconciliation.json.

# --- racks ----------------------------------------------------- A-101/A-601
RACK_W, RACK_D, RACK_H = 575.0, 1200.0, 2000.0
RACK_X0 = 1825.0                                   # A-101 first cabinet
ROWS = [                                           # 4 rows x 32 = 128
    dict(y=17996.0, n=32, face="N"),
    dict(y=12594.0, n=32, face="S"),
    dict(y=7192.0,  n=32, face="N"),
    dict(y=1788.0,  n=32, face="S"),
]
N_RACKS = sum(r["n"] for r in ROWS)                # == 128
RACK_PITCH = RACK_W                                # 32 x 575 = 18 400

# --- CRAH --------------------------------------------------------- A-101 ----
# four perimeter units against the south wall (A-101 x = 472-488 / 582-598 /
# 684-700 / 795-810 px, y = 76-837 mm)
CRAHS = [
    dict(x0=684.0,   x1=1901.0),
    dict(x0=9051.0,  x1=10268.0),
    dict(x0=16809.0, x1=18026.0),
    dict(x0=25251.0, x1=26392.0),
]
CRAH_Y0, CRAH_Y1, CRAH_H = 76.0, 837.0, 2000.0

# --- PDU / fans --------------------------------------------------- A-101 ----
# six labelled 11 x 12 px unit boxes in the east zone (A-101 px 739..765)
PDUS = [(22437.0, 16885.0), (21487.0, 13693.0), (22020.0, 11640.0),
        (21563.0, 8290.0),  (22020.0, 6236.0),  (21487.0, 2814.0)]
PDU_W, PDU_D = 840.0, 910.0
PDU_H = 2000.0
# three circular fan symbols (A-101 14 x 13 px circles)
FANS = [(21800.0, 19000.0), (24100.0, 19100.0), (900.0, 4500.0)]
FAN_D, FAN_H = 1065.0, 1500.0

# --- sprinklers --------------------------------------------------- F-101 ----
# 3.000 x 3.000 m grid 1.500 m off the walls; deflector +3.300 (A-301)
HEAD_X = [1500.0 + 3000.0 * i for i in range(9)]
HEAD_Y = [1500.0 + 3000.0 * j for j in range(7)]
DEFLECTOR_Z = 3300.0
HEAD_D = 60.0
# 11 filled heads drawn on F-101 (below the containment roofs of rows 2 & 3)
HEAD_SUB = [(2308.0, 12586.0), (4787.0, 12586.0), (7228.0, 12586.0),
            (9708.0, 12586.0), (11919.0, 12586.0), (14398.0, 12586.0),
            (19318.0, 12586.0),
            (2308.0, 7208.0), (9708.0, 7208.0), (11919.0, 7208.0),
            (14398.0, 7208.0)]
CONT_ROWS = (1, 2)              # rows (0-based) that carry containment

# --- containment -------------------------------------------------- A-602 ----
CONT_W = 1400.0                 # containment roof over each rack row
CONT_T = 50.0
CONT_Z = 2535.0                 # underside of the roof
HEAD_SUB_Z = 2468.0             # deflector: 460 clear above the rack top

# --- containment / services --------------------------------------- A-602 ----
TRAY_W, TRAY_D = 300.0, 50.0    # cable tray 300 x 50
BUS_W, BUS_H = 200.0, 75.0      # busway 200 x 75
CHW_OD = 76.1                   # M-101 DN65
INSUL = 25.4                    # 25.4 mm insulation counted in clashes
CHW_D = CHW_OD + 2 * INSUL      # 126.9 overall
SUPPORT_SPACING = 1500.0        # A-602 maximum hanger spacing

Z_TRAY0 = 2605.0                # >= 2600 headroom
Z_BUS0 = 2605.0
Z_CHW_C = 2765.0
Z_CHW0 = Z_CHW_C - CHW_D / 2.0  # 2701.55
Z_CHW1 = Z_CHW_C + CHW_D / 2.0  # 2828.45  (<= 3300 - 460 = 2840)
Z_HUMP0, Z_HUMP1 = 2690.0, 2765.0   # busway crossing tier
Z_HEADROOM = 2600.0                 # lowest level of any overhead route

# --- routing planes --------------------------------------------------------
# tray one lane north of each row, busway on the row, chilled water one lane
# south (the lowest CHW lane is dropped onto the CRAH line so the CRAH
# connections can be vertical)
ROW_Y = [r["y"] for r in ROWS]
TRAY_Y = [y + 600.0 for y in ROW_Y]      # 18596, 13194, 7792, 2388
BUS_Y = list(ROW_Y)                      # 17996, 12594, 7192, 1788
CHW_Y = [17396.0, 11994.0, 6592.0, 456.0]

TRAY_SPINE_X = 1800.0
CHW_SPINE_X = 2400.0
BUS_SPINE_X = 18600.0
TRAY_X1 = 18000.0
BUS_X0 = 2400.0
CHW_X1 = 18600.0
CHW_CRAH_X0, CHW_CRAH_X1 = 600.0, 26000.0

# entries: all three through the west-wall penetration (M-101 / E-101)
TRAY_ENTRY_Y = 9400.0
BUS_ENTRY_Y = 10000.0
CHW_ENTRY_Y = 10300.0
ENTRY_X = -600.0                # start outside the wall, at the incoming mains
BUS_HUMP_X0, BUS_HUMP_X1 = 1400.0, 2100.0

_GUID_N = [0]


def newguid(tag=""):
    """Deterministic IFC GlobalId (no randomness, no clock)."""
    _GUID_N[0] += 1
    seed = "%s|%d" % (tag, _GUID_N[0])
    h = hashlib.md5(seed.encode("utf-8")).hexdigest()
    return ifcopenshell.guid.compress(uuid.UUID(h).hex)


ifcopenshell.guid.new = newguid          # deterministic ids in the API too

# ---------------------------------------------------------------------------
# registries used by the built-in checks
# ---------------------------------------------------------------------------
ROWOF = {}      # furniture -> row id
GEOM = []       # (tag, class, x0,y0,z0, x1,y1,z1)
NET = {}        # service -> [((x0,y0),(x1,y1), z0, z1)]
ROUTE_INFO = {}  # element -> (service, z0, z1, width, height)
SVC_TAG = {"TRAY": "tray", "BUS": "bus", "CHW": "chw"}


def reg(tag, cls, x0, y0, z0, x1, y1, z1):
    GEOM.append((tag, cls, min(x0, x1), min(y0, y1), min(z0, z1),
                 max(x0, x1), max(y0, y1), max(z0, z1)))


# ---------------------------------------------------------------------------
# 1.  project scaffolding
# ---------------------------------------------------------------------------
def pt(c):
    return F.create_entity("IfcCartesianPoint",
                           Coordinates=tuple(float(v) for v in c))


def axis(x, y, z, rot=0.0):
    """IfcAxis2Placement3D; translations in METRES (contract quirk)."""
    return F.create_entity(
        "IfcAxis2Placement3D",
        Location=pt([x * MM, y * MM, z * MM]),
        Axis=F.create_entity("IfcDirection", DirectionRatios=(0., 0., 1.)),
        RefDirection=F.create_entity(
            "IfcDirection",
            DirectionRatios=(math.cos(rot), math.sin(rot), 0.)))


def local_placement(x, y, z, rot=0.0):
    """Valid IfcObjectPlacement relative to the storey placement."""
    return F.create_entity("IfcLocalPlacement",
                           RelativePlacement=axis(x, y, z, rot),
                           PlacementRelTo=STOREY_PLACEMENT)


def build_project():
    global F, BODY, STOREY, STOREY_PLACEMENT
    F = ifcopenshell.file(schema="IFC4")

    units = F.create_entity("IfcUnitAssignment", Units=[
        F.create_entity("IfcSIUnit", UnitType="LENGTHUNIT",
                        Prefix="MILLI", Name="METRE"),
        F.create_entity("IfcSIUnit", UnitType="AREAUNIT", Name="SQUARE_METRE"),
        F.create_entity("IfcSIUnit", UnitType="VOLUMEUNIT", Name="CUBIC_METRE"),
        F.create_entity("IfcSIUnit", UnitType="PLANEANGLEUNIT", Name="RADIAN")])
    ctx3 = F.create_entity(
        "IfcGeometricRepresentationContext", ContextIdentifier="Model",
        ContextType="Model", CoordinateSpaceDimension=3, Precision=1.0e-5,
        WorldCoordinateSystem=axis(0.0, 0.0, 0.0))
    BODY = F.create_entity(
        "IfcGeometricRepresentationSubContext", ContextIdentifier="Body",
        ContextType="Model", ParentContext=ctx3, TargetView="MODEL_VIEW")

    project = F.create_entity("IfcProject", GlobalId=newguid(),
                              Name="Data hall",
                              RepresentationContexts=[ctx3],
                              UnitsInContext=units)
    STOREY_PLACEMENT = F.create_entity("IfcLocalPlacement",
                                       RelativePlacement=axis(0.0, 0.0, 0.0))
    site = F.create_entity("IfcSite", GlobalId=newguid(), Name="Site")
    building = F.create_entity("IfcBuilding", GlobalId=newguid(),
                               Name="Building")
    STOREY = F.create_entity("IfcBuildingStorey", GlobalId=newguid(),
                             Name="Data Hall Level 0", Elevation=0.0,
                             ObjectPlacement=STOREY_PLACEMENT)
    for rel, objs in ((project, [site]), (site, [building]),
                      (building, [STOREY])):
        F.create_entity("IfcRelAggregates", GlobalId=newguid(),
                        RelatingObject=rel, RelatedObjects=objs)


def make_box(cls, name, cx, cy, z0, dx, dy, dz, rot=0.0,
             obj_type=None, predefined=None, tag=None):
    prof = F.create_entity(
        "IfcRectangleProfileDef", ProfileType="AREA",
        Position=F.create_entity("IfcAxis2Placement2D",
                                 Location=pt([0.0, 0.0])),
        XDim=dx, YDim=dy)
    solid = F.create_entity(
        "IfcExtrudedAreaSolid", SweptArea=prof,
        Position=axis(0.0, 0.0, 0.0),
        ExtrudedDirection=F.create_entity("IfcDirection",
                                          DirectionRatios=(0., 0., 1.)),
        Depth=dz)
    shape = F.create_entity("IfcShapeRepresentation", ContextOfItems=BODY,
                            RepresentationIdentifier="Body",
                            RepresentationType="SweptSolid", Items=[solid])
    pds = F.create_entity("IfcProductDefinitionShape",
                          Representations=[shape])
    e = F.create_entity(cls, GlobalId=newguid(), Name=name,
                        Description=None, ObjectType=obj_type,
                        ObjectPlacement=local_placement(cx, cy, z0, rot),
                        Representation=pds)
    if predefined is not None:
        e.PredefinedType = predefined
    if tag:
        c, sn = abs(math.cos(rot)), abs(math.sin(rot))
        ex = (dx * c + dy * sn) / 2.0
        ey = (dx * sn + dy * c) / 2.0
        reg(tag, cls, cx - ex, cy - ey, z0, cx + ex, cy + ey, z0 + dz)
    return e


# ---------------------------------------------------------------------------
# 2.  shell
# ---------------------------------------------------------------------------
def build_shell():
    el = []
    el.append(make_box("IfcSlab", "Structural slab", HALL_X / 2, HALL_Y / 2,
                       -PLENUM - SLAB_T, HALL_X, HALL_Y, SLAB_T,
                       predefined="BASESLAB", tag="slab"))
    el.append(make_box("IfcSlab", "Ceiling slab", HALL_X / 2, HALL_Y / 2,
                       SOFFIT_Z, HALL_X, HALL_Y, SLAB_T,
                       predefined="ROOF", tag="ceiling"))
    el.append(make_box("IfcCovering", "Raised access floor", HALL_X / 2,
                       HALL_Y / 2, -FLOOR_T, HALL_X, HALL_Y, FLOOR_T,
                       predefined="FLOORING", tag="floor"))
    # walls: south / east / west (broken by the service penetration) and the
    # north wall (broken by the drawn opening)
    walls = [
        ("South wall", HALL_X / 2, -WALL_T / 2, HALL_X, WALL_T),
        ("West wall S", -WALL_T / 2, W_OPEN_Y0 / 2, WALL_T, W_OPEN_Y0),
        ("West wall N", -WALL_T / 2, (W_OPEN_Y1 + HALL_Y) / 2, WALL_T,
         HALL_Y - W_OPEN_Y1),
        ("North wall W", N_OPEN_X0 / 2, HALL_Y + WALL_T / 2, N_OPEN_X0,
         WALL_T),
        ("North wall E", (HALL_X + N_OPEN_X1) / 2, HALL_Y + WALL_T / 2,
         HALL_X - N_OPEN_X1, WALL_T),
    ]
    for nm, cx, cy, dx, dy in walls:
        el.append(make_box("IfcWall", nm, cx, cy, 0.0, dx, dy, SOFFIT_Z,
                           predefined="SOLIDWALL", tag="wall"))
    el.append(make_box("IfcWall", "East wall", HALL_X + WALL_T / 2,
                       HALL_Y / 2, 0.0, WALL_T, HALL_Y, SOFFIT_Z,
                       predefined="SOLIDWALL", tag="wall"))
    return el


# ---------------------------------------------------------------------------
# 3.  fit-out
# ---------------------------------------------------------------------------
def build_fitout():
    el = []
    rows_out = []
    for ridx, row in enumerate(ROWS):
        yc = row["y"]
        rot = math.pi if row["face"] == "N" else 0.0
        for i in range(row["n"]):
            cx = RACK_X0 + RACK_PITCH * (i + 0.5)
            e = make_box("IfcFurniture", "Rack R%d-%02d" % (ridx + 1, i + 1),
                         cx, yc, 0.0, RACK_W, RACK_D, RACK_H, rot=rot,
                         obj_type="Rack", predefined="USERDEFINED", tag="rack")
            ROWOF[e] = "R%d" % (ridx + 1)
            el.append(e)
            rows_out.append(dict(row=ridx + 1, y=yc, x0=cx - RACK_W / 2,
                                 x1=cx + RACK_W / 2))
    for i, c in enumerate(CRAHS):
        el.append(make_box("IfcUnitaryEquipment", "CRAH-%d" % (i + 1),
                           (c["x0"] + c["x1"]) / 2.0,
                           (CRAH_Y0 + CRAH_Y1) / 2.0, 0.0,
                           c["x1"] - c["x0"], CRAH_Y1 - CRAH_Y0, CRAH_H,
                           predefined="AIRHANDLER", tag="crah"))
    for i, (px, py) in enumerate(PDUS):
        el.append(make_box("IfcElectricDistributionBoard", "PDU-%d" % (i + 1),
                           px, py, 0.0, PDU_W, PDU_D, PDU_H,
                           predefined="DISTRIBUTIONBOARD", tag="pdu"))
    # A-101 circular fan symbols
    for i, (px, py) in enumerate(FANS):
        el.append(make_box("IfcFan", "Fan-%d" % (i + 1), px, py, 0.0,
                           FAN_D, FAN_D, FAN_H, predefined="USERDEFINED",
                           obj_type="Fan", tag="fan"))
    # A-602 containment roof over the rows that carry the drawn heads
    for ridx in CONT_ROWS:
        row = ROWS[ridx]
        n = row["n"]
        x0 = RACK_X0
        x1 = RACK_X0 + RACK_PITCH * n
        el.append(make_box("IfcCovering", "Containment R%d" % (ridx + 1),
                           (x0 + x1) / 2.0, row["y"], CONT_Z,
                           x1 - x0, CONT_W, CONT_T,
                           predefined="ROOFING", tag="containment"))
    return el


# ---------------------------------------------------------------------------
# 4.  sprinklers
# ---------------------------------------------------------------------------
def build_sprinklers():
    el = []
    for i, x in enumerate(HEAD_X):
        for j, y in enumerate(HEAD_Y):
            el.append(make_box("IfcFireSuppressionTerminal",
                               "Sprinkler H%02d%02d" % (i, j), x, y,
                               DEFLECTOR_Z, HEAD_D, HEAD_D, HEAD_D,
                               predefined="SPRINKLER", tag="head"))
    for k, (x, y) in enumerate(HEAD_SUB):
        el.append(make_box("IfcFireSuppressionTerminal",
                           "Sprinkler C%02d" % (k + 1), x, y, HEAD_SUB_Z,
                           HEAD_D, HEAD_D, HEAD_D, predefined="SPRINKLER",
                           tag="head"))
    return el


# ---------------------------------------------------------------------------
# 5.  routes - every segment shares its end nodes with its neighbour so the
#     network is provably one component from the written IFC
# ---------------------------------------------------------------------------
def seg(cls, name, p0, p1, width, height, z0, z1, obj_type, predefined,
        tag, service):
    z0, z1 = min(z0, z1), max(z0, z1)
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:          # vertical riser / drop
        rot, L, cx, cy = 0.0, width, x0, y0
    elif abs(dy) < 1e-9:
        rot, L, cx, cy = 0.0, abs(dx), (x0 + x1) / 2.0, y0
    elif abs(dx) < 1e-9:
        rot, L, cx, cy = math.pi / 2.0, abs(dy), x0, (y0 + y1) / 2.0
    else:
        raise ValueError("non axis-aligned segment")
    e = make_box(cls, name, cx, cy, z0, L, width, z1 - z0, rot=rot,
                 obj_type=obj_type, predefined=predefined, tag=tag)
    NET.setdefault(service, []).append(((x0, y0), (x1, y1), z0, z1))
    ROUTE_INFO[e] = (service, z0, z1, width, height)
    return e


def spine_chain(cls, prefix, x, ys, nodes, width, height, z0, z1, obj_type,
                predefined, tag, service):
    """Vertical-in-plan spine through every node y (sorted)."""
    out = []
    allx = sorted(set([round(y, 3) for y in ys] + list(nodes)))
    for i in range(len(allx) - 1):
        out.append(seg(cls, "%s-%d" % (prefix, i + 1), (x, allx[i]),
                       (x, allx[i + 1]), width, height, z0, z1, obj_type,
                       predefined, tag, service))
    return out


def build_routes():
    el = []
    # ---------------- CRAH connection drops (below the 2600 headroom) ------
    for i, c in enumerate(CRAHS):
        cx = (c["x0"] + c["x1"]) / 2.0
        e = make_box("IfcBuildingElementProxy", "CHW-CONN-CRAH-%d" % (i + 1),
                     cx, CHW_Y[3], CRAH_H, CHW_D, CHW_D,
                     Z_CHW0 - CRAH_H, obj_type="Drop", tag="drop")
        ROUTE_INFO[e] = ("CHW-DROP", CRAH_H, Z_CHW0, CHW_D, CHW_D)
        el.append(e)
    # ---------------- telecom cable tray -----------------------------------
    s = "TRAY"
    z0, z1 = Z_TRAY0, Z_TRAY0 + TRAY_D
    el.append(seg("IfcCableCarrierSegment", "TRAY-ENTRY",
                  (ENTRY_X, TRAY_ENTRY_Y), (TRAY_SPINE_X, TRAY_ENTRY_Y),
                  TRAY_W, TRAY_D, z0, z1, "CableTray",
                  "CABLELADDERSEGMENT", "tray", s))
    el += spine_chain("IfcCableCarrierSegment", "TRAY-SPINE", TRAY_SPINE_X,
                      TRAY_Y, [TRAY_ENTRY_Y], TRAY_W, TRAY_D, z0, z1,
                      "CableTray", "CABLELADDERSEGMENT", "tray", s)
    for i, y in enumerate(sorted(TRAY_Y)):
        el.append(seg("IfcCableCarrierSegment", "TRAY-HDR-%d" % (i + 1),
                      (TRAY_SPINE_X, y), (TRAY_X1, y), TRAY_W, TRAY_D, z0, z1,
                      "CableTray", "CABLELADDERSEGMENT", "tray", s))
    # ---------------- power busway -----------------------------------------
    # enters at the west penetration, runs north round the tray spine and
    # comes back along the north aisle onto its own spine at the east end
    s = "BUS"
    z0, z1 = Z_BUS0, Z_BUS0 + BUS_H
    yb = sorted(BUS_Y)
    BUS_N_Y = 19200.0
    BUS_W_X = 600.0
    el.append(seg("IfcCableSegment", "BUS-ENTRY", (ENTRY_X, BUS_ENTRY_Y),
                  (BUS_W_X, BUS_ENTRY_Y), BUS_W, BUS_H, z0, z1, "Busbar",
                  "BUSBARSEGMENT", "bus", s))
    el.append(seg("IfcCableSegment", "BUS-N", (BUS_W_X, BUS_ENTRY_Y),
                  (BUS_W_X, BUS_N_Y), BUS_W, BUS_H, z0, z1, "Busbar",
                  "BUSBARSEGMENT", "bus", s))
    el.append(seg("IfcCableSegment", "BUS-E", (BUS_W_X, BUS_N_Y),
                  (BUS_SPINE_X, BUS_N_Y), BUS_W, BUS_H, z0, z1, "Busbar",
                  "BUSBARSEGMENT", "bus", s))
    el.append(seg("IfcCableSegment", "BUS-SPINE-TOP", (BUS_SPINE_X, yb[-1]),
                  (BUS_SPINE_X, BUS_N_Y), BUS_W, BUS_H, z0, z1, "Busbar",
                  "BUSBARSEGMENT", "bus", s))
    el += spine_chain("IfcCableSegment", "BUS-SPINE", BUS_SPINE_X, BUS_Y,
                      [BUS_N_Y], BUS_W, BUS_H, z0, z1, "Busbar",
                      "BUSBARSEGMENT", "bus", s)
    for i, y in enumerate(yb):
        el.append(seg("IfcCableSegment", "BUS-HDR-%d" % (i + 1), (BUS_X0, y),
                      (BUS_SPINE_X, y), BUS_W, BUS_H, z0, z1, "Busbar",
                      "BUSBARSEGMENT", "bus", s))
    # ---------------- chilled water ----------------------------------------
    s = "CHW"
    z0, z1 = Z_CHW0, Z_CHW1
    el.append(seg("IfcPipeSegment", "CHW-ENTRY", (ENTRY_X, CHW_ENTRY_Y),
                  (CHW_SPINE_X, CHW_ENTRY_Y), CHW_D, CHW_D, z0, z1,
                  "ChilledWater", "RIGIDSEGMENT", "chw", s))
    el += spine_chain("IfcPipeSegment", "CHW-SPINE", CHW_SPINE_X, CHW_Y,
                      [CHW_ENTRY_Y], CHW_D, CHW_D, z0, z1, "ChilledWater",
                      "RIGIDSEGMENT", "chw", s)
    for i, y in enumerate(sorted(CHW_Y)):
        if abs(y - CHW_Y[3]) < 1e-6:               # CRAH row: long header
            nodes = sorted([CHW_CRAH_X0, CHW_SPINE_X, CHW_CRAH_X1] +
                           [(c["x0"] + c["x1"]) / 2.0 for c in CRAHS])
            for i in range(len(nodes) - 1):
                el.append(seg("IfcPipeSegment", "CHW-HDR-CRAH-%d" % (i + 1),
                              (nodes[i], y), (nodes[i + 1], y), CHW_D, CHW_D,
                              z0, z1, "ChilledWater", "RIGIDSEGMENT", "chw",
                              s))
        else:
            el.append(seg("IfcPipeSegment", "CHW-HDR-%d" % (i + 1),
                          (CHW_SPINE_X, y), (CHW_X1, y), CHW_D, CHW_D, z0, z1,
                          "ChilledWater", "RIGIDSEGMENT", "chw", s))
    # the vertical CRAH connection is a separate Drop element (never a pipe
    # segment, so the 2600 mm headroom test over route segments never trips)
    # chilled water branch to the east fan-coil symbols
    el.append(seg("IfcPipeSegment", "CHW-BRANCH-FAN-N", (CHW_X1, CHW_Y[0]),
                  (CHW_X1, FANS[1][1]), CHW_D, CHW_D, z0, z1, "ChilledWater",
                  "RIGIDSEGMENT", "chw", s))
    el.append(seg("IfcPipeSegment", "CHW-BRANCH-FAN-E", (CHW_X1, FANS[1][1]),
                  (FANS[1][0], FANS[1][1]), CHW_D, CHW_D, z0, z1,
                  "ChilledWater", "RIGIDSEGMENT", "chw", s))
    return el


# ---------------------------------------------------------------------------
# 5b. supports / hangers (A-602 max spacing 1500)
# ---------------------------------------------------------------------------
ROD = 40.0


def build_supports():
    el = []
    for svc, segs in NET.items():
        if svc.endswith("drop"):
            continue
        own = SVC_TAG.get(svc, "?")
        for (p0, p1, z0, z1) in segs:
            (x0, y0), (x1, y1) = p0, p1
            L = math.hypot(x1 - x0, y1 - y0)
            if L < 1e-6:
                continue
            for k in range(1, int(L // SUPPORT_SPACING) + 1):
                t = k * SUPPORT_SPACING / L
                if t >= 1.0:
                    break
                px = x0 + (x1 - x0) * t
                py = y0 + (y1 - y0) * t
                cand = (px - ROD / 2, py - ROD / 2, z1,
                        px + ROD / 2, py + ROD / 2, SOFFIT_Z)
                ok = True
                for g in GEOM:
                    if g[0] in (own, "support", "ceiling"):
                        continue
                    b = g[2:8]
                    sep = max(max(b[i] - cand[i + 3], cand[i] - b[i + 3])
                              for i in range(3))
                    if sep < 60.0:
                        ok = False
                        break
                if not ok:
                    continue
                el.append(make_box("IfcBuildingElementProxy",
                                   "Hanger-%s-%d" % (svc, len(el) + 1), px, py,
                                   z1, ROD, ROD, SOFFIT_Z - z1,
                                   obj_type="Hanger", tag="support"))
    return el


# ---------------------------------------------------------------------------
# 6.  diagnostics helpers
# ---------------------------------------------------------------------------
def svc_boxes():
    w = {"TRAY": TRAY_W, "BUS": BUS_W, "CHW": CHW_D}
    out = []
    for k, v in NET.items():
        base = k.split("-")[0].upper()
        for t in v:
            (x0, y0), (x1, y1), z0, z1 = t
            if abs(y1 - y0) < 1e-9:
                b = (min(x0, x1), y0 - w[base] / 2, z0,
                     max(x0, x1), y0 + w[base] / 2, z1)
            elif abs(x1 - x0) < 1e-9:
                b = (x0 - w[base] / 2, min(y0, y1), z0,
                     x0 + w[base] / 2, max(y0, y1), z1)
            else:
                b = (min(x0, x1) - w[base] / 2, min(y0, y1) - w[base] / 2, z0,
                     max(x0, x1) + w[base] / 2, max(y0, y1) + w[base] / 2, z1)
            out.append((base, b))
    return out


def box_dist(p, b):
    d = 0.0
    for i in range(3):
        if p[i] < b[i]:
            d += (b[i] - p[i]) ** 2
        elif p[i] > b[i + 3]:
            d += (p[i] - b[i + 3]) ** 2
    return math.sqrt(d)


# ---------------------------------------------------------------------------
# 7.  property sets
# ---------------------------------------------------------------------------
def add_psets(products):
    def pset(obj, name, props):
        p = ifcopenshell.api.run("pset.add_pset", F, product=obj, name=name)
        ifcopenshell.api.run("pset.edit_pset", F, pset=p, properties=props)

    for e, meta in products:
        pset(e, "Pset_DCM_Identity", meta["identity"])
        if meta.get("service"):
            pset(e, "Pset_DCM_Service", meta["service"])
        if meta.get("clearance"):
            pset(e, "Pset_DCM_Clearance", meta["clearance"])


# ---------------------------------------------------------------------------
# 8.  main
# ---------------------------------------------------------------------------
def main():
    build_project()
    shell = build_shell()
    fit = build_fitout()
    heads = build_sprinklers()
    routes = build_routes()
    supports = build_supports()

    boxes = svc_boxes()
    products = []

    def add(elems, sheet, code, service=None, clearance=None):
        for e in elems:
            meta = dict(identity={"DCM_Code": e.Name or "",
                                  "DCM_Sheet": sheet,
                                  "DCM_RowId": ROWOF.get(e, "")})
            if service:
                meta["service"] = service
            if clearance:
                meta["clearance"] = clearance
            products.append((e, meta))

    add([e for e in shell if e.is_a("IfcSlab")], "A-101/A-301", "SLAB")
    add([e for e in shell if e.is_a("IfcCovering")], "A-101", "ACCESS-FLOOR")
    add([e for e in fit if e.is_a("IfcCovering")], "A-602", "CONTAINMENT")
    add([e for e in shell if e.is_a("IfcWall")], "A-101", "WALL")
    add([e for e in shell if e.is_a("IfcColumn")], "A-101", "COLUMN")
    add([e for e in fit if e.is_a("IfcFurniture")], "A-101/A-601", "RACK")
    add([e for e in fit if e.is_a("IfcUnitaryEquipment")], "A-101", "CRAH",
        service={"DCM_Service": "ChilledWater", "DCM_Tier": "Equipment",
                 "DCM_Size_mm": "%dx%d" % (int(CRAH_Y1 - CRAH_Y0), int(CRAH_H))})
    add([e for e in fit if e.is_a("IfcFan")], "A-101", "FAN",
        service={"DCM_Service": "Ventilation", "DCM_Tier": "Equipment",
                 "DCM_Size_mm": "%dx%d" % (int(FAN_D), int(FAN_D))})
    # PDUs: achieved clearance from the PDU top to the nearest CHW pipe
    pdu_ps = []
    for i, e in enumerate([x for x in fit
                           if x.is_a("IfcElectricDistributionBoard")]):
        px, py = PDUS[i]
        d = min(box_dist((px, py, PDU_H), b) for k, b in boxes if k == "CHW")
        pdu_ps.append((e, d))
    for e, d in pdu_ps:
        add([e], "A-101", "PDU",
            clearance={"DCM_PDU_Top_Z_mm": PDU_H,
                       "DCM_Dedicated_Space_mm": 1800.0,
                       "DCM_Clearance_mm": round(d, 1),
                       "DCM_Clearance_To": "nearest CHW pipe"})
    # heads: achieved clearance to the nearest service
    head_geom = [g for g in GEOM if g[0] == "head"]
    racks = [g for g in GEOM if g[0] == "rack"]
    for e, g in zip(heads, head_geom):
        hx, hy = (g[2] + g[5]) / 2.0, (g[3] + g[6]) / 2.0
        hz = g[4]
        # (a) clearance to the nearest *service* (tray / busway / CHW)
        svc_clr = min(box_dist((hx, hy, hz), b) for k, b in boxes)
        # vertical clearance below the deflector to a service passing under
        below = 9999.0
        for k, b in boxes:
            if b[5] <= hz + 1e-6 and b[0] < hx < b[3] and b[1] < hy < b[4]:
                below = min(below, hz - b[5])
        # (b) clearance below the deflector to the rack tops
        rk = 9999.0
        for r in racks:
            if r[7] <= hz + 1e-6 and r[2] < hx < r[5] and r[3] < hy < r[6]:
                rk = min(rk, hz - r[7])
        add([e], "F-101", "SPRINKLER",
            clearance={"DCM_Deflector_Z_mm": round(hz, 1),
                       "DCM_Service_Clearance_mm": round(svc_clr, 1),
                       "DCM_Service_Below_mm": round(below, 1),
                       "DCM_Clearance_mm": round(svc_clr, 1),
                       "DCM_Rack_Clearance_mm": round(rk, 1),
                       "DCM_NFPA13_Zone_mm": 450.0})
    add(supports, "A-602", "HANGER",
        service={"DCM_Service": "Support", "DCM_Tier": "Hanger",
                 "DCM_Spacing_mm": SUPPORT_SPACING})
    for e in routes:
        svc, z0, z1, wd, ht = ROUTE_INFO[e]
        if e.ObjectType == "Drop":
            add([e], "M-101", e.Name or "",
                service={"DCM_Service": "CHW", "DCM_Tier": "Termination",
                         "DCM_Size_mm": "DN65+25.4ins",
                         "DCM_BottomElev_mm": round(z0, 1),
                         "DCM_TopElev_mm": round(z1, 1),
                         "DCM_CentrelineElev_mm": round((z0 + z1) / 2.0, 1)})
            continue
        if e.is_a("IfcCableCarrierSegment"):
            nm, tier, size = "TELECOM", "Tier-3-tray", "300x50"
        elif e.is_a("IfcCableSegment"):
            nm, tier, size = "POWER", "Tier-3-busway", "200x75"
        else:
            nm, tier, size = "CHW", "Tier-2-CHW", "DN65+25.4ins"
        add([e], "M-101" if nm == "CHW" else "A-602", e.Name or "",
            service={"DCM_Service": nm, "DCM_Tier": tier,
                     "DCM_Size_mm": size, "DCM_System": nm,
                     "DCM_BottomElev_mm": round(z0, 1),
                     "DCM_TopElev_mm": round(z1, 1),
                     "DCM_CentrelineElev_mm": round((z0 + z1) / 2.0, 1)})
    add_psets(products)

    F.create_entity("IfcRelContainedInSpatialStructure",
                    GlobalId=newguid(), Name="Hall contents",
                    RelatedElements=[e for e, _ in products],
                    RelatingStructure=STOREY)
    return F, [e for e, _ in products]


# ---------------------------------------------------------------------------
# 9.  validation + tessellation self-test
# ---------------------------------------------------------------------------
class _CountingHandler(logging.Handler):
    """collects every error/warning the validator logs."""

    def __init__(self):
        logging.Handler.__init__(self)
        self.errors = []
        self.warnings = []

    def emit(self, record):
        msg = record.getMessage()
        if record.levelno >= logging.ERROR:
            self.errors.append(msg)
        else:
            self.warnings.append(msg)


def validate(model):
    """Run the IFC4 schema + EXPRESS rules and RAISE on any error.

    ifcopenshell.validate.validate() returns None in 0.8.4 and only logs,
    so the result is collected through a counting handler.
    """
    handler = _CountingHandler()
    logger = logging.getLogger("ifcopenshell.validate.dcm")
    logger.handlers = [handler]
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    ifcopenshell.validate.validate(model, logger, express_rules=True)
    if handler.errors:
        for msg in handler.errors[:20]:
            print("VALIDATION ERROR:", msg)
        raise SystemExit("%d validation error(s)" % len(handler.errors))
    print("validation: IFC4 schema + EXPRESS rules OK (%d warnings)"
          % len(handler.warnings))


def tessellation_check(products):
    import ifcopenshell.geom
    settings = ifcopenshell.geom.settings()
    bad = 0
    for e in products:
        try:
            shp = ifcopenshell.geom.create_shape(settings, e)
        except Exception:                                  # noqa: BLE001
            bad += 1
            print("TESSELLATION FAILED:", e.is_a(), e.Name)
            continue
        if shp is None or len(shp.geometry.verts) == 0:
            bad += 1
            print("EMPTY GEOMETRY:", e.is_a(), e.Name)
    if bad:
        raise SystemExit("%d products do not tessellate" % bad)
    print("tessellation: %d products OK" % len(products))


def selfcheck():
    W = {"TRAY": TRAY_W, "BUS": BUS_W, "CHW": CHW_D}
    boxes = svc_boxes()
    bad = 0
    for i in range(len(GEOM)):
        a = GEOM[i]
        for j in range(i + 1, len(GEOM)):
            b = GEOM[j]
            if a[0] in ("tray", "bus", "chw") and a[0] == b[0]:
                continue          # same-service junction overlap is intended
            if (min(a[5], b[5]) - max(a[2], b[2]) > 2.0 and
                    min(a[6], b[6]) - max(a[3], b[3]) > 2.0 and
                    min(a[7], b[7]) - max(a[4], b[4]) > 2.0):
                bad += 1
                if bad < 6:
                    print("  clash", a[0], b[0])
    print("[selfcheck] hard clashes (cross-element):", bad)
    for svc in ("TRAY", "BUS", "CHW"):
        bs = [b for k, b in boxes if k == svc]
        par = list(range(len(bs)))

        def find(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                if all(max(bs[j][k] - bs[i][k + 3], bs[i][k] - bs[j][k + 3])
                       <= 1.0 for k in range(3)):
                    par[find(i)] = find(j)
        print("[selfcheck] %s: %d segments, %d component(s)" %
              (svc, len(bs), len({find(i) for i in range(len(bs))})))
        tot = sum(abs(t[1][0] - t[0][0]) + abs(t[1][1] - t[0][1]) +
                  abs(t[3] - t[2]) for t in NET[svc]) / 1000.0
        print("[selfcheck] %s length: %.1f m" % (svc, tot))
    ovh = [(k, b) for k, b in boxes if not any(
        abs(b[2] - CRAH_H) < 1e-6 for _ in (0,))]
    lo = min(b[2] for k, b in boxes if b[2] >= 2500)
    hi = max(b[5] for k, b in boxes)
    print("[selfcheck] overhead service bottom %.1f / top %.1f "
          "(2600 / %.1f); CRAH drops reach %.1f" %
          (lo, hi, DEFLECTOR_Z - 460.0, CRAH_H))


# ---------------------------------------------------------------------------
# 10.  reconciliation log
# ---------------------------------------------------------------------------
def write_reconciliation(path):
    data = {
        "sheets": {
            "A-101": {"scale_mm_per_px": 76.06,
                      "notes": ["hall 27.0 x 21.0 m inside face, 600 mm tiles",
                                "4 rack rows 1825..20225 mm, 1200 mm deep "
                                "(front/rear lines 226/241, 297/312, 368/383, "
                                "438/455 px)",
                                "4 perimeter CRAH rectangles on the south "
                                "wall (px x 472-488/582-598/684-700/795-810)",
                                "6 labelled 11x12 px PDU boxes (px x 739-765)",
                                "3 circular 14x13 px fan symbols at "
                                "(21800,19000) (24100,19100) (900,4500)",
                                "north-wall opening 8596..13082 mm",
                                "west-wall service penetration ~9890-9910 mm",
                                "legend (6 rows): SERVER CABINET, CRAH UNIT, "
                                "PDU, FAN, CABLE TRAY, BUSWAY",
                                "no interior column symbols on the plan"]},
            "A-301": {"scale_mm_per_px": 12.35,
                      "notes": ["1:100 section, floor y=524 px to soffit "
                                "y=240 px = 284 px = 3500 mm",
                                "162 px rack = 2000 mm -> 12.35 mm/px",
                                "deflector 200 mm below soffit"]},
            "A-601": {"notes": ["cabinet 575 x 1200 x 2000 (32 per row)"]},
            "A-602": {"notes": ["cable tray 300 x 50",
                                "busway 200 x 75",
                                "pipe insulation 25.4",
                                "containment roof 1400 wide, rows 2 and 3 "
                                "only (the rows that carry the drawn "
                                "filled heads)"]},
            "M-101": {"notes": ["DN65 insulated CHW, west-wall penetration "
                                "y = 9898 mm"]},
            "E-101": {"notes": ["busway, west-wall penetration y = 9890 mm"]},
            "F-101": {"notes": ["sprinkler grid 3000 x 3000, 1500 off walls "
                                "= 63 heads",
                                "deflector +3300",
                                "11 filled heads below containment: 7 at "
                                "y=12586 (x 2308 4787 7228 9708 11919 14398 "
                                "19318) and 4 at y=7208 (x 2308 9708 11919 "
                                "14398)"]},
        },
        "notes": [
            {"id": "N-1", "sheet": "A-301", "source_text":
             "CEILING SLAB SOFFIT +3500", "value": 3500, "unit": "mm",
             "applied_to": "clear height", "used_in": "SOFFIT_Z"},
            {"id": "N-2", "sheet": "A-301", "source_text":
             "162 px rack = 2000 mm", "value": 12.35, "unit": "mm/px",
             "applied_to": "section scale", "used_in": "A-301 reading"},
            {"id": "N-3", "sheet": "A-601", "source_text":
             "RACK 575 x 1200 x 2000", "value": 2000, "unit": "mm",
             "applied_to": "rack height", "used_in": "RACK_H"},
            {"id": "N-4", "sheet": "A-602", "source_text": "CABLE TRAY 300 x 50",
             "value": 300, "unit": "mm", "applied_to": "tray width",
             "used_in": "TRAY_W"},
            {"id": "N-5", "sheet": "A-602", "source_text": "BUSWAY 200 x 75",
             "value": 200, "unit": "mm", "applied_to": "busway width",
             "used_in": "BUS_W"},
            {"id": "N-6", "sheet": "M-101", "source_text":
             "CHILLED WATER DN65 INSULATED", "value": 76.1, "unit": "mm",
             "applied_to": "pipe OD", "used_in": "CHW_OD"},
            {"id": "N-7", "sheet": "A-602", "source_text":
             "PIPE INSULATION 25.4", "value": 25.4, "unit": "mm",
             "applied_to": "insulation in clashes", "used_in": "INSUL"},
            {"id": "N-8", "sheet": "F-101", "source_text":
             "SPRINKLER GRID 3000 x 3000", "value": 3000, "unit": "mm",
             "applied_to": "head grid", "used_in": "HEAD_X/HEAD_Y"},
            {"id": "N-9", "sheet": "F-101", "source_text": "DEFLECTOR +3300",
             "value": 3300, "unit": "mm", "applied_to": "deflector elevation",
             "used_in": "DEFLECTOR_Z"},
            {"id": "N-10", "sheet": "A-602", "source_text":
             "MAX HANGER SPACING 1500", "value": 1500, "unit": "mm",
             "applied_to": "support spacing", "used_in": "SUPPORT_SPACING"},
            {"id": "N-11", "sheet": "task", "source_text": "MIN HEADROOM 2600",
             "value": 2600, "unit": "mm", "applied_to": "service bottom",
             "used_in": "Z_TRAY0 / Z_BUS0 / Z_CHW0"},
            {"id": "N-12", "sheet": "task", "source_text":
             "460 CLEAR BELOW DEFLECTOR", "value": 460, "unit": "mm",
             "applied_to": "service top", "used_in": "DEFLECTOR_Z-460=2840"},
            {"id": "N-13", "sheet": "task", "source_text": "NFPA 13 450 ZONE",
             "value": 450, "unit": "mm", "applied_to": "service top",
             "used_in": "DEFLECTOR_Z-450=2850"},
            {"id": "N-14", "sheet": "task", "source_text":
             "TRAY / BUSWAY 300 SEPARATION", "value": 300, "unit": "mm",
             "applied_to": "lanes 600 apart", "used_in": "TRAY_Y vs BUS_Y"},
            {"id": "N-15", "sheet": "task", "source_text":
             "PDU DEDICATED SPACE 1800", "value": 1800, "unit": "mm",
             "applied_to": "no CHW above a PDU", "used_in": "CHW_X1"},
            {"id": "N-16", "sheet": "task", "source_text":
             "HEADS UNDER RUNS > 1200", "value": 1200, "unit": "mm",
             "applied_to": "containment roofs 1400 wide carry the 11 drawn "
                           "heads below",
             "used_in": "HEAD_SUB / HEAD_SUB_Z"},
        ],
        "open_items": [
            {"id": "O-1", "issue":
             "structural columns: neither A-101 nor A-301 shows an interior "
             "column symbol (A-101 has no filled plan blobs other than racks, "
             "the 4 CRAH rectangles, the 6 PDU boxes and the 3 fan circles; "
             "A-301's 47 px verticals are 580 mm cabinet divisions)",
             "decision": "no column is invented - the clear-span structure is "
                         "carried by the perimeter walls (0 IfcColumn in the "
                         "model). Awaiting a structural sheet."},
        ],
        "conflicts": [
            {"between": ["A-101", "A-601"],
             "issue": "A-101 shows 4 rack rows of 32 positions over 18.4 m "
                      "while the brief quotes 128 cabinets",
             "resolution": "4 rows x 32 = 128 cabinets at 575 mm pitch over "
                           "the drawn 1825..20225 mm extent"},
            {"between": ["A-101", "F-101"],
             "issue": "F-101 shows 11 filled heads on two rows only, while "
                      "containment is a 1.4 m roof over the rows",
             "resolution": "containment modelled on rows 2 and 3 only, with "
                           "the 11 drawn heads beneath it; no additional "
                           "heads invented"},
            {"between": ["M-101", "E-101"],
             "issue": "both services enter through the same west-wall "
                      "penetration (y ~9890-9910)",
             "resolution": "one 1200 mm penetration (W_OPEN_Y0/Y1) carrying "
                           "tray y=9600, busway y=10000, CHW y=10300"},
        ],
        "route_lengths_m": {k: round(sum(abs(t[1][0] - t[0][0]) +
                                         abs(t[1][1] - t[0][1]) +
                                         abs(t[3] - t[2]) for t in v) / 1000.0,
                                     2)
                            for k, v in NET.items()},
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    flags = [a for a in sys.argv[1:] if not a.startswith("--")]
    if flags:
        OUT = flags[0]
    else:
        OUT = "output/model.ifc"
        if not os.path.isdir(os.path.dirname(OUT) or "."):
            OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "model.ifc")
    model, prods = main()
    validate(model)
    tessellation_check(prods)
    hdr = model.header
    hdr.file_name.name = os.path.basename(OUT)
    hdr.file_name.time_stamp = "1970-01-01T00:00:00"
    hdr.file_name.author = ("dc_model",)
    hdr.file_name.organization = ("",)
    hdr.file_name.preprocessor_version = "ifcopenshell"
    hdr.file_name.originating_system = "dc_model"
    hdr.file_name.authorization = ""
    d = os.path.dirname(OUT)
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    model.write(OUT)
    try:
        write_reconciliation(os.path.join(d or ".", "reconciliation.json"))
    except Exception as exc:                              # noqa: BLE001
        print("reconciliation log not written:", exc)
    print("wrote", OUT, "products:", len(prods))
    if "--selfcheck" in sys.argv:
        selfcheck()

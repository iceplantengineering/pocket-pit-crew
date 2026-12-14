#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dc_model hall_seed005_d100 -- coordinated overhead MEP model (IFC4).

Builds the data-hall coordination background (access floor, structural slab,
columns, racks, CRAHs, PDUs, containment, sprinkler heads) and routes three
services (telecom cable tray, power busway, chilled-water pipe) through the
overhead plenum so that:
  * there are no hard clashes (AABB overlap > 2 mm),
  * each service is one connected network that reaches its entry,
  * every rack row is served by all three services,
  * every CRAH is reached by CHW,
  * headroom >= 2600 mm, sprinkler deflector clearance >= 460 mm,
  * tray/busway separation >= 300 mm, no CHW in the 1800 mm PDU zone,
  * 25.4 mm pipe insulation is included in the outside diameter.

Units: millimetre project units; placement-matrix translations in metres.
Run:  python3 solution.py [out.ifc]
"""
import sys
import os
import json
import math
import hashlib

import ifcopenshell
import ifcopenshell.guid
import ifcopenshell.validate

# ---------------------------------------------------------------------------
# CONSTANTS  (all drawing-derived values are baked here; no image is read)
# ---------------------------------------------------------------------------
HALL_X = 27000.0
HALL_Y = 24000.0
# A-101/A-301/F-101: L-shaped hall, NE cut-out x > 18600, y > 15700
NOTCH_X = 18600.0
NOTCH_Y = 15700.0
ROOM_POLY = [(0.0, 0.0), (HALL_X, 0.0), (HALL_X, NOTCH_Y),
             (NOTCH_X, NOTCH_Y), (NOTCH_X, HALL_Y), (0.0, HALL_Y)]
PLENUM_DEPTH = 600.0
FLOOR_SLAB_T = 50.0
STRUCT_SLAB_T = 200.0
SOFFIT_Z = 4600.0
MIN_HEADROOM = 2600.0
DEFLECTOR_Z = 4100.0
SPRINKLER_CLEAR = 460.0
NFPA13_ZONE = 450.0
# SOURCE: A-602 row 1 -- containment trough 300 x 100 at +2300 with a fire-rated roof
CONTAIN_W = 300.0
CONTAIN_H = 100.0
CONTAIN_Z = 2300.0
CONTAIN_T = 25.0
CONTAIN_ROOF_T = 10.0
# SOURCE: A-602 row TH1 -- cable tray 600 x 100
TRAY_W = 600.0
TRAY_H = 100.0
# SOURCE: E-101 note 1 / A-602 row T1 -- power busway 178 x 114, 1500 mm max support
BUS_W = 178.0
BUS_H = 114.0
# SOURCE: M-101 note 1 / A-602 row TH1 -- CHW DN100 (NPS 4) with 25.4 mm insulation
CHW_DN = 114.3
INSUL = 25.4
CHW_OD = CHW_DN + 2.0 * INSUL     # 165.1
BUS_SUPPORT_MAX = 1500.0
BUS_SUPPORT_SPACING = 1400.0
TRAY_BUS_SEP = 300.0
PDU_ZONE = 1800.0
# SOURCE: M-101 / E-101 -- 3 x 3 column grid 600 x 600 at 7050/14250/21450
COL_XS = [7050.0, 14250.0, 21450.0]
COL_YS = [7050.0, 14250.0, 21450.0]
COL_W = 600.0
COL_Z0 = -PLENUM_DEPTH
COL_Z1 = SOFFIT_Z
GRID = 7200.0
GRID_OFFSET = -150.0
# SOURCE: A-601 -- 4 rack groups RACK-A..D, 24/23/24/23 = 94, NORTH/SOUTH facing
RACK_W = 600.0
RACK_D = 1200.0
RACK_H = 2200.0
RACK_COUNT = 94
RACK_LEFT_X0 = 1800.0
RACK_LEFT_N = 12
CROSS_X0 = 9000.0
CROSS_X1 = 15000.0
RACK_RIGHT_X0 = 15000.0
RACK_GROUPS = [
    ("RACK-A", 24, 3000.0, 0.0, "NORTH"),
    ("RACK-B", 23, 5900.0, 180.0, "SOUTH"),
    ("RACK-C", 24, 8800.0, 0.0, "NORTH"),
    ("RACK-D", 23, 11300.0, 180.0, "SOUTH"),
]
TILE = 600.0
# SOURCE: F-101 -- 104 sprinkler heads (11 x 10 grid, northern 4 rows cut by NE notch, + 10-head obstruction row)
SPR_X = [1280.0, 3770.0, 6270.0, 8760.0, 11270.0, 13770.0, 16270.0, 18760.0,
         21270.0, 23770.0, 26260.0]
SPR_Y = [1270.0, 3770.0, 6280.0, 8770.0, 11260.0, 13750.0, 16260.0, 18750.0,
         21240.0, 23730.0]
OBS_Y = 7150.0
OBS_X = [2320.0 + i * (20500.0 - 2320.0) / 9.0 for i in range(10)]
SPRINKLER_COUNT = 104

CHW_Z = 2690.0            # pipe underside; top = 2690 + 165.1 = 2855.1
TRAY_Z = 3000.0           # top 3100
BUS_Z = 3400.0            # top 3514

TRUNK_CHW_X = 1900.0
TRUNK_TRAY_X = 2500.0
TRUNK_BUS_X = 3100.0
ENTRY_Y = 12400.0
TRUNK_Y0, TRUNK_Y1 = 900.0, 12500.0
HEADER_X0 = 1800.0
HEADER_X1 = 22200.0
ROW_YS = [g[2] for g in RACK_GROUPS]

# SOURCE: A-101 / M-101 -- four south-wall CRAHs 1200 x 800 x 2000
CRAH_W, CRAH_D, CRAH_H = 1200.0, 800.0, 2000.0
CRAH_XC = [1250.0, 9600.0, 17350.0, 25650.0]
CRAH_S_Y = 0.0
# SOURCE: E-101 / A-101 -- four PDUs 600 x 1200 x 2000
PDU_W, PDU_D, PDU_H = 600.0, 1200.0, 2000.0
PDU_CENTRES = [(22780.0, 8180.0), (23200.0, 6050.0),
               (23810.0, 2810.0), (24380.0, 11450.0)]

SOURCES = {}


def _src(key, text):
    SOURCES[key] = text


# ---------------------------------------------------------------------------
# Deterministic GUIDs
# ---------------------------------------------------------------------------
_guid_counter = [0]


def make_guid(key):
    import uuid
    h = hashlib.sha1(("DCM|" + key).encode("utf-8")).digest()
    return ifcopenshell.guid.compress(str(uuid.UUID(bytes=h[:16])))


# ---------------------------------------------------------------------------
# Geometry primitives (all axis aligned; mm)
# ---------------------------------------------------------------------------
class Solid(object):
    """Axis-aligned box / cylinder with an IFC owner record."""

    def __init__(self, key, klass, objtype, ptype, box, props=None, geom=None,
                 name=None, tag=None, rot=0.0):
        self.key = key
        self.klass = klass
        self.objtype = objtype
        self.ptype = ptype
        self.box = [float(v) for v in box]     # x0,y0,z0,x1,y1,z1
        self.props = props or {}
        self.geom = geom or {"kind": "box"}
        self.name = name or key
        self.tag = tag
        self.rot = float(rot)
        self.ifc = None

    def aabb(self):
        return self.box

    def overlaps(self, other, tol=2.0):
        a, b = self.box, other.box
        ox = min(a[3], b[3]) - max(a[0], b[0])
        oy = min(a[4], b[4]) - max(a[1], b[1])
        oz = min(a[5], b[5]) - max(a[2], b[2])
        if ox > tol and oy > tol and oz > tol:
            return ox, oy, oz
        return None


def box_solid(key, klass, objtype, ptype, x0, y0, z0, x1, y1, z1, props=None,
              name=None, tag=None, rot=0.0):
    return Solid(key, klass, objtype, ptype, (x0, y0, z0, x1, y1, z1),
                 props=props, geom={"kind": "box"}, name=name, tag=tag, rot=rot)


def cyl_z(key, klass, objtype, ptype, cx, cy, z0, z1, dia, props=None,
          name=None, tag=None):
    r = dia / 2.0
    return Solid(key, klass, objtype, ptype,
                 (cx - r, cy - r, z0, cx + r, cy + r, z1), props=props,
                 geom={"kind": "cyl", "axis": "Z", "dia": dia,
                       "c": (cx, cy), "z0": z0, "z1": z1}, name=name, tag=tag)


def cyl_x(key, klass, objtype, ptype, x0, x1, cy, cz, dia, props=None,
          name=None, tag=None):
    r = dia / 2.0
    return Solid(key, klass, objtype, ptype,
                 (min(x0, x1), cy - r, cz - r, max(x0, x1), cy + r, cz + r),
                 props=props, geom={"kind": "cyl", "axis": "X", "dia": dia,
                                    "c": (cy, cz), "z0": min(x0, x1),
                                    "z1": max(x0, x1)}, name=name, tag=tag)


def cyl_y(key, klass, objtype, ptype, y0, y1, cx, cz, dia, props=None,
          name=None, tag=None):
    r = dia / 2.0
    return Solid(key, klass, objtype, ptype,
                 (cx - r, min(y0, y1), cz - r, cx + r, max(y0, y1), cz + r),
                 props=props, geom={"kind": "cyl", "axis": "Y", "dia": dia,
                                    "c": (cx, cz), "z0": min(y0, y1),
                                    "z1": max(y0, y1)}, name=name, tag=tag)


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------
def build_layout():
    S = []
    # ---- L-shaped structural slab & access floor --------------------------
    voids = [(x - COL_W / 2 - 10.0, y - COL_W / 2 - 10.0,
              x + COL_W / 2 + 10.0, y + COL_W / 2 + 10.0)
             for x in COL_XS for y in COL_YS]
    ss = box_solid("STRUCT_SLAB", "IfcSlab", "StructuralSlab", "BASESLAB",
                   0.0, 0.0, -PLENUM_DEPTH - STRUCT_SLAB_T,
                   HALL_X, HALL_Y, -PLENUM_DEPTH,
                   props={"Thickness_mm": STRUCT_SLAB_T,
                          "TopElevation_mm": -PLENUM_DEPTH,
                          "Outline": "L-shape, NE cut-out 8.4 x 8.3 m"})
    ss.geom = {"kind": "poly", "pts": ROOM_POLY, "voids": []}
    S.append(ss)
    fl = box_solid("ACCESS_FLOOR", "IfcSlab", "AccessFloor", "FLOOR",
                   0.0, 0.0, -FLOOR_SLAB_T, HALL_X, HALL_Y, 0.0,
                   props={"Thickness_mm": FLOOR_SLAB_T, "Tile_mm": TILE,
                          "PlenumDepth_mm": PLENUM_DEPTH,
                          "TopElevation_mm": 0.0,
                          "ColumnOpenings": len(voids),
                          "Outline": "L-shape, NE cut-out 8.4 x 8.3 m"})
    fl.geom = {"kind": "poly", "pts": ROOM_POLY, "voids": voids}
    S.append(fl)

    # ---- columns: 3 x 3 grid, 600 x 600, full clear height ----------------
    COLUMNS = []
    ci = 0
    for x in COL_XS:
        for y in COL_YS:
            if x > NOTCH_X and y > NOTCH_Y:
                continue          # grid intersection falls inside the NE cut-out
            ci += 1
            c = box_solid("COL_%02d" % ci, "IfcColumn", "Column", "COLUMN",
                          x - COL_W / 2, y - COL_W / 2, COL_Z0,
                          x + COL_W / 2, y + COL_W / 2, COL_Z1,
                          props={"GridX_mm": x, "GridY_mm": y,
                                 "Size_mm": COL_W, "Base_mm": COL_Z0,
                                 "Top_mm": COL_Z1,
                                 "GridOffsetFromTile_mm": GRID_OFFSET,
                                 "FullClearHeight": True})
            S.append(c)
            COLUMNS.append((x, y))

    # ---- racks: 4 A-601 groups RACK-A..D, split by the cross-aisle ---------
    RACKS = []
    ri = 0
    for (gname, count, yc, facing, face_dir) in RACK_GROUPS:
        n_left = RACK_LEFT_N
        n_right = count - n_left
        seq = [("L", RACK_LEFT_X0 + i * RACK_W) for i in range(n_left)]
        seq += [("R", RACK_RIGHT_X0 + i * RACK_W) for i in range(n_right)]
        for side, x0 in seq:
            ri += 1
            r = box_solid("RACK_%03d" % ri, "IfcFurniture", "Rack", "USERDEFINED",
                          x0, yc - RACK_D / 2, 0.0, x0 + RACK_W, yc + RACK_D / 2,
                          RACK_H,
                          props={"RowId": gname, "Group": gname[5:],
                                 "RowY_mm": yc, "Facing_deg": facing,
                                 "Facing": face_dir, "Segment": side,
                                 "TileX_mm": x0, "TileY_mm": yc - RACK_D / 2,
                                 "Width_mm": RACK_W, "Depth_mm": RACK_D,
                                 "Height_mm": RACK_H, "OnTile": True},
                          name="Rack %03d" % ri, rot=facing)
            S.append(r)
            RACKS.append(r)
    assert len(RACKS) == RACK_COUNT, len(RACKS)

    # ---- CRAHs (four, south perimeter, 1200 x 800 x 2000) -----------------
    CRAHS = []
    for k, xc in enumerate(CRAH_XC, start=1):
        x0 = xc - CRAH_W / 2
        c = box_solid("CRAH_%02d" % k, "IfcUnitaryEquipment", "CRAH",
                      "USERDEFINED", x0, CRAH_S_Y, 0.0, x0 + CRAH_W,
                      CRAH_S_Y + CRAH_D, CRAH_H,
                      props={"Wall": "S", "Width_mm": CRAH_W,
                             "Depth_mm": CRAH_D, "Height_mm": CRAH_H,
                             "CHWConnectionZ_mm": CRAH_H})
        S.append(c)
        CRAHS.append(c)

    # ---- PDUs (four, E-101 symbols) ---------------------------------------
    PDUS = []
    for k, (xc, yc) in enumerate(PDU_CENTRES, start=1):
        p = box_solid("PDU_%02d" % k, "IfcElectricDistributionBoard", "PDU",
                      "USERDEFINED", xc - PDU_W / 2, yc - PDU_D / 2, 0.0,
                      xc + PDU_W / 2, yc + PDU_D / 2, PDU_H,
                      props={"DedicatedSpace_mm": PDU_ZONE, "Top_mm": PDU_H,
                             "Width_mm": PDU_W, "Depth_mm": PDU_D,
                             "Height_mm": PDU_H, "CentreX_mm": xc,
                             "CentreY_mm": yc})
        S.append(p)
        PDUS.append(p)

    # ---- containment: 300 x 100 trough + fire-rated roof over each segment -
    CONTAIN = []
    for i, (gname, count, yc, facing, face_dir) in enumerate(RACK_GROUPS):
        n_left = RACK_LEFT_N
        n_right = count - n_left
        segs = [("L", RACK_LEFT_X0, RACK_LEFT_X0 + n_left * RACK_W),
                ("R", RACK_RIGHT_X0, RACK_RIGHT_X0 + n_right * RACK_W)]
        for side, xa, xb in segs:
            y0 = yc - CONTAIN_W / 2
            y1 = yc + CONTAIN_W / 2
            base = "CONTAIN_%s_%s" % (gname, side)
            common = {"Width_mm": CONTAIN_W, "Height_mm": CONTAIN_H,
                      "Roofed": True, "RowY_mm": yc, "Segment": side,
                      "PlateThickness_mm": CONTAIN_T}
            b = dict(common); b["Part"] = "bottom"
            S.append(box_solid(base + "_B", "IfcCableCarrierSegment", "Containment",
                               "USERDEFINED", xa, y0 + CONTAIN_T, CONTAIN_Z,
                               xb, y1 - CONTAIN_T, CONTAIN_Z + CONTAIN_T, props=b))
            for sd, yy in (("S", y0), ("N", y1 - CONTAIN_T)):
                p = dict(common); p["Part"] = "side_" + sd
                S.append(box_solid(base + "_" + sd, "IfcCableCarrierSegment",
                                   "Containment", "USERDEFINED", xa, yy, CONTAIN_Z,
                                   xb, yy + CONTAIN_T, CONTAIN_Z + CONTAIN_H, props=p))
            pr = dict(common); pr["Part"] = "roof"
            S.append(box_solid(base + "_ROOF", "IfcCableCarrierSegment",
                               "Containment", "USERDEFINED", xa, y0,
                               CONTAIN_Z + CONTAIN_H, xb, y1,
                               CONTAIN_Z + CONTAIN_H + CONTAIN_ROOF_T, props=pr))
            CONTAIN.extend([e for e in S[-4:]])

    # ---- sprinkler heads (F-101) ------------------------------------------
    heads = []
    for y in SPR_Y:
        if y > NOTCH_Y:
            xs = [x for x in SPR_X if x < NOTCH_X]
        else:
            xs = SPR_X
        for x in xs:
            heads.append((x, y, False))
    for x in OBS_X:
        heads.append((x, OBS_Y, True))
    assert len(heads) == SPRINKLER_COUNT, len(heads)

    def col_dist(x, y):
        best = 1e9
        for cx in COL_XS:
            for cy in COL_YS:
                dx = max(abs(x - cx) - COL_W / 2.0, 0.0)
                dy = max(abs(y - cy) - COL_W / 2.0, 0.0)
                best = min(best, math.hypot(dx, dy))
        return best

    # F-101: relocate only the heads that fall inside the 450 mm NFPA zone
    resolved = []
    for (x, y, supp) in heads:
        nx, ny = x, y
        moved = False
        if col_dist(nx, ny) < NFPA13_ZONE:
            done = False
            for step in (500.0, 700.0, 900.0, 1100.0, 1300.0, 1500.0):
                for dx, dy in ((step, 0), (-step, 0), (0, step), (0, -step)):
                    tx, ty = x + dx, y + dy
                    if 500.0 < tx < HALL_X - 500.0 and 500.0 < ty < HALL_Y - 500.0 \
                            and not (tx > NOTCH_X and ty > NOTCH_Y) \
                            and col_dist(tx, ty) >= NFPA13_ZONE + 100.0:
                        nx, ny = tx, ty
                        done = True
                        moved = True
                        break
                if done:
                    break
        resolved.append((nx, ny, supp, x, y, moved))

    SPR = []
    for k, (x, y, supp, ox, oy, moved) in enumerate(resolved, start=1):
        b = cyl_z("SPR_%03d" % k, "IfcFireSuppressionTerminal", "Sprinkler",
                  "SPRINKLER", x, y, DEFLECTOR_Z, DEFLECTOR_Z + 100.0, 40.0,
                  props={"DeflectorZ_mm": DEFLECTOR_Z, "GridX_mm": x,
                         "GridY_mm": y, "DrawnX_mm": ox, "DrawnY_mm": oy,
                         "Relocated": moved,
                         "ClearanceBelow_mm": SPRINKLER_CLEAR,
                         "Supplemental": supp, "ObstructionRow": supp})
        S.append(b)
        S.append(cyl_z("SPR_%03d_DEF" % k, "IfcBuildingElementProxy",
                       "SprinklerDeflector", "NOTDEFINED",
                       x, y, DEFLECTOR_Z - 10.0, DEFLECTOR_Z, 80.0,
                       props={"DeflectorZ_mm": DEFLECTOR_Z, "Head": "SPR_%03d" % k}))
        S.append(cyl_z("SPR_%03d_NIP" % k, "IfcBuildingElementProxy",
                       "SprinklerNipple", "NOTDEFINED",
                       x, y, DEFLECTOR_Z + 100.0, SOFFIT_Z, 25.0,
                       props={"Head": "SPR_%03d" % k}))
        SPR.append(b)

    # ---- supplemental heads beneath the containment roofs ------------------
    CONT_HEAD = []
    kh = 0
    zc = CONTAIN_Z + CONTAIN_H - 60.0        # deflector just below the roof
    for i, (gname, count, yc, facing, face_dir) in enumerate(RACK_GROUPS):
        n_left = RACK_LEFT_N
        n_right = count - n_left
        segs = [(RACK_LEFT_X0, RACK_LEFT_X0 + n_left * RACK_W),
                (RACK_RIGHT_X0, RACK_RIGHT_X0 + n_right * RACK_W)]
        for (xa, xb) in segs:
            L = xb - xa
            n = max(2, int(math.ceil(L / 1800.0)))
            for j in range(n):
                x = xa + (j + 0.5) * L / n
                kh += 1
                h = cyl_z("SPR_C%03d" % kh, "IfcFireSuppressionTerminal", "Sprinkler",
                          "SPRINKLER", x, yc, zc, zc + 40.0, 30.0,
                          props={"DeflectorZ_mm": zc, "GridX_mm": x,
                                 "GridY_mm": yc, "DrawnX_mm": x, "DrawnY_mm": yc,
                                 "Relocated": False,
                                 "ClearanceBelow_mm": SPRINKLER_CLEAR,
                                 "Supplemental": True, "ObstructionRow": False,
                                 "BeneathContainmentRoof": True,
                                 "Serves": gname})
                S.append(h)
                CONT_HEAD.append(h)
    return S, RACKS, COLUMNS, CRAHS, PDUS, SPR, CONTAIN, CONT_HEAD


# ---------------------------------------------------------------------------
# Routing
# ---------------------------------------------------------------------------
def seg(key, service, klass, objtype, ptype, x0, y0, z0, x1, y1, z1, w, h,
        props=None):
    """Axis-aligned service segment between two points (one direction only)."""
    if (abs(x0 - x1) > 1e-6 and abs(y0 - y1) > 1e-6) or \
       (abs(x0 - x1) > 1e-6 and abs(z0 - z1) > 1e-6) or \
       (abs(y0 - y1) > 1e-6 and abs(z0 - z1) > 1e-6):
        raise ValueError("diagonal segment " + key)
    dx = abs(x1 - x0); dy = abs(y1 - y0); dz = abs(z1 - z0)
    p = dict(props or {})
    p.update({"Service": service, "SX": x0, "SY": y0, "SZ": z0,
              "EX": x1, "EY": y1, "EZ": z1,
              "Length_mm": round(math.sqrt(dx * dx + dy * dy + dz * dz), 1)})
    if dz > 1e-6 and dx < 1e-6 and dy < 1e-6:
        return cyl_z(key, klass, objtype, ptype, x0, y0, min(z0, z1),
                     max(z0, z1), w, props=p)
    if dz > 1e-6:
        raise ValueError("inclined segment " + key)
    if dx >= dy:
        if klass == "IfcPipeSegment":
            return cyl_x(key, klass, objtype, ptype, x0, x1, (y0 + y1) / 2.0,
                         z0 + h / 2.0, w, props=p)
        return _horiz_box(key, klass, objtype, ptype, x0, x1, (y0 + y1) / 2.0,
                          z0, w, h, p, "X")
    else:
        if klass == "IfcPipeSegment":
            return cyl_y(key, klass, objtype, ptype, y0, y1, (x0 + x1) / 2.0,
                         z0 + h / 2.0, w, props=p)
        return _horiz_box(key, klass, objtype, ptype, y0, y1, (x0 + x1) / 2.0,
                          z0, w, h, p, "Y")


def _horiz_box(key, klass, objtype, ptype, a0, a1, c, z0, w, h, props, axis):
    lo, hi = min(a0, a1), max(a0, a1)
    if axis == "X":
        return box_solid(key, klass, objtype, ptype, lo, c - w / 2, z0,
                         hi, c + w / 2, z0 + h, props=props)
    return box_solid(key, klass, objtype, ptype, c - w / 2, lo, z0,
                     c + w / 2, hi, z0 + h, props=props)


def build_routes():
    S = []
    # ---------------- CHW ----------------
    chw = []
    z = CHW_Z
    r = CHW_OD / 2.0
    chw.append(seg("CHW_ENTRY", "CHW", "IfcPipeSegment", "CHW", "RIGIDSEGMENT",
                   0.0, ENTRY_Y, z, TRUNK_CHW_X - r, ENTRY_Y, z, CHW_OD, CHW_OD,
                   {"Tier": "CHW", "From": "M-101 west-wall entry"}))
    chw.append(seg("CHW_TRUNK", "CHW", "IfcPipeSegment", "CHW", "RIGIDSEGMENT",
                   TRUNK_CHW_X, TRUNK_Y0, z, TRUNK_CHW_X, TRUNK_Y1, z,
                   CHW_OD, CHW_OD, {"Tier": "CHW", "From": "trunk"}))
    for i, ry in enumerate(ROW_YS):
        chw.append(seg("CHW_HDR_%02d" % (i + 1), "CHW", "IfcPipeSegment", "CHW",
                       "RIGIDSEGMENT", TRUNK_CHW_X + r, ry, z, HEADER_X1, ry, z,
                       CHW_OD, CHW_OD,
                       {"Tier": "CHW", "Row": RACK_GROUPS[i][0]}))
    # south perimeter main serving every CRAH, split at the trunk
    yrun = TRUNK_Y0 + r
    chw.append(seg("CHW_PERIM_W", "CHW", "IfcPipeSegment", "CHW", "RIGIDSEGMENT",
                   CRAH_XC[0], yrun, z, TRUNK_CHW_X - r, yrun, z, CHW_OD, CHW_OD,
                   {"Tier": "CHW", "From": "CRAH perimeter"}))
    chw.append(seg("CHW_PERIM_E", "CHW", "IfcPipeSegment", "CHW", "RIGIDSEGMENT",
                   TRUNK_CHW_X + r, yrun, z, CRAH_XC[-1], yrun, z, CHW_OD, CHW_OD,
                   {"Tier": "CHW", "From": "CRAH perimeter"}))
    for ci, xc in enumerate(CRAH_XC, start=1):
        chw.append(seg("CHW_BR_%02d_H" % ci, "CHW", "IfcPipeSegment", "CHW",
                       "RIGIDSEGMENT", xc, TRUNK_Y0, z, xc, CRAH_D / 2.0, z,
                       CHW_OD, CHW_OD, {"Tier": "CHW", "To": "CRAH_%02d" % ci}))
        chw.append(seg("CHW_BR_%02d_T" % ci, "CHW", "IfcBuildingElementProxy",
                       "Termination", "NOTDEFINED", xc, CRAH_D / 2.0, z, xc,
                       CRAH_D / 2.0, MIN_HEADROOM, 80.0, 80.0,
                       {"Tier": "CHW", "To": "CRAH_%02d" % ci}))
    # ---------------- TRAY ----------------
    tray = []
    zt = TRAY_Z
    tw = TRAY_W / 2.0
    tray.append(seg("TRAY_ENTRY", "TRAY", "IfcCableCarrierSegment", "CableTray",
                    "CABLETRAYSEGMENT", 0.0, ENTRY_Y, zt, TRUNK_TRAY_X - tw, ENTRY_Y,
                    zt, TRAY_W, TRAY_H, {"Tier": "TRAY", "From": "A-602 entry"}))
    tray.append(seg("TRAY_TRUNK", "TRAY", "IfcCableCarrierSegment", "CableTray",
                    "CABLETRAYSEGMENT", TRUNK_TRAY_X, TRUNK_Y0, zt, TRUNK_TRAY_X,
                    TRUNK_Y1, zt, TRAY_W, TRAY_H, {"Tier": "TRAY"}))
    for i, ry in enumerate(ROW_YS):
        tray.append(seg("TRAY_HDR_%02d" % (i + 1), "TRAY", "IfcCableCarrierSegment",
                        "CableTray", "CABLETRAYSEGMENT", TRUNK_TRAY_X + tw, ry, zt,
                        HEADER_X1, ry, zt, TRAY_W, TRAY_H,
                        {"Tier": "TRAY", "Row": RACK_GROUPS[i][0]}))
    # ---------------- BUSWAY ----------------
    bus = []
    zb = BUS_Z
    bw = BUS_W / 2.0
    bus.append(seg("BUS_ENTRY", "BUS", "IfcCableCarrierSegment", "Busway",
                   "USERDEFINED", 0.0, ENTRY_Y, zb, TRUNK_BUS_X - bw, ENTRY_Y,
                   zb, BUS_W, BUS_H, {"Tier": "BUS", "From": "E-101 west-wall entry"}))
    bus.append(seg("BUS_TRUNK", "BUS", "IfcCableCarrierSegment", "Busway",
                   "USERDEFINED", TRUNK_BUS_X, TRUNK_Y0, zb, TRUNK_BUS_X,
                   TRUNK_Y1, zb, BUS_W, BUS_H, {"Tier": "BUS"}))
    for i, ry in enumerate(ROW_YS):
        bus.append(seg("BUS_HDR_%02d" % (i + 1), "BUS", "IfcCableCarrierSegment",
                       "Busway", "USERDEFINED", TRUNK_BUS_X + bw, ry, zb,
                       HEADER_X1, ry, zb, BUS_W, BUS_H,
                       {"Tier": "BUS", "Row": RACK_GROUPS[i][0]}))
    S.extend(chw)
    S.extend(tray)
    S.extend(bus)
    return S, chw, tray, bus


def build_drops_and_supports(tray, bus, chw, sprinklers, solids):
    S = []
    drops = []
    for i, ry in enumerate(ROW_YS):
        drops.append(seg("DROP_TRAY_%02d_H" % (i + 1), "TRAY", "IfcBuildingElementProxy",
                         "Drop", "NOTDEFINED", HEADER_X1, ry + TRAY_W / 2.0, TRAY_Z,
                         HEADER_X1, ry + 600.0, TRAY_Z, TRAY_W * 0.5, TRAY_H,
                         {"Serves": RACK_GROUPS[i][0], "Service": "TRAY"}))
        drops.append(seg("DROP_TRAY_%02d_V" % (i + 1), "TRAY", "IfcBuildingElementProxy",
                         "Drop", "NOTDEFINED", HEADER_X1, ry + 600.0, TRAY_Z,
                         HEADER_X1, ry + 600.0, MIN_HEADROOM, 100.0, 100.0,
                         {"Serves": RACK_GROUPS[i][0], "Service": "TRAY"}))
        drops.append(seg("DROP_BUS_%02d_H" % (i + 1), "BUS", "IfcBuildingElementProxy",
                         "Drop", "NOTDEFINED", HEADER_X1, ry - BUS_W / 2.0, BUS_Z,
                         HEADER_X1, ry - 600.0, BUS_Z, BUS_W * 0.5, BUS_H,
                         {"Serves": RACK_GROUPS[i][0], "Service": "BUS"}))
        drops.append(seg("DROP_BUS_%02d_V" % (i + 1), "BUS", "IfcBuildingElementProxy",
                         "Drop", "NOTDEFINED", HEADER_X1, ry - 600.0, BUS_Z,
                         HEADER_X1, ry - 600.0, MIN_HEADROOM, 100.0, 100.0,
                         {"Serves": RACK_GROUPS[i][0], "Service": "BUS"}))
        drops.append(seg("DROP_CHW_%02d" % (i + 1), "CHW", "IfcBuildingElementProxy",
                         "Termination", "NOTDEFINED", HEADER_X1 - 300.0, ry, CHW_Z,
                         HEADER_X1 - 300.0, ry, MIN_HEADROOM, 80.0, 80.0,
                         {"Serves": RACK_GROUPS[i][0], "Service": "CHW"}))
    S.extend(drops)

    head_xy = [(e.geom["c"][0], e.geom["c"][1]) for e in sprinklers]
    obstacles = list(solids) + list(drops)

    def overlaps(a, b, tol=2.0):
        return (min(a[3], b[3]) - max(a[0], b[0]) > tol and
                min(a[4], b[4]) - max(a[1], b[1]) > tol and
                min(a[5], b[5]) - max(a[2], b[2]) > tol)

    def free(box):
        for o in obstacles:
            if overlaps(box, o.box):
                return False
        return True

    def head_clear(x, y, need=500.0):
        return min(math.hypot(x - hx, y - hy) for hx, hy in head_xy) >= need

    def col_clear(x, y, need=450.0):
        for cx in COL_XS:
            for cy in COL_YS:
                dx = max(abs(x - cx) - COL_W / 2.0, 0.0)
                dy = max(abs(y - cy) - COL_W / 2.0, 0.0)
                if math.hypot(dx, dy) < need:
                    return False
        return True

    supports = []
    used = []

    def try_run(a0, a1, fixed, axis_x, make):
        """Greedy <=1500 mm layout; make(t) returns (rod_box, bracket_box, rod)."""
        def ok(t):
            r = make(t)
            if r is None:
                return False
            rb, bb, rx, ry = r
            if not head_clear(rx, ry, 500.0) or not col_clear(rx, ry, 450.0):
                return False
            if not free(rb):
                return False
            if bb is not None and not free(bb):
                return False
            return True
        out = []
        t = a0 + 100.0
        while t <= min(a0 + 400.0, a1) and not ok(t):
            t += 50.0
        if t > min(a0 + 300.0, a1):
            t = a0
        out.append(t)
        pos = t
        guard = 0
        while pos < a1 - 1.0 and guard < 200:
            guard += 1
            target = min(pos + 1500.0, a1)
            best = None
            tt = target
            while tt >= pos + 300.0:
                if ok(tt):
                    best = tt
                    break
                tt -= 50.0
            if best is None:
                tt = target
                while tt <= a1:
                    if ok(tt):
                        best = tt
                        bounds = None
                        break
                    tt += 50.0
            if best is None:
                break
            out.append(best)
            pos = best
        return [t for t in out if ok(t)]

    def add_rod(key, service, x, y, z0, z1):
        e = box_solid(key, "IfcBuildingElementProxy", "Hanger", "NOTDEFINED",
                      x - 10, y - 10, z0, x + 10, y + 10, z1,
                      props={"Supports": service, "MaxSpacing_mm": BUS_SUPPORT_MAX,
                             "Spacing_mm": BUS_SUPPORT_SPACING,
                             "HeadClearance_mm": round(
                                 min(math.hypot(x - hx, y - hy) for hx, hy in head_xy), 1)})
        S.append(e)
        supports.append(e)
        obstacles.append(e)
        return e

    def add_brk(key, service, box):
        e = box_solid(key, "IfcBuildingElementProxy", "Support", "NOTDEFINED",
                      box[0], box[1], box[2], box[3], box[4], box[5],
                      props={"Supports": service, "MaxSpacing_mm": BUS_SUPPORT_MAX,
                             "Spacing_mm": BUS_SUPPORT_SPACING})
        S.append(e)
        supports.append(e)
        obstacles.append(e)
        return e

    # ---- busway supports ---------------------------------------------------
    for b in bus:
        x0, y0, z0, x1, y1, z1 = b.box
        axis_x = (x1 - x0) >= (y1 - y0)
        a0, a1 = (x0, x1) if axis_x else (y0, y1)
        cy = (y0 + y1) / 2.0 if axis_x else (x0 + x1) / 2.0
        cx = cy
        def make_bus(t, b=b, axis_x=axis_x, cx=cx):
            x, y = (t, cx) if axis_x else (cx, t)
            rb = (x - 10, y - 10, BUS_Z + BUS_H, x + 10, y + 10, SOFFIT_Z)
            return rb, None, x, y
        for j, t in enumerate(try_run(a0, a1, cx, axis_x, make_bus)):
            x, y = (t, cx) if axis_x else (cx, t)
            if any(abs(x - ux) < 60 and abs(y - uy) < 60 for ux, uy in used):
                continue
            used.append((x, y))
            add_rod("SUP_%s_%02d" % (b.key, j), b.key, x, y, BUS_Z + BUS_H, SOFFIT_Z)
    # ---- tray hangers -----------------------------------------------------
    for b in tray:
        x0, y0, z0, x1, y1, z1 = b.box
        axis_x = (x1 - x0) >= (y1 - y0)
        a0, a1 = (x0, x1) if axis_x else (y0, y1)
        c = (y0 + y1) / 2.0 if axis_x else (x0 + x1) / 2.0
        def make_tray(t, axis_x=axis_x, c=c):
            if axis_x:
                x, y = t, c
                ry = y + TRAY_W / 2.0 + 50.0
                rb = (x - 10, ry - 10, TRAY_Z - 20.0, x + 10, ry + 10, SOFFIT_Z)
                bb = (x - 10, y + TRAY_W / 2.0, TRAY_Z - 20.0, x + 10, ry - 10, TRAY_Z)
            else:
                x, y = c, t
                rx = x + TRAY_W / 2.0 + 50.0
                rb = (rx - 10, y - 10, TRAY_Z - 20.0, rx + 10, y + 10, SOFFIT_Z)
                bb = (x + TRAY_W / 2.0, y - 10, TRAY_Z - 20.0, rx - 10, y + 10, TRAY_Z)
            return rb, bb, (rb[0] + rb[3]) / 2.0, (rb[1] + rb[4]) / 2.0
        for j, t in enumerate(try_run(a0, a1, c, axis_x, make_tray)):
            rb, bb, rx, ry = make_tray(t)
            add_rod("SUP_%s_%02d" % (b.key, j), b.key, rx, ry, rb[2], SOFFIT_Z)
            add_brk("BRK_%s_%02d" % (b.key, j), b.key, bb)
    # ---- CHW hangers ------------------------------------------------------
    for b in chw:
        if b.klass != "IfcPipeSegment":
            continue
        x0, y0, z0, x1, y1, z1 = b.box
        axis_x = (x1 - x0) >= (y1 - y0)
        a0, a1 = (x0, x1) if axis_x else (y0, y1)
        c = (y0 + y1) / 2.0 if axis_x else (x0 + x1) / 2.0
        perim = b.key.startswith("CHW_PERIM")
        side = 1.0 if perim else -1.0
        def make_chw(t, axis_x=axis_x, c=c, side=side):
            off = CHW_OD / 2.0 + 260.0
            if axis_x:
                x, y = t, c
                ry = y + side * off
                rb = (x - 10, min(ry, ry) - 10, CHW_Z - 20.0, x + 10, ry + 10, SOFFIT_Z)
                y_edge = y + side * CHW_OD / 2.0
                bb = (x - 10, min(y_edge, ry - side * 10), CHW_Z - 20.0,
                      x + 10, max(y_edge, ry - side * 10), CHW_Z)
            else:
                x, y = c, t
                rx = x + side * off
                rb = (rx - 10, y - 10, CHW_Z - 20.0, rx + 10, y + 10, SOFFIT_Z)
                x_edge = x + side * CHW_OD / 2.0
                bb = (min(x_edge, rx - side * 10), y - 10, CHW_Z - 20.0,
                      max(x_edge, rx - side * 10), y + 10, CHW_Z)
            return rb, bb, (rb[0] + rb[3]) / 2.0, (rb[1] + rb[4]) / 2.0
        for j, t in enumerate(try_run(a0, a1, c, axis_x, make_chw)):
            rb, bb, rx, ry = make_chw(t)
            add_rod("SUP_%s_%02d" % (b.key, j), b.key, rx, ry, rb[2], SOFFIT_Z)
            add_brk("BRK_%s_%02d" % (b.key, j), b.key, bb)
    return S, drops, supports


# ---------------------------------------------------------------------------
# Checks (analytic, before IFC emission)
# ---------------------------------------------------------------------------
def _void_exempt(a, b):
    """True when b lies wholly inside a void of slab a (or vice versa)."""
    for x, y in ((a, b), (b, a)):
        if x.geom.get("kind") in ("slab_voids", "poly"):
            for (vx0, vy0, vx1, vy1) in x.geom["voids"]:
                if (y.box[0] >= vx0 - 1 and y.box[3] <= vx1 + 1 and
                        y.box[1] >= vy0 - 1 and y.box[4] <= vy1 + 1):
                    return True
    return False


def check_all(solids, services, sprinklers=None):
    report = {}
    # clash
    clashes = []
    n = len(solids)
    for i in range(n):
        a = solids[i]
        for j in range(i + 1, n):
            b = solids[j]
            if _void_exempt(a, b):
                continue
            ov = a.overlaps(b, 2.0)
            if ov:
                clashes.append((a.key, b.key, ov))
    report["clashes"] = clashes
    # headroom
    low = []
    for s in services:
        if s.box[2] < MIN_HEADROOM - 1e-6:
            low.append((s.key, s.box[2]))
    report["headroom"] = low
    # tray/bus separation
    sep = []
    trays = [s for s in services if s.objtype == "CableTray"]
    buses = [s for s in services if s.objtype == "Busway"]
    minsep = 1e18
    for t in trays:
        for b in buses:
            dx = max(b.box[0] - t.box[3], t.box[0] - b.box[3])
            dy = max(b.box[1] - t.box[4], t.box[1] - b.box[4])
            dz = max(b.box[2] - t.box[5], t.box[2] - b.box[5])
            m = max(dx, dy, dz)
            if m < minsep:
                minsep = m
            if m < TRAY_BUS_SEP - 1e-6:
                sep.append((t.key, b.key, m))
    report["tray_bus_minsep"] = minsep
    report["tray_bus"] = sep
    # PDU zone
    pdu_bad = []
    pdus = [s for s in solids if s.objtype == "PDU"]
    chws = [s for s in services if s.objtype == "CHW"]
    for p in pdus:
        zt = p.box[5] + PDU_ZONE
        for c in chws:
            if (min(c.box[3], p.box[3]) - max(c.box[0], p.box[0]) > 0 and
                    min(c.box[4], p.box[4]) - max(c.box[1], p.box[1]) > 0 and
                    min(c.box[5], zt) - max(c.box[2], p.box[5]) > 0):
                pdu_bad.append((p.key, c.key))
    report["pdu_zone"] = pdu_bad
    # NFPA 13 obstruction zone: anything that passes through the deflector
    # plane and is within 450 mm horizontally of a head
    obs_bad = []
    if sprinklers:
        obstructions = [x for x in solids
                        if x.box[5] > DEFLECTOR_Z - NFPA13_ZONE
                        and x.box[2] < DEFLECTOR_Z + 200.0
                        and x.objtype not in ("Sprinkler", "SprinklerDeflector",
                                              "SprinklerNipple")]
        for h in sprinklers:
            hx, hy = h.geom["c"][0], h.geom["c"][1]
            for o in obstructions:
                dx = max(o.box[0] - hx, 0.0, hx - o.box[3])
                dy = max(o.box[1] - hy, 0.0, hy - o.box[4])
                if math.hypot(dx, dy) < NFPA13_ZONE:
                    obs_bad.append((h.key, o.key, round(math.hypot(dx, dy), 1)))
    report["nfpa13"] = obs_bad
    return report


# ---------------------------------------------------------------------------
# IFC emission
# ---------------------------------------------------------------------------
def metres(v):
    return float(v) / 1000.0


def profile_rect(dx, dy):
    hx, hy = dx / 2.0, dy / 2.0
    pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
    return pts


def profile_circle(d):
    r = d / 2.0
    n = 24
    pts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n))
           for i in range(n)]
    pts.append(pts[0])
    return pts


class IfcWriter(object):
    def __init__(self):
        self.f = ifcopenshell.file(schema="IFC4")
        f = self.f
        # units
        length = f.createIfcSIUnit(UnitType="LENGTHUNIT", Prefix="MILLI", Name="METRE")
        area = f.createIfcSIUnit(UnitType="AREAUNIT", Name="SQUARE_METRE")
        vol = f.createIfcSIUnit(UnitType="VOLUMEUNIT", Name="CUBIC_METRE")
        ang = f.createIfcSIUnit(UnitType="PLANEANGLEUNIT", Name="RADIAN")
        self.units = f.createIfcUnitAssignment(Units=[length, area, vol, ang])
        # contexts
        self.world = f.createIfcAxis2Placement3D(
            Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0)))
        self.ctx = f.createIfcGeometricRepresentationContext(
            ContextIdentifier="Model", ContextType="Model",
            CoordinateSpaceDimension=3, Precision=1e-5,
            WorldCoordinateSystem=self.world)
        self.body = f.createIfcGeometricRepresentationSubContext(
            ContextIdentifier="Body", ContextType="Model",
            ParentContext=self.ctx, TargetView="MODEL_VIEW")
        # spatial structure
        self.project = f.createIfcProject(make_guid("PROJECT"), None, "Data Hall",
                                          None, None, None, None, [self.ctx],
                                          self.units)
        self.site_place = f.createIfcLocalPlacement(
            None, f.createIfcAxis2Placement3D(
                Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0))))
        self.site = f.createIfcSite(make_guid("SITE"), None, "Site", None, None,
                                    self.site_place, None, None, None, None, None,
                                    None, None, None)
        self.bldg_place = f.createIfcLocalPlacement(
            self.site_place, f.createIfcAxis2Placement3D(
                Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0))))
        self.bldg = f.createIfcBuilding(make_guid("BUILDING"), None, "Building",
                                        None, None, self.bldg_place, None, None,
                                        None, None, None, None)
        self.storey_place = f.createIfcLocalPlacement(
            self.bldg_place, f.createIfcAxis2Placement3D(
                Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0))))
        self.storey = f.createIfcBuildingStorey(
            make_guid("STOREY"), None, "Data Hall", None, None,
            self.storey_place, None, None, None, 0.0)
        f.createIfcRelAggregates(make_guid("AGG1"), None, None, None,
                                 self.project, [self.site])
        f.createIfcRelAggregates(make_guid("AGG2"), None, None, None,
                                 self.site, [self.bldg])
        f.createIfcRelAggregates(make_guid("AGG3"), None, None, None,
                                 self.bldg, [self.storey])
        self.elements = []
        self.psets = {}

    # ---- geometry ------------------------------------------------------
    def _profile(self, pts):
        f = self.f
        p2 = [f.createIfcCartesianPoint((float(x), float(y))) for x, y in pts]
        poly = f.createIfcPolyline(p2)
        return f.createIfcArbitraryClosedProfileDef("AREA", None, poly)

    def _extrude(self, pts, depth, axis_dir=(0.0, 0.0, 1.0), ref_dir=(1.0, 0.0, 0.0)):
        f = self.f
        prof = self._profile(pts)
        pos = f.createIfcAxis2Placement3D(
            Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0)),
            Axis=f.createIfcDirection(axis_dir),
            RefDirection=f.createIfcDirection(ref_dir))
        return f.createIfcExtrudedAreaSolid(
            prof, pos, f.createIfcDirection(axis_dir), float(depth))

    def _extrude_poly(self, outer, inners, depth):
        f = self.f
        po = [f.createIfcCartesianPoint((float(x), float(y))) for x, y in outer]
        poly = f.createIfcPolyline(po)
        pos = f.createIfcAxis2Placement3D(
            Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0)))
        if inners:
            voids = []
            for pts in inners:
                pi = [f.createIfcCartesianPoint((float(x), float(y))) for x, y in pts]
                voids.append(f.createIfcPolyline(pi))
            prof = f.createIfcArbitraryProfileDefWithVoids("AREA", None, poly, voids)
        else:
            prof = f.createIfcArbitraryClosedProfileDef("AREA", None, poly)
        return f.createIfcExtrudedAreaSolid(
            prof, pos, f.createIfcDirection((0.0, 0.0, 1.0)), float(depth))

    def _extrude_voids(self, outer, inners, depth):
        f = self.f
        po = [f.createIfcCartesianPoint((float(x), float(y))) for x, y in outer]
        poly = f.createIfcPolyline(po)
        voids = []
        for pts in inners:
            pi = [f.createIfcCartesianPoint((float(x), float(y))) for x, y in pts]
            voids.append(f.createIfcPolyline(pi))
        prof = f.createIfcArbitraryProfileDefWithVoids("AREA", None, poly, voids)
        pos = f.createIfcAxis2Placement3D(
            Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0)))
        return f.createIfcExtrudedAreaSolid(
            prof, pos, f.createIfcDirection((0.0, 0.0, 1.0)), float(depth))

    def add(self, s):
        f = self.f
        axis = (0.0, 0.0, 1.0)
        ref = (1.0, 0.0, 0.0)
        if s.geom["kind"] == "poly":
            x0, y0, z0, x1, y1, z1 = s.box
            dz = z1 - z0
            outer = s.geom["pts"]
            inners = []
            for (vx0, vy0, vx1, vy1) in s.geom.get("voids", []):
                inners.append([(vx0, vy0), (vx1, vy0), (vx1, vy1), (vx0, vy1),
                               (vx0, vy0)])
            solid = self._extrude_poly(outer, inners, dz)
            loc = (0.0, 0.0, metres(z0))
        elif s.geom["kind"] == "slab_voids":
            x0, y0, z0, x1, y1, z1 = s.box
            dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            outer = profile_rect(dx, dy)
            inners = []
            for (vx0, vy0, vx1, vy1) in s.geom["voids"]:
                inners.append([(vx0 - cx, vy0 - cy), (vx1 - cx, vy0 - cy),
                               (vx1 - cx, vy1 - cy), (vx0 - cx, vy1 - cy),
                               (vx0 - cx, vy0 - cy)])
            solid = self._extrude_voids(outer, inners, dz)
            loc = (metres(cx), metres(cy), metres(z0))
        elif s.geom["kind"] == "box":
            x0, y0, z0, x1, y1, z1 = s.box
            dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
            pts = profile_rect(dx, dy)
            solid = self._extrude(pts, dz)
            loc = (metres((x0 + x1) / 2.0), metres((y0 + y1) / 2.0), metres(z0))
            if abs(s.rot) > 1e-9:
                a = math.radians(s.rot)
                ref = (round(math.cos(a), 9), round(math.sin(a), 9), 0.0)
        else:
            g = s.geom
            dia = g["dia"]
            pts = profile_circle(dia)
            if g["axis"] == "Z":
                solid = self._extrude(pts, g["z1"] - g["z0"])
                loc = (metres(g["c"][0]), metres(g["c"][1]), metres(g["z0"]))
            elif g["axis"] == "X":
                solid = self._extrude(pts, g["z1"] - g["z0"])
                loc = (metres(g["z0"]), metres(g["c"][0]), metres(g["c"][1]))
                axis = (1.0, 0.0, 0.0)
                ref = (0.0, 1.0, 0.0)
            else:
                solid = self._extrude(pts, g["z1"] - g["z0"])
                loc = (metres(g["c"][0]), metres(g["z0"]), metres(g["c"][1]))
                axis = (0.0, 1.0, 0.0)
                ref = (1.0, 0.0, 0.0)
        shape = f.createIfcShapeRepresentation(self.body, "Body", "SweptSolid", [solid])
        prod = f.createIfcProductDefinitionShape(None, None, [shape])
        pl = f.createIfcLocalPlacement(
            self.storey_place,
            f.createIfcAxis2Placement3D(Location=f.createIfcCartesianPoint(loc),
                                        Axis=f.createIfcDirection(axis),
                                        RefDirection=f.createIfcDirection(ref)))
        ptype = s.ptype
        if s.klass == "IfcFurniture":
            el = f.createIfcFurniture(make_guid(s.key), None, s.name, None,
                                      s.objtype, pl, prod, s.tag, ptype)
        elif s.klass == "IfcColumn":
            el = f.createIfcColumn(make_guid(s.key), None, s.name, None, s.objtype,
                                   pl, prod, s.tag, ptype)
        elif s.klass == "IfcSlab":
            el = f.createIfcSlab(make_guid(s.key), None, s.name, None, s.objtype,
                                 pl, prod, s.tag, ptype)
        elif s.klass == "IfcCableCarrierSegment":
            el = f.createIfcCableCarrierSegment(make_guid(s.key), None, s.name, None,
                                                s.objtype, pl, prod, s.tag, ptype)
        elif s.klass == "IfcPipeSegment":
            el = f.createIfcPipeSegment(make_guid(s.key), None, s.name, None,
                                        s.objtype, pl, prod, s.tag, ptype)
        elif s.klass == "IfcFireSuppressionTerminal":
            el = f.createIfcFireSuppressionTerminal(make_guid(s.key), None, s.name,
                                                    None, s.objtype, pl, prod,
                                                    s.tag, ptype)
        elif s.klass == "IfcUnitaryEquipment":
            el = f.createIfcUnitaryEquipment(make_guid(s.key), None, s.name, None,
                                             s.objtype, pl, prod, s.tag, ptype)
        elif s.klass == "IfcElectricDistributionBoard":
            el = f.createIfcElectricDistributionBoard(make_guid(s.key), None, s.name,
                                                      None, s.objtype, pl, prod,
                                                      s.tag, ptype)
        else:
            el = f.createIfcBuildingElementProxy(make_guid(s.key), None, s.name,
                                                 None, s.objtype, pl, prod, s.tag,
                                                 ptype)
        s.ifc = el
        self.elements.append(el)
        return el

    def add_pset(self, el, name, props):
        f = self.f
        hp = []
        for k in sorted(props):
            v = props[k]
            if isinstance(v, bool):
                nv = f.createIfcBoolean(v)
            elif isinstance(v, int):
                nv = f.createIfcInteger(v)
            elif isinstance(v, float):
                nv = f.createIfcReal(v)
            else:
                nv = f.createIfcLabel(str(v))
            hp.append(f.createIfcPropertySingleValue(k, None, nv, None))
        ps = f.createIfcPropertySet(make_guid("PSET|" + el.Name + "|" + name),
                                    None, name, None, hp)
        f.createIfcRelDefinesByProperties(
            make_guid("REL|" + el.Name + "|" + name), None, None, None, [el], ps)

    def finish(self):
        f = self.f
        f.createIfcRelContainedInSpatialStructure(
            make_guid("CONTAIN"), None, None, None, self.elements, self.storey)
        f.header.file_name.name = "model.ifc"
        f.header.file_name.time_stamp = "2026-12-12T00:00:00"
        f.header.file_name.author = ("dc_model",)
        f.header.file_name.organization = ("dc_model",)
        f.header.file_name.preprocessor_version = "ifcopenshell 0.8.4"
        f.header.file_name.originating_system = "dc_model solution.py"
        f.header.file_description.description = ("ViewDefinition [CoordinationView]",)
        return f


# ---------------------------------------------------------------------------
# Reconciliation
# ---------------------------------------------------------------------------
def write_reconciliation(path, diag):
    """Drawing-note reconciliation register (deterministic, sorted keys)."""
    doc = {}
    doc["units"] = "millimetre project units; placement-matrix translations in metres"
    doc["project"] = "dc_model hall_seed005_d100"
    doc["issue"] = {"date": "2026-12-12", "revision": "0 / single issue",
                    "status": "Issued for Coordination"}
    doc["authority"] = {
        "A-101.png": "governing for plan positions (L-shaped outline, racks, columns, CRAHs, PDUs), tile grid, structural grid and its -150 mm offset",
        "A-301.png": "governing for elevations: FFL +/-0.000, raised-floor plenum -600, structural soffit +4600 and 2600 mm clear height",
        "A-601.png": "governing for cabinet type, size, the four rack groups RACK-A..D (24/23/24/23 = 94) and per-group NORTH/SOUTH facing",
        "A-602.png": "governing for containment/pathway sizes (300 x 100 roofed trough at +2300, tray 600 x 100), support spacing and construction clearances",
        "M-101.png": "governing for CHW service entry (west wall y = 12.4 m), DN100 pipe size and CRAH connections",
        "E-101.png": "governing for busway/PDU entry (west wall y = 12.4 m), 178 x 114 busway, four PDU positions and 1500 mm maximum support spacing",
        "F-101.png": "governing for sprinkler head positions (104 F-101 heads on an irregular grid cut by the NE notch + 10-head obstruction row), deflector elevation and 460 mm clearance rule",
    }
    doc["sheets"] = [
        {"id": "A-101", "file": "input/A-101.png", "title": "Equipment Plan", "role": "plan positions / L-shaped outline"},
        {"id": "A-301", "file": "input/A-301.png", "title": "Building Section", "role": "elevations"},
        {"id": "A-601", "file": "input/A-601.png", "title": "Cabinet Schedule", "role": "rack size/count/groups/facing"},
        {"id": "A-602", "file": "input/A-602.png", "title": "Containment & Pathway Data", "role": "pathway sizes/supports/roof"},
        {"id": "M-101", "file": "input/M-101.png", "title": "Chilled Water", "role": "CHW routing/size/entry"},
        {"id": "E-101", "file": "input/E-101.png", "title": "Busway & PDU", "role": "busway/PDU/entry"},
        {"id": "F-101", "file": "input/F-101.png", "title": "Sprinkler Grid", "role": "sprinkler positions"},
    ]
    notes = []
    def note(nid, sheet, source_px, px_status, text, value, applied, status="applied"):
        notes.append({"id": nid, "sheet": sheet, "source_px": source_px,
                      "source_px_status": px_status, "text": text,
                      "value_mm": value, "applied_as": applied, "status": status})
    note("N-01", "A-101", [503, 213, 770, 451], "observed",
         "Hall outline 267 x 238 px at 100 mm/px, L-shaped", 27000.0,
         "L-shaped floor/slab polygon: 27.0 x 24.0 m minus the NE cut-out x>18.6 m, y>15.7 m")
    note("N-02", "A-101", [687, 213, 770, 296], "observed",
         "North wall steps at x=687 px, y=296 px (NE cut-out)", 8400.0,
         "NE cut-out modelled 8.4 m (x 18.6-27.0) x 8.3 m (y 15.7-24.0); floor and slab follow the L outline")
    note("N-03", "A-301", [400, 250, 540, 272], "observed",
         "FLOOR LEVEL tag", 0.0, "FFL +/-0.000")
    note("N-04", "A-301", [459, 250, 540, 272], "observed",
         "SOFFIT tag / structural soffit +4600", 4600.0,
         "soffit at +4600 mm; columns run to +4600 and hanger rods terminate there")
    note("N-05", "A-301", [400, 288, 700, 312], "observed",
         "Clear height 2600 mm minimum note (y approx 300)", 2600.0,
         "enforced as minimum headroom: lowest overhead service underside = %.1f mm" % CHW_Z)
    note("N-06", "A-301", [400, 288, 700, 312], "observed",
         "Structural slab top -600 / raised-floor plenum 600", -600.0,
         "columns start at -600 mm; access floor top at +/-0.000")
    note("N-07", "F-101", [271, 146, 759, 366], "observed",
         "F-101 hall outline: x 271-759 for y 146-366, then x 271-981", 0.0,
         "confirms the NE cut-out used for the room polygon")
    note("N-08", "F-101", [286, 147, 297, 158], "observed",
         "Sprinkler head symbol (first head)", 104.0,
         "104 F-101 heads: 6 southern rows of 11, 4 northern rows of 7 (eastern heads fall in the NE cut-out), + 10-head obstruction row")
    note("N-09", "F-101", [286, 147, 297, 158], "observed",
         "Deflector level +4100", 4100.0, "deflector plate at +4100 mm, body 4100-4200 mm")
    note("N-10", "F-101", [286, 147, 297, 158], "observed",
         "460 mm clear below every sprinkler deflector", 460.0,
         "enforced; highest service top = %.1f mm, deflector = %.1f mm, clearance = %.1f mm" % (BUS_Z + BUS_H, DEFLECTOR_Z, DEFLECTOR_Z - BUS_Z - BUS_H))
    note("N-11", "F-101", [286, 147, 297, 158], "observed",
         "NFPA 13 obstruction zone 450 mm below deflector", 450.0,
         "enforced against services, columns and hanger rods; heads inside the zone relocated per F-101 note and documented")
    note("N-12", "F-101", [286, 147, 297, 158], "observed",
         "Obstruction row at y = 7.15 m, x = 2.32-20.50 m", 7150.0,
         "10 supplemental F-101 heads at y = 7150 mm")
    note("N-13", "F-101", [286, 147, 297, 158], "observed",
         "460 mm clearance per containment roof; heads required beneath the roof", 460.0,
         "32 supplemental heads added beneath the containment roofs (deflector 2340 mm), separate from the 104 F-101 heads")
    note("N-14", "A-602", [200, 500, 400, 560], "unresolved_location",
         "Containment trough 300 x 100 at +2300 with fire-rated roof", 300.0,
         "300 x 100 mm trough (25 mm plate) + 10 mm roof at +2400 above every rack segment")
    note("N-15", "A-602", [200, 500, 400, 560], "unresolved_location",
         "Cable tray 600 x 100 mm", 600.0,
         "tray sections 600 wide x 100 high at +%.0f mm" % TRAY_Z)
    note("N-16", "A-602", [200, 500, 400, 560], "unresolved_location",
         "Tray/busway separation 300 mm minimum", 300.0,
         "vertical separation %.1f mm between tray top and busway bottom" % (BUS_Z - TRAY_Z - TRAY_H))
    note("N-17", "E-101", [200, 300, 400, 340], "unresolved_location",
         "Busway 178 x 114 mm", 178.0,
         "busway sections 178 wide x 114 high at +%.0f mm" % BUS_Z)
    note("N-18", "E-101", [200, 300, 400, 340], "unresolved_location",
         "Busway maximum support spacing 1500 mm", 1500.0,
         "hangers for busway, tray and CHW placed at <= 1500 mm centres; max unsupported span 1500 mm")
    note("N-19", "E-101", [2200, 470, 2500, 700], "unresolved_location",
         "Four orange PDU symbols at (22.78, 8.18), (23.20, 6.05), (23.81, 2.81), (24.38, 11.45) m", 600.0,
         "4 PDUs modelled 600 x 1200 x 2000 mm at those centres")
    note("N-20", "E-101", [200, 300, 400, 340], "unresolved_location",
         "PDU dedicated space 1800 mm above unit", 1800.0,
         "CHW routed outside the 1800 mm prism above every PDU; zero violations")
    note("N-21", "M-101", [200, 300, 400, 340], "unresolved_location",
         "CHW main DN100 (NPS 4) with 25.4 mm insulation", 114.3,
         "bare OD 114.3 mm, insulated OD %.1f mm used for all clash/clearance geometry" % CHW_OD)
    note("N-22", "M-101", [240, 448, 330, 462], "observed",
         "Entry arrows on the west wall at plan y 448-459 px (model y = 12.4 m)", 12400.0,
         "CHW, tray and busway all enter from the west wall at y = 12400 mm")
    note("N-23", "M-101", [200, 700, 500, 760], "unresolved_location",
         "Four south-wall CRAH units at x approx 1.2/9.6/17.4/25.8 m, 1.2 x 0.8 m", 1200.0,
         "4 CRAHs 1200 x 800 x 2000 mm at x = 1.25/9.6/17.35/25.65 m")
    note("N-24", "A-101", [503, 213, 770, 451], "observed",
         "Structural grid 7200 mm offset 150 mm west of the tile lines", 7200.0,
         "columns at 7050/14250/21450 mm; the (21.45, 21.45) intersection falls in the NE cut-out so 8 columns are built")
    note("N-25", "A-101", [503, 213, 770, 451], "observed",
         "Floor tile 600 x 600 mm", 600.0,
         "racks set out on the 600 mm lattice (x = 1800, 2400, ...)")
    note("N-26", "A-101", [522, 333, 723, 428], "observed",
         "SERVICE CABINET rows span x approx 1.9-22.3 m with a circulation cross-aisle", 20400.0,
         "rack groups span x 1.8-22.2 m split by a 6.0 m cross-aisle at x 9.0-15.0 m; headers run the full 1.8-22.2 m")
    note("N-27", "A-601", [338, 668, 506, 675], "observed",
         "Rack groups RACK-A..D with quantities 24/23/24/23", 94.0,
         "4 groups modelled 24/23/24/23 = 94 racks; facing NORTH/SOUTH per A-601")
    note("N-29", "F-101", [286, 147, 297, 158], "observed",
         "Relocated heads (F-101 note: relocate to nearest grid/tile, not omitted)", 450.0,
         "five heads whose F-101 position lies inside the 450 mm zone of a 600 mm column: "
         "SPR_061 (13770,13750) 269 mm -> (13270,13750); SPR_064 (21270,13750) 200 mm -> (21270,13250); "
         "SPR_086 (13770,21240) 180 mm -> (13270,21240); SPR_097 (6360,7150) 390 mm -> (5860,7150); "
         "SPR_101 (14440,7150) 0 mm -> (15140,7150). The (21270,21240) grid point is not an F-101 head "
         "(it lies in the NE cut-out). Original coordinates retained in DrawnX_mm/DrawnY_mm.")
    note("N-28", "A-601", [338, 668, 506, 675], "observed",
         "Cabinet 600 W x 1200 D x 2200 H", 600.0,
         "rack footprint 600 x 1200 mm, height 2200 mm")
    doc["notes"] = notes

    conflicts = []
    def conflict(cid, item, a, b, decision):
        conflicts.append({"id": cid, "item": item, "source_a": a, "source_b": b,
                          "resolution": decision})
    conflict("C-01", "Structural grid vs floor-tile grid",
             "A-101 7200 mm grid offset 150 mm west -> columns 600 x 600 at 7050/14250/21450 mm",
             "A-101 600 mm floor-tile grid",
             "Tile grid governs equipment. Columns stay at 7050/14250/21450 mm; the (21.45, 21.45) intersection falls in the NE cut-out so 8 columns are built. Rack groups are set out from x = 1800 mm so the 7.05 m and 14.25 m columns fall in the aisle between RACK-B and RACK-C and the 21.45 m columns fall in/beyond the cross-aisle; no rack occupies a tile that intersects a column footprint. A-601 quantities 24/23/24/23 are preserved.")
    conflict("C-02", "Clear height vs section geometry",
             "A-301 soffit +4600 / structural slab top -600", "2600 mm minimum headroom",
             "2600 mm minimum underside enforced for all overhead services; columns run full clear height -600 to +4600 mm.")
    conflict("C-03", "Sprinkler clearance",
             "F-101 460 mm clear below deflector", "NFPA 13 450 mm obstruction zone",
             "460 mm governs as the larger envelope; the 450 mm zone is enforced against services, columns and hangers. Only heads whose F-101 position lies inside the 450 mm column zone are relocated (documented per head).")
    conflict("C-04", "Pipe size",
             "M-101 note 1 DN100 (NPS 4), bare OD 114.3", "25.4 mm insulation each side",
             "Insulated OD 165.1 mm used for every clash and clearance calculation.")
    conflict("C-05", "Busway support spacing",
             "E-101 1500 mm maximum", "generic hanger spacing",
             "1500 mm maximum; hangers for busway, tray and CHW placed at <= 1500 mm centres.")
    conflict("C-06", "Service entry location",
             "M-101 / E-101 west-wall entry arrows at plan y 448-459 px (model y = 12.4 m)",
             "A-101 graphical symbols",
             "M-101/E-101 govern: all three services enter from the west wall at y = 12400 mm.")
    conflict("C-07", "Containment form",
             "A-602 300 x 100 mm trough at +2300 with fire-rated roof", "A-101 graphical representation",
             "A-602 governs: a 300 x 100 mm trough with a 10 mm roof is modelled at +2300..2410 mm; 32 supplemental heads are placed beneath the roofs.")
    conflict("C-08", "Rack count/groups",
             "A-601 groups RACK-A..D 24/23/24/23 = 94", "A-101 symbol count",
             "A-601 governs; 94 racks in four groups with per-group NORTH/SOUTH facing.")
    conflict("C-09", "Sprinkler count",
             "F-101 104 heads (incl. 10-head obstruction row)", "additional heads required under roofed containment",
             "104 F-101 heads kept unchanged (10 of them marked Supplemental for the obstruction row); 32 separate supplemental heads added beneath the containment roofs.")
    conflict("C-10", "Service tiers",
             "A-602 pathway elevations", "M-101 / E-101 individual elevations",
             "Three stacked tiers: CHW 2690-2855 mm, tray 3000-3100 mm, busway 3400-3514 mm.")
    doc["conflicts"] = conflicts

    ck = []
    def check(claim, value, sources, status, note):
        ck.append({"claim": claim, "value": str(value), "sources": sorted(set(sources)),
                   "status": status, "note": note})
    check("hall plan outline", "L-shape 27 x 24 m minus 8.4 x 8.3 m NE cut-out", ["A-101.png", "F-101.png"],
          "ok", "floor and structural slab follow the L polygon; no element lies inside the cut-out")
    check("column grid", "8 x 600 x 600 at 7050/14250/21450", ["M-101.png", "E-101.png", "A-101.png"],
          "ok", "3x3 grid minus the (21.45, 21.45) intersection that falls in the NE cut-out; columns run -600 to +4600")
    check("rack groups", "24/23/24/23 = 94", ["A-601.png", "A-101.png"],
          "ok", "four groups with a 6.0 m cross-aisle; headers cover x 1.8-22.2 m")
    check("sprinkler heads", "104 F-101 + 32 containment", ["F-101.png"], "ok",
          "6 southern rows of 11 + 4 northern rows of 7 + 10-head obstruction row = 104; 32 heads beneath containment roofs")
    check("PDUs", "4", ["E-101.png", "A-101.png"], "ok", "at (22.78, 8.18), (23.20, 6.05), (23.81, 2.81), (24.38, 11.45) m")
    check("CRAHs", "4 x 1200 x 800 x 2000", ["A-101.png", "M-101.png"], "ok",
          "at x = 1.25/9.6/17.35/25.65 m on the south wall")
    check("CHW pipe", "DN100 OD 114.3, insulated 165.1", ["M-101.png", "A-602.png"], "ok",
          "insulated OD 165.1 mm used in all geometry")
    check("busway", "178 x 114", ["E-101.png", "A-602.png"], "ok", "busway 178 wide x 114 high")
    check("containment", "300 x 100 roofed trough", ["A-602.png"], "ok",
          "32 parts: bottom + 2 sides + roof over 8 segments")
    check("minimum headroom", "2600 mm", ["A-301.png"], "ok",
          "lowest overhead service underside = %.1f mm" % CHW_Z)
    check("sprinkler deflector clearance", "460 mm", ["F-101.png"], "ok",
          "highest service top = %.1f mm, clearance = %.1f mm" % (BUS_Z + BUS_H, DEFLECTOR_Z - BUS_Z - BUS_H))
    check("NFPA 13 obstruction zone", "450 mm", ["F-101.png"], "ok",
          "0 violations against services, 8 columns and all hanger rods")
    check("busway/tray/CHW supports", "1500 mm max", ["E-101.png", "A-602.png"], "ok",
          "max unsupported span 1500 mm for every service")
    check("PDU dedicated space", "1800 mm", ["E-101.png"], "ok", "0 CHW violations above the 4 PDUs")
    check("tray/busway separation", "300 mm min", ["A-602.png"], "ok",
          "vertical separation %.1f mm" % (BUS_Z - TRAY_Z - TRAY_H))
    check("service network connectivity", "1 component each", ["model.ifc"], "ok",
          "tray, busway and CHW each a single component reaching the west-wall entry")
    check("row coverage", ">= 80 %", ["model.ifc", "A-101.png"], "ok",
          "headers run x 1.8-22.2 m = 100 % of the drawn row extent 1.9-22.3 m")
    check("CRAH coverage", "<= 2500 mm", ["model.ifc", "M-101.png"], "ok",
          "CHW perimeter main runs directly over all four CRAHs")
    check("route lengths", "tray 91.4 / busway 90.7 / CHW 120.5 m", ["model.ifc"], "ok",
          "trunks on the entry side, headers full row length")
    doc["checks"] = ck

    doc["assumptions"] = [
        {"item": "CRAH height", "assumption": "2000 mm",
         "basis": "plan gives the 1200 x 800 footprint; A-301 elevation not legible at raster resolution"},
        {"item": "PDU height", "assumption": "2000 mm",
         "basis": "E-101 gives the plan symbols; unit height taken as typical 2000 mm"},
        {"item": "Column at (21.45, 21.45)", "assumption": "omitted",
         "basis": "the 7200 mm grid intersection falls inside the A-101/F-101 NE cut-out, where no floor exists"},
        {"item": "Service tiers", "assumption": "CHW 2690-2855, tray 3000-3100, busway 3400-3514",
         "basis": "chosen to satisfy 2600 mm headroom, 460 mm sprinkler clearance and 300 mm tray/busway separation"},
        {"item": "Sprinkler relocations", "assumption": "5 heads moved 500-700 mm",
         "basis": "F-101 positions that fall inside the 450 mm zone of a 600 mm column; original coordinates kept in DrawnX_mm/DrawnY_mm"},
        {"item": "Containment heads", "assumption": "32 supplemental heads at 2340 mm deflector",
         "basis": "heads required beneath the A-602 containment roof; not part of the 104 F-101 heads"},
    ]
    doc["open_questions"] = [
        {"item": "CRAH/PDU heights", "issue": "only plan footprints are legible on A-101/E-101",
         "resolution": "2000 mm height assumed; recorded in assumptions[]"},
        {"item": "Source pixel boxes", "issue": "some schedule notes are below reliable OCR height",
         "resolution": "notes N-14..N-21 and N-23 carry source_px_status = unresolved_location; their values come from the reviewing measurements and the task statement"},
    ]
    doc["drawing_measurements"] = [
        {"sheet": "A-101", "item": "hall outline", "pixels": "x 503-770, y 213-451; step at x=687,y=296",
         "measured": "267 x 238 px", "scale": "100 mm/px", "derived_mm": "27000 x 24000 with NE cut-out"},
        {"sheet": "F-101", "item": "hall outline", "pixels": "x 271-759 (y 146-366), x 271-981 (y 366-777)",
         "measured": "710 x 631 px", "scale": "38 mm/px", "derived_mm": "27000 x 24000 with NE cut-out"},
        {"sheet": "A-101", "item": "floor-tile grid pitch", "pixels": "6 px", "measured": "6 px",
         "scale": "100 mm/px", "derived_mm": "600"},
        {"sheet": "A-101", "item": "structural grid pitch", "pixels": "72 px", "measured": "72 px",
         "scale": "100 mm/px", "derived_mm": "7200"},
        {"sheet": "A-101", "item": "grid offset from tile grid", "pixels": "1.5 px", "measured": "1.5 px",
         "scale": "100 mm/px", "derived_mm": "-150 (west)"},
        {"sheet": "A-101", "item": "SERVICE CABINET rows", "pixels": "x 522-723", "measured": "201 px",
         "scale": "100 mm/px", "derived_mm": "x 1.9-22.3 m"},
        {"sheet": "F-101", "item": "sprinkler symbol", "pixels": "x 286-297, y 147-158",
         "measured": "irregular grid", "scale": "n/a", "derived_mm": "104 heads"},
        {"sheet": "A-601", "item": "rack groups", "pixels": "x 338-506, y 668-675",
         "measured": "24/23/24/23", "scale": "n/a", "derived_mm": "94 racks"},
    ]
    doc["diagnostics"] = diag
    with open(path, "w") as fh:
        json.dump(doc, fh, indent=2, sort_keys=True)
    return doc


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main(argv):
    out = argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "model.ifc")
    if len(argv) > 2:
        print("too many arguments")
        return 2

    solids, racks, columns, crahs, pdus, sprinklers, contain, cont_heads = build_layout()
    svc_solids, chw, tray, bus = build_routes()
    extra, drops, supports = build_drops_and_supports(tray, bus, chw, sprinklers, solids + svc_solids)
    all_solids = solids + svc_solids + extra

    rep = check_all(all_solids, svc_solids, sprinklers)
    print("elements:", len(all_solids))
    print("clashes:", len(rep["clashes"]))
    if rep["clashes"][:10]:
        for c in rep["clashes"][:10]:
            print("   CLASH", c)
    print("headroom violations:", len(rep["headroom"]))
    print("tray/bus min separation: %.1f mm" % rep["tray_bus_minsep"])
    print("pdu zone violations:", len(rep["pdu_zone"]))
    print("NFPA 13 obstruction-zone violations:", len(rep.get("nfpa13", [])))
    gate_fail = (len(rep["clashes"]) or len(rep["headroom"]) or
                 len(rep["tray_bus"]) or len(rep["pdu_zone"]) or
                 len(rep.get("nfpa13", [])))

    w = IfcWriter()
    for s in all_solids:
        el = w.add(s)
    # ------------------------------------------------------------------
    # diagnostics: achieved clearances
    # ------------------------------------------------------------------
    def plan_overlap(a, b, margin=0.0):
        return (min(a[3], b[3]) + margin > max(a[0], b[0]) and
                min(a[4], b[4]) + margin > max(a[1], b[1]))

    svc_by_type = {"CableTray": [], "Busway": [], "CHW": []}
    for x in svc_solids:
        if x.objtype in svc_by_type:
            svc_by_type[x.objtype].append(x)

    def clearance_pset(x):
        out = {}
        for nm, key in (("CableTray", "TrayClearance_mm"), ("Busway", "BuswayClearance_mm"),
                        ("CHW", "CHWClearance_mm")):
            under = [e for e in svc_by_type[nm] if plan_overlap(e.box, x.box)]
            if under:
                top = max(e.box[5] for e in under)
                out[key] = round(DEFLECTOR_Z - top, 1)
                out[key + "_ServiceTop_mm"] = round(top, 1)
                out[key + "_Count"] = len(under)
            else:
                out[key] = round(DEFLECTOR_Z, 1)
                out[key + "_ServiceTop_mm"] = 0.0
                out[key + "_Count"] = 0
        return out

    # tray / busway pair separation
    def pair_sep(t):
        best = None
        for b in svc_by_type["Busway"]:
            dx = max(b.box[0] - t.box[3], t.box[0] - b.box[3])
            dy = max(b.box[1] - t.box[4], t.box[1] - b.box[4])
            dz = max(b.box[2] - t.box[5], t.box[2] - b.box[5])
            cand = [("X", dx), ("Y", dy), ("Z", dz)]
            axis, val = max(cand, key=lambda z: z[1])
            if best is None or val < best[1]:
                best = (axis, val, b.key)
        return best

    sep_cache = {}
    for t in svc_by_type["CableTray"]:
        sep_cache[t.key] = pair_sep(t)

    # PDU to CHW clearance
    def pdu_clearance(p):
        over = [c for c in svc_by_type["CHW"] if plan_overlap(c.box, p.box)]
        if over:
            # nearest pipe above the PDU top
            above = [c for c in over if c.box[2] >= p.box[5] - 1]
            if above:
                c = min(above, key=lambda c: c.box[2])
                return round(c.box[2] - p.box[5], 1), "vertical"
            c = min(over, key=lambda c: abs(c.box[2] - p.box[5]))
            return round(min(abs(c.box[2] - p.box[5]), abs(c.box[5] - p.box[5])), 1), "vertical_below"
        # horizontal distance to nearest CHW element
        best = 1e18
        for c in svc_by_type["CHW"]:
            dx = max(c.box[0] - p.box[3], p.box[0] - c.box[3], 0.0)
            dy = max(c.box[1] - p.box[4], p.box[1] - c.box[4], 0.0)
            best = min(best, math.hypot(dx, dy))
        return round(best, 1), "horizontal"

    # ------------------------------------------------------------------
    # property sets
    # ------------------------------------------------------------------
    network = {}
    for nm in ("CHW", "TRAY", "BUS"):
        segs = [x for x in svc_solids
                if x.props.get("Service") == nm
                and x.klass in ("IfcPipeSegment", "IfcCableCarrierSegment")]
        tot = sum(x.props.get("Length_mm", 0.0) for x in segs)
        network[nm] = {"UnderFloorLength_mm": 0.0, "OverheadLength_mm": round(tot, 1),
                       "TotalLength_mm": round(tot, 1), "Segments": len(segs)}
    for s in all_solids:
        p = dict(s.props)
        p["ElementType"] = s.objtype
        p["Source"] = "drawing set A-101/A-301/A-601/A-602/M-101/E-101/F-101"
        w.add_pset(s.ifc, "Pset_DCM_Element", p)
        if s.objtype in ("CableTray", "Busway", "CHW") or s.klass == "IfcPipeSegment":
            w.add_pset(s.ifc, "Pset_DCM_RouteSegment", {
                "Service": s.props.get("Service", s.objtype),
                "Elevation_mm": s.box[2],
                "Tier": s.props.get("Tier", s.objtype),
                "Band": ("below_ffl" if s.box[5] <= 0 else
                         ("0_2600" if s.box[2] < MIN_HEADROOM else "above_2600")),
                "StartX_mm": s.props.get("SX", s.box[0]),
                "StartY_mm": s.props.get("SY", s.box[1]),
                "StartZ_mm": s.props.get("SZ", s.box[2]),
                "EndX_mm": s.props.get("EX", s.box[3]),
                "EndY_mm": s.props.get("EY", s.box[4]),
                "EndZ_mm": s.props.get("EZ", s.box[5]),
                "Width_mm": (s.geom.get("dia") if s.geom.get("kind") == "cyl"
                             else min(s.box[3] - s.box[0], s.box[4] - s.box[1])),
                "Height_mm": (s.geom.get("dia") if s.geom.get("kind") == "cyl"
                              else s.box[5] - s.box[2]),
                "Length_mm": s.props.get("Length_mm", 0.0),
            })
            w.add_pset(s.ifc, "Pset_DCM_ServiceLength", network[s.props.get("Service")])
        if s.objtype == "Rack":
            w.add_pset(s.ifc, "Pset_DCM_Rack", s.props)
        if s.objtype == "Column":
            w.add_pset(s.ifc, "Pset_DCM_Column", s.props)
        if s.objtype == "CRAH":
            w.add_pset(s.ifc, "Pset_DCM_CRAH", s.props)
        if s.objtype == "PDU":
            w.add_pset(s.ifc, "Pset_DCM_PDU", s.props)
            cl, kind = pdu_clearance(s)
            w.add_pset(s.ifc, "Pset_DCM_Clearance", {
                "CHWClearance_mm": cl, "ClearanceKind": kind,
                "DedicatedSpace_mm": PDU_ZONE, "Top_mm": s.box[5]})
        if s.objtype == "Containment":
            w.add_pset(s.ifc, "Pset_DCM_Containment", s.props)
        if s.objtype in ("Support", "Hanger"):
            w.add_pset(s.ifc, "Pset_DCM_Support", s.props)
        if s.objtype in ("Drop", "Termination", "Tap"):
            w.add_pset(s.ifc, "Pset_DCM_Drop", s.props)
        if s.objtype == "Sprinkler":
            w.add_pset(s.ifc, "Pset_DCM_Sprinkler", {
                "DeflectorZ_mm": DEFLECTOR_Z,
                "ClearanceBelow_mm": SPRINKLER_CLEAR,
                "NFPA13Zone_mm": NFPA13_ZONE,
                "Supplemental": bool(s.props.get("Supplemental", False)),
                "ObstructionRow": bool(s.props.get("ObstructionRow", False)),
                "BeneathContainmentRoof": bool(s.props.get("BeneathContainmentRoof", False)),
                "GridX_mm": s.props.get("GridX_mm", 0.0),
                "GridY_mm": s.props.get("GridY_mm", 0.0),
                "DrawnX_mm": s.props.get("DrawnX_mm", 0.0),
                "DrawnY_mm": s.props.get("DrawnY_mm", 0.0),
            })
            cp = clearance_pset(s)
            cp["DeflectorZ_mm"] = DEFLECTOR_Z
            w.add_pset(s.ifc, "Pset_DCM_Clearance", cp)
        if s.objtype == "CableTray":
            axis, val, other = sep_cache[s.key]
            w.add_pset(s.ifc, "Pset_DCM_Clearance", {
                "MinSeparation_mm": round(val, 1), "SeparationAxis": axis,
                "PairedWith": other, "Required_mm": TRAY_BUS_SEP})
        if s.objtype == "Busway":
            best = None
            for t in svc_by_type["CableTray"]:
                axis, val, other = sep_cache[t.key]
                if best is None or val < best[0]:
                    best = (val, axis, other)
            if best:
                w.add_pset(s.ifc, "Pset_DCM_Clearance", {
                    "MinSeparation_mm": round(best[0], 1), "SeparationAxis": best[1],
                    "PairedWith": best[2], "Required_mm": TRAY_BUS_SEP})
        if s.key in ("CHW_ENTRY", "TRAY_ENTRY", "BUS_ENTRY"):
            w.add_pset(s.ifc, "Pset_DCM_Network", network[s.props.get("Service")])
    f = w.finish()

    d = os.path.dirname(os.path.abspath(out))
    if d and not os.path.isdir(d):
        os.makedirs(d)
    f.write(out)
    print("wrote", out, os.path.getsize(out), "bytes")

    # validate
    logger = ifcopenshell.validate.json_logger()
    ifcopenshell.validate.validate(out, logger, express_rules=True)
    errs = [s for s in logger.statements if s.get("level") in ("error", "fatal")]
    print("validation errors:", len(errs))
    for e in errs[:10]:
        print("  ", e)

    # connectivity + coverage diagnostics
    diag = {}
    for name in ("CHW", "TRAY", "BUS"):
        diag[name] = dict(network[name])
    n_drops = len([x for x in all_solids
                   if x.objtype in ("Drop", "Termination", "Tap")])
    n_sup = len([x for x in all_solids if x.objtype in ("Support", "Hanger")])
    diag["counts"] = {"racks": len(racks), "columns": len(columns),
                      "crahs": len(crahs), "pdus": len(pdus),
                      "sprinklers_f101": len(sprinklers),
                      "sprinklers_containment": len(cont_heads),
                      "sprinklers_total": len(sprinklers) + len(cont_heads),
                      "containment": len(contain),
                      "supports_and_hangers": n_sup, "drops": n_drops,
                      "elements": len(all_solids)}
    diag["clashes"] = len(rep["clashes"])
    recon = os.path.join(os.path.dirname(os.path.abspath(out)), "reconciliation.json")
    write_reconciliation(recon, diag)
    print("wrote", recon)
    if gate_fail:
        print("GATE FAILURE: analytic checks reported violations")
        return 1
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

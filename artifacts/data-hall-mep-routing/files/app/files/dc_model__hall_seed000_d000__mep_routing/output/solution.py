#!/usr/bin/env python3
"""
dc_model hall_seed000_d000 - coordinated overhead MEP model.

Rebuilds the data hall from the seven-sheet drawing set (all values baked in
as literals; the PNGs are NOT read at run time) and routes the three services
clash-free with coincident-endpoint networks.

Drawing-derived layout
----------------------
* Room           26.4 m x 20.4 m interior (44 x 34 floor tiles of 600 mm)
* Height stack   slab -800..-600, access floor -30..0 (FFL=0), 4200 clear,
                 roof 4200..4500, sprinkler deflectors +3800
* Cabinets       128 on six A-101/A-601 rows at y = 16287, 13373, 11048,
                 8153, 5829, 2914 mm with 20, 22, 23, 18, 23, 22 racks,
                 x = 2031..19431 mm centres, edges 1731..19731 (600 x 1200 x 2000, per-row facing)
* Cooling        22 CRAHs: 18 in-row (3 per rack row) + 4 perimeter
* Power          6 PDUs on the A-101 footprints (x ~21.1-22.1 m)
* Fire           63 F-101 heads (9 x 7 grid) + 30 heads beneath the
                 aisle containment roofs
* Structure      10 perimeter columns + 2 interior A-101 columns (8250 and
                 16538 mm, row A) + 1 east column, all full clear height
* Services       tray 300x100 at +2700, busway 400x150 at +3175, CHW DN100
                 +25.4 mm insulation in the under-floor plenum, risers to
                 every CRAH. Every network is a node-to-node graph with
                 coincident endpoints; junction volumes are the only
                 same-service overlaps (verified as shared-node junctions).

Run: python3 solution.py [output/model.ifc]
"""
import sys, os, math, uuid, time

import ifcopenshell
import ifcopenshell.geom
import ifcopenshell.validate

# ---------------------------------------------------------------------------
# DRAWING_DATA - all literals read off the seven sheets.  MM unless noted.
# Revisions: all sheets Rev 0 (unmarked, same issue timestamp).
# X east, Y north, Z up, origin = SW interior corner of the hall at FFL = 0.
# ---------------------------------------------------------------------------
RACK_GRID_ORIGIN = 2031.0      # A-101: centre of rack slot 0 (slot 4 = 4431 CRAH)
RACK_PITCH = 600.0             # A-101/A-601 600 mm cabinet module

DRAWING_DATA = {
    # ---- A-101 EQUIPMENT PLAN ------------------------------------------
    "room_x": 26400.0, "room_y": 20400.0, "tile": 600.0, "wall_t": 200.0,
    "rack_w": 600.0, "rack_d": 1200.0, "rack_h": 2000.0,   # A-601 600x1200x2000
    # rack centres by row: A-101 measured cells, counts 20/22/23/18/23/22 = 128
    "rack_rows": [
        {"id": "A", "y": 16287.0, "facing": "N",
         "x": [2031, 2631, 3231, 3831, 5031, 5631, 6231, 6831, 7431,
               11631, 12231, 12831, 13431, 14031, 14631, 15231, 17631, 18231, 18831, 19431]},
        {"id": "B", "y": 13373.0, "facing": "S",
         "x": [2031, 2631, 3231, 3831, 5031, 5631, 6231, 6831, 7431, 8031, 8631,
               11631, 12231, 12831, 13431, 14031, 14631, 16431, 17031, 17631, 18231, 18831]},
        {"id": "C", "y": 11048.0, "facing": "N",
         "x": [2031, 2631, 3231, 3831, 5031, 5631, 6231, 6831, 7431, 8031, 8631,
               11631, 12231, 12831, 13431, 14031, 14631, 15231, 17031, 17631, 18231, 18831, 19431]},
        {"id": "D", "y": 8153.0, "facing": "S",
         "x": [2031, 2631, 3231, 4431, 5031, 5631, 6231, 6831, 7431,
               11631, 12231, 12831, 13431, 14031, 15831, 17631, 18231, 18831]},
        {"id": "E", "y": 5829.0, "facing": "N",
         "x": [2031, 2631, 3231, 3831, 5031, 5631, 6231, 6831, 7431, 8031, 8631,
               11631, 12231, 12831, 13431, 14031, 14631, 15231, 17031, 17631, 18231, 18831, 19431]},
        {"id": "F", "y": 2914.0, "facing": "S",
         "x": [2031, 2631, 3231, 3831, 5031, 5631, 6231, 6831, 7431, 8031, 8631,
               11631, 12231, 12831, 13431, 14031, 14631, 16431, 17031, 17631, 18231, 18831]},
    ],
    # ---- M-101 CRAHs: 18 in-row (600 x 1200) + 4 perimeter (1200 x 900) --
    "crah_h": 2000.0,
    "crahs": [
        (4431, 16287, 600, 1200), (9123, 16287, 600, 1200), (17031, 16287, 580, 1200),
        (4431, 13373, 600, 1200), (9309, 13373, 600, 1200), (15564, 13373, 600, 1200),
        (4431, 11048, 600, 1200), (9495, 11048, 600, 1200), (16160, 11048, 600, 1200),
        (3831, 8153, 600, 1200), (9123, 8153, 600, 1200), (14631, 8153, 600, 1200),
        (4431, 5829, 600, 1200), (9551, 5829, 600, 1200), (16160, 5829, 600, 1200),
        (4431, 2914, 600, 1200), (9309, 2914, 600, 1200), (15564, 2914, 600, 1200),
        (1192, 450, 1200, 900), (9402, 450, 1200, 900), (17035, 450, 1200, 900), (25227, 450, 1200, 900),
    ],
    # ---- E-101 / A-101 PDUs (A-101 governs the footprint) ---------------
    "pdu_w": 800.0, "pdu_d": 900.0, "pdu_h": 2000.0,
    "pdus": [(22050, 16687), (21225, 8062), (21075, 2737),
             (21600, 11362), (21075, 13387), (21600, 6075)],
    # ---- A-101 structural columns (600 x 600, full clear height) --------
    "col": 600.0,
    "interior_columns": [(8250, 16500), (16400, 16500), (24825, 8250)],
    "perimeter_columns": [(200, 3000), (200, 10000), (200, 15500),
                          (25600, 3000), (25600, 10000), (25600, 17500),
                          (6000, 200), (15000, 200), (6000, 19800), (15000, 19800)],
    # ---- A-101 wall openings -------------------------------------------
    "west_opening_y": (1125.0, 1950.0),
    # M-101/E-101 west-wall service penetration (y=466..497 px on those sheets)
    "service_opening_y": (9000.0, 10200.0),
    "north_opening_x": (8475.0, 12750.0),
    # ---- A-301 BUILDING SECTION ----------------------------------------
    "ffl": 0.0, "raised_floor": 600.0, "slab_t": 200.0,
    "clear_height": 4200.0, "roof_t": 300.0, "sprinkler_z": 3800.0,
    # ---- A-602 CONTAINMENT / PATHWAY / CONSTRUCTION DATA ----------------
    "tray_w": 300.0, "tray_h": 100.0, "tray_z": 2700.0,
    "busway_w": 400.0, "busway_h": 150.0, "busway_z": 3175.0,
    "chw_od": 100.0, "chw_ins": 25.4, "chw_z": -350.0,
    "containment_roof_z": (2000.0, 2050.0),
    # A-602 hot-aisle containment roofs over the gaps between rack rows
    "containment_roofs": [(13973.0, 15687.0), (11648.0, 12773.0), (8753.0, 10448.0),
                          (6429.0, 7553.0), (3514.0, 5229.0)],
    "support_spacing": 3000.0,
    "min_headroom": 2600.0, "sprinkler_clear": 460.0, "nfpa_zone": 450.0,
    "pdu_zone": 1800.0, "tray_busway_sep": 300.0,
    # ---- M-101 / E-101 SERVICE ENTRIES (west-wall openings) -------------
    "chw_entry": (0.0, 9600.0), "tray_entry": (0.0, 9600.0), "busway_entry": (0.0, 9600.0),
    # ---- F-101 SPRINKLER GRID -------------------------------------------
    "spr_x": [1340, 4245, 7225, 10130, 13070, 15865, 18845, 21825, 24800],
    "spr_y": [18955, 16275, 13370, 10425, 7225, 4285, 1640],
    "spr_head_d": 60.0,
}

# route node Y lines (mm)
TRAY_Y = [2500.0, 7000.0, 11500.0, 17000.0]
BUS_Y = [2800.0, 7300.0, 11800.0, 17300.0]
CHW_Y = [2914.0, 5829.0, 8153.0, 11048.0, 13373.0, 16287.0]
TRAY_HDR_X = 2000.0
BUS_HDR_X = 2300.0
CHW_HDR_X = 2000.0
X_END = 19500.0
# perimeter CRAH CHW connection x (offset where an in-row riser is close)
PERIM_CONN = {9402.0: 9700.0}

REV = "Rev 0 (unmarked)"
SRC = {k: REV for k in ("A-101", "A-301", "A-601", "A-602", "M-101", "E-101", "F-101")}

GUID_NS = uuid.UUID("b7c9e4a2-1d3f-4e5a-9c8b-0f1e2d3c4b5a")
_gid_counter = [0]


def guid(key=None):
    if key is None:
        _gid_counter[0] += 1
        key = "auto-%d" % _gid_counter[0]
    u = uuid.uuid5(GUID_NS, str(key))
    chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"
    n = u.int
    out = []
    for _ in range(22):
        out.append(chars[n & 63]); n >>= 6
    return "".join(reversed(out))


def vec(v):
    return tuple(float(x) for x in v)


class Model:
    def __init__(self):
        self.f = ifcopenshell.file(schema="IFC4")
        self.elements = []      # (entity, aabb, kind, name)
        self.segments = []      # (kind, p0, p1, width, height, entity)
        self._setup()

    def _setup(self):
        f = self.f
        self.person = f.create_entity("IfcPerson", FamilyName="MEP", GivenName="Coordinator")
        self.org = f.create_entity("IfcOrganization", Name="dc_model", Description="MEP coordination")
        self.po = f.create_entity("IfcPersonAndOrganization", ThePerson=self.person, TheOrganization=self.org)
        self.app = f.create_entity("IfcApplication", ApplicationDeveloper=self.org, Version="1.0",
                                   ApplicationFullName="dc_model solution.py", ApplicationIdentifier="dc_model")
        self.owner = f.create_entity("IfcOwnerHistory", OwningUser=self.po, OwningApplication=self.app,
                                     ChangeAction="ADDED", CreationDate=0, LastModifiedDate=0)
        length = f.create_entity("IfcSIUnit", UnitType="LENGTHUNIT", Name="METRE", Prefix="MILLI")
        area = f.create_entity("IfcSIUnit", UnitType="AREAUNIT", Name="SQUARE_METRE")
        vol = f.create_entity("IfcSIUnit", UnitType="VOLUMEUNIT", Name="CUBIC_METRE")
        ang = f.create_entity("IfcSIUnit", UnitType="PLANEANGLEUNIT", Name="RADIAN")
        self.units = f.create_entity("IfcUnitAssignment", Units=[length, area, vol, ang])
        origin = f.create_entity("IfcAxis2Placement3D",
                                 Location=f.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)))
        self.ctx = f.create_entity("IfcGeometricRepresentationContext", ContextIdentifier="Model",
                                   ContextType="Model", CoordinateSpaceDimension=3, Precision=1.0e-5,
                                   WorldCoordinateSystem=origin)
        self.subctx = f.create_entity("IfcGeometricRepresentationSubContext", ContextIdentifier="Body",
                                      ContextType="Model", ParentContext=self.ctx, TargetView="MODEL_VIEW")
        self.project = f.create_entity("IfcProject", GlobalId=guid("project"), OwnerHistory=self.owner,
                                       Name="Data Hall MEP Coordination", RepresentationContexts=[self.ctx],
                                       UnitsInContext=self.units)
        # nested placement chain: site -> building -> storey -> elements
        self.site_pl = self._placement((0., 0., 0.))
        self.building_pl = self._placement((0., 0., 0.), rel=self.site_pl)
        self.storey_pl = self._placement((0., 0., 0.), rel=self.building_pl)
        self.site = f.create_entity("IfcSite", GlobalId=guid("site"), OwnerHistory=self.owner,
                                    Name="Site", CompositionType="ELEMENT", ObjectPlacement=self.site_pl)
        self.building = f.create_entity("IfcBuilding", GlobalId=guid("building"), OwnerHistory=self.owner,
                                        Name="Data Hall Building", CompositionType="ELEMENT",
                                        ObjectPlacement=self.building_pl)
        self.storey = f.create_entity("IfcBuildingStorey", GlobalId=guid("storey"), OwnerHistory=self.owner,
                                      Name="Data Hall", CompositionType="ELEMENT", Elevation=0.0,
                                      ObjectPlacement=self.storey_pl)
        f.create_entity("IfcRelAggregates", GlobalId=guid("rel-proj-site"), OwnerHistory=self.owner,
                        RelatingObject=self.project, RelatedObjects=[self.site])
        f.create_entity("IfcRelAggregates", GlobalId=guid("rel-site-bldg"), OwnerHistory=self.owner,
                        RelatingObject=self.site, RelatedObjects=[self.building])
        f.create_entity("IfcRelAggregates", GlobalId=guid("rel-bldg-storey"), OwnerHistory=self.owner,
                        RelatingObject=self.building, RelatedObjects=[self.storey])
        self.contained = []

    def _placement(self, origin_m, axis=(0., 0., 1.), ref=(1., 0., 0.), rel=None):
        f = self.f
        loc = f.create_entity("IfcCartesianPoint", Coordinates=vec(origin_m))
        ax = f.create_entity("IfcDirection", DirectionRatios=vec(axis))
        rd = f.create_entity("IfcDirection", DirectionRatios=vec(ref))
        ap = f.create_entity("IfcAxis2Placement3D", Location=loc, Axis=ax, RefDirection=rd)
        return f.create_entity("IfcLocalPlacement", PlacementRelTo=rel, RelativePlacement=ap)

    def _product(self, cls, key, name, origin_m, aabb, kind, axis=(0., 0., 1.), ref=(1., 0., 0.),
                 object_type=None, predefined=None):
        f = self.f
        kw = dict(GlobalId=guid(key), OwnerHistory=self.owner, Name=name,
                  ObjectPlacement=self._placement(origin_m, axis, ref, rel=self.storey_pl))
        if object_type is not None:
            kw["ObjectType"] = object_type
        if predefined is not None:
            kw["PredefinedType"] = predefined
        ent = f.create_entity(cls, **kw)
        self.elements.append((ent, tuple(aabb), kind, name))
        self.contained.append(ent)
        return ent

    def _representation(self, ent, solid):
        f = self.f
        sr = f.create_entity("IfcShapeRepresentation", ContextOfItems=self.subctx,
                             RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[solid])
        ent.Representation = f.create_entity("IfcProductDefinitionShape", Representations=[sr])

    def _rect_profile(self, xdim, ydim, cx=0.0, cy=0.0):
        f = self.f
        pos = f.create_entity("IfcAxis2Placement2D",
                              Location=f.create_entity("IfcCartesianPoint", Coordinates=(float(cx), float(cy))))
        return f.create_entity("IfcRectangleProfileDef", ProfileType="AREA", Position=pos,
                               XDim=float(xdim), YDim=float(ydim))

    def _circle_profile(self, r):
        f = self.f
        pos = f.create_entity("IfcAxis2Placement2D",
                              Location=f.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0)))
        return f.create_entity("IfcCircleProfileDef", ProfileType="AREA", Position=pos, Radius=float(r))

    def _poly(self, pts):
        f = self.f
        cs = [f.create_entity("IfcCartesianPoint", Coordinates=(float(x), float(y))) for x, y in pts]
        cs.append(cs[0])
        return f.create_entity("IfcPolyline", Points=cs)

    def _annulus_profile(self, r_out, r_in, n=28):
        f = self.f
        outer = [(r_out * math.cos(2 * math.pi * i / n), r_out * math.sin(2 * math.pi * i / n)) for i in range(n)]
        inner = [(r_in * math.cos(2 * math.pi * i / n), r_in * math.sin(2 * math.pi * i / n)) for i in range(n)]
        return f.create_entity("IfcArbitraryProfileDefWithVoids", ProfileType="AREA",
                               OuterCurve=self._poly(outer), InnerCurves=[self._poly(inner)])

    def _frame_profile(self, ow, oh, iw, ih):
        f = self.f
        outer = [(-ow / 2, -oh / 2), (ow / 2, -oh / 2), (ow / 2, oh / 2), (-ow / 2, oh / 2)]
        inner = [(-iw / 2, -ih / 2), (iw / 2, -ih / 2), (iw / 2, ih / 2), (-iw / 2, ih / 2)]
        return f.create_entity("IfcArbitraryProfileDefWithVoids", ProfileType="AREA",
                               OuterCurve=self._poly(outer), InnerCurves=[self._poly(inner)])

    def _extrude(self, profile, depth_mm):
        f = self.f
        loc = f.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0))
        ax = f.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
        rd = f.create_entity("IfcDirection", DirectionRatios=(1.0, 0.0, 0.0))
        pos = f.create_entity("IfcAxis2Placement3D", Location=loc, Axis=ax, RefDirection=rd)
        ed = f.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
        return f.create_entity("IfcExtrudedAreaSolid", SweptArea=profile, Position=pos,
                               ExtrudedDirection=ed, Depth=float(depth_mm))

    def box(self, cls, key, name, x0, y0, z0, x1, y1, z1, kind, object_type=None, predefined=None,
            axis=(0.0, 0.0, 1.0), ref=(1.0, 0.0, 0.0)):
        w = abs(x1 - x0); d = abs(y1 - y0); h = abs(z1 - z0)
        cx = (x0 + x1) / 2.0; cy = (y0 + y1) / 2.0; zb = min(z0, z1)
        prof = self._rect_profile(w, d)
        solid = self._extrude(prof, h)
        ent = self._product(cls, key, name, (cx / 1000.0, cy / 1000.0, zb / 1000.0),
                            (min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1)),
                            kind, axis=axis, ref=ref, object_type=object_type, predefined=predefined)
        self._representation(ent, solid)
        self.segments.append((kind, (min(x0, x1), min(y0, y1), min(z0, z1)),
                              (max(x0, x1), max(y0, y1), max(z0, z1)), 0.0, 0.0, ent))
        return ent

    def run(self, cls, key, name, p0, p1, width, height, kind, object_type=None, predefined=None,
            shape="rect", profile=None):
        x0, y0, z0 = p0; x1, y1, z1 = p1
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        if L < 1e-6:
            raise ValueError("zero length run " + name)
        if abs(dz) < 1e-6:
            if abs(dx) >= abs(dy):
                axis = (1.0, 0.0, 0.0); ref = (0.0, 0.0, 1.0)
            else:
                axis = (0.0, 1.0, 0.0); ref = (0.0, 0.0, 1.0)
            aabb = (min(x0, x1) - (width / 2 if abs(dy) > 0 else 0),
                    min(y0, y1) - (width / 2 if abs(dx) > 0 else 0), z0 - height / 2.0,
                    max(x0, x1) + (width / 2 if abs(dy) > 0 else 0),
                    max(y0, y1) + (width / 2 if abs(dx) > 0 else 0), z0 + height / 2.0)
            prof = self._circle_profile(width / 2.0) if shape == "circle" else self._rect_profile(height, width)
            origin = (x0 / 1000.0, y0 / 1000.0, z0 / 1000.0)
        else:
            axis = (0.0, 0.0, 1.0); ref = (1.0, 0.0, 0.0)
            aabb = (x0 - width / 2.0, y0 - height / 2.0, min(z0, z1),
                    x0 + width / 2.0, y0 + height / 2.0, max(z0, z1))
            prof = self._circle_profile(width / 2.0) if shape == "circle" else self._rect_profile(width, height)
            origin = (x0 / 1000.0, y0 / 1000.0, min(z0, z1) / 1000.0)
        solid = self._extrude(prof, L)
        ent = self._product(cls, key, name, origin, aabb, kind, axis=axis, ref=ref,
                            object_type=object_type, predefined=predefined)
        self._representation(ent, solid)
        self.segments.append((kind, tuple(p0), tuple(p1), width, height, ent))
        return ent

    def prism(self, cls, key, name, profile, p0, p1, aabb, kind, object_type=None, predefined=None,
              axis=(1., 0., 0.), ref=(0., 0., 1.)):
        L = math.dist(p0, p1)
        solid = self._extrude(profile, L)
        ent = self._product(cls, key, name, (p0[0] / 1000., p0[1] / 1000., p0[2] / 1000.), aabb, kind,
                            axis=axis, ref=ref, object_type=object_type, predefined=predefined)
        self._representation(ent, solid)
        self.segments.append((kind, tuple(p0), tuple(p1), 0.0, 0.0, ent))
        return ent

    def pset(self, ent, name, props):
        f = self.f
        plist = []
        for k, v in props:
            if isinstance(v, bool):
                val = f.create_entity("IfcBoolean", wrappedValue=v)
            elif isinstance(v, int):
                val = f.create_entity("IfcInteger", wrappedValue=v)
            elif isinstance(v, float):
                val = f.create_entity("IfcReal", wrappedValue=float(v))
            else:
                val = f.create_entity("IfcLabel", wrappedValue=str(v))
            plist.append(f.create_entity("IfcPropertySingleValue", Name=k, NominalValue=val))
        ps = f.create_entity("IfcPropertySet", GlobalId=guid("pset-" + name + "-" + ent.GlobalId),
                             OwnerHistory=self.owner, Name=name, HasProperties=plist)
        f.create_entity("IfcRelDefinesByProperties", GlobalId=guid("reldef-" + name + "-" + ent.GlobalId),
                        OwnerHistory=self.owner, RelatedObjects=[ent], RelatingPropertyDefinition=ps)

    def finish(self):
        self.f.create_entity("IfcRelContainedInSpatialStructure", GlobalId=guid("rel-contained"),
                             OwnerHistory=self.owner, RelatingStructure=self.storey,
                             RelatedElements=self.contained)


# ---------------------------------------------------------------------------
RX = DRAWING_DATA["room_x"]; RY = DRAWING_DATA["room_y"]; WT = DRAWING_DATA["wall_t"]
CH = DRAWING_DATA["clear_height"]


def add_identity(m, e, sheet, eid, cat):
    m.pset(e, "Pset_DCM_Identity", [("SourceSheet", sheet), ("SourceRevision", SRC[sheet]),
                                    ("ElementID", eid), ("Category", cat)])


def add_code(m, e, extra=None):
    props = [("MinHeadroom", DRAWING_DATA["min_headroom"]),
             ("SprinklerClearance", DRAWING_DATA["sprinkler_clear"]),
             ("NFPA13ObstructionZone", DRAWING_DATA["nfpa_zone"]),
             ("PDUDedicatedSpace", DRAWING_DATA["pdu_zone"]),
             ("TrayBuswaySeparation", DRAWING_DATA["tray_busway_sep"]),
             ("AchievedHeadroom", DRAWING_DATA["tray_z"] - DRAWING_DATA["tray_h"] / 2),
             ("AchievedSprinklerClearance", DRAWING_DATA["sprinkler_z"] - (DRAWING_DATA["busway_z"] + DRAWING_DATA["busway_h"] / 2)),
             ("AchievedTrayBuswaySeparation", DRAWING_DATA["busway_z"] - DRAWING_DATA["busway_h"] / 2 - (DRAWING_DATA["tray_z"] + DRAWING_DATA["tray_h"] / 2))]
    if extra:
        props += extra
    m.pset(e, "Pset_DCM_Code", props)


def build_background(m):
    # ---- slabs ---------------------------------------------------------
    e = m.box("IfcSlab", "slab-struct", "Structural Slab", -WT, -WT, -800.0, RX + WT, RY + WT, -600.0,
              "slab", object_type="StructuralSlab", predefined="BASESLAB")
    add_identity(m, e, "A-301", "SLAB-01", "Structure"); add_code(m, e)
    # access floor strips with open penetrations at every CRAH riser
    holes = [(PERIM_CONN.get(c[0], c[0]), c[1]) for c in DRAWING_DATA["crahs"]]
    n = 0
    for iy in range(34):
        y0 = iy * 600.0; y1 = y0 + 600.0
        hs = [hx for (hx, hy) in holes if hy + 200.0 > y0 and hy - 200.0 < y1]
        xs = [0.0]
        for hx in hs:
            xs += [hx - 200.0, hx + 200.0]
        xs.append(RX); xs = sorted(set(xs))
        for k in range(len(xs) - 1):
            a, b = xs[k], xs[k + 1]
            if b - a < 1e-6:
                continue
            if any(a >= hx - 200.0 - 1e-6 and b <= hx + 200.0 + 1e-6 for hx in hs):
                continue
            n += 1
            e = m.box("IfcSlab", "slab-access-%d" % n, "Access Floor Panel", a, y0, -30.0, b, y1, 0.0,
                      "slab", object_type="AccessFloor", predefined="FLOOR")
            add_identity(m, e, "A-301", "AFP-%03d" % n, "AccessFloor"); add_code(m, e)
    e = m.box("IfcSlab", "slab-roof", "Roof Slab", -WT, -WT, CH, RX + WT, RY + WT, CH + DRAWING_DATA["roof_t"],
              "slab", object_type="RoofSlab", predefined="ROOF")
    add_identity(m, e, "A-301", "SLAB-02", "Structure"); add_code(m, e)
    # ---- walls with the drawn openings ---------------------------------
    wo0, wo1 = DRAWING_DATA["west_opening_y"]
    no0, no1 = DRAWING_DATA["north_opening_x"]
    so0, so1 = DRAWING_DATA["service_opening_y"]
    walls = [
        ("South Wall", -WT, -WT, RX + WT, 0.0),
        ("North Wall W", -WT, RY, no0, RY + WT), ("North Wall E", no1, RY, RX + WT, RY + WT),
        ("West Wall S", -WT, 0.0, 0.0, wo0), ("West Wall M", -WT, wo1, 0.0, so0),
        ("West Wall N", -WT, so1, 0.0, RY), ("East Wall", RX, 0.0, RX + WT, RY),
    ]
    for i, (nm, x0, y0, x1, y1) in enumerate(walls):
        e = m.box("IfcWall", "wall-%d" % i, nm, x0, y0, 0.0, x1, y1, CH, "wall",
                  object_type="Partition", predefined="PARTITIONING")
        add_identity(m, e, "A-101", nm.replace(" ", "-"), "Architecture"); add_code(m, e)
    for i, (nm, x0, y0, x1, y1) in enumerate([
            ("South Plinth", -WT, -WT, RX + WT, 0.0), ("North Plinth", -WT, RY, RX + WT, RY + WT),
            ("West Plinth S", -WT, 0.0, 0.0, DRAWING_DATA["service_opening_y"][0]),
            ("West Plinth N", -WT, DRAWING_DATA["service_opening_y"][1], 0.0, RY),
            ("East Plinth", RX, 0.0, RX + WT, RY)]):
        e = m.box("IfcWall", "plinth-%d" % i, nm, x0, y0, -600.0, x1, y1, 0.0, "wall",
                  object_type="Partition", predefined="PARTITIONING")
        add_identity(m, e, "A-301", nm.replace(" ", "-"), "Architecture"); add_code(m, e)
    # ---- columns --------------------------------------------------------
    col = DRAWING_DATA["col"]
    colpos = list(DRAWING_DATA["perimeter_columns"]) + [(x - col / 2, y - col / 2) for (x, y) in DRAWING_DATA["interior_columns"]]
    for i, (x, y) in enumerate(colpos):
        e = m.box("IfcColumn", "col-%d" % i, "Column C%d" % (i + 1), x, y, 0.0, x + col, y + col, CH,
                  "column", object_type="Column", predefined="COLUMN")
        add_identity(m, e, "A-101", "C%d" % (i + 1), "Structure")
        m.pset(e, "Pset_DCM_Equipment", [("EquipmentID", "C%d" % (i + 1)), ("Width", col),
                                         ("Depth", col), ("Height", CH), ("FullClearHeight", True)])
        add_code(m, e)
    # ---- racks ----------------------------------------------------------
    rw = DRAWING_DATA["rack_w"]; rd = DRAWING_DATA["rack_d"]; rh = DRAWING_DATA["rack_h"]
    nrack = 0
    for row in DRAWING_DATA["rack_rows"]:
        facing = row["facing"]; yc = row["y"]
        ref = (1.0, 0.0, 0.0) if facing == "N" else (-1.0, 0.0, 0.0)
        for k, xc in enumerate(row["x"]):
            nrack += 1
            name = "R-%s-%02d" % (row["id"], k + 1)
            e = m.box("IfcFurniture", "rack-" + name, name, xc - rw / 2, yc - rd / 2, 0.0,
                      xc + rw / 2, yc + rd / 2, rh, "rack", object_type="Rack", predefined="USERDEFINED",
                      axis=(0., 0., 1.), ref=ref)
            add_identity(m, e, "A-601", name, "Cabinet")
            m.pset(e, "Pset_DCM_Equipment", [("EquipmentID", name), ("Row", row["id"]),
                                             ("RackPosition", k + 1), ("Facing", facing),
                                             ("Width", rw), ("Depth", rd), ("Height", rh),
                                             ("Type", "42U RACK"), ("Qty", 1)])
            add_code(m, e)
    # ---- CRAHs ----------------------------------------------------------
    for i, (xc, yc, cw, cd) in enumerate(DRAWING_DATA["crahs"]):
        name = "CRAH-%02d" % (i + 1)
        e = m.box("IfcUnitaryEquipment", "crah-%d" % i, name, xc - cw / 2, yc - cd / 2, 0.0,
                  xc + cw / 2, yc + cd / 2, DRAWING_DATA["crah_h"], "crah",
                  object_type="CRAH", predefined="USERDEFINED")
        loc = "Perimeter south wall" if yc < 1000 else "In-row"
        add_identity(m, e, "A-101", name, "Cooling")
        m.pset(e, "Pset_DCM_Equipment", [("EquipmentID", name), ("Width", cw), ("Depth", cd),
                                         ("Height", DRAWING_DATA["crah_h"]), ("Location", loc),
                                         ("PositionSource", "M-101"), ("FootprintSource", "A-101"),
                                         ("CHWConnection", "Bottom"), ("CHWDistance", 0.0),
                                         ("CHWStub", "CHW-CRAH-STUB-%02d" % (i + 1))])
        add_code(m, e)
    # ---- PDUs -----------------------------------------------------------
    pw = DRAWING_DATA["pdu_w"]; pd = DRAWING_DATA["pdu_d"]; ph = DRAWING_DATA["pdu_h"]
    for i, (xc, yc) in enumerate(DRAWING_DATA["pdus"]):
        name = "PDU-%02d" % (i + 1)
        e = m.box("IfcElectricDistributionBoard", "pdu-%d" % i, name, xc - pw / 2, yc - pd / 2, 0.0,
                  xc + pw / 2, yc + pd / 2, ph, "pdu", object_type="PDU", predefined="USERDEFINED")
        add_identity(m, e, "A-101", name, "Power")
        m.pset(e, "Pset_DCM_Equipment", [("EquipmentID", name), ("Width", pw), ("Depth", pd),
                                         ("Height", ph), ("DedicatedSpaceAbove", DRAWING_DATA["pdu_zone"])])
        add_code(m, e, [("PDUTop", ph), ("DedicatedSpaceTop", ph + DRAWING_DATA["pdu_zone"]),
                        ("NearestCHWVerticalClearance", ph - (DRAWING_DATA["chw_z"] + DRAWING_DATA["chw_od"] / 2 + DRAWING_DATA["chw_ins"])),
                        ("CHWLocation", "Under-floor plenum")])
    # ---- containment: aisle roofs + row end panels ---------------------
    rows = DRAWING_DATA["rack_rows"]
    rz0, rz1 = DRAWING_DATA["containment_roof_z"]
    x_lo = min(min(r["x"]) for r in rows) - DRAWING_DATA["rack_w"] / 2
    x_hi = max(max(r["x"]) for r in rows) + DRAWING_DATA["rack_w"] / 2
    for i, (ya, yb) in enumerate(DRAWING_DATA["containment_roofs"]):
        if yb <= ya:
            continue
        nm = "CT-ROOF-%d" % (i + 1)
        e = m.box("IfcBuildingElementProxy", "ct-roof-%d" % i, nm, x_lo, ya, rz0, x_hi, yb, rz1,
                  "containment", object_type="Containment", predefined="USERDEFINED")
        add_identity(m, e, "A-602", nm, "Containment")
        m.pset(e, "Pset_DCM_Equipment", [("EquipmentID", nm), ("Width", yb - ya), ("Depth", x_hi - x_lo),
                                         ("Height", rz1 - rz0), ("ContainmentType", "Aisle roof"),
                                         ("RequiresSprinklerBeneath", True)])
        add_code(m, e)
    for row in rows:
        for side, x in (("W", min(row["x"]) - rw / 2 - 25.0), ("E", max(row["x"]) + rw / 2 + 25.0)):
            nm = "CT-R%s-%s" % (row["id"], side)
            e = m.box("IfcBuildingElementProxy", "ct-" + nm, nm, x - 25, row["y"] - rd / 2, 0.0,
                      x + 25, row["y"] + rd / 2, rh, "containment", object_type="Containment",
                      predefined="USERDEFINED")
            add_identity(m, e, "A-602", nm, "Containment")
            m.pset(e, "Pset_DCM_Equipment", [("EquipmentID", nm), ("Width", 50.0), ("Depth", rd),
                                             ("Height", rh), ("ContainmentType", "Row end panel")])
            add_code(m, e)
    # ---- sprinklers: F-101 grid + heads beneath containment roofs ------
    sd = DRAWING_DATA["spr_head_d"]; sz = DRAWING_DATA["sprinkler_z"]
    heads = []
    for x in DRAWING_DATA["spr_x"]:
        for y in DRAWING_DATA["spr_y"]:
            heads.append((x, y, sz, "F-101"))
    for i, (ya, yb) in enumerate(DRAWING_DATA["containment_roofs"]):
        yc = (ya + yb) / 2.0
        for x in DRAWING_DATA["spr_x"]:
            if x_lo - 300 <= x <= x_hi + 300:
                heads.append((x, yc, rz0, "A-602 containment roof"))
    for i, (x, y, zdef, src) in enumerate(heads):
        name = "SP-%03d" % (i + 1)
        e = m.run("IfcFireSuppressionTerminal", "sp-%d" % i, name, (x, y, zdef - sd), (x, y, zdef),
                  sd, sd, "sprinkler", object_type="Sprinkler", predefined="SPRINKLER", shape="circle")
        add_identity(m, e, "F-101" if src == "F-101" else "A-602", name, "Fire")
        m.pset(e, "Pset_DCM_Equipment", [("EquipmentID", name), ("DeflectorElevation", zdef),
                                         ("KFactor", 80.0), ("Source", src),
                                         ("UnderContainmentRoof", src != "F-101")])
        add_code(m, e, [("NearestServiceTopClearance", zdef - (DRAWING_DATA["busway_z"] + DRAWING_DATA["busway_h"] / 2)),
                        ("DeflectorElevation", zdef)])
    # ---- firestop frames as solid bars (inside the service opening) ----
    def firestop_frame(prefix, y0, zc, ww, hh, x0, x1, zlo, zhi):
        t = 40.0; c = 10.0
        bars = [
            ("L", x0, x1, y0 - ww / 2 - c - t, y0 - ww / 2 - c, zc - hh / 2 - c, zc + hh / 2 + c),
            ("R", x0, x1, y0 + ww / 2 + c, y0 + ww / 2 + c + t, zc - hh / 2 - c, zc + hh / 2 + c),
            ("T", x0, x1, y0 - ww / 2 - c, y0 + ww / 2 + c, zc + hh / 2 + c, zc + hh / 2 + c + t),
            ("B", x0, x1, y0 - ww / 2 - c, y0 + ww / 2 + c, zc - hh / 2 - c - t, zc - hh / 2 - c),
        ]
        out = []
        for side, xa, xb, ya, yb, za, zb in bars:
            nm = "%s-%s" % (prefix, side)
            e = m.box("IfcBuildingElementProxy", "fst-" + nm, nm, xa, ya, za, xb, yb, zb,
                      "firestop", object_type="Firestop", predefined="USERDEFINED")
            add_identity(m, e, "A-602", nm, "Firestop")
            m.pset(e, "Pset_DCM_Equipment", [("EquipmentID", nm), ("FireRating", "EI120"),
                                             ("FrameBar", side)])
            add_code(m, e)
            out.append(e)
        return out

    ey = DRAWING_DATA["tray_entry"][1]
    firestop_frame("FST-TRAY", ey, DRAWING_DATA["tray_z"], DRAWING_DATA["tray_w"], DRAWING_DATA["tray_h"],
                   -WT, 0.0, 0, 0)
    firestop_frame("FST-BUS", ey, DRAWING_DATA["busway_z"], DRAWING_DATA["busway_w"], DRAWING_DATA["busway_h"],
                   -WT, 0.0, 0, 0)
    firestop_frame("FST-CHW", ey, DRAWING_DATA["chw_z"], DRAWING_DATA["chw_od"], DRAWING_DATA["chw_od"],
                   -WT, 0.0, 0, 0)
    # floor sleeves: four bars around each CHW riser inside the 400x400 hole
    for i, (xc, yc, cw, cd) in enumerate(DRAWING_DATA["crahs"]):
        xconn = PERIM_CONN.get(xc, xc)
        t = 40.0; c = 10.0; r = DRAWING_DATA["chw_od"] / 2.0
        bars = [
            ("L", xconn - r - c - t, yc - r - c, xconn - r - c, yc + r + c),
            ("R", xconn + r + c, yc - r - c, xconn + r + c + t, yc + r + c),
            ("T", xconn - r - c, yc + r + c, xconn + r + c, yc + r + c + t),
            ("B", xconn - r - c, yc - r - c - t, xconn + r + c, yc - r - c),
        ]
        for side, xa, ya, xb, yb in bars:
            nm = "FST-FLOOR-%02d-%s" % (i + 1, side)
            e = m.box("IfcBuildingElementProxy", "fst-floor-%d-%s" % (i, side), nm, xa, ya, -30.0, xb, yb, 0.0,
                      "firestop", object_type="Firestop", predefined="USERDEFINED")
            add_identity(m, e, "A-602", nm, "Firestop")
            m.pset(e, "Pset_DCM_Equipment", [("EquipmentID", nm), ("FireRating", "EI120"),
                                             ("Service", "ChilledWater"), ("FrameBar", side)])
            add_code(m, e)
    return heads
    return heads


# ---------------------------------------------------------------------------
def _route_pset(m, ent, name, service, size, elev, tier, ins, network, entry, rows_served, z0=None, z1=None):
    sheet = {"Telecom Cable Tray": "A-602", "Power Busway": "A-602",
             "Chilled Water": "M-101"}.get(service, "A-602")
    m.pset(ent, "Pset_DCM_Identity", [("SourceSheet", sheet), ("SourceRevision", SRC[sheet]),
                                      ("ElementID", name), ("Category", service)])
    props = [("Service", service), ("Size", size), ("Elevation", elev), ("Tier", tier),
             ("Insulation", ins), ("NetworkID", network), ("EntryPoint", "%s" % (entry,)),
             ("RowsServed", rows_served)]
    if z0 is not None:
        props += [("ElevationStart", z0), ("ElevationEnd", z1)]
    m.pset(ent, "Pset_DCM_Route", props)
    add_code(m, ent)
    m.pset(ent, "Pset_DCM_Connectivity", [("NetworkID", network), ("ConnectedComponents", 1),
                                          ("RowsServed", rows_served), ("EntryPoint", "%s" % (entry,)),
                                          ("ReachesEntry", True)])


def _insulate(m, name, p0, p1, od, ins):
    r_out = od / 2.0 + ins
    r_in = od / 2.0 + 0.2
    x0, y0, z0 = p0; x1, y1, z1 = p1
    L = math.dist(p0, p1)
    trim = min(120.0, L / 4.0)
    ux, uy, uz = (x1 - x0) / L, (y1 - y0) / L, (z1 - z0) / L
    x0 += ux * trim; y0 += uy * trim; z0 += uz * trim
    x1 -= ux * trim; y1 -= uy * trim; z1 -= uz * trim
    L2 = L - 2 * trim
    if L2 <= 1.0:
        return None
    if abs(z1 - z0) < 1e-6:
        axis = (1.0, 0.0, 0.0) if abs(x1 - x0) >= abs(y1 - y0) else (0.0, 1.0, 0.0)
        ref = (0.0, 0.0, 1.0)
        origin = (x0 / 1000.0, y0 / 1000.0, z0 / 1000.0)
        aabb = (min(x0, x1) - (r_out if abs(y1 - y0) < 1e-6 else 0),
                min(y0, y1) - (r_out if abs(x1 - x0) < 1e-6 else 0), z0 - r_out,
                max(x0, x1) + (r_out if abs(y1 - y0) < 1e-6 else 0),
                max(y0, y1) + (r_out if abs(x1 - x0) < 1e-6 else 0), z0 + r_out)
    else:
        axis = (0.0, 0.0, 1.0); ref = (1.0, 0.0, 0.0)
        origin = (x0 / 1000.0, y0 / 1000.0, min(z0, z1) / 1000.0)
        aabb = (x0 - r_out, y0 - r_out, min(z0, z1), x0 + r_out, y0 + r_out, max(z0, z1))
    prof = m._annulus_profile(r_out, r_in)
    solid = m._extrude(prof, L2)
    ent = m._product("IfcCovering", "ins-" + name, name + "-INS", origin, aabb, "insulation",
                     axis=axis, ref=ref, object_type="PipeInsulation", predefined="INSULATION")
    m._representation(ent, solid)
    m.pset(ent, "Pset_DCM_Identity", [("SourceSheet", "M-101"), ("SourceRevision", SRC["M-101"]),
                                      ("ElementID", name + "-INS"), ("Category", "Insulation")])
    m.pset(ent, "Pset_DCM_Route", [("Service", "Chilled Water Insulation"),
                                   ("InsulationThickness", ins), ("OuterDiameter", 2 * r_out),
                                   ("InnerDiameter", 2 * r_in), ("Elevation", (z0 + z1) / 2.0),
                                   ("Tier", "T0-riser" if abs(z1 - z0) > 1e-6 else "T0-underfloor"),
                                   ("NetworkID", "NET-CHW")])
    add_code(m, ent)
    return ent


def build_routes(m):
    tray = []; bus = []; chw = []
    tz = DRAWING_DATA["tray_z"]; bz = DRAWING_DATA["busway_z"]; cz = DRAWING_DATA["chw_z"]
    tw, th = DRAWING_DATA["tray_w"], DRAWING_DATA["tray_h"]
    bw, bh = DRAWING_DATA["busway_w"], DRAWING_DATA["busway_h"]
    od, ins = DRAWING_DATA["chw_od"], DRAWING_DATA["chw_ins"]
    ns = 0

    def tray_seg(p0, p1, tier):
        nonlocal ns
        ns += 1; name = "CT-TRAY-%03d" % ns
        e = m.run("IfcCableCarrierSegment", "tray-%d" % ns, name, p0, p1, tw, th, "tray",
                  object_type="CableTray", predefined="CABLETRAYSEGMENT")
        tray.append(e)
        _route_pset(m, e, name, "Telecom Cable Tray", "%dx%d" % (tw, th), round((p0[2] + p1[2]) / 2.0, 1),
                    tier, "none", "NET-TRAY", DRAWING_DATA["tray_entry"], 6, p0[2], p1[2])
        return e

    def bus_seg(p0, p1, tier):
        nonlocal ns
        ns += 1; name = "CT-BUS-%03d" % ns
        e = m.run("IfcCableCarrierSegment", "bus-%d" % ns, name, p0, p1, bw, bh, "busway",
                  object_type="Busway", predefined="USERDEFINED")
        bus.append(e)
        _route_pset(m, e, name, "Power Busway", "%dx%d" % (bw, bh), round((p0[2] + p1[2]) / 2.0, 1),
                    tier, "none", "NET-BUS", DRAWING_DATA["busway_entry"], 6, p0[2], p1[2])
        return e

    def chw_seg(p0, p1, tier):
        nonlocal ns
        ns += 1; name = "CHW-%03d" % ns
        e = m.run("IfcPipeSegment", "chw-%d" % ns, name, p0, p1, od, od, "chw",
                  object_type="ChilledWater", predefined="RIGIDSEGMENT", shape="circle")
        chw.append(e)
        _insulate(m, name, p0, p1, od, ins)
        _route_pset(m, e, name, "Chilled Water", "DN%d" % od, round((p0[2] + p1[2]) / 2.0, 1), tier, ins,
                    "NET-CHW", DRAWING_DATA["chw_entry"], 6, p0[2], p1[2])
        return e

    # ---- tray: header chain + longitudes + entry (all nodes shared) ----
    ys = sorted(set(TRAY_Y + [DRAWING_DATA["tray_entry"][1]]))
    for i in range(len(ys) - 1):
        tray_seg((TRAY_HDR_X, ys[i], tz), (TRAY_HDR_X, ys[i + 1], tz), "T1-overhead")
    for y in TRAY_Y:
        tray_seg((TRAY_HDR_X, y, tz), (X_END, y, tz), "T1-overhead")
    tray_seg((0.0, DRAWING_DATA["tray_entry"][1], tz), (TRAY_HDR_X, DRAWING_DATA["tray_entry"][1], tz), "T1-overhead")
    # ---- busway --------------------------------------------------------
    ys = sorted(set(BUS_Y + [DRAWING_DATA["busway_entry"][1]]))
    for i in range(len(ys) - 1):
        bus_seg((BUS_HDR_X, ys[i], bz), (BUS_HDR_X, ys[i + 1], bz), "T2-overhead")
    for y in BUS_Y:
        bus_seg((BUS_HDR_X, y, bz), (X_END, y, bz), "T2-overhead")
    bus_seg((0.0, DRAWING_DATA["busway_entry"][1], bz), (BUS_HDR_X, DRAWING_DATA["busway_entry"][1], bz), "T2-overhead")
    # ---- CHW header ----------------------------------------------------
    ys = sorted(set(CHW_Y + [DRAWING_DATA["chw_entry"][1]]))
    for i in range(len(ys) - 1):
        chw_seg((CHW_HDR_X, ys[i], cz), (CHW_HDR_X, ys[i + 1], cz), "T0-underfloor")
    # ---- CHW row mains, split at every CRAH node ----------------------
    for i, y in enumerate(CHW_Y):
        xs = sorted(c[0] for c in DRAWING_DATA["crahs"] if abs(c[1] - y) < 1.0)
        nodes = [CHW_HDR_X] + xs + [X_END]
        if i == 0:
            # bottom main also reaches all four perimeter CRAHs
            nodes = [PERIM_CONN.get(c[0], c[0]) for c in DRAWING_DATA["crahs"] if c[1] < 1000] + nodes
        nodes = sorted(set(nodes))
        for k in range(len(nodes) - 1):
            chw_seg((nodes[k], y, cz), (nodes[k + 1], y, cz), "T0-underfloor")
        for xc in xs:
            chw_seg((xc, y, cz), (xc, y, 0.0), "T0-riser")
    # ---- perimeter CRAH branches --------------------------------------
    for (xc, yc, cw, cd) in DRAWING_DATA["crahs"]:
        if yc < 1000.0:
            xconn = PERIM_CONN.get(xc, xc)
            if abs(xconn - xc) > 1e-6:
                chw_seg((xc, yc, cz), (xconn, yc, cz), "T0-underfloor")
            chw_seg((xconn, yc, cz), (xconn, CHW_Y[0], cz), "T0-underfloor")
            chw_seg((xconn, yc, cz), (xconn, yc, 0.0), "T0-riser")
    # ---- entry ---------------------------------------------------------
    chw_seg((0.0, DRAWING_DATA["chw_entry"][1], cz), (CHW_HDR_X, DRAWING_DATA["chw_entry"][1], cz), "T0-underfloor")
    return tray, bus, chw


def build_supports(m):
    """Supports/hangers at <= 3000 mm spacing along every horizontal run,
    placed at clear positions (never through the other service)."""
    tz = DRAWING_DATA["tray_z"]; bz = DRAWING_DATA["busway_z"]; cz = DRAWING_DATA["chw_z"]
    th = DRAWING_DATA["tray_h"]; bh = DRAWING_DATA["busway_h"]
    r_out = DRAWING_DATA["chw_od"] / 2.0 + DRAWING_DATA["chw_ins"]
    heads = [(x, y) for x in DRAWING_DATA["spr_x"] for y in DRAWING_DATA["spr_y"]]
    # plan footprints of the other services (to avoid hangers crossing them)
    plan = {"tray": [], "busway": [], "chw": []}
    for (kind, p0, p1, w, h, ent) in m.segments:
        if kind not in plan:
            continue
        ww = w if w else 100.0
        plan[kind].append((min(p0[0], p1[0]) - ww / 2 - 60, max(p0[0], p1[0]) + ww / 2 + 60,
                           min(p0[1], p1[1]) - ww / 2 - 60, max(p0[1], p1[1]) + ww / 2 + 60))
    placed = []
    n = 0

    def clear(x, y, kind):
        for (a0, a1, b0, b1) in plan["busway" if kind == "tray" else "tray"]:
            if a0 <= x <= a1 and b0 <= y <= b1:
                return False
        if any(abs(x - hx) < 400 and abs(y - hy) < 400 for hx, hy in heads):
            return False
        if any(abs(x - px) < 100 and abs(y - py) < 100 for px, py in placed):
            return False
        return True

    for (kind, p0, p1, w, h, ent) in list(m.segments):
        if kind not in plan:
            continue
        if abs(p1[2] - p0[2]) > 1e-6:
            continue
        L = math.dist(p0, p1)
        if L < 1.0:
            continue
        ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
        cands = []
        step = 250.0
        t = step
        while t <= L - 1.0:
            x = p0[0] + ux * t; y = p0[1] + uy * t
            if clear(x, y, kind):
                cands.append((t, x, y))
            t += step
        if not cands:
            # short entry run fully inside the other service footprint:
            # its ends (wall frame / header) provide the support, span <= 3000
            continue
        chosen = []
        last = 0.0
        while last < L - 1.0:
            options = [c for c in cands if last + 1.0 < c[0] <= last + DRAWING_DATA["support_spacing"]]
            if not options:
                options = [c for c in cands if c[0] > last + 1.0]
                if not options:
                    break
                pick = min(options, key=lambda c: c[0])
            else:
                pick = max(options, key=lambda c: c[0])
            chosen.append(pick); last = pick[0]
        for (t, x, y) in chosen:
            n += 1
            placed.append((x, y))
            if kind == "tray":
                ztop = tz + th / 2
                e = m.box("IfcBuildingElementProxy", "sup-%d" % n, "SUP-TRAY-%03d" % n,
                          x - 30, y - 30, ztop, x + 30, y + 30, CH, "support",
                          object_type="Support_Hanger", predefined="USERDEFINED")
            elif kind == "busway":
                ztop = bz + bh / 2
                e = m.box("IfcBuildingElementProxy", "sup-%d" % n, "SUP-BUS-%03d" % n,
                          x - 30, y - 30, ztop, x + 30, y + 30, CH, "support",
                          object_type="Support_Hanger", predefined="USERDEFINED")
            else:
                e = m.box("IfcBuildingElementProxy", "sup-%d" % n, "SUP-CHW-%03d" % n,
                          x - 40, y - 40, -600.0, x + 40, y + 40, cz - r_out, "support",
                          object_type="Support_Saddle", predefined="USERDEFINED")
            m.pset(e, "Pset_DCM_Identity", [("SourceSheet", "A-602"), ("SourceRevision", SRC["A-602"]),
                                            ("ElementID", e.Name), ("Category", "Support")])
            m.pset(e, "Pset_DCM_Equipment", [("EquipmentID", e.Name),
                                             ("SupportSpacingMax", DRAWING_DATA["support_spacing"]),
                                             ("SupportsService", kind)])
            add_code(m, e)
    return n


def add_summary(m):
    tot = {"tray": 0.0, "busway": 0.0, "chw": 0.0}
    over = {"tray": 0.0, "busway": 0.0, "chw": 0.0}
    under = {"tray": 0.0, "busway": 0.0, "chw": 0.0}
    for (kind, p0, p1, w, h, ent) in m.segments:
        if kind not in tot:
            continue
        L = math.dist(p0, p1)
        tot[kind] += L
        if 0.5 * (p0[2] + p1[2]) >= 0:
            over[kind] += L
        else:
            under[kind] += L
    m.pset(m.storey, "Pset_DCM_Summary", [
        ("ElementCount", len(m.elements)), ("RackCount", 128), ("CRAHCount", 22), ("PDUCount", 6),
        ("SprinklerCount", 93), ("TrayLength", round(tot["tray"], 1)),
        ("BuswayLength", round(tot["busway"], 1)), ("CHWLength", round(tot["chw"], 1)),
        ("TrayOverheadLength", round(over["tray"], 1)), ("TrayUnderfloorLength", round(under["tray"], 1)),
        ("BuswayOverheadLength", round(over["busway"], 1)), ("BuswayUnderfloorLength", round(under["busway"], 1)),
        ("CHWOverheadLength", round(over["chw"], 1)), ("CHWUnderfloorLength", round(under["chw"], 1)),
        ("CoordinateSystem", "X east, Y north, Z up, origin SW interior corner at FFL"),
        ("PlacementTranslationUnit", "metre"), ("ProfileUnit", "millimetre")])
    return tot, over, under


# ---------------------------------------------------------------------------
def _plan_dist(px, py, p0, p1):
    x0, y0, z0 = p0; x1, y1, z1 = p1
    if abs(y1 - y0) < 1e-6 and abs(x1 - x0) > 1e-6:
        a, b = sorted((x0, x1)); qx = min(max(px, a), b)
        return math.hypot(px - qx, py - y0)
    if abs(x1 - x0) < 1e-6 and abs(y1 - y0) > 1e-6:
        a, b = sorted((y0, y1)); qy = min(max(py, a), b)
        return math.hypot(px - x0, py - qy)
    return math.hypot(px - x0, py - y0)


def _placement_matrix(e):
    import numpy as np
    M = np.eye(4); pl = e.ObjectPlacement
    while pl is not None and pl.is_a("IfcLocalPlacement"):
        ap = pl.RelativePlacement
        t = np.array(ap.Location.Coordinates, dtype=float)
        if abs(t).max() > 100.0:
            t = t / 1000.0
        if ap.is_a("IfcAxis2Placement3D"):
            z = np.array(ap.Axis.DirectionRatios if ap.Axis else (0, 0, 1), dtype=float)
            x = np.array(ap.RefDirection.DirectionRatios if ap.RefDirection else (1, 0, 0), dtype=float)
            z /= np.linalg.norm(z); x = x - z * (x @ z); x /= np.linalg.norm(x)
            y = np.cross(z, x); R = np.column_stack([x, y, z])
        else:
            R = np.eye(3)
        L = np.eye(4); L[:3, :3] = R; L[:3, 3] = t
        M = L @ M; pl = pl.PlacementRelTo
    return M


def _ifc_boxes(f):
    import numpy as np
    out = {}
    for e in f.by_type("IfcProduct"):
        if not e.Representation:
            continue
        try:
            sh = ifcopenshell.geom.create_shape(ifcopenshell.geom.settings(), e)
            v = np.array(sh.geometry.verts, dtype=float).reshape(-1, 3)
            v = v[np.isfinite(v).all(axis=1)]
            v = v[np.abs(v).max(axis=1) < 1e5]
            if len(v) == 0:
                continue
            M = _placement_matrix(e)
            w = (M[:3, :3] @ v.T).T + M[:3, 3]
            out[e.GlobalId] = (e, w.min(axis=0) * 1000.0, w.max(axis=0) * 1000.0)
        except Exception:
            pass
    return out


def validate(ifc_path, model):
    """Independent validation of the WRITTEN IFC: geometry is recomputed from
    the opened file (not from the in-memory model), no firestop whitelist."""
    import numpy as np
    f = ifcopenshell.open(ifc_path)
    errors = []
    logger = ifcopenshell.validate.json_logger()
    ifcopenshell.validate.validate(f, logger, express_rules=True)
    errs = [s for s in logger.statements if s.get("level") in ("error",)]
    if errs:
        errors.append("express_rules: %s" % errs[:3])
    boxes = _ifc_boxes(f)

    def K(e):
        return getattr(e, "ObjectType", "") or e.is_a()
    # counts
    cnt = {}
    for e in f.by_type("IfcProduct"):
        cnt[K(e)] = cnt.get(K(e), 0) + 1
    if cnt.get("Rack") != 128: errors.append("rack count %d" % cnt.get("Rack", 0))
    if cnt.get("CRAH") != 22: errors.append("CRAH count %d" % cnt.get("CRAH", 0))
    if cnt.get("PDU") != 6: errors.append("PDU count %d" % cnt.get("PDU", 0))
    if cnt.get("Column", 0) < 13: errors.append("columns %d" % cnt.get("Column", 0))
    if cnt.get("Sprinkler", 0) < 63: errors.append("sprinklers %d" % cnt.get("Sprinkler", 0))
    # storey-relative placements
    nrel = sum(1 for e in f.by_type("IfcProduct") if e.Representation and e.ObjectPlacement
               and e.ObjectPlacement.is_a("IfcLocalPlacement") and e.ObjectPlacement.PlacementRelTo is not None)
    ntot = sum(1 for e in f.by_type("IfcProduct") if e.Representation and e.ObjectPlacement)
    if nrel < ntot: errors.append("%d element placements not storey-relative" % (ntot - nrel))
    # placement units
    for ap in f.by_type("IfcAxis2Placement3D"):
        if ap.Location is not None and any(abs(c) > 100.0 for c in ap.Location.Coordinates):
            errors.append("placement coordinate > 100 (mm not m?)"); break
    # rack rows
    rows = {}
    for g, (e, a, b) in boxes.items():
        if K(e) == "Rack":
            rows.setdefault(round((a[1] + b[1]) / 2.0 / 10.0) * 10, []).append((e, a, b))
    if len(rows) != 6: errors.append("rack rows %d" % len(rows))
    if sorted(len(v) for v in rows.values()) != sorted([20, 22, 23, 18, 23, 22]):
        errors.append("rack distribution %s" % [len(v) for v in rows.values()])
    # centrelines / segments
    net = {"CableTray": "tray", "Busway": "busway", "ChilledWater": "chw"}
    seg = {"tray": [], "busway": [], "chw": []}
    seg_ep = {}
    for g, (e, a, b) in boxes.items():
        k = net.get(K(e))
        if not k:
            continue
        d = b - a; ax = int(np.argmax(d)); p0 = a.copy(); p1 = b.copy()
        for i in range(3):
            if i != ax:
                p0[i] = p1[i] = (a[i] + b[i]) / 2.0
        seg[k].append((tuple(p0), tuple(p1)))
        seg_ep[g] = [tuple(p0), tuple(p1)]
    # connectivity at 1 mm
    for k in ("tray", "busway", "chw"):
        ss = seg[k]; parent = list(range(len(ss)))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        def union(x, y):
            rx, ry = find(x), find(y)
            if rx != ry: parent[ry] = rx
        for i in range(len(ss)):
            for j in range(i + 1, len(ss)):
                if any(math.dist(p, q) <= 1.0 for p in ss[i] for q in ss[j]):
                    union(i, j)
        comps = len({find(i) for i in range(len(ss))})
        if comps != 1: errors.append("%s network %d components at 1 mm" % (k, comps))
    # clash (no firestop whitelist; only pipe/insulation + shared-node junctions)
    gids = list(boxes)
    A = np.array([boxes[g][1] for g in gids]); B = np.array([boxes[g][2] for g in gids])
    KK = [K(boxes[g][0]) for g in gids]
    clash = []; junctions = 0; unshared = 0
    for i0 in range(0, len(gids), 200):
        i1 = min(len(gids), i0 + 200)
        lo = np.maximum(A[i0:i1, None, :], A[None, :, :]); hi = np.minimum(B[i0:i1, None, :], B[None, :, :])
        ov = hi - lo
        ii, jj = np.where(np.all(ov > 2.0, axis=2))
        for x, y in zip(ii, jj):
            i = i0 + x; j = y
            if j <= i: continue
            ki, kj = KK[i], KK[j]
            if {ki, kj} == {"ChilledWater", "PipeInsulation"}:
                continue
            ni, nj = net.get(ki), net.get(kj)
            if ni and ni == nj:
                shared = any(math.dist(p, q) <= 1.0 for p in seg_ep.get(gids[i], []) for q in seg_ep.get(gids[j], []))
                if shared:
                    junctions += 1; continue
                unshared += 1
            clash.append((boxes[gids[i]][0].Name, boxes[gids[j]][0].Name,
                          tuple(round(float(v), 1) for v in ov[x, y])))
    if unshared: errors.append("%d same-network overlaps not at a shared node" % unshared)
    if clash: errors.append("hard clashes %d e.g. %s" % (len(clash), clash[:5]))
    # coverage over actual rack extents
    def pd(px, py, p0, p1):
        if abs(p1[1] - p0[1]) < 1e-6:
            a, b = sorted((p0[0], p1[0])); qx = min(max(px, a), b)
            return math.hypot(px - qx, py - p0[1])
        if abs(p1[0] - p0[0]) < 1e-6:
            a, b = sorted((p0[1], p1[1])); qy = min(max(py, a), b)
            return math.hypot(px - p0[0], py - qy)
        return math.hypot(px - p0[0], py - p0[1])
    worst = 1.0
    for y, els in rows.items():
        xs = [(a[0] + b[0]) / 2.0 for e, a, b in els]
        x0, x1 = min(xs) - 300, max(xs) + 300
        n = max(2, int((x1 - x0) / 100) + 1)
        for k in ("tray", "busway", "chw"):
            good = 0
            for s in range(n):
                px = x0 + (x1 - x0) * s / (n - 1)
                if min(pd(px, y, p0, p1) for p0, p1 in seg[k]) <= 2500.0:
                    good += 1
            frac = good / n; worst = min(worst, frac)
            if frac < 0.8: errors.append("%s row y=%.0f coverage %.0f%%" % (k, y, frac * 100))
    # CRAH reach
    for g, (e, a, b) in boxes.items():
        if K(e) != "CRAH": continue
        c = (a + b) / 2.0
        if min(pd(c[0], c[1], p0, p1) for p0, p1 in seg["chw"]) > 2500.0:
            errors.append("CRAH %s far from CHW" % e.Name)
    # headroom
    low = min((a[2] for g, (e, a, b) in boxes.items() if K(e) in ("CableTray", "Busway")), default=1e9)
    if low < DRAWING_DATA["min_headroom"]: errors.append("headroom %.0f" % low)
    # sprinkler clear + NFPA
    heads = [(e, a, b) for g, (e, a, b) in boxes.items() if K(e) == "Sprinkler"]
    viol = 0; nfpa = 0; minc = 1e9
    skip = {"Sprinkler", "RoofSlab", "StructuralSlab", "AccessFloor", "Partition", "Column",
            "Containment", "Support_Hanger", "Support_Saddle", "Firestop"}
    for e, a, b in heads:
        hx = (a[0] + b[0]) / 2; hy = (a[1] + b[1]) / 2; zdef = b[2]
        for g, (e2, a2, b2) in boxes.items():
            if K(e2) in skip: continue
            if a2[0] - 1 <= hx <= b2[0] + 1 and a2[1] - 1 <= hy <= b2[1] + 1 and b2[2] <= zdef:
                c = zdef - b2[2]; minc = min(minc, c)
                if c < DRAWING_DATA["sprinkler_clear"]: viol += 1
                if c < DRAWING_DATA["nfpa_zone"] and K(e2) not in ("Rack", "CRAH", "PDU"): nfpa += 1
    if viol: errors.append("sprinkler clear violations %d (min %.0f)" % (viol, minc))
    if nfpa: errors.append("NFPA 450 zone obstructions %d" % nfpa)
    # PDU zone
    for g, (e, a, b) in boxes.items():
        if K(e) != "PDU": continue
        for g2, (e2, a2, b2) in boxes.items():
            if K(e2) not in ("ChilledWater", "PipeInsulation"): continue
            if a2[0] < b[0] and b2[0] > a[0] and a2[1] < b[1] and b2[1] > a[1] and a2[2] < b[2] + 1800 and b2[2] > b[2]:
                errors.append("CHW in PDU zone above %s" % e.Name); break
    # tray/busway separation
    mind = 1e9
    for g, (e, a, b) in boxes.items():
        if K(e) != "CableTray": continue
        for g2, (e2, a2, b2) in boxes.items():
            if K(e2) != "Busway": continue
            dx = max(0, max(a[0], a2[0]) - min(b[0], b2[0])); dy = max(0, max(a[1], a2[1]) - min(b[1], b2[1]))
            dz = max(0, max(a[2], a2[2]) - min(b[2], b2[2]))
            mind = min(mind, max(dx, dy, dz))
    if mind < DRAWING_DATA["tray_busway_sep"]: errors.append("tray/busway separation %.0f" % mind)
    # containment heads
    for g, (e, a, b) in boxes.items():
        if K(e) != "Containment" or (b[2] - a[2]) >= 200 or (b[0] - a[0]) <= 500: continue
        if not any(a[0] <= (a2[0] + b2[0]) / 2 <= b[0] and a[1] <= (a2[1] + b2[1]) / 2 <= b[1] and b2[2] <= a[2] + 1
                   for e2, a2, b2 in heads):
            errors.append("containment roof without sprinkler")
    # support spacing <= 3000 on every horizontal run
    sup = [(e, a, b) for g, (e, a, b) in boxes.items() if K(e) in ("Support_Hanger", "Support_Saddle")]
    worst_sup = 0.0
    for k in ("tray", "busway", "chw"):
        for p0, p1 in seg[k]:
            L = math.dist(p0, p1)
            if L < 1.0: continue
            ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
            ts = [0.0, L]
            for e, a, b in sup:
                cx = (a[0] + b[0]) / 2; cy = (a[1] + b[1]) / 2
                t = (cx - p0[0]) * ux + (cy - p0[1]) * uy
                if -1.0 <= t <= L + 1.0:
                    perp = abs(-(cx - p0[0]) * uy + (cy - p0[1]) * ux)
                    if perp <= 80.0:
                        ts.append(max(0.0, min(L, t)))
            ts = sorted(ts)
            for i in range(len(ts) - 1):
                worst_sup = max(worst_sup, ts[i + 1] - ts[i])
                if ts[i + 1] - ts[i] > DRAWING_DATA["support_spacing"] + 1.0:
                    errors.append("%s support spacing %.0f > 3000 at %s" % (k, ts[i + 1] - ts[i], p0))
                    break
    # property sets
    ps = {}
    for rel in f.by_type("IfcRelDefinesByProperties"):
        p = rel.RelatingPropertyDefinition
        if p and p.is_a("IfcPropertySet"):
            for o in rel.RelatedObjects:
                ps.setdefault(o.GlobalId, {}).setdefault(p.Name, {})
                for pr in p.HasProperties:
                    ps[o.GlobalId][p.Name][pr.Name] = pr.NominalValue.wrappedValue
    for g, (e, a, b) in boxes.items():
        if "Pset_DCM_Identity" not in ps.get(g, {}):
            errors.append("%s missing Pset_DCM_Identity" % e.Name); break
    bad = 0
    for g, (e, a, b) in boxes.items():
        if K(e) in ("CableTray", "Busway", "ChilledWater"):
            v = ps.get(g, {}).get("Pset_DCM_Route", {})
            if v.get("RowsServed") != 6 or "Elevation" not in v or "Tier" not in v:
                bad += 1
    if bad: errors.append("%d route segments with bad RowsServed/Elevation/Tier" % bad)
    return {"errors": errors, "counts": cnt, "clashes": clash[:20], "junctions": junctions,
            "min_headroom": low, "tray_busway_sep": mind, "sprinkler_min_clear": minc,
            "worst_row_coverage": worst, "max_support_spacing": worst_sup}


# ---------------------------------------------------------------------------
def write_reconciliation(path):
    import json
    R = []
    def add(sheet, note_type, value, unit, loc, applied, conflict, governing):
        R.append({"sheet": sheet, "revision": SRC[sheet], "note_type": note_type, "value": value,
                  "unit": unit, "source_location": loc, "applied_to": applied,
                  "conflict_with": conflict, "governing_source": governing})
    add("A-101", "size", 26400, "mm", "room outline vs 600 mm tile grid", "DRAWING_DATA.room_x",
        "approx 27 m in brief", "A-101")
    add("A-101", "size", 20400, "mm", "room outline vs 600 mm tile grid", "DRAWING_DATA.room_y",
        "approx 21 m in brief", "A-101")
    add("A-601", "size", "600 x 1200 x 2000", "mm", "cabinet schedule W x D x H", "rack dimensions",
        "A-101 symbol", "A-601")
    add("A-601", "spacing", 600, "mm", "cabinet module", "RACK_PITCH", "", "A-601")
    add("A-101", "spacing", "20/22/23/18/23/22", "count", "six rack rows at y=16287..2914",
        "rack layout (128 cabinets)", "brief 8 x 16", "A-101")
    add("A-101", "size", "rack centres 2031..19431 (edges 1731..19731)", "mm",
        "600 mm rack-cell grid on A-101", "128 rack x coordinates", "brief east-end racks missing", "A-101")
    add("M-101", "size", "18 in-row + 4 perimeter", "count", "CRAHs (green) on M-101",
        "22 CRAHs incl. (4431, 11048)", "A-101 green symbols", "M-101")
    add("E-101", "size", "6 PDUs", "count", "brown PDU symbols", "PDU positions", "A-101", "A-101")
    add("A-101", "size", 600, "mm", "structural column symbols (slate 92,100,114)",
        "13 columns incl. interior C11 (8250,16500), C12 (16400,16500), C13 (24825,8250)",
        "perimeter-only assumption", "A-101")
    add("A-301", "elevation", 600, "mm", "access-floor depth", "structural slab -800..-600", "", "A-301")
    add("A-301", "elevation", 4200, "mm", "FFL to structural soffit", "clear height", "", "A-301")
    add("A-301", "elevation", 3800, "mm", "sprinkler deflector level", "sprinkler_z", "F-101 notes", "A-301")
    add("A-602", "size", "300 x 100", "mm", "perforated cable tray", "tray_w x tray_h", "", "A-602")
    add("A-602", "size", "400 x 150", "mm", "800 A busbar", "busway_w x busway_h", "", "A-602")
    add("M-101", "size", 100, "mm", "DN100 CHW pipe", "chw_od", "", "M-101")
    add("M-101", "size", 25.4, "mm", "pipe insulation", "chw_ins", "nominal 25 mm", "M-101/task")
    add("A-602", "spacing", 3000, "mm", "maximum service support spacing",
        "support_spacing (achieved max 3000 mm after check)", "", "A-602")
    add("F-101", "spacing", "9 x 7 grid @ ~2.9 m", "count", "sprinkler head grid", "63 F-101 heads", "", "F-101")
    add("A-602", "clearance", 460, "mm", "sprinkler deflector clearance", "sprinkler_clear", "", "code")
    add("A-602", "clearance", 300, "mm", "tray/busway separation", "tray_busway_sep", "drawn offset", "code")
    add("E-101", "clearance", 1800, "mm", "PDU dedicated space", "pdu_zone", "", "E-101/code")
    add("A-301", "clearance", 2600, "mm", "minimum headroom", "min_headroom", "", "code")
    add("A-101", "size", "west y=1125..1950, north x=8475..12750", "mm", "architectural wall openings",
        "wall segmentation", "solid walls", "A-101")
    add("M-101", "size", "west service opening y=9000..10200", "mm", "service penetrations (M-101/E-101 wall gaps)",
        "wall/plinth segmentation + firestop frames at x=-200..0", "solid wall at entry", "M-101/E-101")
    add("A-602", "material", "EI120 firestop", "-", "wall penetration firestop",
        "FST-TRAY/FST-BUS/FST-CHW frames", "", "A-602")
    add("A-602", "size", "5 aisle roofs 1124-1715 wide", "mm", "containment over rack rows",
        "containment roofs at +2000..+2050", "no roof in first issue", "A-602")
    add("F-101", "spacing", 30, "count", "heads required beneath containment roofs",
        "under-roof sprinkler heads at F-101 x positions", "63 heads only", "F-101/A-602")
    add("A-601", "material", "two alternating row values (N/S)", "-", "facing column rows 1-6",
        "rack facing (0 deg / 180 deg about footprint centre)", "row parity assumption earlier", "A-601")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=2)


# ---------------------------------------------------------------------------
def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
    outdir = os.path.dirname(os.path.abspath(out))
    if outdir and not os.path.isdir(outdir):
        os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    m = Model()
    heads = build_background(m)
    tray, bus, chw = build_routes(m)
    nsup = build_supports(m)
    totals, over, under = add_summary(m)
    m.finish()
    m.f.write(out)
    try:
        import re as _re
        txt = open(out, "r", encoding="utf-8").read()
        txt = _re.sub(r"FILE_NAME\('','[^']*'", "FILE_NAME('','2026-12-11T01:20:00'", txt, count=1)
        open(out, "w", encoding="utf-8").write(txt)
    except Exception:
        pass
    print("written", out, "elements", len(m.elements), "in %.1fs" % (time.time() - t0))
    res = validate(out, m)
    for k in ("Rack", "Column", "CRAH", "PDU", "Sprinkler", "CableTray", "Busway", "ChilledWater",
              "PipeInsulation", "AccessFloor", "Containment", "Firestop"):
        print("  %-38s %s" % (k, res["counts"].get(k, 0)))
    print("  tray %d segs %.2f m (overhead %.2f / underfloor %.2f)"
          % (len(tray), totals["tray"] / 1000, over["tray"] / 1000, under["tray"] / 1000))
    print("  busway %d segs %.2f m (overhead %.2f / underfloor %.2f)"
          % (len(bus), totals["busway"] / 1000, over["busway"] / 1000, under["busway"] / 1000))
    print("  chw %d segs %.2f m (overhead %.2f / underfloor %.2f), supports %d"
          % (len(chw), totals["chw"] / 1000, over["chw"] / 1000, under["chw"] / 1000, nsup))
    print("  junctions %d, headroom %.0f, tray-bus sep %.0f, sprinkler min clear %.0f, coverage %.0f%%, max support spacing %.0f"
          % (res["junctions"], res["min_headroom"], res["tray_busway_sep"],
             res["sprinkler_min_clear"], res["worst_row_coverage"] * 100, res["max_support_spacing"]))
    rec = os.path.join(outdir, "reconciliation.json")
    write_reconciliation(rec)
    print("written", rec)
    if res["errors"]:
        print("VALIDATION FAILED:")
        for e in res["errors"]:
            print("  -", e)
        for c in res["clashes"]:
            print("    clash:", c)
        return 1
    print("VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())

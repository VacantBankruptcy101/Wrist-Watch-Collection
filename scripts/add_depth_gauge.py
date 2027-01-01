# Add Daniel's depth gauge (Dec 31, 2026 design change) to each watch model.
# Imports the original STEP, appends gauge solids on the dial, exports a NEW
# STEP under realistic-v2/cad/ (originals untouched), and writes render meshes
# (v1 tessellation + gauge tessellation) + materials for Blender.
# No triple quotes. Python 3.12, build123d.
import json
import math
import os
import time

from build123d import (
    Box, Color, Compound, Cylinder, Pos, Rot, Text, export_step, extrude,
    import_step,
)

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
PORT = os.path.dirname(HERE)
CAD_IN = os.path.join(PORT, "cad")
CAD_OUT = os.path.join(HERE, "cad")
MESH_IN = os.path.join(PORT, "realistic", "meshes")
MESH_OUT = os.path.join(HERE, "meshes")
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
os.makedirs(CAD_OUT, exist_ok=True)
os.makedirs(MESH_OUT, exist_ok=True)

SLUGS = [
    "01_halo_terrace_45", "02_meridian_diver_45", "03_halo_terrace_emerald",
    "04_dodeca_prism_44", "05_strata_minimal_44", "06_cushion_openheart_44",
    "07_eclipse_monolith_46", "08_lumen_alloy_45_special_edition",
]
# gauge center (x, y) per piece; 06 shifted right to clear the open-heart
CENTER = {s: (0.0, -7.9) for s in SLUGS}
CENTER["06_cushion_openheart_44"] = (8.2, -5.8)

NAVY = (0.03, 0.07, 0.16)
ORANGE = (0.95, 0.45, 0.05)
WHITE = (0.95, 0.97, 1.0)


def checkpoint(n, total, msg):
    print("[%d/%d] %s  (%.1fs)" % (n, total, msg, time.time() - T0), flush=True)


def cyl(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def dial_top(model):
    found = []

    def walk(n):
        if n.label and n.label.lower() == "dial":
            found.append(n.bounding_box().max.Z)
        for c in (n.children or []):
            walk(c)

    walk(model)
    return found[0]


def gauge_parts(cx, cy, z):
    # Returns list of (label, color, solid). Arc sweeps 240 deg: 0 m at
    # lower-left (210 deg), 300 m at lower-right (-30 deg), clockwise.
    parts = []
    R = 4.7
    disc = cyl(R, z + 0.02, z + 0.34, cx, cy)
    parts.append(("depth_gauge_disc", NAVY, disc))
    rim = cyl(R, z + 0.34, z + 0.52, cx, cy) - cyl(R - 0.38, z + 0.2, z + 0.7, cx, cy)
    parts.append(("depth_gauge_rim", ORANGE, rim))
    ticks = []
    for depth in range(0, 301, 25):
        ang = math.radians(210 - 240 * depth / 300.0)
        major = depth % 50 == 0
        length = 0.95 if major else 0.55
        width = 0.30 if major else 0.18
        r = R - 0.85
        ticks.append(
            Pos(cx + r * math.cos(ang), cy + r * math.sin(ang), z + 0.43)
            * Rot(0, 0, math.degrees(ang) - 90)
            * Box(width, length, 0.18))
    parts.append(("depth_gauge_ticks", WHITE, Compound(children=ticks)))
    # Numerals 0 / 150 / 300 inside the arc
    for depth in (0, 150, 300):
        ang = math.radians(210 - 240 * depth / 300.0)
        r = R - 2.0
        x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
        txt = Pos(x, y, z + 0.34) * extrude(
            Text(str(depth) + ("m" if depth == 300 else ""), 1.25, font_path=FONT_B), 0.16)
        parts.append(("depth_gauge_text", WHITE, txt))
    # Needle at 120 m + hub
    ang = math.radians(210 - 240 * 120 / 300.0)
    needle = (Pos(cx, cy, z + 0.55) * Rot(0, 0, math.degrees(ang) - 90)
              * Pos(0, 1.55, 0) * Box(0.42, 3.5, 0.20))
    parts.append(("depth_gauge_needle", ORANGE, needle))
    parts.append(("depth_gauge_hub", ORANGE, cyl(0.62, z + 0.4, z + 0.78, cx, cy)))
    # DEPTH marking below hub, units above
    parts.append(("depth_gauge_text", ORANGE,
                  Pos(cx, cy - 2.05, z + 0.40) * extrude(
                      Text("DEPTH", 1.15, font_path=FONT_B), 0.16)))
    return parts


GAUGE_MATS = {
    "depth_gauge_disc__0.03_0.07_0.16": dict(
        category="gauge_disc", base=list(NAVY), metallic=0.25,
        roughness=0.42, emission=0.0),
    "depth_gauge_accent__0.95_0.45_0.05": dict(
        category="gauge_accent", base=list(ORANGE), metallic=0.35,
        roughness=0.32, emission=0.35),
    "depth_gauge_white__0.95_0.97_1.00": dict(
        category="gauge_white", base=list(WHITE), metallic=0.1,
        roughness=0.4, emission=0.55),
}
MAT_FOR_LABEL = {
    "depth_gauge_disc": "depth_gauge_disc__0.03_0.07_0.16",
    "depth_gauge_rim": "depth_gauge_accent__0.95_0.45_0.05",
    "depth_gauge_needle": "depth_gauge_accent__0.95_0.45_0.05",
    "depth_gauge_hub": "depth_gauge_accent__0.95_0.45_0.05",
    "depth_gauge_ticks": "depth_gauge_white__0.95_0.97_1.00",
    "depth_gauge_text": None,  # by colour below
}

with open(os.path.join(MESH_IN, "materials.json")) as f:
    v1_manifest = json.load(f)
manifest = {}

for i, slug in enumerate(SLUGS, 1):
    checkpoint(i, len(SLUGS), "depth gauge " + slug)
    model = import_step(os.path.join(CAD_IN, slug + ".step"))
    z = dial_top(model)
    cx, cy = CENTER[slug]
    parts = gauge_parts(cx, cy, z)
    children = list(model.children or [])
    for label, color, solid in parts:
        solid.label = label
        solid.color = Color(*color)
        children.append(solid)
    new_model = Compound(children=children)
    new_model.label = slug + "_depth_gauge"
    step_out = os.path.join(CAD_OUT, slug + "_depth_gauge.step")
    export_step(new_model, step_out)

    # Mesh: v1 tessellation verbatim + gauge solids tessellated
    with open(os.path.join(MESH_IN, slug + ".obj")) as f:
        obj_text = f.read()
    vcount = obj_text.count("\nv ") + (1 if obj_text.startswith("v ") else 0)
    tcount = obj_text.count("\nf ")
    lines = [obj_text.rstrip("\n")]
    for label, color, solid in parts:
        mname = MAT_FOR_LABEL[label]
        if mname is None:
            mname = ("depth_gauge_accent__0.95_0.45_0.05" if color == ORANGE
                     else "depth_gauge_white__0.95_0.97_1.00")
        for s in solid.solids():
            verts, tris = s.tessellate(0.03, 0.12)
            if not tris:
                continue
            lines.append("o " + label)
            lines.append("usemtl " + mname)
            for v in verts:
                lines.append("v %.4f %.4f %.4f" % (v.X, v.Y, v.Z))
            for t in tris:
                lines.append("f %d %d %d" % (t[0] + 1 + vcount,
                                             t[1] + 1 + vcount,
                                             t[2] + 1 + vcount))
            vcount += len(verts)
            tcount += len(tris)
    obj_out = os.path.join(MESH_OUT, slug + ".obj")
    with open(obj_out, "w") as f:
        f.write("\n".join(lines) + "\n")
    mats = dict(v1_manifest[slug]["materials"])
    mats.update(GAUGE_MATS)
    manifest[slug] = dict(obj=obj_out, materials=mats, vertices=vcount,
                          triangles=tcount)
    print("   dial_top=%.2f gauge at (%.1f, %.1f) step=%s verts=%d"
          % (z, cx, cy, os.path.basename(step_out), vcount), flush=True)

with open(os.path.join(MESH_OUT, "materials.json"), "w") as f:
    json.dump(manifest, f, indent=1)
checkpoint(len(SLUGS), len(SLUGS), "all depth-gauge models done")

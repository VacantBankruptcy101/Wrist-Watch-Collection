# Cad Crowd "Architecture Beyond Earth" watch -- parametric model + renders.
# Concept/design decisions: Daniel Fowler (terraced case, twelve faceted Torx
# screws, dial inside an inner crystal prism, mirrored halo inner bezel,
# glowing Roman numerals, stepped integrated bracelet, retractable flush
# adjustment button). AI-assisted CAD scripting,
# disclosed per buyer rule. All renders are drawn from this model's tessellation.
# No triple-quoted strings (Daniel's preference). Python 3.12.
import math
import os
import time

import numpy as np
from build123d import (
    Box, Color, Compound, Cone, Cylinder, FontStyle, Polygon, Pos, Rot,
    RegularPolygon, Text, Torus, export_step, export_stl, extrude,
)

T0 = time.time()
OUT = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

# ---- Parameters (mm) -------------------------------------------------------
P = dict(
    case_dia=45.0,          # brief: 44-46
    total_thickness=15.0,   # bezel top z=15, caseback z=0
    crystal_thickness=3.5,  # brief: 3-4+
    crystal_r=16.8,
    dial_r=16.8,
    numeral_r=12.9,
    screw_count=12,         # Daniel decision; brief requires exactly six (deviation)
    screw_circle_r=18.9,
    screw_head_r=1.65,
    movement_r=13.0,        # G101 casing 26 mm
    movement_h=4.45,        # G101 height
    crown_r=3.4,
)

# ---- Variant palettes (geometry identical, colors differ) ------------------
STEEL = (0.72, 0.74, 0.76)
STEEL_DARK = (0.45, 0.47, 0.50)
IVORY = (0.96, 0.93, 0.84)
SAPPHIRE = (0.05, 0.16, 0.62)
LUME = (0.85, 0.95, 0.80)
EMERALD = (0.02, 0.62, 0.34)
EMERALD_DARK = (0.01, 0.38, 0.20)
NEON = (0.15, 0.95, 0.25)
CHARTREUSE = (0.62, 0.95, 0.15)
CRYSTAL = (0.75, 0.88, 0.98)
MOVEMENT = (0.55, 0.50, 0.38)

VARIANTS = {
    "variant_a_compliant": dict(
        case=STEEL, bezel=STEEL, bracelet=STEEL, crown=STEEL,
        button=STEEL, button_accent=SAPPHIRE, mechanism=STEEL_DARK,
        screw_head=STEEL, screw_recess=SAPPHIRE,
        dial=IVORY, numerals=SAPPHIRE, numeral_edge=LUME,
        hands=SAPPHIRE, ticks=(0.25, 0.30, 0.45),
        mirror=(0.92, 0.95, 0.98), halo=(0.70, 0.88, 1.00),
        crystal=(0.75, 0.88, 0.98),
    ),
    "variant_b_emerald_neon": dict(
        case=STEEL, bezel=STEEL, bracelet=STEEL, crown=STEEL,
        button=EMERALD, button_accent=CHARTREUSE, mechanism=STEEL_DARK,
        screw_head=EMERALD, screw_recess=EMERALD_DARK,
        dial=IVORY, numerals=NEON, numeral_edge=CHARTREUSE,
        hands=NEON, ticks=(0.20, 0.55, 0.25),
        mirror=(0.85, 0.98, 0.88), halo=(0.62, 1.00, 0.20),
        crystal=(0.78, 0.96, 0.85),
    ),
}


def checkpoint(n, total, msg):
    print("[%d/%d] %s  (%.1fs)" % (n, total, msg, time.time() - T0), flush=True)


def cyl(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def ring(r_out, r_in, z0, z1):
    return cyl(r_out, z0, z1) - cyl(r_in, z0 - 0.5, z1 + 0.5)


def frustum(r_bottom, r_top, z0, z1):
    return Pos(0, 0, (z0 + z1) / 2) * Cone(r_bottom, r_top, z1 - z0)


def star_prism(r_out, r_in, depth, points=6):
    pts = []
    for i in range(points * 2):
        ang = math.pi * i / points + math.pi / 2
        r = r_out if i % 2 == 0 else r_in
        pts.append((r * math.cos(ang), r * math.sin(ang)))
    return extrude(Polygon(*pts), depth)


def build_parts(state="flush"):
    # Returns list of (name, role, part). Role keys into variant palettes.
    parts = []

    # -- Terraced case: levels step down/outward from bezel to bracelet level
    parts.append(("caseback", "case", frustum(17.5, 19.0, 0.0, 1.6)))
    parts.append(("caseback_ring", "case", Torus(13.5, 0.35).located(
        Pos(0, 0, 0.25) * Rot(0, 0, 0))))
    parts.append(("terrace_low", "case", ring(21.3, 16.8, 1.6, 4.2)))
    parts.append(("terrace_mid", "case", ring(22.5, 16.8, 4.2, 8.6)))  # 45 mm max
    parts.append(("terrace_high", "case",
                  frustum(22.5, 21.6, 8.6, 10.2) - cyl(16.8, 8.0, 10.8)))
    parts.append(("terrace_top", "case", ring(21.6, 16.8, 10.2, 11.8)))

    # -- Bezel ring (top level) with twelve counterbores
    bezel = ring(21.0, 16.8, 11.8, 15.0)
    screw_xy = []
    for k in range(P["screw_count"]):
        ang = math.radians(15 + 30 * k)  # every 30 deg, offset from 12 o'clock
        x = P["screw_circle_r"] * math.sin(ang)
        y = P["screw_circle_r"] * math.cos(ang)
        screw_xy.append((x, y))
        bezel = bezel - cyl(1.85, 13.9, 15.6, x, y)
    parts.append(("bezel", "bezel", bezel))

    # -- Twelve faceted Torx-head star-socket screws
    for i, (x, y) in enumerate(screw_xy):
        head = Pos(x, y, 14.05) * extrude(
            RegularPolygon(P["screw_head_r"], 12), 0.95)
        socket = Pos(x, y, 14.55) * star_prism(0.95, 0.62, 0.6)
        parts.append(("screw_%d_head" % (i + 1), "screw_head", head - socket))
        recess = Pos(x, y, 14.50) * star_prism(0.92, 0.60, 0.12)
        parts.append(("screw_%d_recess" % (i + 1), "screw_recess", recess))

    # -- Inner crystal prism: 12-facet frustum ring framing the dial opening,
    #    dial/hands/numerals sit inside the prism chamber; flat top crystal
    #    disc closes it. Total crystal stack 11.4 -> 15.0 (3.6 mm).
    prism_outer = Pos(0, 0, 11.4) * Rot(0, 0, 15) * extrude(
        RegularPolygon(17.8, 12), 3.6, taper=11)
    prism_inner = frustum(16.9, 15.6, 11.2, 15.2)
    parts.append(("crystal_prism", "crystal", prism_outer - prism_inner))
    parts.append(("crystal_top", "crystal",
                  cyl(16.2, 14.55, 15.0) - cyl(0.01, 14.4, 15.1)))
    # -- Mirrored inner bezel (rehaut) + unseen-source halo glow ring
    mirror_bezel = frustum(17.7, 16.9, 11.05, 12.15) - cyl(16.25, 10.9, 12.3)
    parts.append(("mirror_inner_bezel", "mirror", mirror_bezel))
    parts.append(("halo_glow_ring", "halo", ring(16.30, 15.92, 11.18, 11.62)))
    parts.append(("chapter_ring", "case", ring(18.4, 17.4, 10.6, 11.8)))
    parts.append(("dial", "dial", cyl(P["dial_r"], 10.7, 11.15)))

    # -- Minute ticks
    ticks = []
    for m in range(60):
        ang = math.radians(6 * m)
        big = (m % 5 == 0)
        length = 1.5 if big else 0.9
        width = 0.32 if big else 0.18
        r = 15.55
        x, y = r * math.sin(ang), r * math.cos(ang)
        ticks.append(Pos(x, y, 11.22) * Rot(0, 0, -6 * m) * Box(width, length, 0.14))
    parts.append(("minute_ticks", "ticks", Compound(children=ticks)))

    # -- Applied Roman numerals I..XII, raised, luminous inlay = edge color
    numerals = ["XII", "I", "II", "III", "IV", "V",
                "VI", "VII", "VIII", "IX", "X", "XI"]
    for h, label in enumerate(numerals):
        ang = math.radians(30 * h)
        x = P["numeral_r"] * math.sin(ang)
        y = P["numeral_r"] * math.cos(ang)
        size = 4.1 if len(label) <= 2 else (3.5 if len(label) == 3 else 3.0)
        face = Text(label, size, font_path=FONT, font_style=FontStyle.BOLD)
        solid = extrude(face, 0.65)
        parts.append(("numeral_%s" % label, "numerals",
                      Pos(x, y, 11.15) * Rot(0, 0, -30 * h) * solid))

    # -- Hands at 10:10:35, baton style, staggered heights
    def hand(length, width, tail, z, deg_clockwise):
        pts = [(-width / 2, -tail), (width / 2, -tail),
               (width * 0.32, length), (-width * 0.32, length)]
        solid = extrude(Polygon(*pts), 0.32)
        return Pos(0, 0, z) * Rot(0, 0, -deg_clockwise) * solid

    parts.append(("hand_hour", "hands", hand(9.0, 2.3, 2.2, 11.95, 305)))
    parts.append(("hand_minute", "hands", hand(13.4, 1.8, 2.2, 12.35, 60)))
    parts.append(("hand_second", "hands", hand(14.6, 0.55, 4.2, 12.72, 210)))
    parts.append(("hand_cap", "hands", cyl(1.05, 11.8, 13.15)))

    # -- Retractable adjustment button (Daniel decision): press to click out,
    #    twist knurled section to adjust/wind, press to lock flush. No guards.
    #    Axis along +X at 3 o'clock, z=7.0 (movement/stem height).
    btn_z = 7.0

    def xcyl(r, x0, x1, y=0.0, z=None):
        return Pos((x0 + x1) / 2, y, btn_z if z is None else z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)

    def xprism(r, sides, x0, x1):
        # Faceted disc whose axis is +X, spanning x0..x1
        return Pos(x0, 0, btn_z) * Rot(0, 90, 0) * extrude(RegularPolygon(r, sides), x1 - x0)

    def knurl_teeth(xc, length, radius, count, tooth_w=0.62, tooth_h=0.55):
        teeth = []
        for i in range(count):
            a = math.radians(360.0 * i / count)
            ty = (radius + tooth_h / 2 - 0.12) * math.cos(a)
            tz = btn_z + (radius + tooth_h / 2 - 0.12) * math.sin(a)
            teeth.append(Pos(xc, ty, tz) * Rot(math.degrees(a), 0, 0)
                         * Box(length, tooth_w, tooth_h))
        return teeth

    # Case tube + housing collar the button seats into (both states)
    parts.append(("button_housing", "case", xcyl(4.05, 18.6, 22.42)))
    parts.append(("button_case_tube", "mechanism", xcyl(2.95, 21.7, 22.62)))
    # Bayonet slots in the case tube mouth (dark insets, both states)
    slots = []
    for i in range(3):
        a = math.radians(30 + 120 * i)
        slots.append(Pos(22.55, 2.95 * math.cos(a), btn_z + 2.95 * math.sin(a))
                     * Rot(math.degrees(a), 0, 0) * Box(0.35, 1.15, 0.85))
    if state == "extended":
        parts.append(("button_bayonet_slots", "button_accent", Compound(children=slots)))
    # Seam ring marking the pressable button boundary (both states)
    parts.append(("button_seam_ring", "mechanism",
                  Pos(22.48, 0, btn_z) * Rot(0, 90, 0) * Torus(3.72, 0.20)))

    if state == "flush":
        # Cap face flush/contoured with case edge (case max radius 22.5)
        cap = xprism(3.55, 24, 19.4, 22.52)
        # shallow dished center + star socket accent, like the bezel screws
        dish = xcyl(1.55, 22.30, 22.75)
        parts.append(("button_cap_flush", "button", cap - dish))
        socket = Pos(22.28, 0, btn_z) * Rot(0, 90, 0) * star_prism(0.92, 0.60, 0.26)
        parts.append(("button_cap_socket", "button_accent", socket))
        # subtle knurl/facet grip edge peeking at the cap rim
        parts.append(("button_cap_rim_knurl", "button",
                      Compound(children=knurl_teeth(22.18, 0.62, 3.42, 28, 0.55, 0.42))))
        # hidden stem inside the case (named, internal)
        parts.append(("button_stem_internal", "mechanism", xcyl(1.05, 13.5, 19.6)))
    else:
        travel = 6.4  # click-out travel, mm (cap face 22.52 -> ~30.5)
        cap_x0 = 19.4 + travel + 1.6   # cap back face when extended
        cap_x1 = cap_x0 + 3.1          # cap outer face
        # Exposed splined shaft: core + 12 longitudinal spline teeth
        parts.append(("button_shaft_core", "mechanism", xcyl(1.45, 20.5, cap_x0 + 0.4)))
        splines = []
        for i in range(12):
            a = math.radians(30 * i)
            splines.append(Pos((22.6 + cap_x0) / 2, 1.62 * math.cos(a),
                               btn_z + 1.62 * math.sin(a))
                           * Rot(math.degrees(a), 0, 0) * Box(cap_x0 - 22.6, 0.62, 0.55))
        parts.append(("button_shaft_splines", "mechanism", Compound(children=splines)))
        # Bayonet interlock lugs on the shaft, engaging the case-tube slots
        lugs = []
        for i in range(3):
            a = math.radians(30 + 120 * i)
            lugs.append(Pos(23.35, 2.05 * math.cos(a), btn_z + 2.05 * math.sin(a))
                        * Rot(math.degrees(a), 0, 0) * Box(0.85, 1.05, 0.95))
        parts.append(("button_bayonet_lugs", "button_accent", Compound(children=lugs)))
        # Locking collar with knurling, mid-shaft
        collar = xcyl(2.55, 24.05, 25.25)
        parts.append(("button_locking_collar", "button",
                      Compound(children=[collar] + knurl_teeth(24.65, 1.15, 2.48, 24, 0.58, 0.5))))
        # Twistable knurled grip section just behind the cap
        grip = xcyl(3.05, cap_x0 - 1.55, cap_x0 + 0.25)
        parts.append(("button_knurled_grip", "button",
                      Compound(children=[grip] + knurl_teeth(cap_x0 - 0.65, 1.75, 2.98, 28, 0.62, 0.58))))
        # Extended cap: faceted, dished, star socket accent
        cap = xprism(3.55, 24, cap_x0, cap_x1)
        dish = xcyl(1.55, cap_x1 - 0.22, cap_x1 + 0.25)
        parts.append(("button_cap_extended", "button", cap - dish))
        socket = Pos(cap_x1 - 0.24, 0, btn_z) * Rot(0, 90, 0) * star_prism(0.92, 0.60, 0.26)
        parts.append(("button_cap_socket", "button_accent", socket))
        parts.append(("button_stem_internal", "mechanism", xcyl(1.05, 13.5, 20.7)))

    # -- Placeholder G101 movement (26 x 4.45), internal
    parts.append(("movement_G101_placeholder", "movement",
                  cyl(P["movement_r"], 3.4, 3.4 + P["movement_h"])))

    # -- Lug slabs integrating bracelet into the lowest terrace
    for sign, tag in ((1, "top"), (-1, "bottom")):
        pts = [(-13.5, 15.0), (13.5, 15.0), (12.0, 27.0), (-12.0, 27.0)]
        slab = extrude(Polygon(*pts), 3.4)
        if sign < 0:
            slab = Rot(0, 0, 180) * slab
        parts.append(("lug_slab_%s" % tag, "case", Pos(0, 0, 2.6) * slab))

    # -- Stepped bracelet links, curving down on a wrist arc
    arc_r = 62.0
    for sign, tag in ((1, "top"), (-1, "bottom")):
        for i in range(5):
            theta = math.radians(2 + 7.4 * i)
            width = 24.5 - 0.85 * i
            cy = sign * (24.0 + arc_r * math.sin(theta))
            cz = 4.4 - arc_r * (1 - math.cos(theta))
            center = Box(width * 0.40, 8.3, 3.1)
            step = Pos(0, 0, 1.85) * Box(width * 0.40, 5.6, 0.8)
            side_l = Pos(-width * 0.345, 0, -0.45) * Box(width * 0.29, 8.3, 2.3)
            side_r = Pos(width * 0.345, 0, -0.45) * Box(width * 0.29, 8.3, 2.3)
            link = Compound(children=[center, step, side_l, side_r])
            placed = Pos(0, cy, cz) * Rot(-sign * math.degrees(theta), 0, 0) * link
            parts.append(("bracelet_%s_link_%d" % (tag, i + 1), "bracelet", placed))

    return parts


# ---- Rendering from tessellation -------------------------------------------
VIEWS = {
    "front": ((0, 0, 1), (0, 1, 0), False),
    "rear": ((0, 0, -1), (0, 1, 0), False),
    "right": ((1, 0, 0), (0, 0, 1), False),
    "left": ((-1, 0, 0), (0, 0, 1), False),
    "top": ((0, 1, 0), (0, 0, 1), False),
    "bottom": ((0, -1, 0), (0, 0, 1), False),
    "three_quarter": ((0.72, -0.82, 1.18), (0, 1, 0), True),
    "extended_right": ((1, 0, 0), (0, 0, 1), False),
    "extended_three_quarter_closeup": ((0.38, -1.0, 0.42), (0, 0, 1), True),
}


def render(parts, palette, variant, view, path, state="flush"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    d, up, perspective = VIEWS[view]
    d = np.array(d, float); d /= np.linalg.norm(d)
    up = np.array(up, float)
    u = np.cross(up, d); u /= np.linalg.norm(u)
    v = np.cross(d, u)
    light = d * 0.75 + np.array([0.35, 0.45, 0.55])
    light /= np.linalg.norm(light)

    faces, colors, edges, depths, alphas = [], [], [], [], []
    crystal_faces = []
    halo_faces = []
    for name, role, part in parts:
        if role == "movement" or name == "crystal_top":
            continue  # internal placeholder / flat top disc (fan lines over dial)  # internal placeholder, not a presentation surface
        verts, tris = part.tessellate(0.06, 0.16)
        verts = np.array([[p.X, p.Y, p.Z] for p in verts])
        tris = np.array(tris)
        tri_v = verts[tris]
        normals = np.cross(tri_v[:, 1] - tri_v[:, 0], tri_v[:, 2] - tri_v[:, 0])
        norms = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = normals / np.where(norms == 0, 1, norms)
        shade = 0.52 + 0.48 * np.clip(normals @ light, 0, 1)
        if role == "mirror":  # mirror finish: bright, high contrast facets
            shade = 0.78 + 0.34 * np.clip(normals @ light, 0, 1)
        if role == "halo":  # emissive-looking: ignore lighting, full bright
            shade = np.full(len(tris), 1.0)
        base = np.array(palette[role])
        proj = np.stack([tri_v @ u, tri_v @ v], axis=-1)
        depth = tri_v.mean(axis=1) @ d
        if perspective:
            scale = 190.0 / (190.0 - depth)
            proj = proj * scale[:, None, None]
        for j in range(len(tris)):
            item = (proj[j], tuple(base * shade[j]), depth[j])
            if role == "crystal":
                if normals[j] @ d > 0.45:  # camera-facing crystal surface only
                    crystal_faces.append(item)
            elif role == "halo":
                if normals[j] @ d > 0.02:
                    halo_faces.append(item)
                    faces.append(item[0]); colors.append(item[1]); depths.append(item[2])
                    edges.append(item[1]); alphas.append(1.0)
            elif normals[j] @ d > 0.02:  # backface cull: painter-sort safety
                faces.append(item[0]); colors.append(item[1]); depths.append(item[2])
                if role == "numerals":
                    edges.append(palette["numeral_edge"]); alphas.append(0.9)
                else:
                    edges.append(tuple(base * shade[j] * 0.72)); alphas.append(0.35)

    order = np.argsort(depths)
    fig, ax = plt.subplots(figsize=(8, 8), dpi=200)
    fig.patch.set_facecolor("#15181d")
    ax.set_facecolor("#15181d")
    coll = PolyCollection([faces[i] for i in order],
                          facecolors=[colors[i] for i in order],
                          edgecolors=[edges[i] for i in order],
                          linewidths=0.12)
    ax.add_collection(coll)
    if crystal_faces and view in ("front", "three_quarter", "extended_three_quarter_closeup"):
        cf = sorted(crystal_faces, key=lambda t: t[2])
        ax.add_collection(PolyCollection(
            [c[0] for c in cf], facecolors=[c[1] + (0.10,) for c in cf],
            edgecolors=[c[1] + (0.55,) for c in cf], linewidths=0.7))
    if halo_faces and view in ("front", "three_quarter", "top", "bottom", "extended_three_quarter_closeup"):
        # Bloom post-process: layered thick translucent strokes over halo ring
        for lw, al in ((9, 0.07), (5, 0.12), (2.5, 0.22), (1.2, 0.80)):
            ax.add_collection(PolyCollection(
                [h[0] for h in halo_faces], facecolors="none",
                edgecolors=[h[1] + (al,) for h in halo_faces], linewidths=lw))
    allpts = np.concatenate(faces)
    pad = 4
    if view == "extended_three_quarter_closeup":
        # Crop on the extended button mechanism at 3 o'clock
        center = np.array([26.0, 0.0, 7.0])
        cx, cy = center @ u, center @ v
        if perspective:
            sc = 190.0 / (190.0 - center @ d)
            cx, cy = cx * sc, cy * sc
        ax.set_xlim(cx - 17, cx + 17)
        ax.set_ylim(cy - 17, cy + 17)
    else:
        ax.set_xlim(allpts[:, 0].min() - pad, allpts[:, 0].max() + pad)
        ax.set_ylim(allpts[:, 1].min() - pad, allpts[:, 1].max() + pad)
    ax.set_aspect("equal"); ax.axis("off")
    label = "Variant A - sapphire blue" if variant.startswith("variant_a") \
        else "Variant B - emerald / neon"
    ax.set_title("%s | %s | button %s" % (label, view.replace("_", " "), state),
                 color="#e8e8e8", fontsize=11, pad=12)
    fig.tight_layout()
    fig.savefig(path, facecolor=fig.get_facecolor())
    plt.close(fig)


def export_variant(parts, palette, variant, suffix, vdir):
    children = []
    for name, role, part in parts:
        part.label = name
        rgb = MOVEMENT if role == "movement" else palette[role]
        part.color = Color(*rgb)
        children.append(part)
    assembly = Compound(children=children)
    assembly.label = variant + suffix
    export_step(assembly, os.path.join(vdir, variant + suffix + ".step"))
    export_stl(assembly, os.path.join(vdir, variant + suffix + ".stl"),
               tolerance=0.05, angular_tolerance=0.25)
    solids = assembly.solids()
    bb = assembly.bounding_box()
    print("    %s%s: %d solids, bbox %.1f x %.1f x %.1f mm"
          % (variant, suffix, len(solids), bb.max.X - bb.min.X,
             bb.max.Y - bb.min.Y, bb.max.Z - bb.min.Z), flush=True)


def main():
    total = 10
    checkpoint(1, total, "Building flush-button geometry (shared by both variants)")
    parts_flush = build_parts("flush")
    checkpoint(2, total, "Building extended-button geometry")
    parts_ext = build_parts("extended")
    for tag, parts in (("flush", parts_flush), ("extended", parts_ext)):
        screws = [p for p in parts if p[0].endswith("_head")]
        assert len(screws) == 12, "screw count %d" % len(screws)
        print("    %s parts: %d, screws: %d" % (tag, len(parts), len(screws)))

    checkpoint(3, total, "Checking case dimensions (flush state)")
    case = Compound(children=[p for n, r, p in parts_flush
                              if r in ("case", "bezel")])
    bb = case.bounding_box()
    print("    case bbox mm: X %.2f  Y %.2f  Z %.2f"
          % (bb.max.X - bb.min.X, bb.max.Y - bb.min.Y, bb.max.Z - bb.min.Z))
    btn = Compound(children=[p for n, r, p in parts_flush
                             if n.startswith("button_cap") or n == "button_seam_ring"])
    bb = btn.bounding_box()
    print("    flush button max X %.2f mm (case radius 22.50)" % bb.max.X)
    btn = Compound(children=[p for n, r, p in parts_ext
                             if n.startswith("button_")])
    bb = btn.bounding_box()
    print("    extended button max X %.2f mm" % bb.max.X)

    std_views = ["front", "rear", "right", "left", "top", "bottom", "three_quarter"]
    for vi, (variant, palette) in enumerate(VARIANTS.items()):
        vdir = os.path.join(OUT, variant)
        os.makedirs(os.path.join(vdir, "renders"), exist_ok=True)
        checkpoint(4 + vi * 3, total, "Exporting STEP/STL flush+extended: %s" % variant)
        export_variant(parts_flush, palette, variant, "", vdir)
        export_variant(parts_ext, palette, variant, "_extended", vdir)

        checkpoint(5 + vi * 3, total, "Rendering views: %s" % variant)
        for view in std_views:
            render(parts_flush, palette, variant, view,
                   os.path.join(vdir, "renders", view + ".png"), state="flush")
            print("    rendered %s/%s.png (flush)" % (variant, view), flush=True)
        for view in ("extended_right", "extended_three_quarter_closeup"):
            render(parts_ext, palette, variant, view,
                   os.path.join(vdir, "renders", view + ".png"), state="extended")
            print("    rendered %s/%s.png (extended)" % (variant, view), flush=True)
        checkpoint(6 + vi * 3, total, "Done: %s" % variant)

    checkpoint(10, total, "All variants complete")


if __name__ == "__main__":
    main()

# Export each STEP watch to OBJ with per-part material categories.
# Geometry comes only from Daniel's editable STEP models. No triple quotes.
import json
import math
import os
import re
import time

from build123d import import_step

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(os.path.dirname(HERE), "cad")
MESH = os.path.join(HERE, "meshes")
os.makedirs(MESH, exist_ok=True)

SLUGS = [
    "01_halo_terrace_45", "02_meridian_diver_45", "03_halo_terrace_emerald",
    "04_dodeca_prism_44", "05_strata_minimal_44", "06_cushion_openheart_44",
    "07_eclipse_monolith_46",
    "06_cushion_openheart_44_chromium_band",
    "07_eclipse_monolith_46_chromium_band",
    "08_lumen_alloy_45_special_edition",
]


def checkpoint(n, total, msg):
    print("[%d/%d] %s  (%.1fs)" % (n, total, msg, time.time() - T0), flush=True)


def leaves(node, inherited_label=None, inherited_color=None, acc_loc=None):
    from build123d import Location
    label = node.label or inherited_label or "part"
    color = node.color if node.color is not None else inherited_color
    # STEP geometry already includes each part's own location; only ancestor
    # locations (e.g. bracelet link placement) must be applied to leaves.
    kids = list(node.children) if node.children else []
    if kids:
        child_acc = node.location if acc_loc is None else acc_loc * node.location
        for k in kids:
            yield from leaves(k, label, color, child_acc)
    else:
        yield label, color, (node if acc_loc is None else node.moved(acc_loc))


def rgb(color):
    if color is None:
        return (0.72, 0.74, 0.76)
    try:
        return (float(color.red), float(color.green), float(color.blue))
    except Exception:
        return tuple(float(x) for x in list(color)[:3])


def category(slug, label, c):
    # Returns (material_key, base_rgb, metallic, roughness, emission_strength)
    l = label.lower()
    r, g, b = c
    if "movement" in l and "placeholder" in l:
        return None  # internal placeholder, not part of visible design
    if "crystal" in l:
        return ("crystal_glass", (0.92, 0.97, 1.0), 0.0, 0.03, 0.0)
    if "halo" in l:
        return ("halo_emission", c, 0.0, 0.4, 2.4)
    if "mirror" in l:
        return ("mirror_polished", (0.95, 0.97, 1.0), 1.0, 0.05, 0.0)
    if "stitching" in l:
        return ("stitch_thread", c, 0.0, 0.85, 0.0)
    if "strap_hole" in l:
        return ("strap_hole_dark", (0.08, 0.05, 0.03), 0.0, 0.9, 0.0)
    if "strap" in l:
        if slug.startswith("06"):
            return ("leather_brown", c, 0.0, 0.72, 0.0)
        return ("rubber_black", c, 0.0, 0.62, 0.0)
    if "dial" == l or l.startswith("dial"):
        rough = 0.42 if max(c) < 0.2 else 0.55
        return ("dial_matte", c, 0.0, rough, 0.0)
    if "chapter" in l:
        return ("chapter_ring", c, 0.65, 0.38, 0.0)
    if "minute_ticks" in l:
        return ("ticks_matte", c, 0.2, 0.5, 0.0)
    if "jewel" in l:
        return ("ruby_jewel", c, 0.1, 0.15, 0.25)
    if "openheart_plate" in l or "balance" in l or "bridge" in l:
        return ("movement_gold", c, 1.0, 0.3, 0.0)
    if slug.startswith("08") and "screw" in l:
        if "recess" in l:
            return ("chromium_brushed", c, 1.0, 0.3, 0.0)
        return ("alloy_polished", c, 1.0, 0.18, 0.0)
    if "screw" in l and "recess" in l:
        # Coloured recess accents (sapphire / emerald-dark / dark steel)
        emit = 0.55 if (b > 0.4 or g > 0.3) else 0.0
        return ("screw_recess", c, 0.85, 0.28, emit)
    if "screw" in l:
        # Emerald polished heads on piece 3, polished steel elsewhere
        return ("screw_head_polished", c, 1.0, 0.16, 0.0)
    if any(k in l for k in ("numeral", "marker", "hand")):
        # Lume-coloured parts glow; neon glows; sapphire/silver metallic
        if r > 0.75 and g > 0.85:
            return ("lume_emission", c, 0.0, 0.5, 1.6)
        if g > 0.8 and r < 0.4:
            return ("neon_emission", c, 0.0, 0.4, 1.8)
        return ("applied_metal_color", c, 0.9, 0.24, 0.0)
    if "button_cap_socket" in l or "button_seam" in l:
        emit = 0.8 if (b > 0.4 or g > 0.5) else 0.0
        return ("button_accent", c, 0.8, 0.3, emit)
    if "chromium_band" in slug and "bracelet" in l:
        return ("chromium_polished", c, 1.0, 0.24, 0.0)
    if slug.startswith("08") and any(k in l for k in
            ("case", "bezel", "bracelet", "crown", "lug", "screw")):
        if "recess" in l:
            return ("chromium_brushed", c, 1.0, 0.3, 0.0)
        return ("alloy_polished", c, 1.0, 0.2, 0.0)
    # Case, bezel, terraces, bracelet, crown, lugs, button housing...
    if max(c) < 0.32:
        return ("blackened_steel", c, 0.9, 0.42, 0.0)
    if abs(r - 0.45) < 0.03 and abs(g - 0.47) < 0.03:
        return ("steel_dark_brushed", c, 1.0, 0.4, 0.0)
    return ("steel_brushed", c, 1.0, 0.34, 0.0)


def safe(s):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", s)


manifest = {}
for i, slug in enumerate(SLUGS, 1):
    checkpoint(i, len(SLUGS), "exporting " + slug)
    model = import_step(os.path.join(CAD, slug + ".step"))
    obj_path = os.path.join(MESH, slug + ".obj")
    mats = {}
    vcount = 0
    tcount = 0
    with open(obj_path, "w") as f:
        f.write("# " + slug + " tessellated from editable STEP model\n")
        for label, color, node in leaves(model):
            c = rgb(color)
            cat = category(slug, label, c)
            if cat is None:
                continue
            key, base, metallic, rough, emit = cat
            # Distinct material per category+colour so accents keep their hue
            mname = key + "__" + "_".join("%.2f" % x for x in base)
            mats[mname] = dict(category=key, base=list(base), metallic=metallic,
                               roughness=rough, emission=emit)
            for solid in node.solids():
                verts, tris = solid.tessellate(0.06, 0.18)
                if not tris:
                    continue
                f.write("o %s\n" % safe(label))
                f.write("usemtl %s\n" % mname)
                for v in verts:
                    f.write("v %.4f %.4f %.4f\n" % (v.X, v.Y, v.Z))
                for t in tris:
                    f.write("f %d %d %d\n" % (t[0] + 1 + vcount, t[1] + 1 + vcount,
                                               t[2] + 1 + vcount))
                vcount += len(verts)
                tcount += len(tris)
    manifest[slug] = dict(obj=obj_path, materials=mats, vertices=vcount,
                          triangles=tcount)
    print("   verts=%d tris=%d materials=%d" % (vcount, tcount, len(mats)), flush=True)

with open(os.path.join(MESH, "materials.json"), "w") as f:
    json.dump(manifest, f, indent=1)
checkpoint(len(SLUGS), len(SLUGS), "done")

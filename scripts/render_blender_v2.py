# Realistic Cycles renders of Daniel's watches, from tessellations of his
# editable STEP models (meshes/*.obj + materials.json). No AI-generated images.
# Usage: blender -b --python render_blender.py -- slug [slug...] [--samples N]
#        [--res N] [--views hero,front]
import json
import math
import os
import sys
import time

import bpy
from mathutils import Vector

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
MESH = os.path.join(HERE, "meshes")
OUT = os.path.join(HERE, "renders")
os.makedirs(OUT, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
samples = 128
res = 1600
views = ["hero", "front"]
engine = "cycles"
slugs = []
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--samples":
        samples = int(argv[i + 1]); i += 2
    elif a == "--res":
        res = int(argv[i + 1]); i += 2
    elif a == "--engine":
        engine = argv[i + 1]; i += 2
    elif a == "--views":
        views = argv[i + 1].split(","); i += 2
    else:
        slugs.append(a); i += 1

with open(os.path.join(MESH, "materials.json")) as f:
    MANIFEST = json.load(f)
if not slugs:
    slugs = sorted(MANIFEST.keys())


def checkpoint(n, total, msg):
    print("[%d/%d] %s  (%.1fs)" % (n, total, msg, time.time() - T0), flush=True)


def srgb_to_linear(c):
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4)
                 for x in c)


def make_material(name, spec):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    base = srgb_to_linear(spec["base"])
    if spec["category"] in ("steel_brushed", "steel_dark_brushed", "screw_head_polished"):
        base = tuple(x * 0.72 for x in base)
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Metallic"].default_value = spec["metallic"]
    bsdf.inputs["Roughness"].default_value = spec["roughness"]
    cat = spec["category"]
    if cat in ("steel_brushed", "steel_dark_brushed", "blackened_steel",
               "chromium_brushed"):
        # Fine brushed grain: stretched noise driving roughness + micro bump
        tex = nt.nodes.new("ShaderNodeTexCoord")
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (0.6, 14.0, 0.6)
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 90.0
        noise.inputs["Detail"].default_value = 2.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        r0 = spec["roughness"]
        ramp.color_ramp.elements[0].color = (max(r0 - 0.13, 0.04),) * 3 + (1,)
        ramp.color_ramp.elements[1].color = (r0 + 0.16,) * 3 + (1,)
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.12
        bump.inputs["Distance"].default_value = 0.015
        nt.links.new(tex.outputs["Object"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        if "Anisotropic" in bsdf.inputs:
            bsdf.inputs["Anisotropic"].default_value = 0.55
    if cat == "leather_brown":
        tex = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 260.0
        noise.inputs["Detail"].default_value = 4.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        bump.inputs["Distance"].default_value = 0.02
        nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if cat == "crystal_glass":
        bsdf.inputs["Base Color"].default_value = (0.96, 0.99, 1.0, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.03
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 1.0
        elif "Transmission" in bsdf.inputs:
            bsdf.inputs["Transmission"].default_value = 1.0
        bsdf.inputs["IOR"].default_value = 1.76
        bsdf.inputs["Alpha"].default_value = 0.07
        mat.blend_method = "BLEND"
        mat.shadow_method = "NONE"
        if hasattr(mat, "use_screen_refraction"):
            mat.use_screen_refraction = True
    emit = spec.get("emission", 0.0)
    if emit > 0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*base, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = (*base, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def look_at(obj, target, up_hint=(0, 0, 1)):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_area(name, loc, target, energy, size, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "RECTANGLE"
    data.size = size
    data.size_y = size * 0.55
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    look_at(obj, target)
    return obj


def setup_scene(slug):
    clear_scene()
    scene = bpy.context.scene
    obj_path = os.path.join(MESH, slug + ".obj")
    bpy.ops.wm.obj_import(filepath=obj_path, forward_axis="Y", up_axis="Z")
    specs = MANIFEST[slug]["materials"]
    for name, spec in specs.items():
        make_material(name, spec)
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH":
            ob.data.use_auto_smooth = True
            ob.data.auto_smooth_angle = math.radians(38)
            for poly in ob.data.polygons:
                poly.use_smooth = True
    # World: soft studio gradient
    world = bpy.data.worlds.new("Studio")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    bg.inputs[0].default_value = (0.035, 0.045, 0.065, 1.0)
    bg.inputs[1].default_value = 0.55
    # Ground shadow catcher
    bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, -8.8))
    ground = bpy.context.object
    ground.name = "shadow_catcher"
    gmat = bpy.data.materials.new("ground")
    gmat.use_nodes = True
    gbsdf = gmat.node_tree.nodes["Principled BSDF"]
    gbsdf.inputs["Base Color"].default_value = (0.045, 0.05, 0.065, 1.0)
    gbsdf.inputs["Roughness"].default_value = 0.92
    ground.data.materials.append(gmat)
    ground.is_shadow_catcher = True
    # Studio softboxes (units are mm, so energies are large)
    add_area("key", (-95, -80, 150), (0, 0, 4), 120000, 110, (1.0, 0.97, 0.92))
    add_area("fill", (120, -40, 70), (0, 0, 4), 42000, 170, (0.85, 0.92, 1.0))
    add_area("rim", (30, 130, 120), (0, 0, 6), 200000, 90, (0.75, 0.88, 1.0))
    add_area("top_strip", (0, -10, 210), (0, 0, 0), 55000, 200, (1, 1, 1))
    # Emissive reflection cards (not camera-visible) so polished metal has
    # something real to reflect: long soft strip left, cool strip right.
    for cname, cloc, crot, cscale, ccol, cstr in [
        ("card_left", (-150, -30, 90), (0.9, 0.0, 0.7), (38, 300), (1.0, 0.98, 0.94), 2.2),
        ("card_right", (150, 40, 70), (0.9, 0.0, -0.7), (26, 260), (0.72, 0.85, 1.0), 2.4),
        ("card_top", (0, 30, 230), (0.25, 0.0, 0.0), (240, 34), (1.0, 1.0, 1.0), 2.0),
    ]:
        bpy.ops.mesh.primitive_plane_add(size=1, location=cloc)
        card = bpy.context.object
        card.name = cname
        card.scale = (cscale[0], cscale[1], 1)
        card.rotation_euler = crot
        cm = bpy.data.materials.new(cname + "_mat")
        cm.use_nodes = True
        em = cm.node_tree.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*ccol, 1.0)
        em.inputs["Strength"].default_value = cstr
        cm.node_tree.links.new(em.outputs["Emission"],
                               cm.node_tree.nodes["Material Output"].inputs["Surface"])
        card.data.materials.append(cm)
        card.visible_camera = False
    # Camera
    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 62
    cam = bpy.data.objects.new("cam", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    # Render settings
    if engine == "eevee":
        scene.render.engine = "BLENDER_EEVEE"
        ee = scene.eevee
        ee.taa_render_samples = 16
        ee.use_bloom = True
        ee.bloom_threshold = 1.0
        ee.bloom_intensity = 0.22
        ee.use_ssr = True
        ee.use_ssr_refraction = False
        ee.use_gtao = True
        ee.shadow_cube_size = "1024"
        ee.shadow_cascade_size = "1024"
        ee.use_soft_shadows = True
    else:
        scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False  # Debian build has no OIDN denoiser
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.01
    scene.cycles.device = "CPU"
    scene.cycles.max_bounces = 8
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX" if "AgX" in [
        i.identifier for i in scene.view_settings.bl_rna.properties[
            "view_transform"].enum_items] else "Filmic"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.1
    return scene, cam


CAMERAS = {
    # hero three-quarter: front-right, elevated, bracelet running away
    "hero": dict(loc=(54, -88, 76), target=(0, -3, 0), lens=60),
    # front: straight onto dial, bracelet vertical in frame
    "front": dict(loc=(0, -34, 262), target=(0, 0, 2), lens=68),
}

total = len(slugs) * len(views)
n = 0
for slug in slugs:
    scene, cam = setup_scene(slug)
    for view in views:
        n += 1
        checkpoint(n, total, slug + " " + view)
        cfg = CAMERAS[view]
        cam.location = cfg["loc"]
        cam.data.lens = cfg["lens"]
        look_at(cam, cfg["target"])
        scene.render.filepath = os.path.join(OUT, slug + "_v2_" + view + ".png")
        bpy.ops.render.render(write_still=True)
        print("   wrote " + scene.render.filepath, flush=True)
checkpoint(total, total, "all renders done")

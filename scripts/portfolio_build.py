# Watch-design portfolio builder for Daniel Fowler (Cad Crowd buyer denisr3).
# Concepts/design decisions: Daniel. AI-assisted CAD scripting (build123d),
# disclosed in the portfolio intro. Renders drawn from each model's own
# tessellation; no AI-generated images. No triple-quoted strings. Python 3.12.
# Pieces 1 and 3 reuse the existing HALO TERRACE 45 models/renders;
# pieces 2,4,5,6,7 are built here from the parameterized builder below.
import math
import os
import shutil
import textwrap
import time
import zipfile

import numpy as np
from build123d import (
    Box, Color, Compound, Cone, Cylinder, FontStyle, Polygon, Pos, Rot,
    RegularPolygon, Text, Torus, export_step, extrude, import_step,
)

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

STEEL = (0.72, 0.74, 0.76)
STEEL_DARK = (0.45, 0.47, 0.50)
BLACK_STEEL = (0.24, 0.25, 0.28)
IVORY = (0.96, 0.93, 0.84)
CREAM = (0.94, 0.89, 0.76)
SAPPHIRE = (0.05, 0.16, 0.62)
DEEP_BLUE_DIAL = (0.04, 0.10, 0.34)
BLACK_DIAL = (0.05, 0.05, 0.07)
SILVER = (0.88, 0.90, 0.93)
LUME = (0.85, 0.95, 0.80)
LEATHER = (0.42, 0.25, 0.13)
LEATHER_DARK = (0.30, 0.17, 0.09)
STITCH = (0.92, 0.82, 0.60)
RUBBER = (0.20, 0.20, 0.22)
GOLD = (0.78, 0.62, 0.28)
RUBY = (0.75, 0.05, 0.15)
MOVEMENT = (0.55, 0.50, 0.38)
CRYSTAL = (0.75, 0.88, 0.98)


def checkpoint(n, total, msg):
    print("[%d/%d] %s  (%.1fs)" % (n, total, msg, time.time() - T0), flush=True)


# ---- Piece definitions ------------------------------------------------------
PIECES = [
    dict(num=1, slug="01_halo_terrace_45", name="HALO TERRACE 45",
         existing=("variant_a_compliant", "variant_a_compliant"),
         dims="45.0 mm case, ~15 mm thick, 33.6 mm ivory dial, G101 26 x 4.45 mm",
         feature="Terraced case, 12 Torx screws, crystal prism + halo, Roman numerals",
         note="The flagship concept: the case steps down in architectural terraces, "
              "twelve faceted Torx screws ring the bezel, and the ivory dial with "
              "applied sapphire Roman numerals sits inside a faceted inner crystal "
              "prism, lit by a mirrored inner bezel with halo illumination from an "
              "unseen source. The adjustment button sits flush with the case edge "
              "and clicks out to expose a knurled, interlocking twist mechanism; "
              "stepped bracelet links continue the terrace language."),
    dict(num=2, slug="02_meridian_diver_45", name="MERIDIAN DIVER 45",
         case_style="diver", case_dia=45.0, thickness=15.0,
         screw_count=6, screw_style="hex", marker_style="baton",
         crown_style="knurled", strap_style="solid_bracelet", lug_style="slab",
         palette=dict(case=STEEL, bezel=STEEL, strap=STEEL, stitch=STITCH,
                      dial=IVORY, markers=SAPPHIRE, marker_edge=LUME,
                      hands=SAPPHIRE, ticks=(0.25, 0.30, 0.45),
                      screw_head=STEEL, screw_recess=STEEL_DARK, crown=STEEL,
                      chapter=STEEL_DARK, crystal=CRYSTAL, halo=SAPPHIRE,
                      mirror=SILVER, movement_plate=GOLD, jewel=RUBY),
         dims="45.0 mm case, 15.0 mm thick, ivory dial, G101 26 x 4.45 mm, 3.5 mm crystal",
         feature="Brief-compliant diver: 6 hex screws, sapphire batons, slab lugs",
         note="The disciplined interpretation of the brief: a brushed stainless "
              "diver case with exactly six hex-socket bezel screws, light ivory "
              "dial, deep sapphire-blue applied baton markers and matching hands, "
              "one knurled winding crown without guards, and slab lugs flowing "
              "into a solid-link steel bracelet. No date, no logo, no decoration "
              "beyond proportion and finish - robustness first, architecture in "
              "the massing of case, bezel and lugs."),
    dict(num=3, slug="03_halo_terrace_emerald", name="HALO TERRACE 45 - EMERALD",
         existing=("variant_b_emerald_neon", "variant_b_emerald_neon"),
         dims="45.0 mm case, ~15 mm thick, 33.6 mm ivory dial, G101 26 x 4.45 mm",
         feature="Emerald Torx screws, neon Roman numerals, chartreuse halo",
         note="The same terraced architecture and crystal-prism dial chamber as "
              "piece 1, in Daniel's original colourway: polished emerald-green "
              "faceted Torx screws, neon-green Roman numerals with chartreuse "
              "glow outline, and a chartreuse halo ring. Shown as its own piece "
              "because the colour identity changes the character completely - "
              "from quiet sapphire architecture to a luminous artifact."),
    dict(num=4, slug="04_dodeca_prism_44", name="DODECA PRISM 44",
         case_style="faceted", case_dia=44.0, thickness=14.0,
         screw_count=6, screw_style="hex", marker_style="stick",
         crown_style="faceted", strap_style="angular_bracelet", lug_style="integrated",
         palette=dict(case=STEEL, bezel=STEEL_DARK, strap=STEEL, stitch=STITCH,
                      dial=DEEP_BLUE_DIAL, markers=SILVER, marker_edge=LUME,
                      hands=SILVER, ticks=(0.75, 0.82, 0.95),
                      screw_head=SILVER, screw_recess=(0.10, 0.12, 0.20),
                      crown=STEEL_DARK, chapter=DEEP_BLUE_DIAL, crystal=CRYSTAL,
                      halo=SAPPHIRE, mirror=SILVER, movement_plate=GOLD, jewel=RUBY),
         dims="44.0 mm 12-sided case, 14.0 mm thick, deep blue dial, G101 26 x 4.45 mm",
         feature="12-facet angular case and bezel, deep blue dial, stick markers",
         note="Geometry leads: case and bezel are twelve-sided prisms, so every "
              "view catches a different facet, and the six hex screws sit on "
              "alternate facets. A deep sapphire-blue dial with slim silver stick "
              "markers and hands keeps the face calm against the angular shell; "
              "the faceted crown and angular bracelet links repeat the same "
              "twelve-sided language. An extraterrestrial artifact reading, "
              "without science-fiction decoration."),
    dict(num=5, slug="05_strata_minimal_44", name="STRATA MINIMAL 44",
         case_style="minimal", case_dia=44.0, thickness=12.5,
         screw_count=0, screw_style="caseback", marker_style="thin_baton",
         crown_style="small_knurled", strap_style="integrated_bracelet",
         lug_style="integrated",
         palette=dict(case=STEEL, bezel=STEEL, strap=STEEL, stitch=STITCH,
                      dial=CREAM, markers=STEEL_DARK, marker_edge=LUME,
                      hands=STEEL_DARK, ticks=(0.45, 0.42, 0.35),
                      screw_head=STEEL_DARK, screw_recess=(0.15, 0.15, 0.17),
                      crown=STEEL, chapter=CREAM, crystal=CRYSTAL, halo=SAPPHIRE,
                      mirror=SILVER, movement_plate=GOLD, jewel=RUBY),
         dims="44.0 mm case, 12.5 mm thick, cream dial, G101 26 x 4.45 mm",
         feature="Smooth stepped case, no bezel screws, thin batons, integrated bracelet",
         note="Architecture by subtraction: smooth stepped strata rise from case "
              "to bezel with no visible bezel screws at all - the six case screws "
              "move to the caseback. A warm cream dial carries only thin baton "
              "markers and slender hands, and the bracelet is integrated into the "
              "lowest stratum so case and bracelet read as one continuous "
              "structure. The quietest piece in the portfolio; depth rather "
              "than shine."),
    dict(num=6, slug="06_cushion_openheart_44", name="CUSHION OPEN-HEART 44",
         case_style="cushion", case_dia=44.0, thickness=13.5,
         screw_count=4, screw_style="hex", marker_style="arabic",
         crown_style="knurled", strap_style="leather", lug_style="blocks",
         open_heart=True,
         palette=dict(case=STEEL, bezel=STEEL, strap=LEATHER, stitch=STITCH,
                      dial=IVORY, markers=(0.20, 0.22, 0.30), marker_edge=(0.20, 0.22, 0.30),
                      hands=(0.20, 0.22, 0.30), ticks=(0.45, 0.42, 0.35),
                      screw_head=STEEL, screw_recess=STEEL_DARK, crown=STEEL,
                      chapter=STEEL_DARK, crystal=CRYSTAL, halo=SAPPHIRE,
                      mirror=SILVER, movement_plate=GOLD, jewel=RUBY),
         dims="44 x 48 mm cushion case, 13.5 mm thick, ivory dial, G101 26 x 4.45 mm",
         feature="Cushion case, open-heart aperture, Arabic numerals, leather strap",
         note="A cushion-shaped case softens the architecture: rounded-square "
              "terraces frame a round ivory dial with upright Arabic numerals, "
              "and an open-heart aperture at seven-thirty reveals the balance "
              "wheel and jewelled movement plate beneath. Four hex screws pin "
              "the bezel corners, and a stitched brown leather strap replaces "
              "the bracelet - the warm, mechanical counterpoint to the steel "
              "pieces, still built around the same G101 movement."),
    dict(num=7, slug="07_eclipse_monolith_46", name="ECLIPSE MONOLITH 46",
         case_style="monolith", case_dia=46.0, thickness=16.0,
         screw_count=6, screw_style="torx", marker_style="baton",
         crown_style="knurled", strap_style="rubber", lug_style="slab",
         palette=dict(case=BLACK_STEEL, bezel=BLACK_STEEL, strap=RUBBER,
                      stitch=STITCH, dial=BLACK_DIAL, markers=LUME,
                      marker_edge=LUME, hands=LUME, ticks=(0.55, 0.60, 0.55),
                      screw_head=STEEL_DARK, screw_recess=(0.05, 0.05, 0.06),
                      crown=BLACK_STEEL, chapter=BLACK_STEEL, crystal=CRYSTAL,
                      halo=LUME, mirror=SILVER, movement_plate=GOLD, jewel=RUBY),
         dims="46.0 mm case, 16.0 mm thick, black dial, G101 26 x 4.45 mm",
         feature="Blackened monolith case, luminous batons, 6 Torx screws, rubber strap",
         note="The dark extreme of the family: a 46 mm blackened-steel monolith "
              "with a wide bezel pinned by six faceted Torx screws, a black dial "
              "carrying only luminous baton markers and hands, and a grooved "
              "rubber strap. Where the other pieces play with light on brushed "
              "steel, this one absorbs it - a silhouette first, details second, "
              "readable in the dark by lume alone."),
]


# ---- Geometry helpers -------------------------------------------------------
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


def superellipse_pts(a, b, exponent=3.2, n=72):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(c) ** (2.0 / exponent), c)
        y = b * math.copysign(abs(s) ** (2.0 / exponent), s)
        pts.append((x, y))
    return pts


def build_piece(cfg):
    R = cfg["case_dia"] / 2.0
    T = cfg["thickness"]
    dial_r = R - 5.7
    dial_top = T - 3.85
    style = cfg["case_style"]
    parts = []

    # -- Case body by style; bezel kept separate so screws can counterbore it
    if style == "diver":
        parts.append(("caseback", "case", frustum(R - 5.0, R - 3.5, 0.0, 1.6)))
        parts.append(("case_main", "case", ring(R, dial_r, 1.6, T - 3.4)))
        parts.append(("case_chamfer", "case",
                      frustum(R, R - 0.6, T - 3.4, T - 2.6) - cyl(dial_r, T - 3.8, T - 2.2)))
        bezel = ring(R - 0.6, dial_r, T - 2.6, T)
    elif style == "faceted":
        def poly_ring(r_out, z0, z1):
            body = Pos(0, 0, z0) * Rot(0, 0, 15) * extrude(RegularPolygon(r_out, 12), z1 - z0)
            return body - cyl(dial_r, z0 - 0.5, z1 + 0.5)
        parts.append(("caseback", "case",
                      Pos(0, 0, 0.0) * Rot(0, 0, 15) * extrude(RegularPolygon(R - 3.2, 12), 1.6)))
        parts.append(("case_main", "case", poly_ring(R, 1.6, T - 3.2)))
        parts.append(("case_step", "case", poly_ring(R - 1.1, T - 3.2, T - 2.4)))
        bezel = poly_ring(R - 1.6, T - 2.4, T)
    elif style == "minimal":
        parts.append(("caseback", "case", frustum(R - 4.6, R - 2.8, 0.0, 1.5)))
        parts.append(("stratum_low", "case", ring(R, dial_r, 1.5, T - 5.2)))
        parts.append(("stratum_mid", "case",
                      frustum(R, R - 1.4, T - 5.2, T - 3.6) - cyl(dial_r, T - 5.6, T - 3.2)))
        parts.append(("stratum_high", "case", ring(R - 1.4, dial_r, T - 3.6, T - 1.8)))
        bezel = ring(R - 1.9, dial_r, T - 1.8, T)
    elif style == "cushion":
        def cushion(a, b, z0, z1, hollow=True):
            body = Pos(0, 0, z0) * extrude(Polygon(*superellipse_pts(a, b)), z1 - z0)
            if hollow:
                body = body - cyl(dial_r, z0 - 0.5, z1 + 0.5)
            return body
        parts.append(("caseback", "case", cushion(R - 3.4, R - 1.4, 0.0, 1.6, hollow=False)))
        parts.append(("case_main", "case", cushion(R, R + 2.0, 1.6, T - 3.6)))
        parts.append(("case_step", "case", cushion(R - 1.2, R + 0.8, T - 3.6, T - 2.2)))
        bezel = cushion(R - 2.0, R, T - 2.2, T)
    elif style == "monolith":
        parts.append(("caseback", "case", frustum(R - 5.5, R - 3.8, 0.0, 1.8)))
        parts.append(("case_main", "case", ring(R, dial_r, 1.8, T - 4.6)))
        parts.append(("case_shoulder", "case",
                      frustum(R, R - 0.8, T - 4.6, T - 3.6) - cyl(dial_r, T - 5.0, T - 3.2)))
        bezel = ring(R - 0.8, dial_r, T - 3.6, T)
    else:
        raise ValueError(style)

    # -- Bezel screws (counterbored) or caseback screws
    screw_circle = R - 3.55
    if cfg["screw_count"]:
        screw_xy = []
        for k in range(cfg["screw_count"]):
            ang = math.radians(360.0 * k / cfg["screw_count"] + 30)
            if style == "cushion":  # corner screws
                ang = math.radians(45 + 90 * k)
                x, y = (R - 4.6) * math.cos(ang), (R - 2.6) * math.sin(ang)
            else:
                x = screw_circle * math.sin(ang)
                y = screw_circle * math.cos(ang)
            screw_xy.append((x, y))
            bezel = bezel - cyl(1.8, T - 1.1, T + 0.5, x, y)
        parts.append(("bezel", "bezel", bezel))
        for i, (x, y) in enumerate(screw_xy):
            if cfg["screw_style"] == "torx":
                head = Pos(x, y, T - 1.0) * extrude(RegularPolygon(1.6, 12), 0.95)
                socket = Pos(x, y, T - 0.5) * star_prism(0.92, 0.60, 0.6)
                recess = Pos(x, y, T - 0.55) * star_prism(0.90, 0.58, 0.12)
            else:  # hex socket
                head = cyl(1.6, T - 1.0, T - 0.05, x, y)
                socket = Pos(x, y, T - 0.55) * extrude(RegularPolygon(0.85, 6), 0.6)
                recess = Pos(x, y, T - 0.60) * extrude(RegularPolygon(0.83, 6), 0.12)
            parts.append(("screw_%d_head" % (i + 1), "screw_head", head - socket))
            parts.append(("screw_%d_recess" % (i + 1), "screw_recess", recess))
    else:
        parts.append(("bezel", "bezel", bezel))
        for k in range(6):  # caseback screws, flush with rear face
            ang = math.radians(60 * k + 15)
            x, y = (R - 6.5) * math.sin(ang), (R - 6.5) * math.cos(ang)
            head = cyl(1.15, 0.0, 0.55, x, y)
            socket = Pos(x, y, -0.3) * extrude(RegularPolygon(0.62, 6), 0.45)
            recess = Pos(x, y, -0.04) * extrude(RegularPolygon(0.60, 6), 0.10)
            parts.append(("caseback_screw_%d_head" % (k + 1), "screw_head", head - socket))
            parts.append(("caseback_screw_%d_recess" % (k + 1), "screw_recess", recess))

    # -- Chapter ring, dial, crystal
    parts.append(("chapter_ring", "chapter", ring(dial_r + 0.9, dial_r - 0.4,
                                                  dial_top - 0.5, dial_top + 0.75)))
    dial = cyl(dial_r, dial_top - 0.45, dial_top)
    if cfg.get("open_heart"):
        dial = dial - cyl(4.3, dial_top - 0.8, dial_top + 0.4, -7.6, -7.6)
    parts.append(("dial", "dial", dial))
    parts.append(("crystal", "crystal", cyl(dial_r + 0.3, T - 3.5, T)))
    parts.append(("crystal_edge", "crystal", ring(dial_r + 0.85, dial_r + 0.25, T - 1.2, T)))

    if cfg.get("open_heart"):
        ox, oy = -7.6, -7.6
        parts.append(("openheart_plate", "movement_plate",
                      cyl(5.0, dial_top - 1.5, dial_top - 0.95, ox, oy)))
        parts.append(("openheart_rim", "chapter",
                      ring(4.55, 4.28, dial_top - 0.45, dial_top + 0.05).located(
                          Pos(ox, oy, 0))))
        wheel = [Pos(ox, oy, dial_top - 0.62) * Torus(2.55, 0.34)]
        for a in (0, 60, 120):
            wheel.append(Pos(ox, oy, dial_top - 0.62) * Rot(0, 0, a) * Box(5.1, 0.55, 0.3))
        parts.append(("balance_wheel", "movement_plate", Compound(children=wheel)))
        parts.append(("balance_jewel", "jewel", cyl(0.62, dial_top - 0.85, dial_top - 0.35, ox, oy)))
        parts.append(("openheart_bridge", "chapter",
                      Pos(ox + 1.8, oy + 2.6, dial_top - 0.45) * Rot(0, 0, -38) * Box(6.4, 1.5, 0.35)))

    # -- Minute ticks
    ticks = []
    for m in range(60):
        ang = math.radians(6 * m)
        big = (m % 5 == 0)
        length = 1.5 if big else 0.9
        width = 0.32 if big else 0.18
        r = dial_r - 1.25
        ticks.append(Pos(r * math.sin(ang), r * math.cos(ang), dial_top + 0.07)
                     * Rot(0, 0, -6 * m) * Box(width, length, 0.14))
    parts.append(("minute_ticks", "ticks", Compound(children=ticks)))

    # -- Markers by style
    marker_r = dial_r - 3.9
    if cfg["marker_style"] in ("baton", "stick", "thin_baton"):
        w, ln = {"baton": (1.7, 4.4), "stick": (0.85, 4.8),
                 "thin_baton": (0.7, 3.6)}[cfg["marker_style"]]
        for h in range(12):
            ang = math.radians(30 * h)
            x, y = marker_r * math.sin(ang), marker_r * math.cos(ang)
            if h == 0 and cfg["marker_style"] == "baton":
                for dx in (-1.25, 1.25):
                    parts.append(("marker_12_%s" % ("l" if dx < 0 else "r"), "markers",
                                  Pos(dx, marker_r, dial_top) * Box(w, ln, 0.65)))
            else:
                parts.append(("marker_%d" % h, "markers",
                              Pos(x, y, dial_top + 0.32) * Rot(0, 0, -30 * h)
                              * Box(w, ln, 0.65)))
    elif cfg["marker_style"] == "arabic":
        for h in range(12):
            label = str(12 if h == 0 else h)
            if label in ("7", "8"):  # open-heart aperture sits there
                continue
            ang = math.radians(30 * h)
            x, y = marker_r * math.sin(ang), marker_r * math.cos(ang)
            face = Text(label, 3.6, font_path=FONT_SERIF, font_style=FontStyle.BOLD)
            parts.append(("numeral_%s" % label, "markers",
                          Pos(x, y, dial_top) * extrude(face, 0.6)))

    # -- Hands at 10:10:35
    def hand(length, width, tail, z, deg):
        pts = [(-width / 2, -tail), (width / 2, -tail),
               (width * 0.32, length), (-width * 0.32, length)]
        return Pos(0, 0, z) * Rot(0, 0, -deg) * extrude(Polygon(*pts), 0.32)
    hz = dial_top + 0.85
    parts.append(("hand_hour", "hands", hand(8.8, 2.2, 2.2, hz, 305)))
    parts.append(("hand_minute", "hands", hand(13.0, 1.7, 2.2, hz + 0.4, 60)))
    parts.append(("hand_second", "hands", hand(14.2, 0.55, 4.2, hz + 0.78, 210)))
    parts.append(("hand_cap", "hands", cyl(1.05, hz - 0.15, hz + 1.25)))

    # -- Crown (conventional; no guards)
    crown_z = T * 0.47
    crown_r = 2.6 if cfg["crown_style"] == "small_knurled" else 3.3
    x0 = R - 2.5

    def xcyl(r, xa, xb, z=None):
        return Pos((xa + xb) / 2, 0, crown_z if z is None else z) * Rot(0, 90, 0) * Cylinder(r, xb - xa)

    parts.append(("crown_tube", "case", xcyl(crown_r * 0.62, x0, R + 0.8)))
    if cfg["crown_style"] == "faceted":
        crown = Pos(R + 0.7, 0, crown_z) * Rot(0, 90, 0) * extrude(
            RegularPolygon(crown_r + 0.25, 12), 3.4)
        parts.append(("crown", "crown", crown))
    else:
        teeth = []
        for i in range(24):
            a = math.radians(15 * i)
            ty = (crown_r + 0.1) * math.cos(a)
            tz = crown_z + (crown_r + 0.1) * math.sin(a)
            teeth.append(Pos(R + 2.45, ty, tz) * Rot(math.degrees(a), 0, 0)
                         * Box(3.3, 0.6, 0.55))
        parts.append(("crown", "crown",
                      Compound(children=[xcyl(crown_r, R + 0.7, R + 4.2)] + teeth)))
    parts.append(("crown_cap", "crown", xcyl(crown_r * 0.72, R + 4.15, R + 4.55)))

    # -- Movement placeholder (G101)
    parts.append(("movement_G101_placeholder", "movement",
                  cyl(13.0, 3.2, 3.2 + 4.45)))

    # -- Lugs
    lug_y = R + (2.0 if style == "cushion" else 0.0)
    for sign, tag in ((1, "top"), (-1, "bottom")):
        if cfg["lug_style"] == "slab":
            pts = [(-13.5, 14.0), (13.5, 14.0), (12.0, lug_y + 4.5), (-12.0, lug_y + 4.5)]
            slab = extrude(Polygon(*pts), 3.6)
            if sign < 0:
                slab = Rot(0, 0, 180) * slab
            parts.append(("lug_slab_%s" % tag, "case", Pos(0, 0, 2.4) * slab))
        elif cfg["lug_style"] == "integrated":
            pts = [(-12.5, 13.0), (12.5, 13.0), (11.2, lug_y + 3.6), (-11.2, lug_y + 3.6)]
            slab = extrude(Polygon(*pts), 4.4)
            if sign < 0:
                slab = Rot(0, 0, 180) * slab
            parts.append(("lug_integrated_%s" % tag, "case", Pos(0, 0, 2.2) * slab))
        else:  # blocks + spring bar (leather)
            for sx in (-1, 1):
                parts.append(("lug_%s_%s" % (tag, "l" if sx < 0 else "r"), "case",
                              Pos(sx * 10.6, sign * (lug_y + 1.6), 4.6)
                              * Box(3.4, 6.4, 4.6)))
            bar = Pos(0, sign * (lug_y + 3.4), 4.6) * Rot(0, 90, 0) * Cylinder(0.55, 21.0)
            parts.append(("spring_bar_%s" % tag, "chapter", bar))

    # -- Bracelet / strap on a wrist arc
    arc_r = 62.0
    strap = cfg["strap_style"]
    for sign, tag in ((1, "top"), (-1, "bottom")):
        for i in range(5):
            theta = math.radians(2 + 7.4 * i)
            width = 24.5 - 0.85 * i
            cy = sign * (lug_y + 1.5 + arc_r * math.sin(theta))
            cz = 4.4 - arc_r * (1 - math.cos(theta))
            rot = Rot(-sign * math.degrees(theta), 0, 0)
            if strap == "solid_bracelet":
                link = Compound(children=[
                    Box(width * 0.42, 8.3, 3.2),
                    Pos(-width * 0.355, 0, -0.3) * Box(width * 0.29, 8.3, 2.6),
                    Pos(width * 0.355, 0, -0.3) * Box(width * 0.29, 8.3, 2.6)])
                parts.append(("bracelet_%s_link_%d" % (tag, i + 1), "strap",
                              Pos(0, cy, cz) * rot * link))
            elif strap == "angular_bracelet":
                link = Compound(children=[
                    Box(width, 8.3, 2.9),
                    Pos(0, 0, 1.75) * Rot(0, 0, 0) * Box(width * 0.55, 5.8, 0.7)])
                parts.append(("bracelet_%s_link_%d" % (tag, i + 1), "strap",
                              Pos(0, cy, cz) * rot * link))
            elif strap == "integrated_bracelet":
                w2 = 23.0 - 0.7 * i
                link = Box(w2, 8.4, 3.0)
                parts.append(("bracelet_%s_link_%d" % (tag, i + 1), "strap",
                              Pos(0, cy, cz) * rot * link))
            elif strap in ("leather", "rubber"):
                w2 = 22.0 - 0.8 * i
                seg = [Box(w2, 8.6, 2.4)]
                if strap == "leather":
                    for sx in (-1, 1):
                        for sy in (-3.0, 0.0, 3.0):
                            seg.append(Pos(sx * (w2 / 2 - 1.5), sy, 1.32)
                                       * Box(0.55, 1.7, 0.28))
                    parts.append(("strap_%s_seg_%d" % (tag, i + 1), "strap",
                                  Pos(0, cy, cz) * rot * Compound(children=[seg[0]])))
                    parts.append(("stitching_%s_seg_%d" % (tag, i + 1), "stitch",
                                  Pos(0, cy, cz) * rot * Compound(children=seg[1:])))
                    if sign < 0 and i >= 1:  # adjustment holes, bottom strap
                        parts.append(("strap_hole_%d" % i, "chapter",
                                      Pos(0, cy, cz) * rot * cyl(0.85, 0.9, 1.45)))
                else:
                    grooves = [Pos(0, sy, 1.28) * Box(w2 * 0.8, 0.8, 0.3)
                               for sy in (-2.6, 0.0, 2.6)]
                    parts.append(("strap_%s_seg_%d" % (tag, i + 1), "strap",
                                  Pos(0, cy, cz) * rot * Compound(children=seg)))
                    parts.append(("strap_grooves_%s_seg_%d" % (tag, i + 1), "chapter",
                                  Pos(0, cy, cz) * rot * Compound(children=grooves)))
    return parts


# ---- Rendering (same painter approach as watch_model.py) --------------------
VIEWS = {
    "front": ((0, 0, 1), (0, 1, 0), False),
    "rear": ((0, 0, -1), (0, 1, 0), False),
    "right": ((1, 0, 0), (0, 0, 1), False),
    "three_quarter": ((0.72, -0.82, 1.18), (0, 1, 0), True),
}


def render(parts, palette, title, view, path):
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

    faces, colors, edges, depths = [], [], [], []
    crystal_faces = []
    for name, role, part in parts:
        if role == "movement" or name == "crystal":
            continue
        verts, tris = part.tessellate(0.06, 0.16)
        verts = np.array([[p.X, p.Y, p.Z] for p in verts])
        tris = np.array(tris)
        tri_v = verts[tris]
        normals = np.cross(tri_v[:, 1] - tri_v[:, 0], tri_v[:, 2] - tri_v[:, 0])
        norms = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = normals / np.where(norms == 0, 1, norms)
        shade = 0.52 + 0.48 * np.clip(normals @ light, 0, 1)
        base = np.array(palette[role])
        proj = np.stack([tri_v @ u, tri_v @ v], axis=-1)
        depth = tri_v.mean(axis=1) @ d
        if perspective:
            proj = proj * (190.0 / (190.0 - depth))[:, None, None]
        for j in range(len(tris)):
            if normals[j] @ d <= 0.02:
                continue
            if role == "crystal":
                if normals[j] @ d > 0.45:
                    crystal_faces.append((proj[j], tuple(base * shade[j]), depth[j]))
                continue
            faces.append(proj[j]); colors.append(tuple(base * shade[j]))
            depths.append(depth[j])
            if role == "markers":
                edges.append(palette.get("marker_edge", tuple(base)))
            else:
                edges.append(tuple(base * shade[j] * 0.72))
    order = np.argsort(depths)
    fig, ax = plt.subplots(figsize=(8, 8), dpi=200)
    fig.patch.set_facecolor("#15181d")
    ax.set_facecolor("#15181d")
    ax.add_collection(PolyCollection(
        [faces[i] for i in order], facecolors=[colors[i] for i in order],
        edgecolors=[edges[i] for i in order], linewidths=0.12))
    if crystal_faces and view in ("front", "three_quarter"):
        cf = sorted(crystal_faces, key=lambda t: t[2])
        ax.add_collection(PolyCollection(
            [c[0] for c in cf], facecolors=[c[1] + (0.10,) for c in cf],
            edgecolors=[c[1] + (0.55,) for c in cf], linewidths=0.7))
    allpts = np.concatenate(faces)
    pad = 4
    ax.set_xlim(allpts[:, 0].min() - pad, allpts[:, 0].max() + pad)
    ax.set_ylim(allpts[:, 1].min() - pad, allpts[:, 1].max() + pad)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("%s | %s" % (title, view.replace("_", " ")),
                 color="#e8e8e8", fontsize=11, pad=12)
    fig.tight_layout()
    fig.savefig(path, facecolor=fig.get_facecolor())
    plt.close(fig)


def export_step_piece(parts, palette, path, label):
    children = []
    for name, role, part in parts:
        part.label = name
        part.color = Color(*(MOVEMENT if role == "movement" else palette[role]))
        children.append(part)
    assembly = Compound(children=children)
    assembly.label = label
    export_step(assembly, path)
    bb = assembly.bounding_box()
    return len(assembly.solids()), (bb.max.X - bb.min.X, bb.max.Y - bb.min.Y,
                                     bb.max.Z - bb.min.Z)


# ---- Boards -----------------------------------------------------------------
BG = (21, 24, 29)
PANEL = (30, 34, 41)
INK = (232, 232, 232)
MUTED = (168, 175, 186)
ACCENT = (120, 170, 255)


def load_trim(path, title_crop=115):
    from PIL import Image
    img = Image.open(path).convert("RGB")
    img = img.crop((0, title_crop, img.width, img.height))
    gray = np.asarray(img).astype(int).sum(axis=2)
    mask = gray > 82  # above background #15181d (sum 72); keeps dark straps
    # Drop a baked-in render title: a short content segment separated by a
    # gap from the watch body (side views centre the title mid-image).
    rows = np.where(mask.any(axis=1))[0]
    if len(rows):
        segs, start, prev = [], rows[0], rows[0]
        for r in rows[1:]:
            if r - prev > 25:
                segs.append((start, prev)); start = r
            prev = r
        segs.append((start, prev))
        if len(segs) > 1 and segs[0][1] - segs[0][0] < 60:
            mask[:segs[1][0]] = False
    ys, xs = np.where(mask)
    if len(xs):
        m = 18
        box = (max(0, xs.min() - m), max(0, ys.min() - m),
               min(img.width, xs.max() + m), min(img.height, ys.max() + m))
        img = img.crop(box)
    return img


def fit(img, w, h):
    from PIL import Image
    scale = min(w / img.width, h / img.height)
    return img.resize((max(1, int(img.width * scale)),
                       max(1, int(img.height * scale))), Image.LANCZOS)


def draw_wrapped(draw, text, xy, font, fill, width_px, line_gap=8):
    # wrap by pixel width
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width_px or not cur:
            cur = trial
        else:
            lines.append(cur); cur = word
    if cur:
        lines.append(cur)
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + line_gap
    return y


def build_boards(piece_assets):
    from PIL import Image, ImageDraw, ImageFont
    f_title = ImageFont.truetype(FONT_SANS_B, 74)
    f_sub = ImageFont.truetype(FONT_SANS, 34)
    f_name = ImageFont.truetype(FONT_SANS_B, 40)
    f_feat = ImageFont.truetype(FONT_SANS, 30)
    f_note = ImageFont.truetype(FONT_SANS, 36)
    f_dims = ImageFont.truetype(FONT_SANS, 32)
    boards = []

    # Overview: 4 + 3 grid
    W, H = 3200, 2350
    board = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(board)
    dr.text((90, 55), "WATCH DESIGN PORTFOLIO", font=f_title, fill=INK)
    dr.text((92, 150), "Daniel Fowler - concepts for Architecture Beyond Earth "
                       "(working titles; renders from editable CAD models)",
            font=f_sub, fill=MUTED)
    cols, cell_w, cell_h = 4, 760, 1010
    x0, y0 = 70, 235
    for idx, (cfg, assets) in enumerate(piece_assets):
        cx = x0 + (idx % cols) * (cell_w + 18)
        cy = y0 + (idx // cols) * (cell_h + 18)
        dr.rounded_rectangle([cx, cy, cx + cell_w, cy + cell_h], 26, fill=PANEL)
        img = fit(load_trim(assets["front"]), cell_w - 60, cell_h - 210)
        board.paste(img, (cx + (cell_w - img.width) // 2, cy + 25))
        dr.text((cx + 32, cy + cell_h - 168),
                "%d. %s" % (cfg["num"], cfg["name"]), font=f_name, fill=INK)
        draw_wrapped(dr, cfg["feature"], (cx + 32, cy + cell_h - 108),
                     f_feat, MUTED, cell_w - 64, line_gap=4)
    path = os.path.join(HERE, "boards", "board00_overview.png")
    board.save(path)
    boards.append(path)

    # One board per piece
    for cfg, assets in piece_assets:
        W, H = 3200, 2150
        board = Image.new("RGB", (W, H), BG)
        dr = ImageDraw.Draw(board)
        dr.text((90, 50), "%d. %s" % (cfg["num"], cfg["name"]),
                font=f_title, fill=INK)
        dr.text((92, 148), cfg["dims"], font=f_dims, fill=ACCENT)
        panels = [("front", 70, 230, 980, 1420),
                  ("three_quarter", 1090, 230, 1010, 1420),
                  ("side", 2140, 230, 990, 1420)]
        labels = {"front": "Front", "three_quarter": "Three-quarter",
                  "side": assets.get("side_label", "Side")}
        for key, px, py, pw, ph in panels:
            dr.rounded_rectangle([px, py, px + pw, py + ph], 26, fill=PANEL)
            img = fit(load_trim(assets[key]), pw - 50, ph - 110)
            board.paste(img, (px + (pw - img.width) // 2,
                              py + 10 + (ph - 110 - img.height) // 2))
            dr.text((px + 30, py + ph - 68), labels[key], font=f_feat, fill=MUTED)
        draw_wrapped(dr, cfg["note"], (92, 1710), f_note, INK, W - 184, line_gap=10)
        dr.text((92, H - 62), "Working title - Daniel to approve/change. "
                              "Render from editable CAD model.",
                font=f_feat, fill=MUTED)
        path = os.path.join(HERE, "boards", "board%02d_%s.png" % (cfg["num"], cfg["slug"]))
        board.save(path)
        boards.append(path)
    return boards


def build_intro():
    from PIL import Image, ImageDraw, ImageFont
    W, H = 3200, 2150
    img = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(img)
    f_title = ImageFont.truetype(FONT_SANS_B, 92)
    f_h = ImageFont.truetype(FONT_SANS_B, 44)
    f_body = ImageFont.truetype(FONT_SANS, 40)
    dr.text((140, 130), "Watch Design Portfolio", font=f_title, fill=INK)
    dr.text((142, 260), "Daniel Fowler - for denisr3, Architecture Beyond Earth",
            font=f_h, fill=ACCENT)
    paras = [
        "Seven concepts exploring one architectural identity from different "
        "directions: terraced and faceted cases, a brief-compliant diver, a "
        "minimal screwless-bezel design, a cushion open-heart on leather, and "
        "a blackened monolith. Each piece varies case architecture, screw "
        "system, markers, crown and strap - not only colour.",
        "Disclosure: the concepts and design decisions are mine. I used an AI "
        "assistant (Muse) to help with planning, checking against the brief, "
        "CAD modelling support and scripting. Every presentation image in "
        "this portfolio is rendered directly from my own editable 3D model; "
        "no AI-generated images are submitted as design presentations.",
        "Editable STEP source files for every piece are included in the "
        "accompanying zip and available on request. Movements are modelled "
        "at true La Joux-Perret G101 size (26 mm casing x 4.45 mm); 300 m "
        "water resistance is a target for the engineering stage, not a "
        "tested claim.",
        "I am interested in continuing to the subsequent paid CAD development "
        "stage - editable modelling and preparation for prototyping / 3D "
        "printing - and in long-term collaboration on future models.",
        "Working titles throughout; happy to rename, revise, or develop any "
        "single direction further.",
    ]
    y = 420
    for para in paras:
        y = draw_wrapped(dr, para, (142, y), f_body, INK, W - 284, line_gap=12)
        y += 42
    path = os.path.join(HERE, "boards", "board_intro.png")
    img.save(path)
    return path


def main():
    total = 8
    for sub in ("boards", "cad", "renders", "texts"):
        os.makedirs(os.path.join(HERE, sub), exist_ok=True)
    piece_assets = []

    checkpoint(1, total, "Reusing existing HALO TERRACE pieces 1 and 3")
    for cfg in PIECES:
        if "existing" not in cfg:
            continue
        vdir, base = cfg["existing"]
        rdir = os.path.join(HERE, "renders", cfg["slug"])
        os.makedirs(rdir, exist_ok=True)
        assets = {}
        for view, key in (("front", "front"), ("three_quarter", "three_quarter"),
                          ("right", "side")):
            src = os.path.join(ROOT, vdir, "renders", view + ".png")
            dst = os.path.join(rdir, view + ".png")
            shutil.copyfile(src, dst)
            assets[key] = dst
        assets["side_label"] = "Side (flush button)"
        step_dst = os.path.join(HERE, "cad", cfg["slug"] + ".step")
        shutil.copyfile(os.path.join(ROOT, vdir, base + ".step"), step_dst)
        assets["step"] = step_dst
        piece_assets.append((cfg, assets))
        print("    piece %d %s reused" % (cfg["num"], cfg["name"]))

    checkpoint(2, total, "Building parameterized variation pieces")
    for cfg in PIECES:
        if "existing" in cfg:
            continue
        parts = build_piece(cfg)
        screws = [p for p in parts if p[0].startswith(("screw_", "caseback_screw_"))
                  and p[0].endswith("_head")]
        expected = cfg["screw_count"] if cfg["screw_count"] else 6
        assert len(screws) == expected, (cfg["slug"], len(screws))
        step_path = os.path.join(HERE, "cad", cfg["slug"] + ".step")
        solids, bbox = export_step_piece(parts, cfg["palette"], step_path, cfg["slug"])
        print("    piece %d %s: %d screws, %d solids, bbox %.1f x %.1f x %.1f mm"
              % (cfg["num"], cfg["name"], len(screws), solids, *bbox), flush=True)
        rdir = os.path.join(HERE, "renders", cfg["slug"])
        os.makedirs(rdir, exist_ok=True)
        assets = {"step": step_path}
        views = [("front", "front"), ("three_quarter", "three_quarter"),
                 ("right", "side")]
        if cfg["screw_style"] == "caseback":
            views.append(("rear", "rear"))
        for view, key in views:
            path = os.path.join(rdir, view + ".png")
            render(parts, cfg["palette"], cfg["name"].title(), view, path)
            assets[key] = path
            print("    rendered %s/%s.png" % (cfg["slug"], view), flush=True)
        assets["side_label"] = "Side"
        piece_assets.append((cfg, assets))

    piece_assets.sort(key=lambda item: item[0]["num"])

    checkpoint(3, total, "Verifying STEP files re-import")
    for cfg, assets in piece_assets:
        model = import_step(assets["step"])
        bb = model.bounding_box()
        print("    %s: %d solids, bbox %.1f x %.1f x %.1f mm"
              % (cfg["slug"], len(model.solids()), bb.max.X - bb.min.X,
                 bb.max.Y - bb.min.Y, bb.max.Z - bb.min.Z), flush=True)

    checkpoint(4, total, "Building overview + per-piece boards")
    boards = build_boards(piece_assets)

    checkpoint(5, total, "Building intro page and portfolio PDF")
    intro = build_intro()
    from PIL import Image
    pages = [Image.open(intro).convert("RGB")]
    pages += [Image.open(p).convert("RGB") for p in boards]
    pdf_path = os.path.join(HERE, "watch_design_portfolio.pdf")
    pages[0].save(pdf_path, "PDF", save_all=True, append_images=pages[1:],
                  resolution=200.0)
    print("    PDF: %s (%d pages, %.1f MB)"
          % (pdf_path, len(pages), os.path.getsize(pdf_path) / 1e6))

    checkpoint(6, total, "Writing notes text")
    lines = ["WATCH DESIGN PORTFOLIO - Daniel Fowler",
             "For denisr3, Cad Crowd Architecture Beyond Earth. Working titles.",
             "Concepts/design decisions: Daniel. AI-assisted CAD/scripting "
             "disclosed; renders from editable models; STEP files included.",
             ""]
    for cfg, assets in piece_assets:
        lines += ["%d. %s" % (cfg["num"], cfg["name"]),
                  "Dimensions: " + cfg["dims"],
                  "Features: " + cfg["feature"],
                  textwrap.fill(cfg["note"], 96), ""]
    notes_path = os.path.join(HERE, "texts", "portfolio_notes.txt")
    with open(notes_path, "w") as fh:
        fh.write("\n".join(lines))

    checkpoint(7, total, "Zipping portfolio")
    zip_path = os.path.join(HERE, "watch_design_portfolio.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(pdf_path, "watch_design_portfolio.pdf")
        zf.write(notes_path, "texts/portfolio_notes.txt")
        zf.write(intro, "boards/board_intro.png")
        for p in boards:
            zf.write(p, "boards/" + os.path.basename(p))
        for cfg, assets in piece_assets:
            zf.write(assets["step"], "cad/" + os.path.basename(assets["step"]))
            rdir = os.path.join(HERE, "renders", cfg["slug"])
            for fn in sorted(os.listdir(rdir)):
                zf.write(os.path.join(rdir, fn), "renders/%s/%s" % (cfg["slug"], fn))
        zf.write(os.path.abspath(__file__), "portfolio_build.py")
    with zipfile.ZipFile(zip_path) as zf:
        bad = zf.testzip()
        names = zf.namelist()
    assert bad is None, bad
    print("    zip: %s (%d files, %.1f MB, integrity OK)"
          % (zip_path, len(names), os.path.getsize(zip_path) / 1e6))

    checkpoint(8, total, "Portfolio complete")


if __name__ == "__main__":
    main()

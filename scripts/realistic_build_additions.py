# Chromium link-band variants (pieces 06, 07) + special edition piece 08.
# Reuses Daniel's parameterized portfolio builder; exports real STEP geometry.
# No triple quotes. Python 3.12.
import copy
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PORTFOLIO = os.path.dirname(HERE)
sys.path.insert(0, PORTFOLIO)
import portfolio_build as pb

T0 = time.time()
CAD = os.path.join(PORTFOLIO, "cad")

CHROMIUM = (0.87, 0.89, 0.92)        # bright chromium-steel link finish
CHROMIUM_DARK = (0.62, 0.65, 0.69)
ALLOY_BRIGHT = (0.90, 0.91, 0.93)    # polished clear-anodized 6061-T6
ALLOY_MID = (0.78, 0.80, 0.83)
WHITE_DIAL = (0.97, 0.96, 0.93)
GRAPHITE = (0.16, 0.17, 0.19)


def checkpoint(n, total, msg):
    print("[%d/%d] %s  (%.1fs)" % (n, total, msg, time.time() - T0), flush=True)


def cfg_for(slug):
    for c in pb.PIECES:
        if c["slug"] == slug:
            return copy.deepcopy(c)
    raise KeyError(slug)


jobs = []

# 06 cushion + chromium link band (alternate to leather)
c = cfg_for("06_cushion_openheart_44")
c["slug"] = "06_cushion_openheart_44_chromium_band"
c["strap_style"] = "solid_bracelet"
c["palette"]["strap"] = CHROMIUM
jobs.append((c, "CUSHION OPEN-HEART 44 - CHROMIUM LINK BAND"))

# 07 eclipse + chromium link band (alternate to rubber; bright band vs black case)
c = cfg_for("07_eclipse_monolith_46")
c["slug"] = "07_eclipse_monolith_46_chromium_band"
c["strap_style"] = "solid_bracelet"
c["palette"]["strap"] = CHROMIUM
jobs.append((c, "ECLIPSE MONOLITH 46 - CHROMIUM LINK BAND"))

# 08 special edition: polished clear-anodized 6061-T6, non-coloured, shiny.
# Brief-compliant diver architecture (6 hex screws) so the edition is enterable.
c = cfg_for("02_meridian_diver_45")
c.update(num=8, slug="08_lumen_alloy_45_special_edition",
         name="LUMEN ALLOY 45 - SPECIAL EDITION")
c["palette"] = dict(
    case=ALLOY_BRIGHT, bezel=ALLOY_BRIGHT, strap=ALLOY_BRIGHT,
    stitch=pb.STITCH, dial=WHITE_DIAL, markers=ALLOY_MID,
    marker_edge=pb.LUME, hands=GRAPHITE, ticks=GRAPHITE,
    screw_head=ALLOY_BRIGHT, screw_recess=CHROMIUM_DARK, crown=ALLOY_BRIGHT,
    chapter=ALLOY_MID, crystal=pb.CRYSTAL, halo=ALLOY_BRIGHT,
    mirror=ALLOY_BRIGHT, movement_plate=pb.GOLD, jewel=pb.RUBY)
jobs.append((c, "LUMEN ALLOY 45 SPECIAL EDITION - POLISHED CLEAR-ANODIZED 6061-T6"))

for i, (cfg, label) in enumerate(jobs, 1):
    checkpoint(i, len(jobs), "building " + cfg["slug"])
    parts = pb.build_piece(cfg)
    path = os.path.join(CAD, cfg["slug"] + ".step")
    solids, dims = pb.export_step_piece(parts, cfg["palette"], path, label)
    print("   %s solids=%d dims=%.1f x %.1f x %.1f mm" %
          (path, solids, dims[0], dims[1], dims[2]), flush=True)
checkpoint(len(jobs), len(jobs), "additions built")

# Collection overview board + chromium-band board from realistic renders.
# No triple quotes. Python 3.12.
import os
import time

from PIL import Image, ImageDraw, ImageFont

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.join(HERE, "renders")
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BG = (24, 26, 30)
INK = (238, 238, 238)
MUTED = (170, 178, 190)

PIECES = [
    ("01_halo_terrace_45", "1  HALO TERRACE 45"),
    ("02_meridian_diver_45", "2  MERIDIAN DIVER 45"),
    ("03_halo_terrace_emerald", "3  HALO TERRACE - EMERALD"),
    ("04_dodeca_prism_44", "4  DODECA PRISM 44"),
    ("05_strata_minimal_44", "5  STRATA MINIMAL 44"),
    ("06_cushion_openheart_44", "6  CUSHION OPEN-HEART 44"),
    ("07_eclipse_monolith_46", "7  ECLIPSE MONOLITH 46"),
    ("08_lumen_alloy_45_special_edition", "8  LUMEN ALLOY 45 - SPECIAL EDITION"),
]
CHROMIUM = [
    ("06_cushion_openheart_44_chromium_band", "6  CUSHION OPEN-HEART 44 - CHROMIUM LINK BAND"),
    ("07_eclipse_monolith_46_chromium_band", "7  ECLIPSE MONOLITH 46 - CHROMIUM LINK BAND"),
    ("08_lumen_alloy_45_special_edition", "8  LUMEN ALLOY 45 - POLISHED ANODIZED LINK BAND"),
]


def checkpoint(n, total, msg):
    print("[%d/%d] %s  (%.1fs)" % (n, total, msg, time.time() - T0), flush=True)


def board(items, cols, title, subtitle, out_name, cell=780):
    rows = (len(items) + cols - 1) // cols
    label_h = 64
    head_h = 190
    W = cols * cell + (cols + 1) * 28
    H = head_h + rows * (cell + label_h) + 90
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((48, 42), title, font=ImageFont.truetype(FONT_B, 62), fill=INK)
    d.text((48, 122), subtitle, font=ImageFont.truetype(FONT, 34), fill=MUTED)
    for idx, (slug, name) in enumerate(items):
        r, c = divmod(idx, cols)
        x = 28 + c * (cell + 28)
        y = head_h + r * (cell + label_h)
        path = os.path.join(RENDERS, slug + "_hero.png")
        shot = Image.open(path).convert("RGB")
        shot.thumbnail((cell, cell))
        img.paste(shot, (x + (cell - shot.width) // 2, y))
        d.text((x + 6, y + cell + 12), name,
               font=ImageFont.truetype(FONT_B, 30), fill=INK)
    d.text((48, H - 62),
           "Renders from editable STEP models (Blender Eevee). Concepts: Daniel Fowler. "
           "AI-assisted CAD/scripting disclosed.",
           font=ImageFont.truetype(FONT, 28), fill=MUTED)
    out = os.path.join(HERE, out_name)
    img.save(out)
    print("wrote", out, img.size, flush=True)
    return out


checkpoint(1, 2, "collection overview board")
board(PIECES, 4, "ARCHITECTURE BEYOND EARTH - COLLECTION",
      "Eight mechanical watch concepts by Daniel Fowler - realistic renders from editable models",
      "collection_overview_board.png")
checkpoint(2, 2, "chromium band board")
board(CHROMIUM, 3, "CHROMIUM LINK BANDS + SPECIAL EDITION",
      "Metal-link band variations in chromium-steel and polished anodized alloy finishes",
      "chromium_band_board.png")

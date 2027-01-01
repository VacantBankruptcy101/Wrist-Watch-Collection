#!/usr/bin/env python3
# Build Cad Crowd presentation boards from existing model renders only.
# Checkpoint prints per Daniel preference. No triple-quoted strings.
import os
from PIL import Image, ImageDraw, ImageFont, ImageChops

BASE = os.path.expanduser("~/workspace/cad-crowd-watch")
OUT = os.path.join(BASE, "entry-packet", "boards")
A = os.path.join(BASE, "variant_a_compliant", "renders")
B = os.path.join(BASE, "variant_b_emerald_neon", "renders")
BG = (16, 19, 24)
PANEL = (24, 28, 36)
INK = (238, 240, 244)
MUTED = (170, 178, 190)
ACCENT = (120, 180, 255)
ACCENT_B = (120, 255, 170)
NAME = "HALO TERRACE 45"
NAME_NOTE = "Working title - Daniel to approve or change"

def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + name, size)

def load_trim(path, crop_box=None):
    im = Image.open(path).convert("RGB")
    # remove baked-in render title: first bright row-group, separated from content
    import numpy as np
    gray = np.array(im.convert("L"))
    rows = np.where((gray > 150).sum(axis=1) > 5)[0]
    groups = []
    for r in rows:
        if groups and r - groups[-1][-1] <= 3:
            groups[-1].append(r)
        else:
            groups.append([r])
    if len(groups) >= 2 and groups[0][-1] - groups[0][0] < 50 and groups[1][0] - groups[0][-1] > 40:
        im = im.crop((0, int(groups[0][-1]) + 10, im.width, im.height))
    if crop_box:
        w, h = im.size
        im = im.crop((int(crop_box[0]*w), int(crop_box[1]*h),
                      int(crop_box[2]*w), int(crop_box[3]*h)))
    # trim near-background margins
    bg = Image.new("RGB", im.size, im.getpixel((2, 2)))
    diff = ImageChops.difference(im, bg).convert("L").point(lambda p: 255 if p > 14 else 0)
    box = diff.getbbox()
    if box:
        pad = 24
        box = (max(0, box[0]-pad), max(0, box[1]-pad),
               min(im.width, box[2]+pad), min(im.height, box[3]+pad))
        im = im.crop(box)
    return im

def fit(im, w, h):
    scale = min(w / im.width, h / im.height)
    return im.resize((max(1, int(im.width*scale)), max(1, int(im.height*scale))), Image.LANCZOS)

def board(w, h, title, subtitle, accent=ACCENT):
    im = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 10), fill=accent)
    d.text((80, 56), title, font=font(72, True), fill=INK)
    d.text((82, 150), subtitle, font=font(38), fill=MUTED)
    return im, d

def cell(board_im, d, img, label, x, y, w, h, accent=ACCENT):
    d.rounded_rectangle((x, y, x+w, y+h), radius=28, fill=PANEL, outline=(52, 60, 74), width=2)
    fitted = fit(img, w-56, h-130)
    board_im.paste(fitted, (x + (w-fitted.width)//2, y + 28 + (h-130-fitted.height)//2))
    tw = d.textlength(label, font=font(36, True))
    d.text((x + (w-tw)//2, y + h - 78), label, font=font(36, True), fill=accent)

def footer(d, w, h, text):
    d.text((80, h-72), text, font=font(30), fill=MUTED)

def save(im, name):
    path = os.path.join(OUT, name)
    im.save(path, optimize=True)
    print("CHECKPOINT saved", name, im.size, os.path.getsize(path), "bytes")
    return path

print("CHECKPOINT 1/4 Board 1 Variant A hero")
im, d = board(3200, 2150, NAME + "  -  Variant A, Sapphire Blue",
              "Terraced 45 mm case  |  12 faceted Torx screws  |  crystal prism + halo inner bezel  |  retractable flush button")
items = [(os.path.join(A, "front.png"), "FRONT - BUTTON FLUSH"),
         (os.path.join(A, "three_quarter.png"), "THREE-QUARTER"),
         (os.path.join(A, "extended_three_quarter_closeup.png"), "BUTTON CLICKED OUT")]
for i, (p, label) in enumerate(items):
    cell(im, d, load_trim(p), label, 80 + i*1040, 250, 960, 1620)
footer(d, 3200, 2150, NAME_NOTE + "   |   All views rendered from the editable 3D model   |   45.0 mm case, ~15 mm thick, G101 movement")
save(im, "board1_variant_a_hero.png")

print("CHECKPOINT 2/4 Board 2 Variant A orthographic views")
im, d = board(3200, 2500, NAME + "  -  Variant A, Orthographic Views",
              "Consistent geometry across all views - one editable model, button flush")
views = [("front.png", "FRONT"), ("rear.png", "REAR"), ("left.png", "LEFT SIDE"),
         ("right.png", "RIGHT SIDE"), ("top.png", "TOP"), ("bottom.png", "BOTTOM")]
for i, (f, label) in enumerate(views):
    x = 80 + (i % 3) * 1040
    y = 250 + (i // 3) * 1020
    cell(im, d, load_trim(os.path.join(A, f)), label, x, y, 960, 940)
footer(d, 3200, 2500, NAME_NOTE + "   |   Stepped-link bracelet shown conceptually, integrated into lowest terrace")
save(im, "board2_variant_a_views.png")

print("CHECKPOINT 3/4 Board 3 Variant B hero and views")
im, d = board(3200, 2500, NAME + "  -  Variant B, Emerald / Neon",
              "Same geometry as Variant A - emerald faceted screws, neon Roman numerals, chartreuse halo",
              accent=ACCENT_B)
views = [("front.png", "FRONT"), ("three_quarter.png", "THREE-QUARTER"),
         ("extended_three_quarter_closeup.png", "BUTTON CLICKED OUT"),
         ("rear.png", "REAR"), ("right.png", "RIGHT SIDE - FLUSH"), ("top.png", "TOP")]
for i, (f, label) in enumerate(views):
    x = 80 + (i % 3) * 1040
    y = 250 + (i // 3) * 1020
    cell(im, d, load_trim(os.path.join(B, f)), label, x, y, 960, 940, accent=ACCENT_B)
footer(d, 3200, 2500, NAME_NOTE + "   |   Variant B is an alternate colorway - see entry text for brief deviations")
save(im, "board3_variant_b_hero_views.png")

print("CHECKPOINT 4/4 Board 4 mechanism detail")
im, d = board(3200, 2150, NAME + "  -  Mechanism Detail",
              "Retractable flush adjustment button  |  inner crystal prism  |  mirrored halo inner bezel")
cell(im, d, load_trim(os.path.join(A, "right.png"), crop_box=(0.28, 0.02, 0.72, 0.30)),
     "FLUSH - SEALED AGAINST CASE", 80, 250, 720, 1620)
cell(im, d, load_trim(os.path.join(B, "extended_three_quarter_closeup.png")),
     "CLICKED OUT - VARIANT B", 850, 250, 720, 1620, accent=ACCENT_B)
cell(im, d, load_trim(os.path.join(A, "extended_three_quarter_closeup.png")),
     "KNURLED GRIP + INTERLOCK", 1620, 250, 720, 1620)
# dial crop for prism/halo detail: center region of front render
cell(im, d, load_trim(os.path.join(A, "front.png"), crop_box=(0.24, 0.22, 0.76, 0.78)),
     "PRISM + HALO DIAL DETAIL", 2390, 250, 730, 1620)
footer(d, 3200, 2150, "Press to click out, twist to wind/adjust, press to lock flush   |   Mechanism conceptual - spring, detent, seals in later engineering stage")
save(im, "board4_mechanism_detail.png")
print("CHECKPOINT done - 4 boards")

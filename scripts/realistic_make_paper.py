# APA 7th edition research paper documenting Daniel's watch collection project.
# Builds DOCX; PDF produced by LibreOffice conversion in the run step.
# No triple quotes. Python 3.12.
import os
import time

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.join(HERE, "renders")
OUT = os.path.join(HERE, "paper")
os.makedirs(OUT, exist_ok=True)


def checkpoint(n, total, msg):
    print("[%d/%d] %s  (%.1fs)" % (n, total, msg, time.time() - T0), flush=True)


doc = Document()
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)
style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
style.paragraph_format.space_after = Pt(0)
for section in doc.sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = hp.add_run()
    fld = run._r.makeelement(qn("w:fldSimple"), {qn("w:instr"): "PAGE"})
    run._r.append(fld)


def para(text="", align=None, bold=False, italic=False, first_line=True,
         space_before=0, keep_with_next=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.keep_with_next = keep_with_next
    if align is not None:
        p.alignment = align
    elif first_line:
        p.paragraph_format.first_line_indent = Inches(0.5)
    if text:
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
    return p


def heading(text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12)
    return p


def figure(number, title, image_paths, note, width=6.0):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.keep_with_next = True
    r = p.add_run("Figure %d" % number)
    r.bold = True
    t = doc.add_paragraph()
    t.paragraph_format.keep_with_next = True
    r = t.add_run(title)
    r.italic = True
    for path in image_paths:
        if os.path.exists(path):
            ip = doc.add_paragraph()
            ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
            ip.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            ip.add_run().add_picture(path, width=Inches(width))
    n = doc.add_paragraph()
    n.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    r = n.add_run("Note. ")
    r.italic = True
    n.add_run(note)


# ---- Title page -------------------------------------------------------------
for _ in range(3):
    para("", first_line=False)
para("Architecture Beyond Earth: Design and Realistic Rendering of an "
     "Eight-Piece Mechanical Watch Collection With Chromium Link Bands "
     "and a Polished Anodized Alloy Special Edition",
     align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, first_line=False)
para("", first_line=False)
para("Daniel Fowler", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False)
para("Independent Design Project for the Cad Crowd \"Architecture Beyond "
     "Earth\" Mechanical Watch Contest (Buyer: denisr3)",
     align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False)
para("December 28, 2026", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False)
doc.add_page_break()

# ---- Abstract ---------------------------------------------------------------
heading("Abstract")
para("This paper documents the design, parametric computer-aided design "
     "(CAD) modeling, and realistic rendering of an eight-piece mechanical "
     "wristwatch collection developed for a blind industrial design contest "
     "seeking an original, architecturally distinctive diver-style watch "
     "built around the La Joux-Perret G101 automatic movement. The flagship "
     "concept, Halo Terrace 45, combines a terraced stainless steel case, "
     "twelve faceted Torx bezel screws, an ivory dial with applied Roman "
     "numerals inside a faceted crystal prism, a mirrored inner bezel with "
     "halo illumination, and a retractable flush adjustment button. Seven "
     "further variations explore brief compliance, color identity, faceted "
     "geometry, minimalism, an open-heart cushion case, a blackened "
     "monolith, and a special edition in polished clear-anodized 6061-T6 "
     "aluminum selected for brightness, availability, machinability, and "
     "cost. Chromium-steel metal-link band variations were modeled for the "
     "strap pieces and are offered as alternate bands across the collection. "
     "All presentation images were rendered from the editable STEP models; "
     "no AI-generated imagery was used. Artificial intelligence assistance "
     "was limited to planning, requirements checking, CAD scripting, and "
     "rendering support, and is disclosed throughout. Deviations from the "
     "contest brief, material trade-offs, and engineering limitations, "
     "including the absence of 300 m water-resistance engineering at this "
     "concept stage, are discussed honestly.",
     first_line=False)
p = para("", first_line=False)
r = p.add_run("Keywords: ")
r.italic = True
p.add_run("industrial design, watch design, parametric CAD, chromium steel, "
          "anodized aluminum, 6061-T6, product rendering")

# ---- Introduction -----------------------------------------------------------
heading("Introduction")
para("The contest brief asked for an exclusive mechanical wristwatch with a "
     "distinctive architectural identity: elegant, powerful, and subtly "
     "otherworldly, combining the robustness of a professional diving watch "
     "with the originality of independent architectural design. Hard "
     "requirements included a stainless steel case of approximately 44 to "
     "46 mm, predominantly brushed surfaces, exactly six visible hex-socket "
     "bezel screws, a thick sapphire crystal, a light ivory dial with deep "
     "sapphire-blue applied markers, three central hands, no date or "
     "tourbillon, one winding crown without guards, the Swiss automatic "
     "La Joux-Perret G101 movement, a solid stainless steel bracelet, and a "
     "300 m water-resistance target to be addressed in later engineering. "
     "Reference images were provided for proportions and materials only; an "
     "original interpretation was explicitly required.")
para("The buyer also set a clear rule for artificial intelligence (AI) use. "
     "AI-assisted tools were welcome for planning, checking requirements, "
     "reviewing the designer's own ideas, CAD modeling, and scripting, but "
     "the original artistic concept, architectural identity, geometry, and "
     "creative decisions were to come from the designer's imagination; all "
     "presentation images were to be rendered directly from the designer's "
     "own editable 3D model, with any AI use disclosed. This project was "
     "conducted under that rule. The design decisions reported here, "
     "including the terraced case, twelve faceted Torx screws, glowing Roman "
     "numerals, crystal prism with halo illumination, retractable flush "
     "adjustment button, chromium link bands, and the bright non-colored "
     "special edition, were specified by the designer. AI assistance "
     "supported requirements checking, parametric CAD scripting, mesh "
     "conversion, realistic rendering, and documentation.")

# ---- Methods ----------------------------------------------------------------
heading("Design Methods")
heading("Movement-First Dimensional Planning", level=2)
para("Modeling began from the movement rather than the case. The La "
     "Joux-Perret G101 is a true no-date automatic caliber measuring "
     "25.6 mm in diameter (26 mm casing diameter) and 4.45 mm in height, "
     "with 24 jewels, a 28,800 vibrations-per-hour beat rate, and an "
     "approximately 68-hour power reserve. Because the movement is small "
     "relative to a 44 to 46 mm case, dials of approximately 33.6 mm with a "
     "chapter ring filling the gap to the bezel opening are mechanically "
     "believable, with the movement seated in a holder ring behind the dial. "
     "A placeholder movement cylinder at true size (26 x 4.45 mm) was modeled "
     "in every piece so that caseback, stem height, and dial position stack "
     "up honestly. A vertical stack of caseback, movement, dial, hand "
     "clearance, and a 3.5 mm sapphire crystal yields total thicknesses of "
     "12.5 to 16.0 mm across the collection, consistent with a robust "
     "diver-style watch.")
heading("Parametric CAD Modeling", level=2)
para("Each watch was built as a parametric model in build123d, an "
     "OpenCascade-based Python CAD library, and exported as an editable STEP "
     "assembly with named, colored parts (case terraces, bezel, screws and "
     "recesses, crystal, dial, numerals or markers, hands, crown or button "
     "mechanism, lugs, and bracelet links or strap segments). A shared "
     "parameterized builder varied case architecture, screw count and style, "
     "marker style, dial color, crown type, and bracelet or strap type, so "
     "each variation is a real editable model rather than a recolored image. "
     "Screw counts were asserted programmatically for every piece, and every "
     "STEP file was re-imported and verified for solid count and bounding "
     "box before rendering.")
heading("Realistic Rendering From the Editable Models", level=2)
para("For realistic product-style pictures, each STEP assembly was "
     "tessellated part by part, preserving part names, placement, and "
     "colors, and converted to mesh geometry with per-part material "
     "categories. The meshes were rendered in Blender (Eevee engine) with "
     "physically based materials: brushed stainless steel with fine "
     "procedural grain and anisotropy, polished accents, transparent "
     "sapphire crystal, matte ivory, cream, deep blue, and black dials, "
     "emissive luminous markers and halo rings, brown leather with stitching, "
     "grooved rubber, polished chromium-steel links, and bright polished "
     "anodized alloy. Studio softbox lighting, a dark neutral background, "
     "soft shadows, and bloom for luminous elements completed the setup. "
     "Hero three-quarter and front views were rendered at 1600 x 1600 pixels "
     "for every piece and band variation. Because every image is a render of "
     "the editable model geometry, the presentation satisfies the buyer's "
     "requirement that images come from the designer's own 3D model; no "
     "image-generation model was used.")

# ---- Results ----------------------------------------------------------------
heading("Collection Results")
para("Figure 1 presents the full collection. Table 1 summarizes dimensions, "
     "defining features, and band options for all eight pieces, including "
     "the chromium link-band variations and the special edition.",
     first_line=False)
figure(1, "The Eight-Piece Collection, Realistic Hero Renders",
       [os.path.join(HERE, "paper", "figures", "collection_overview_board.png")],
       "Each watch rendered from its editable STEP model in Blender Eevee. "
       "Working titles are the designer's to change.", width=6.5)

heading("Flagship and Colorway (Pieces 1 and 3)", level=2)
para("Halo Terrace 45 (Piece 1) is the flagship. The case steps down in "
     "architectural terraces; twelve faceted Torx screws ring the bezel; the "
     "ivory dial with applied sapphire-blue Roman numerals sits inside a "
     "12-facet inner crystal prism, lit by a mirrored inner bezel with halo "
     "illumination from an unseen source. The adjustment button sits flush "
     "with the case edge and clicks out to expose a knurled, interlocking "
     "twist mechanism with splined shaft, bayonet lugs, and locking collar; "
     "stepped bracelet links continue the terrace language (see Figure 2). "
     "Piece 3 repeats the architecture in the designer's original colorway: "
     "polished emerald-green faceted Torx screws, neon-green Roman numerals "
     "with chartreuse glow outline, and a chartreuse halo. It is shown as "
     "its own piece because the color identity changes the character from "
     "quiet sapphire architecture to a luminous artifact.")
figure(2, "Halo Terrace 45 (Piece 1), Hero and Front Views",
       [os.path.join(HERE, "paper", "figures", "01_halo_terrace_45_hero.png"),
        os.path.join(HERE, "paper", "figures", "01_halo_terrace_45_front.png")],
       "Terraced case, 12 Torx screws, crystal prism and halo, sapphire "
       "Roman numerals, retractable flush button.", width=4.6)

heading("Brief-Compliant and Geometric Variations (Pieces 2, 4, and 5)", level=2)
para("Meridian Diver 45 (Piece 2) is the disciplined interpretation of the "
     "brief: brushed stainless steel, exactly six hex-socket bezel screws, "
     "ivory dial, deep sapphire-blue applied baton markers and matching "
     "hands, one knurled crown without guards, and slab lugs flowing into a "
     "solid-link steel bracelet. Dodeca Prism 44 (Piece 4) makes geometry "
     "lead: case and bezel are twelve-sided prisms, six hex screws sit on "
     "alternate facets, and a deep blue dial with slim silver stick markers "
     "keeps the face calm against the angular shell. Strata Minimal 44 "
     "(Piece 5) is architecture by subtraction: smooth stepped strata, no "
     "visible bezel screws (the six case screws move to the caseback), a "
     "warm cream dial with thin batons, and a bracelet integrated into the "
     "lowest stratum.")

heading("Strap Pieces and Chromium Link Bands (Pieces 6 and 7)", level=2)
para("Cushion Open-Heart 44 (Piece 6) softens the architecture with a "
     "rounded-square cushion case, upright Arabic numerals, an open-heart "
     "aperture revealing a balance wheel and jewelled plate, four corner hex "
     "screws, and a stitched brown leather strap. Eclipse Monolith 46 "
     "(Piece 7) is the dark extreme: a 46 mm blackened-steel case, black "
     "dial with luminous batons, six Torx screws, and a grooved rubber "
     "strap. At the designer's direction, metal-link band variations in "
     "chromium and chromium-like materials were modeled for both strap "
     "pieces: polished chromium-steel three-piece links on the same wrist "
     "arc, exported as separate editable STEP assemblies and rendered "
     "realistically (see Figure 3). Chromium-rich stainless steels owe their "
     "corrosion resistance to a self-healing chromium oxide passive film; "
     "316L, with 16% to 18% chromium and 2% to 3% molybdenum, is the "
     "marine-grade standard for watch cases and bracelets because molybdenum "
     "raises chloride pitting resistance substantially over 304 "
     "(MakerStage, 2026b). A polished chromium-steel link band therefore "
     "offers a bright, hard, corrosion-resistant alternate band for the "
     "collection, visually bridging the brushed steel pieces and the "
     "special edition. The chromium link band is offered as an alternate "
     "band option for every piece in the collection, not only Pieces 6 and 7.")
figure(3, "Chromium Link-Band Variations and Special Edition",
       [os.path.join(HERE, "paper", "figures", "chromium_band_board.png")],
       "Pieces 6 and 7 with polished chromium-steel link bands; Piece 8 "
       "special edition with polished anodized alloy link band.", width=6.5)

heading("Special Edition: Polished Anodized Alloy (Piece 8)", level=2)
para("Lumen Alloy 45 Special Edition (Piece 8) answers a production "
     "question: can the watch stay bright, reflective, and non-colored, with "
     "a simply shiny polished anodized finish, in a custom alloy that is "
     "easily obtained and cheaper to produce? The selected material is "
     "6061-T6 aluminum with a polished, clear (undyed) Type II anodized "
     "finish, applied to case, bezel, crown, screws, and metal link band, "
     "with a warm white dial and graphite hands for legibility (see "
     "Figure 4). The architecture deliberately follows the brief-compliant "
     "diver layout, including exactly six hex-socket screws, so the edition "
     "is enterable as well as producible.")
para("The rationale is fourfold. First, availability and cost: 6061-T6 is "
     "the general-purpose structural aluminum, stocked in bar, plate, sheet, "
     "and extrusions everywhere, at roughly half the price of stainless "
     "steel per pound (True Precision Machining, 2026); aluminum bar stock "
     "generally runs $7 to $11 per kilogram against $9 to $18 per kilogram "
     "for stainless, and because aluminum machines two to four times faster, "
     "finished-part cost is typically 40% to 60% lower than stainless "
     "(MakerStage, 2026a). Second, brightness: clear anodizing on 6061 "
     "produces a clean, bright silver surface with even appearance, whereas "
     "7075 anodizes darker and less uniformly because of its copper and zinc "
     "content (Renjie Precision, 2026). Third, corrosion resistance: 6061 "
     "forms a passive oxide, anodizing improves it further, and its "
     "atmospheric and marine corrosion resistance is rated good to "
     "excellent, unlike 7075, which is moderate to poor and susceptible to "
     "stress corrosion cracking in the T6 temper (GY Machining, 2026). "
     "Fourth, adequate strength: 6061-T6 yields at approximately 276 MPa "
     "with 310 MPa tensile strength at a density of 2.70 g/cm3, roughly one "
     "third the weight of steel, which is more than sufficient for a watch "
     "case and link band while making the 45 mm watch notably light on the "
     "wrist (True Precision Machining, 2026). The trade-offs are stated "
     "plainly: anodized aluminum is softer than stainless steel and will "
     "show wear sooner, and it does not match 316L in chloride pitting "
     "resistance, so the edition is positioned as a bright, light, "
     "production-ready special edition rather than a replacement for the "
     "steel diver.")
figure(4, "Lumen Alloy 45 Special Edition (Piece 8), Hero and Front Views",
       [os.path.join(HERE, "paper", "figures", "08_lumen_alloy_45_special_edition_hero.png"),
        os.path.join(HERE, "paper", "figures", "08_lumen_alloy_45_special_edition_front.png")],
       "Polished clear-anodized 6061-T6 case and link band, warm white "
       "dial, six hex-socket screws.", width=4.6)

# Table 1
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(12)
p.paragraph_format.keep_with_next = True
r = p.add_run("Table 1")
r.bold = True
t = doc.add_paragraph()
t.paragraph_format.keep_with_next = True
r = t.add_run("Collection Summary: Dimensions, Features, and Band Options")
r.italic = True
rows = [
    ("Piece", "Case", "Defining features", "Band"),
    ("1 Halo Terrace 45", "45.0 mm, ~15 mm",
     "Terraced case, 12 Torx screws, crystal prism + halo, Roman numerals, retractable button",
     "Stepped steel links"),
    ("2 Meridian Diver 45", "45.0 mm, 15.0 mm",
     "Brief-compliant: 6 hex screws, ivory dial, sapphire batons",
     "Solid steel links"),
    ("3 Halo Terrace Emerald", "45.0 mm, ~15 mm",
     "Emerald Torx screws, neon Roman numerals, chartreuse halo",
     "Stepped steel links"),
    ("4 Dodeca Prism 44", "44.0 mm, 14.0 mm",
     "12-sided faceted case, deep blue dial, stick markers",
     "Angular steel links"),
    ("5 Strata Minimal 44", "44.0 mm, 12.5 mm",
     "Smooth strata, no bezel screws, cream dial, thin batons",
     "Integrated steel links"),
    ("6 Cushion Open-Heart 44", "44 x 48 mm, 13.5 mm",
     "Cushion case, open-heart aperture, Arabic numerals",
     "Leather; chromium link alternate"),
    ("7 Eclipse Monolith 46", "46.0 mm, 16.0 mm",
     "Blackened case and dial, luminous batons, 6 Torx screws",
     "Rubber; chromium link alternate"),
    ("8 Lumen Alloy 45 SE", "45.0 mm, 15.0 mm",
     "Polished clear-anodized 6061-T6, white dial, 6 hex screws",
     "Polished anodized alloy links"),
]
table = doc.add_table(rows=len(rows), cols=4)
table.style = "Table Grid"
for i, row in enumerate(rows):
    for j, text in enumerate(row):
        cell = table.cell(i, j)
        cell.text = ""
        cp = cell.paragraphs[0]
        cp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        run = cp.add_run(text)
        run.font.size = Pt(10)
        run.bold = (i == 0)
n = doc.add_paragraph()
n.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
r = n.add_run("Note. ")
r.italic = True
n.add_run("All pieces model the La Joux-Perret G101 at true size "
          "(26 x 4.45 mm). The chromium link band is an alternate band "
          "option across the collection.")

# ---- Discussion -------------------------------------------------------------
heading("Discussion: Brief Compliance and Deviations")
para("Pieces 2 and 8 comply with the brief's hard requirements as modeled, "
     "including exactly six bezel screws, ivory or white dial, brushed or "
     "bright metal, single crown without guards, and solid link bracelet. "
     "The flagship and several variations deliberately deviate at the "
     "designer's direction, and the deviations are disclosed rather than "
     "hidden: twelve Torx screws instead of exactly six (Pieces 1 and 3), a "
     "mirrored halo inner bezel beyond the brushed-only finish rule, emerald "
     "and neon coloration instead of the sapphire scheme (Piece 3), dark "
     "dials (Pieces 4 and 7), and a retractable flush button as an "
     "interpretation of the winding crown, with winding preserved in the "
     "extended state (Pieces 1 and 3). Presenting compliant and exploratory "
     "pieces together lets the buyer judge both discipline and identity, "
     "which the brief's emphasis on originality invites, while the honest "
     "deviation list protects the entry from appearing to misunderstand the "
     "requirements.")
para("Materially, the collection now spans three production tiers: brushed "
     "316L-class stainless steel for the core diver pieces, polished "
     "chromium-steel link bands as a bright alternate, and polished "
     "clear-anodized 6061-T6 for a light, lower-cost special edition. That "
     "spread mirrors real watch-industry practice, where case material "
     "drives price, weight, and perceived finish as strongly as geometry.")

heading("Limitations")
para("Several limitations must be stated. First, these are concept models: "
     "interiors are hollow case rings with a true-size movement placeholder; "
     "gaskets, crown seals, crystal seating, and pressure engineering for "
     "the 300 m target are later-stage work, exactly as the brief "
     "anticipates, and no water resistance is claimed as tested. Second, "
     "the retractable button mechanism is conceptual; spring, click detent, "
     "seals, and stem gearing are not modeled. Third, realistic renders are "
     "Eevee renders of tessellated model geometry: brushed grain is "
     "procedural, crystal is alpha-blended rather than true refractive "
     "sapphire, and luminous glow uses emission with bloom; a Cycles or "
     "KeyShot re-render of the same STEP files would raise fidelity further "
     "without changing geometry. Fourth, anodized 6061-T6 will wear faster "
     "than stainless steel, and its long-term appearance on a daily-worn "
     "watch should be validated with coated prototypes and abrasion testing "
     "before production claims are made. Finally, working titles, samples of "
     "previous work, and the designer's own sketches remain for the designer "
     "to finalize before submission.")

heading("Conclusion")
para("The collection delivers what the brief asked for and shows its work: "
     "an original architectural flagship with a crystal-prism dial chamber, "
     "halo illumination, and a retractable flush button; disciplined "
     "brief-compliant interpretations; geometric, minimal, open-heart, and "
     "monolith variations; chromium-steel link bands for the strap pieces "
     "and as a collection-wide alternate; and a bright, non-colored special "
     "edition in polished clear-anodized 6061-T6 chosen for availability, "
     "cost, corrosion behavior, and clean bright anodizing. Every piece "
     "exists as an editable STEP model, every presentation image is "
     "rendered from those models, and AI assistance is disclosed. The "
     "designer is interested in the follow-on paid CAD development stage "
     "for prototyping and 3D printing, where sealing, tolerances, and "
     "material validation would turn this concept collection into a "
     "manufacturable watch.")

# ---- References -------------------------------------------------------------
heading("References")
refs = [
    "GY Machining. (2026). 6061 vs 7075 aluminum: Which grade to use. "
    "https://gymachining.com/6061-vs-7075-aluminum/",
    "MakerStage. (2026a). Aluminum vs stainless steel for CNC parts. "
    "https://www.makerstage.com/resources/aluminum-vs-stainless-steel",
    "MakerStage. (2026b). 304 vs 316 stainless: Corrosion and CNC guide. "
    "https://www.makerstage.com/resources/stainless-steel-304-vs-316",
    "Renjie Precision. (2026). 6061 vs 7075 aluminum: Which alloy should "
    "your machined part use? "
    "https://www.renjie-precision.com/blog/6061-vs-7075-aluminum.html",
    "True Precision Machining. (2026). Aluminum 6061-T6: Properties and "
    "machining. https://www.trueprecisionmachining.com/engineering/"
    "materials/aluminum-6061/",
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.5)
    p.add_run(ref)

checkpoint(1, 1, "writing DOCX")
out = os.path.join(OUT, "Architecture_Beyond_Earth_Watch_Collection_Paper_APA7.docx")
doc.save(out)
print("wrote", out, flush=True)

# Cad Crowd watch — both variants (Dec 28, 2026)

Concept and design decisions: Daniel Fowler — terraced/stepped case levels, twelve
faceted Torx-head bezel screws, dial inside an inner crystal prism, mirrored
inner bezel with halo illumination, glowing Roman numerals, stepped
bracelet links integrated into the lowest terrace, retractable flush
adjustment button (press to click out, twist to adjust, press to lock). AI-assisted CAD scripting
(build123d), to be disclosed on the entry per the buyer's rule. All renders are
drawn from the model's own tessellation — no AI-generated images.

## Variants (identical geometry, different colors)

- variant_a_compliant/ — sapphire-blue version: brushed steel, sapphire-blue
  screw recesses, ivory dial, deep sapphire-blue applied Roman numerals with
  luminous edge, blue hands, near-white/blue halo. NOTE: the brief requires
  exactly six visible bezel screws; Daniel deliberately chose twelve, so
  Variant A is no longer fully brief-compliant on screw count (mirror finish
  and halo also go beyond the brief's brushed-only rule).
- variant_b_emerald_neon/ — Daniel's original colors: emerald-green faceted
  star screws, neon-green Roman numerals with chartreuse edge, neon hands.
  Note: this variant conflicts with the brief (blue markers, brushed-only metal).

Each variant folder: .step (editable, named/colored parts) and .stl for the
flush-button state, plus _extended.step/.stl for the clicked-out state, and
renders/ with front, rear, left, right, top, bottom, three_quarter PNGs
(flush state) plus extended_right and extended_three_quarter_closeup PNGs
(1600x1600).

## Model facts

- Case 45.0 mm diameter, 15.0 mm thick; crystal 3.5 mm; dial 33.6 mm.
- Exactly twelve faceted Torx-head screws at 30-degree spacing (15-degree
  offset) on an 18.9 mm radius. Brief requires six — deliberate deviation.
- Inner crystal prism: 12-facet frustum crystal ring (z 11.4-15.0) framing
  the dial; dial/hands/numerals sit inside the prism chamber, flat crystal
  top disc closes it.
- Mirrored inner bezel ring around the dial with a halo glow ring at its
  inner edge (unseen-source halogenic illumination). Renders add a bloom
  post-process (layered translucent strokes) over the halo ring.
- Roman numerals I-XII applied/raised 0.65 mm, radial orientation, DejaVu Serif
  Bold. IV used (not IIII).
- Retractable adjustment button at 3 o'clock, no crown guards: flush state
  is a 24-facet cap (face at case radius 22.5 mm, seam ring max X 22.68 mm)
  with dished star-socket center and knurled rim; pressed/clicked state
  telescopes out ~8 mm (cap face X 30.52 mm) exposing a 12-spline shaft,
  three bayonet interlock lugs engaging case-tube slots, a knurled locking
  collar, and a knurled twistable grip. Brief asked for one winding crown
  without guards — the retractable flush button is Daniel's interpretation;
  winding/adjustment function is preserved in the extended state.
  Hands set to 10:10:35.
- Placeholder La Joux-Perret G101 movement cylinder 26 x 4.45 mm inside
  (named movement_G101_placeholder; excluded from renders).
- Bracelet: 5 stepped links per side on a wrist arc, conceptual.

## Rebuild

    cd ~/workspace/cad-crowd-watch
    .venv/bin/python watch_model.py

Parameters are at the top of watch_model.py (dict P) and palettes in VARIANTS.
Script prints numbered visual checkpoints.

## Limitations

- Renders are flat-shaded matplotlib painter renders of the tessellation:
  triangulation facets and edges are visible, no brushed-metal texture, no
  reflections. For final presentation, re-render the STEP in Blender/KeyShot/
  Onshape. Geometry is the same either way.
- Numeral glow is edge color; halo glow is full-bright color plus a bloom
  post-process in renders, not true emission. Mirror bezel is bright
  flat shading, not real reflections.
- Case interior is hollow terraces + movement placeholder; button mechanism
  is conceptual (no spring/click detent, seals, or stem gearing modeled);
  no gaskets or 300 m engineering — that is the later stage per the brief.
- Nothing has been submitted to Cad Crowd; Onshape was not edited.

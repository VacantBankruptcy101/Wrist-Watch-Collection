# Realistic renders v2 — with depth gauge

Daniel's design change, Dec 31, 2026: "Make realistic pictures for the watch
project" + "Make them have a depth gage" [gauge].

- Each of the 8 pieces now has a modeled depth-gauge subdial on the dial:
  navy disc, orange rim and needle (set at 120 m), white arc ticks every
  25 m, numerals 0 / 150 / 300m, and a DEPTH marking. Piece 6 gauge sits
  right of center to clear the open-heart aperture; the rest sit at 6 o'clock.
- Gauge solids were added in build123d to copies of the editable STEP models
  (add_depth_gauge.py); new STEPs are in cad/*_depth_gauge.step. Original
  STEPs and v1 renders are untouched.
- Renders: Blender 4.0.2 Eevee, 1400x1400, dramatic dark studio backdrop,
  cool rim light, emissive reflection cards (camera-hidden) for metal,
  closer hero camera than v1. Rendered from model tessellations
  (meshes/*.obj + materials.json). No AI-generated images.
- Limits: Eevee, not Cycles (CPU Cycles too slow, no OIDN denoiser in this
  build); crystal is alpha-blended, no true refraction; brushed grain is
  procedural; polished bracelet facets still run bright on the key-light
  side (piece 8 re-rendered with a dimmer reflection card); interiors are
  concept-stage (G101 placeholder); the depth gauge is a dial indication
  only — no pressure-sensor engineering, and no 300 m engineering yet.

## Brief note (for Daniel's decision)
The Cad Crowd brief asks for a clean dial (no date, no tourbillon, light
ivory dial, sapphire markers on the lead design) with a 300 m target to be
addressed in later engineering. A depth gauge extends/deviates from that
clean-dial brief — it adds a subdial and orange accents the brief did not
ask for. It is Daniel's design change; label it as a deviation if submitted,
or keep it portfolio-only. Nothing has been submitted to Cad Crowd.

AI-assisted CAD/scripting/rendering disclosed, per buyer rules.

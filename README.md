# Wrist Watch Collection

Concept mechanical wristwatch designs by **Daniel Fowler**, built around the
Cad Crowd contest *"01/01 – Mechanical Watch Design: Architecture Beyond
Earth"* (buyer: denisr3; brief: 44–46 mm brushed stainless case, exactly six
hex-socket bezel screws, thick sapphire crystal, light ivory dial,
sapphire-blue applied markers, no date or tourbillon, one winding crown
without crown guards, Swiss automatic La Joux-Perret G101 movement, solid
stainless bracelet, 300 m water-resistance target for later engineering).

**Status as of January 1, 2027: nothing has been submitted to Cad Crowd yet.**
This repository is the working portfolio and entry packet.

![Collection overview](renders/collection_overview_board.jpg)

## The collection

All pieces are concept-stage parametric models (build123d) at true
dimensions, with a placeholder La Joux-Perret G101 movement
(26 × 4.45 mm) inside. Working titles — Daniel's to approve or change.

| # | Watch | Case | Key features |
|---|-------|------|--------------|
| 1 | **HALO TERRACE 45** | 45.0 mm, ~15 mm thick | Terraced/stepped case, 12 faceted Torx screws, ivory dial with sapphire-blue Roman numerals inside a 12-facet inner crystal prism, mirrored inner bezel with halo illumination, retractable flush adjustment button, stepped bracelet |
| 2 | **MERIDIAN DIVER 45** | 45.0 mm, 15.0 mm thick | The brief-compliant diver: brushed steel, exactly 6 hex-socket screws, ivory dial, sapphire baton markers, knurled crown without guards, slab lugs, solid-link bracelet |
| 3 | **HALO TERRACE 45 – EMERALD** | 45.0 mm, ~15 mm thick | Piece 1 architecture in Daniel's original colourway: emerald-green faceted Torx screws, neon-green Roman numerals with chartreuse glow outline, chartreuse halo |
| 4 | **DODECA PRISM 44** | 44.0 mm, 14.0 mm thick | 12-sided faceted case and bezel, deep blue dial, silver stick markers, 6 hex screws on alternate facets, faceted crown, angular bracelet |
| 5 | **STRATA MINIMAL 44** | 44.0 mm, 12.5 mm thick | Smooth stepped case, no bezel screws (6 caseback screws), cream dial, thin batons, integrated bracelet |
| 6 | **CUSHION OPEN-HEART 44** | 44 × 48 mm, 13.5 mm thick | Cushion case, open-heart aperture with balance wheel and jewel, upright Arabic numerals, 4 corner hex screws, stitched brown leather strap (chromium link-band variant also included) |
| 7 | **ECLIPSE MONOLITH 46** | 46.0 mm, 16.0 mm thick | Blackened steel, black dial, luminous batons, 6 Torx screws, grooved rubber strap (chromium link-band variant also included) |
| 8 | **LUMEN ALLOY 45** (special edition) | 45 mm | Brief-compliant diver architecture (6 hex screws, white dial, graphite hands) in polished clear-anodized 6061-T6 aluminum — a bright, reflective, non-colored alloy chosen for cheaper, easily obtained production material; trade-offs (softer, wears sooner, below 316L pitting resistance) are documented in the APA paper |

Variants A and B are the original two colourways of the Halo Terrace design
(sapphire-blue and emerald/neon), each modeled in two states: adjustment
button flush, and clicked out/extended exposing the knurled interlocking
twist mechanism.

### Depth-gauge edition (v2)

On December 31, 2026 Daniel directed a depth gauge on every piece. The
`cad/depth-gauge/` STEPs and `renders/depth-gauge-v2/` heroes add a modeled
depth-gauge subdial (0 / 150 / 300 m scale, needle set at 120 m, DEPTH
marking) to all eight watches. **Honest note:** the contest brief asks for a
clean dial with 300 m as a later engineering target, so the depth gauge
extends/deviates from that brief, and it is dial indication only — no
pressure-sensor or 300 m engineering has been done. See
`docs/README_depth_gauge_v2.md`.

## Honest notes / disclosure

- The concepts and design decisions are Daniel Fowler's. **AI-assisted CAD
  scripting, rendering, and documentation are disclosed**, per the buyer's
  rules. The full disclosure text is in `docs/ai_disclosure_comment.txt`.
- **All presentation images are renders of the editable STEP models**
  (Blender 4.0.2, Eevee engine) — no AI-generated images. Renderer limits:
  Eevee rather than Cycles, alpha-blended crystal (no true refraction),
  procedural brushed grain, concept-stage interiors.
- Known deviations from the brief, labeled rather than hidden: Halo Terrace
  pieces use **12 Torx screws** (brief: exactly six), a mirrored bezel/halo
  (brief: brushed-only), the emerald/neon colourway, a retractable flush
  button as Daniel's interpretation of the winding crown, and the v2 depth
  gauge. Meridian Diver 45 and Lumen Alloy 45 follow the brief.
- Renders and boards in this repo are JPEG copies (quality 90) of the
  original PNGs, to keep the repository a reasonable size; the originals
  are retained in the working folder.

## Folder guide

- `cad/portfolio/` — editable STEP models of the 8 pieces, including the
  chromium link-band variants of pieces 6 and 7
- `cad/depth-gauge/` — depth-gauge edition STEPs for all 8 pieces
- `cad/variants/` — Variant A (sapphire) and Variant B (emerald/neon),
  flush and extended button states
- `renders/realistic/` — realistic hero and front renders of every piece
- `renders/depth-gauge-v2/` — depth-gauge hero renders
- `renders/` — collection overview boards and the chromium-band board
- `boards/portfolio/` — one presentation board per piece plus overview/intro
- `boards/entry-packet/` — the four Cad Crowd entry boards
- `docs/` — portfolio notes, entry description, AI disclosure, submission
  checklist, portfolio PDF, and the APA 7 research paper (PDF + DOCX)
- `scripts/` — the parametric builder and render scripts that generate the
  models, boards, paper, and renders

## Paper

`docs/Architecture_Beyond_Earth_Watch_Collection_Paper_APA7.pdf` — a 16-page
APA 7 research paper documenting the collection, the chromium bands, and the
6061-T6 alloy rationale for the special edition, with brief-compliance and
deviation notes.

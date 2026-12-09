# Design system and export contract

## Default slide grid
16:9 (13.333 × 7.5 in); 0.55–0.65 in left/right margins; title zone about y=0.35–1.25; body zone y=1.48–6.65; source footer y=6.9–7.30. Bamboo normalized coordinates are relative to body zone only. Use flexible spacing and no decorative clutter. Use dark navy #142B42, teal #167C80 for primary signal, slate #52677A for text, white #FFFFFF, pale gray #F3F6F8. Use a warm muted hue only for meaningful harm/caution. Follow user branding first. Use color-blind-safe contrast and redundant labels, not just color. Keep scientific group colors identical across slides. Avoid gradients, ornamental icons and large meaningless background images.

## Research styles (v2)
Use `themes` in bamboo.json for exact shell palettes and style guidance. Explicit user branding overrides the defaults. Keep the same semantic condition colors across figures; theme accent must never silently recolor original evidence.

| Style ID | Composition priorities |
|---|---|
| academic | Balanced title, central evidence and concise interpretation; standard clinical/scientific deck. |
| drylab | Plot-led layout, aligned axes, legends and data provenance; reserve room for numerical uncertainty and QC. |
| wetlab | Figure-led layout with panel labels, matched conditions, preserved source images/scale bars, adjacent quantification; use left accent bar. |
| omics | Larger heatmaps, annotation strips, cluster labels and scale legends; use sequential/diverging data colors appropriate to meaning. |
| translational | Clearly separate computational discovery, experimental validation and biological/clinical implications; use left accent bar. |
| defense | Minimal chrome, strong takeaway headline and generous whitespace; distribute complex methods/results across slides. |
| dark | High-contrast conference shell with intact light-background source figures; never invert evidence images. |

The offline HTML supports Auto (scenario recommendation) or a selected style. The template exporter uses the same palette and accent mode with `--style`. The preview and exported skeleton are wireframes; the figure/chart choices described above guide the final PowerPoint creation workflow, not automatic reconstruction of research figures.

## Typography and density
Use Arial, Aptos, or another available sans serif with Vietnamese diacritics; choose one consistent family. Aim for 28–36 pt title, 19–24 pt body, 15–19 pt figure axes and labels, 11–13 pt short citations. Dense tables can require smaller text; split into slides instead of shrinking below a readable size. Avoid wall-of-text paragraphs and generic repeated cards. Use no more than one dominant visual per slide, with supporting elements subordinate. Use sentence case and avoid ALL CAPS except standard acronyms. Reserve white space for reading flow. Align decimals and consistent significant digits. Make axes, units, and sample counts visible, and use direct labels or a compact legend. Make relative and absolute effects distinguishable.

## Layout variants
A: reference geometry. B: horizontally mirrored regions (not content); use when figure position or audience reading flow benefits. C: stack two regions with primary region on top, if available. The primary region is the first in the pattern sequence. Do not use variant C if a two-column comparison requires matched spatial weight; keep A/B. Adjust dimensions for actual source visuals. Variants reuse geometry across scenarios, not unique finished deck themes. Use the scenario's `guidance` to choose content inside regions.

## Native objects and figures
Use PowerPoint text boxes for all headings, labels, annotations, and text; tables for structured data; native shape connectors for workflow diagrams. Use native charts when exact source data are available; use custom editable lines and symbols where native charts cannot faithfully display CIs/forest plots. Use original published images or charts for complex scientific plots if the data are unavailable; retain legible scale, axis, caption, attribution and orientation. Do not claim image elements are editable. Do not alter clinical image laterality, scale bars, calibration, or contrast in a misleading manner. Clearly distinguish conceptual illustration from measured data. Preserve logos only when the user provided or authorized them.

## Skeleton generator content JSON
The helper generates text and rectangular region frames, not actual clinical figures or charts. For a finished deck replace figures/charts and remove unnecessary placeholder frames. With no content JSON, the output is explicitly labeled TEMPLATE. A content file may set slide titles and slot text by region key. Example for S002 (partial input; remaining slides stay placeholders):

```json
{
  "slides": [
    {"title": "Study question", "slots": {"population": "Adults meeting eligibility criteria", "intervention": "Source intervention", "comparator": "Source comparator", "outcome": "Primary endpoint", "question": "Exact source research question"}, "citation": "Author, year, page/table"}
  ]
}
```

These are illustrative labels, not factual claims. Unfilled slots retain placeholders and the footer continues to label the deck as a template. `--lang` controls scenario title and generic footer, not automatic translation of slot labels. Use the bamboo reference JSON to discover the region keys. `--style` is optional; if omitted, use the scenario theme. `--variant A|B|C` must be allowed by the selected scenario. The helper does not access the network, install dependencies, or read any files except its own bamboo and an explicitly supplied content file.

## Presentation-specific polish
Avoid overly tight boxes; text should breathe. If a title wraps to three lines, shorten or split it. Keep footer citations tied to claims and use fuller bibliography in notes. Aim for a cohesive deck with several different compositions, rather than a repeated panel design. For a paper presentation, figure numbers on slides and notes linking to page/table help verification. For redesign, compare source and new deck: no silent change of meaning or unsupported additions.

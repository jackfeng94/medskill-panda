# Scientific poster workflow (v1.1.0)

## 1. Brief and evidence
Treat a scientific poster as a single evidence-led communication artifact, not a deck tiled onto one page. Accept a paper, abstract, protocol, PPTX, figures, and/or actual research data. Follow the same source extraction and evidence ledger as for slides. Determine conference-required size/orientation, file format, template, language, author order, affiliations, disclosure requirements and poster number. Follow a supplied conference or university template over this bamboo. If dimensions are absent, propose A0 portrait for print or 16:9 landscape for electronic display, and get the author to confirm before final output. Use a single poster unless the user requests multiple variants. Do not add fake authors, logos, QR targets, ethics approvals, citations, results or funding declarations. Use placeholders for missing required metadata only in a visibly labeled draft.

## 2. Choose a poster scenario
Read `references/posters.json`: 24 scenario IDs P001-P024, eight adaptive layout families, semantic region names and distinct portrait/landscape grid coordinates. Choose the family that matches the narrative; use `python scripts/find-poster.py "single-cell" --top 4` or `--id P014`. Adapt geometry to the content rather than squeeze it. Each grid uses twelve columns and twelve rows for the body between header and footer. Preserve logical reading order. Use one consistent theme from `references/bamboo.json`, with a light print-friendly background by default. Choose dark for e-posters only if appropriate, not automatically for print.

| IDs | Family | Evidence priority |
|---|---|---|
| P001-P003 | Classic IMRaD | Research question, design, results, limits |
| P004-P006 | Takeaway-first / Better Poster | Main supported result and source figure |
| P007-P009 | Clinical visual case | Source clinical images and clinical reasoning |
| P010-P012 | Evidence synthesis | PRISMA, forest plot, certainty and caveats |
| P013-P015 | Data-first | Actual analytic plots, QC, validation |
| P016-P018 | Figure-first | Original experimental images, paired quantification |
| P019-P021 | Translational bridge | Discovery vs independent validation |
| P022-P024 | Research proposal/progress | Gap, aims, planned vs completed work, feasibility |

## 3. Content hierarchy and typography
Use a short accurate title, author line, affiliations, conference identifier when known, 3-6 clearly labeled main sections and a compact references/disclosures/contact footer. Reserve the greatest useful area for results or for aims and design if no results exist. Provide a readable take-home statement; do not overstate causation or statistical certainty. Prefer concise bullets, diagrams, and directly labeled actual data. Use about 250-600 words as a starting point, not a fixed quota; follow conference rules. Leave 3-5% outer margins and visible column gutters. Use a coherent type scale and a sans-serif font with Vietnamese glyph support when needed. At final A0 print size, start around 70-95 pt title, 32-44 pt section headings, 26-36 pt body, 18-24 pt captions and footer; scale proportionally to the actual page and test legibility at intended viewing distance. At 16:9 e-poster size, start at 26-36 pt title and 14-20 pt body; prefer fewer words and larger type over fitting all content. Never shrink to unreadable type to force a template. Make headings and captions explicit and keep source legends and scale bars intact. Distinguish visual schematics from actual data.

Use chart and evidence guidance in `references/evidence-and-qa.md` and lab-specific guidance in `references/lab-research.md`. For a meta-analysis use original forest plot or exact source study data; include pooled CI, heterogeneity and model if reported. For wet lab preserve unaltered blot lanes, microscopy scale bars, group labels, actual replication units and controls; never create artificial experimental panels. For dry lab preserve axes, units, thresholds, sample counts, legends and normalization. For hybrid research show the evidence boundary between computational association, validation and mechanism. For proposals label every planned experiment and hypothetical mechanism; show no fabricated outcome plots. Protect clinical identifiers. Obtain user permission or use only authorized assets for branding/clinical photos.

## 4. Dimensions and file export
The bundled size keys represent A0 (841 x 1189 mm), A1 (594 x 841 mm), A2 (420 x 594 mm), 90 x 120 cm, 36 x 48 in, and e16x9 (7.5 x 13 1/3 in as a convenient screen canvas; portrait yields 9:16). Always specify orientation; custom dimensions override preset. Do not assume pixels determine physical print size. PowerPoint commonly limits a slide edge to 56 inches; the bundled exporter rejects larger unscaled dimensions. If necessary agree on proportional artwork scale, record it, and export/verify a final-size print PDF using available tools; do not label a reduced-size PDF as full size. For e-posters use the event's required pixel dimensions/aspect ratio. For images use vector plots where practical and adequate effective resolution at final physical size (aim for 300 ppi for raster print graphics when feasible, or printer specification); avoid upsampling low-resolution figures as a substitute for real detail. Verify PDF page size, page count, actual text/vector sharpness, margins, font rendering and image quality. Do not promise CMYK, PDF/X or bleed compliance without a supported preflight/conversion and verification. A regular vector PDF is not automatically PDF/X. Add bleed only when required by print provider.

For final editable single-slide PPTX, dispatch to `medskill-panda:pptx-posters` and satisfy its approved manifest and preflight requirements; for a final LaTeX poster use `medskill-panda:latex-posters`. Return PDF if requested and conversion is available. Return PNG only if requested and render at explicit dimensions; PNG is not an editable poster. Use the selected Medskill Panda backend to create populated posters; the bamboo skeleton must never bypass it. Do not stop at a description if file creation is possible. Native shapes/text remain editable; original plots and microscopy may remain placed images. Add a references section and source notes where possible. A QR code is optional; encode only a real URL provided/verified by the user, test it with a QR reader, and include readable contact/link text. Never send private data to an external QR service.

## 5. Optional deterministic editable skeleton
Run `node scripts/build-poster.cjs --id P016 --size a0 --orientation portrait --style wetlab --out poster.pptx` with Node.js and `pptxgenjs`. Use `--orientation landscape`, `--size a1|a2|90x120|36x48|e16x9`, or both `--widthMm 1000 --heightMm 1400`; explicitly set `--scale 0.5` for half-size artwork when needed. For `--lang vi`, titles and placeholder labels default to Vietnamese, but section labels in the catalog are English; localize all headings explicitly through content or the native creation tool. Pass `--content content.json` for text-only content in editable slots:

```json
{"title":"A study title", "authors":"Author names and affiliations", "headings":{"question":"Research question"}, "slots":{"question":"Verified text only"}, "footer":"References and disclosures", "sources":"Source file and location"}
```

Use exact slot names from `find-poster.py --id P016`; fill other keys as needed. The script intentionally leaves a template notice and placeholder boxes for missing text. It cannot create evidence plots or insert original images automatically; use native PPTX tooling to add those, remove the placeholder notice only after full verification, and adjust font sizes and spacing to fit final content. Do not deliver a skeleton as finished poster. If conversion or rendering is not available, state that limitation and do not claim print preflight was done.

## 6. Final quality gate
- Read the poster at thumbnail size: headline, sections, and largest evidence region should be immediately apparent.
- Render the entire page at full resolution; inspect each section, all captions, and borders. Fix overlaps, clipping, too-small text and any invalid characters.
- Confirm reading order, dimensions, one-page PPTX/PDF, author list, conference template, all claims, units, denominators, uncertainty, labels and references.
- Validate source images, rights, privacy, text editability, exact PDF dimensions, and any QR link. Report only actual checks completed; state any unresolved source or print limitations.

# Scientific accuracy and slide QA

## Evidence integrity by topic
| Context | Required checks when reported | Avoid |
|---|---|---|
| Randomized trial | design, allocation, population, comparator, endpoint, time point, sample denominator, effect/CI, harm | causal claims beyond study design; absent harms as zero |
| Crossover | sequence, period, washout, paired analysis, carryover context | treating paired periods as independent arms |
| Non-inferiority | margin, effect direction, CI, analysis populations, prespecification | interpreting non-significance as equivalence |
| Observational | setting, recruitment, exposure/outcome, follow-up, covariates, adjusted effect, bias | causal language from association alone |
| Meta-analysis | question, database search date, selection counts, effect measure, CI, model, heterogeneity, bias/certainty | averaging incompatible effects; inventing PRISMA counts; inferring publication bias from asymmetry alone |
| Diagnostic/prognostic | reference standard, population, threshold, prevalence, validation cohort, CI, calibration when available | equating AUC with clinical utility; applying PPV across prevalence without caveat |
| Clinical case | authorized/de-identified data, timeline, work-up, source findings, diagnostic uncertainty | synthetic clinical scans; fictitious observations; identifying details |
| Laboratory | biological vs technical n, normalization, exposure/time, controls, assay units, statistical analysis | treating technical replicates as independent; invented control results |
| Proposal | objectives, testable hypothesis, planned methods, feasibility and analysis | presenting hypothetical findings as measured data |

## Dry Lab, Wet Lab and Hybrid Lab
Read `lab-research.md` for detailed review rules before designing or auditing these decks. Separate raw observations, statistical summaries, computational predictions, experimental validation, and hypotheses. Preserve donor/animal/sample identity at the appropriate level of aggregation without exposing personal identifiers. Distinguish software outputs from experimentally measured effects. Never generate photorealistic experimental images, synthetic blots, simulated sequencing plots, or fictional evidence to fill missing source panels.

## Charts
- Forest: retain actual estimates, CIs, effect scale, reference line, weights if reported, pooled effect, I-squared and direction of benefit; ratio effects usually need logarithmic positioning. Use a real source plot if exact input data are missing. No fabricated marks or diamonds.
- Kaplan-Meier: retain time zero, axes, censoring and risk table where reported; don't reconstruct smooth curves from endpoint percentages.
- ROC: preserve false-positive rate and true-positive rate definitions, scale and AUC/CI. Don't invent a curve from AUC alone.
- Bar/dot/box/line: label units, sample size, groups and error definition. Prefer dots for individual data if available. Show a zero baseline for magnitude bars unless a clearly justified alternative is labeled. Avoid 3D, dual axes when unnecessary, or misrepresentative area.
- Heatmap: state what color represents, range, normalization or assessment rating legend. No invented values. Distinguish missing from zero.
- Microscopy/imaging: preserve aspect ratio, scale, labels, laterality, and appropriate attribution. Clearly label arrows added by the presenter. Never use fictional images as clinical evidence.
- Network and pathway: legend for direction and relationship; mark proposed/hypothesized links; use solid/dashed distinction when warranted.

## Pre-delivery checklist
1. Every factual claim and number has a verifiable supplied or authorized external source. Source locator and units recorded. No invented citation or unsupported extrapolation.
2. Figures match original populations, denominator, timepoint, analysis set and direction. Legends explain symbols, CI/error bars and scale.
3. Speaker notes and slide footnotes match. Source labels are legible and references can be traced to the exact figure/table/page where available.
4. Widescreen and consistent grid; no collisions, truncation, off-slide objects or unreadable labels. Render each slide. Use text contrast and actual figure legibility at presentation scale.
5. Text, shapes, diagrams and native data charts editable where appropriate. Original images remain images. No whole-slide rasterization. Verify PPTX archive integrity and open/render if supported.
6. Clinical identifiers removed or authorized, images source-labeled; avoid personal identifiers in notes and file names. Distinguish illustration, hypothesis, and result.
7. Deliver file plus explicit unresolved source or rendering limitations. If a skeleton contains placeholders label it as a template, not a completed medical presentation.

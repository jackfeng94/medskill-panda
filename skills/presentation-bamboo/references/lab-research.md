# Dry Lab, Wet Lab and Hybrid Lab: presentation playbook

Use this reference to design biomedical research decks, not to invent results or provide executable experimental protocols. Select the scenario based on communication goal, evidence available and audience. The source paper, dataset, uploaded figures and experimental records are authoritative.

## Dry Lab: data-first narrative
1. Research question and data provenance: accession/source, sample population, inclusion and exclusion, analysis unit, outcome/contrast.
2. Processing and QC: dataset flow, exclusions, normalization, batches, software versions and thresholds only as reported.
3. Main results: one key figure per slide; label units, effect direction, uncertainty and adjusted significance. Preserve source labels and actual numerical values.
4. Interpretation: pathways/signatures/model performance, independent validation and limitations. Distinguish discovery from replication.

| Plot or study | Recommended design and verification |
|---|---|
| Bulk RNA-seq | S106; pipeline, QC/embedding, DEG, enrichment. Show design matrix/contrast, donor or sample n and adjusted P. Never derive a volcano plot from a list of significant genes alone. |
| PCA/UMAP/t-SNE | S105/S117; source embedding with clear labels and legend; preserve scaling and methods. Avoid causal interpretation of clusters. |
| Heatmap | S109; full-width or large panel with color legend and annotation strip. Identify transformations, clustering, missing values and scale. |
| GSEA/GO/KEGG | S110-S112; source gene set plot and compact statistics. Explain gene universe, database and FDR; label inferred pathway activity as inference. |
| Single-cell | S116 onward; donor/cell QC, UMAP, marker panels, sample-level composition and inferential unit. Cell count is not equivalent to independent donor count. |
| Spatial omics | S123; tissue/map pairs with same orientation and source resolution, coordinates and legends. |
| Prediction/ML | S133 onward; data split pipeline, ROC/PR as applicable, calibration and external validation; prevent data leakage and report exact test set. |
| GWAS/MR/docking | Use locus or source structure panels, clear association/assumption labels, correction/sensitivity where available. Do not infer biological causality or efficacy from statistical associations or docking scores. |

## Wet Lab: figure-first narrative
1. Model and group matrix: identify biological material, experimental unit, controls, treatment/exposure labels, readout and time point from the source. Keep planned experiments separate from actual data.
2. Representative data: preserve original blot, micrograph, gating or assay panels, with actual lane/gate/channel labels and scale bars.
3. Quantification: place matched quantification beside representative images; show individual biological data if available, summary and uncertainty. Avoid invented bars, bands, fluorescence or microscopy images.
4. Mechanistic interpretation: distinguish direct perturbation evidence, observational association and hypothesized mechanisms. Include alternative explanations and limitations.

| Assay or model | Recommended design and verification |
|---|---|
| Cell culture / ALI / organoids | S141-S146: model plus conditions and sampling, original images and donor-level readouts. Report passage/model provenance only if supplied. |
| Western blot | S150: source lane labels, molecular weight marker, loading/normalization and densitometry; disclose crops or splices; do not generate missing bands. |
| qPCR / ELISA | Use assay validation + actual group data. State reference/standard, units, sample n and assay limitations. |
| Flow cytometry | Use actual gates, parent population and axis transforms; report controls and gating definitions when available. |
| IF/IHC/H&E | Compare matched scale and channels; use preserved scale bars, original image evidence and sample-level quantification. |
| Longitudinal/barrier assays | Paired donor data and time course where available; retain repeated-measure structure and units, including area-normalized TEER if applicable. |
| Perturbation/rescue | Show the documented control, perturbation and rescue results; do not equate restoration with complete proof of pathway causality. |
| Animal models | Use design, actual timeline, phenotype and source histology; report experimental unit, allocation, attrition, blinding and welfare context as supplied. |

For host-pathogen and exposure research, focus on presentation of reported study design and findings, not operational pathogen manipulation or experimental optimization. Distinguish RNA detection from infectious titers, viral replication from host response, and abundance from activity. Avoid reconstructing missing laboratory procedures or evidence.

## Hybrid Lab: evidence-bridge narrative
- S177: computational discovery -> independent experimental validation -> inference and limits.
- S178: biological sample and assay -> computational processing -> statistical inference.
- S179–S185: biomarker validation, multi-omics, tissue localization, functional validation, structure/binding comparison, in vitro/in vivo comparison and clinical samples.
- S186: evidence synthesis -> explicitly proposed new experiment; never imply the proposed study is already completed.
- S187: mechanism/graphical abstract; solid documented relationships and labeled dashed hypothesized links.
- S188: integrated PhD proposal; link aims by question and evidence dependency rather than claiming agreement before results exist.

A valid translational deck separates discovery, replication, analytical validation, functional evidence and clinical validation when those stages exist. Use explicit labels (measured, inferred, proposed, validated) and describe disagreements instead of hiding them. Do not add an independent cohort or rescue experiment that is absent from source data.

## Layout and style selection
Use Data First for dense computational results; Omics Precision for heatmaps, embeddings and enrichment; Figure First for laboratory images and matched quantitative panels; Translational Evidence Bridge for integrated projects; PhD Defense Minimal for a proposal or defense; Academic Light for mixed clinical seminars; Conference Dark only when venue and source image legibility support it. User branding takes priority. Keep group encoding consistent regardless of accent color. Use actual published/source figures if raw data are unavailable. The bamboo previews are schematic wireframes and do not encode measured observations.

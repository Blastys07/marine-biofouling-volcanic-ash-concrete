# Methods and reproducibility

## Scope

The downstream analysis starts from authorized, previously processed feature tables. Primary sequencing, denoising and taxonomic classification performed by the sequencing service are outside the scope of the scripts provided here.

## Local input layout

Run the diversity scripts from the local analysis directory containing separate 16S and 18S folders. Each requires a filtered frequency table named filtered-table.qza and, where relevant, rooted-tree.qza and metadata.tsv. Metadata must contain the Treatment field and conform to the original script's design checks. These inputs are deliberately not distributed.

## Repeated rarefaction

Activate the QIIME 2 2025.4 environment containing q2-boots, named qiime2-boots-2025.4 for the original postprocessing script.

Run the individual metric script with the marker, metric and --n 100. Alpha metrics are observed_features, chao1, shannon, pielou_e and faith_pd. Beta metrics are braycurtis, jaccard, unweighted_unifrac and weighted_unifrac. The original script uses median aggregation for alpha values and medoid aggregation for beta distances, with sampling without replacement.

The postprocessing script takes the marker and metric, performs statistical comparisons, and exports values and ordinations. The default permutation count for beta comparisons is 9999.

## Robust Aitchison ordination

Activate the original QIIME 2 2025.4 environment containing DEICODE (qiime2-amplicon-2025.4). Run rpca_deicode_2025_4_perm9999.py with the desired marker. This branch uses filtered non-rarefied counts and does not apply the repeated-rarefaction procedure.

## Differential abundance

The original downstream method collapses the non-rarefied frequency table at taxonomic level 6 and applies ANCOM-BC with Treatment as the model term, the control as reference and Holm adjustment. See the [methodological command templates](scripts/qiime2/README.md).

## Reproducibility limits

The original scripts retain the analytical settings and directory conventions of the thesis. Appropriate authorized inputs and compatible software environments are required. No claim is made that the numerical outputs can be reproduced without these inputs. Exact dependency locks have not been independently recovered.

# Marine Biofouling on Volcanic-Ash Concrete

**Master's thesis | Bioinformatics | 16S and 18S rRNA gene metabarcoding**

This repository documents the downstream bioinformatic procedures developed during a Master's thesis investigating bacterial, archaeal and eukaryotic communities associated with marine cementitious substrates incorporating volcanic ash.

The study is associated with the Living Reefs project. This is a personal methodological repository, not an official release of the project's biological datasets.

## Analytical workflow

| Stage | Method |
| --- | --- |
| Input preparation | Filtered ASV frequency tables, taxonomy and phylogenetic trees |
| Taxonomic profiling | Taxonomic collapse and relative read frequencies |
| Alpha diversity | Repeated rarefaction without replacement, median aggregation |
| Beta diversity | Repeated rarefaction without replacement, medoid distance matrix and PCoA |
| Compositional ordination | DEICODE RPCA on non-rarefied filtered counts |
| Statistical comparisons | Kruskal–Wallis, PERMANOVA, PERMDISP |
| Differential abundance | ANCOM and ANCOM-BC; non-rarefied genus-level counts |
| Visualization | Python and R |

## Code

- [Repeated rarefaction: individual metrics](scripts/python/diversity/q2boots_one_metric.py)
- [Statistical postprocessing and export](scripts/python/diversity/q2boots_postprocessing_2025_4.py)
- [DEICODE RPCA and permutation tests](scripts/python/diversity/rpca_deicode_2025_4_perm9999.py)
- [Methods and reproducibility guide](METHODS_AND_REPRODUCIBILITY.md)
- [Software requirements](environment/README.md)

## Data access

Only source code and methodological documentation are intended for public distribution. Raw reads, experimental tables, original metadata, QIIME 2 artifacts, statistical outputs, figures and unpublished technical reports are not included. See [Data availability](DATA_AVAILABILITY.md).

The scripts require separately authorized analytical inputs. The repository supports methodological transparency; it does not by itself enable numerical reproduction of the thesis results.

## Citation and reuse

Please cite the Master's thesis when referring to the workflow, using the final bibliographic details once available. No open-source licence is asserted here. Public visibility does not grant permission to redistribute materials owned by third parties.

[Project documentation](docs/index.md)

## Thesis QR code

[QR generation procedure and verification script](scripts/utilities/README.md). [GitHub Pages](https://blastys07.github.io/marine-biofouling-volcanic-ash-concrete/).

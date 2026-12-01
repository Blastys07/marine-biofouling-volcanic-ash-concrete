# QIIME 2 downstream command templates

These are documented command templates reconstructed from the analytical workflow, not an original executable shell log. Provide the authorized input files and the actual reference treatment label locally. Do not upload the input or output artifacts.

## Taxonomic collapse and relative read frequency

```bash
qiime taxa collapse \
  --i-table input/filtered-table.qza \
  --i-taxonomy input/taxonomy.qza \
  --p-level 6 \
  --o-collapsed-table output/genus-table.qza

qiime feature-table relative-frequency \
  --i-table output/genus-table.qza \
  --o-relative-frequency-table output/genus-relative.qza
```

For differential abundance, retain the count table (not the relative-frequency table).

```bash
# Set CONTROL_LEVEL to the actual control label in the authorized metadata.
qiime composition ancombc \
  --i-table output/genus-table.qza \
  --m-metadata-file metadata/metadata.tsv \
  --p-formula Treatment \
  --p-reference-levels "Treatment::${CONTROL_LEVEL}" \
  --p-p-adj-method holm \
  --p-prv-cut 0.1 \
  --p-lib-cut 0 \
  --o-differentials output/ancombc/ancombc-genus-controlref.qza
```

Use the compatible q2-composition version. These commands do not distribute any biological inputs or statistical results. The diversity scripts in the sibling python directory contain the original repeated-rarefaction and RPCA commands.

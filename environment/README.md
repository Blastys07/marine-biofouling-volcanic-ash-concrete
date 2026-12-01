# Software requirements

The original downstream workflow used Linux/WSL and Conda, with QIIME 2 2025.4. The repeated-rarefaction and postprocessing scripts require a compatible q2-boots installation; the RPCA script requires DEICODE and Emperor. The original postprocessing script checks the Conda environment name. Use separate compatible environments if plugin dependencies conflict.

The three diversity scripts use Python's standard library and invoke the QIIME 2 command-line interface. ANCOM-BC requires a compatible q2-composition installation. Visualization scripts may require pandas, numpy, matplotlib, seaborn, adjustText or R packages appropriate to the script.

This guide is not an exact environment lockfile. Install compatible versions and verify plugin availability before running the analyses.

#!/usr/bin/env python3
"""Recompute DEICODE RPCA + Emperor + PERMANOVA/PERMDISP in QIIME 2 2025.4.

Usage from RAREFACTION_SENSITIVITY:
  conda activate qiime2-amplicon-2025.4
  python rpca_deicode_2025_4_perm9999.py 16S
  python rpca_deicode_2025_4_perm9999.py 18S

Does NOT rarefy and does NOT rerun q2-boots. Uses filtered-table.qza.
Preserves the original DEICODE RPCA parameter values reconstructed from provenance.
Writes into Q2_BOOTS_INDIVIDUAL_N100/<marker>/postprocessing_perm9999/rpca_redone.
"""

import argparse
import collections
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys


def run_command(args, output_dir, log_file):
    with log_file.open('a', encoding='utf-8') as fp:
        fp.write('COMMAND: ' + ' '.join(map(str, args)) + '\n')
    print('\n$ ' + ' '.join(map(str, args)), flush=True)
    with log_file.open('a', encoding='utf-8') as fp:
        result = subprocess.run(list(map(str, args)), stdout=fp,
                                stderr=subprocess.STDOUT)
    if result.returncode:
        recent = log_file.read_text(encoding='utf-8').splitlines()[-35:]
        raise RuntimeError('QIIME 2 command failed; last log lines:\n' +
                           '\n'.join(recent))
    print('OK — ' + args[1] + ' ' + args[2], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('marker', choices=['16S', '18S'])
    args = parser.parse_args()

    # Script MUST be run from the project directory containing 16S and 18S.
    project = Path.cwd()
    marker = args.marker
    table = project / marker / 'filtered-table.qza'
    metadata = project / marker / 'metadata.tsv'
    for path in (table, metadata):
        if not path.is_file():
            sys.exit(f'Missing required input: {path}')

    if not shutil.which('qiime'):
        sys.exit('qiime was not found. Activate qiime2-amplicon-2025.4 first.')

    # Check the plugin commands are available before creating output files.
    for help_cmd in (['qiime','deicode','rpca','--help'],
                     ['qiime','emperor','biplot','--help'],
                     ['qiime','diversity','beta-group-significance','--help']):
        check = subprocess.run(help_cmd, stdout=subprocess.DEVNULL,
                               stderr=subprocess.PIPE, text=True)
        if check.returncode:
            sys.exit(f'Plugin/action unavailable: {" ".join(help_cmd)}\n{check.stderr}')

    result_dir = (project / 'Q2_BOOTS_INDIVIDUAL_N100' / marker /
                  'postprocessing_perm9999' / 'rpca_redone')
    result_dir.mkdir(parents=True, exist_ok=True)

    # Use a clean 11-sample metadata table. The original source includes an
    # excluded S5_3 control row marked DISCARD, which should not enter tests.
    subset_metadata = result_dir / 'metadata-11-samples.tsv'
    with metadata.open(encoding='utf-8-sig', newline='') as fp:
        reader = csv.DictReader(fp, delimiter='\t')
        names = reader.fieldnames or []
        if '#SampleID' not in names or 'Treatment' not in names:
            sys.exit(f'Unexpected metadata header: {names}')
        samples = [(row['#SampleID'], row['Treatment']) for row in reader
                   if row.get('New sample name', '').strip().upper() != 'DISCARD']
    counts = collections.Counter(treatment for _, treatment in samples)
    if len(samples) != 11 or sorted(counts.values()) != [2,3,3,3]:
        sys.exit(f'Unexpected design: n={len(samples)}, groups={dict(counts)}')
    if not subset_metadata.exists():
        with subset_metadata.open('w', encoding='utf-8', newline='') as fp:
            writer = csv.writer(fp, delimiter='\t', lineterminator='\n')
            writer.writerow(['#SampleID','Treatment'])
            writer.writerows(samples)

    biplot = result_dir / 'rpca-biplot.qza'
    distance = result_dir / 'rpca-distance.qza'
    emperor = result_dir / 'rpca-emperor-biplot.qzv'
    log = result_dir / 'commands.log'

    # Reproduce original provenance: 3 components, 500/10/0 filtering, 5 iterations.
    if not biplot.exists() and not distance.exists():
        run_command([
            'qiime','deicode','rpca',
            '--i-table',table,
            '--p-n-components','3',
            '--p-min-sample-count','500',
            '--p-min-feature-count','10',
            '--p-min-feature-frequency','0',
            '--p-max-iterations','5',
            '--o-biplot',biplot,
            '--o-distance-matrix',distance,
        ], result_dir, log)
    elif not (biplot.is_file() and distance.is_file()):
        sys.exit('Partial RPCA output exists. Inspect it before retrying.')
    else:
        print('Reusing the RPCA biplot and distance matrix already in output directory.')

    if not emperor.exists():
        run_command([
            'qiime','emperor','biplot',
            '--i-biplot',biplot,
            '--m-sample-metadata-file',subset_metadata,
            '--o-visualization',emperor,
        ], result_dir, log)

    for method in ('permanova', 'permdisp'):
        destination = result_dir / f'rpca-{method}-global-pairwise-9999.qzv'
        if destination.exists():
            print('Already exists:', destination)
            continue
        run_command([
            'qiime','diversity','beta-group-significance',
            '--i-distance-matrix',distance,
            '--m-metadata-file',subset_metadata,
            '--m-metadata-column','Treatment',
            '--p-method',method,
            '--p-permutations','9999',
            '--p-pairwise',
            '--o-visualization',destination,
        ], result_dir, log)

    # Export an additional copy of the ordination/matrix for R only once.
    for name, artifact in [('rpca_biplot_for_R', biplot),
                           ('rpca_distance_for_R', distance)]:
        export_dir = result_dir / name
        if not export_dir.exists():
            run_command(['qiime','tools','export','--input-path',artifact,
                         '--output-path',export_dir], result_dir, log)

    print('\nCompleted:', marker, '\nOutputs:', result_dir)


if __name__ == '__main__':
    main()

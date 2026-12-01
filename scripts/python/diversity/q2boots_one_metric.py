
from pathlib import Path
import argparse
import os
import shutil
import subprocess
import tempfile

# ==========================================================
# q2-boots - Individual alpha/beta diversity analyses
# QIIME 2 version 2025.4
# ==========================================================

parser = argparse.ArgumentParser()

parser.add_argument(
    "marker",
    choices=["16S", "18S"]
)

parser.add_argument(
    "metric",
    choices=[
        "observed_features",
        "chao1",
        "shannon",
        "pielou_e",
        "faith_pd",
        "braycurtis",
        "jaccard",
        "unweighted_unifrac",
        "weighted_unifrac",
    ]
)

parser.add_argument(
    "--n",
    type=int,
    default=100
)

args = parser.parse_args()

if args.n < 1:
    parser.error("--n must be at least 1")

# Run from the RAREFACTION_SENSITIVITY directory
BASE = Path.cwd()

DEPTHS = {
    "16S": 327077,
    "18S": 161158,
}

ALPHA_METRICS = {
    "observed_features",
    "chao1",
    "shannon",
    "pielou_e",
    "faith_pd",
}

PHYLOGENETIC_METRICS = {
    "faith_pd",
    "unweighted_unifrac",
    "weighted_unifrac",
}

marker = args.marker
metric = args.metric
depth = DEPTHS[marker]

analysis = "alpha" if metric in ALPHA_METRICS else "beta"

table = BASE / marker / "filtered-table.qza"
tree = BASE / marker / "rooted-tree.qza"

output_dir = (
    BASE
    / f"Q2_BOOTS_INDIVIDUAL_N{args.n}"
    / marker
    / analysis
)

output_dir.mkdir(parents=True, exist_ok=True)

output = output_dir / f"{metric}.qza"

scratch = Path.home() / "qiime2_scratch"
scratch.mkdir(parents=True, exist_ok=True)

# ==========================================================
# Input and disk checks
# ==========================================================

if not table.is_file():
    raise FileNotFoundError(table)

if metric in PHYLOGENETIC_METRICS and not tree.is_file():
    raise FileNotFoundError(tree)

if output.exists():
    raise FileExistsError(
        f"Output already exists: {output}"
    )

free_gb = shutil.disk_usage(scratch).free / (1024 ** 3)

print(f"Marker: {marker}", flush=True)
print(f"Metric: {metric}", flush=True)
print(f"Depth: {depth}", flush=True)
print(f"Rarefactions: {args.n}", flush=True)
print(f"Free scratch space: {free_gb:.2f} GiB", flush=True)

# ==========================================================
# Individual q2-boots command
# ==========================================================

command = [
    "qiime",
    "boots",
    analysis,
    "--i-table", str(table),
    "--p-metric", metric,
    "--p-sampling-depth", str(depth),
    "--p-n", str(args.n),
    "--p-no-replacement",
    "--p-average-method",
    "median" if analysis == "alpha" else "medoid",
]

if metric in PHYLOGENETIC_METRICS:
    command += [
        "--i-phylogeny",
        str(tree),
    ]

if analysis == "alpha":
    command += [
        "--o-average-alpha-diversity",
        str(output),
    ]
else:
    command += [
        "--o-average-distance-matrix",
        str(output),
    ]

# ==========================================================
# Run one metric using isolated temporary storage
# ==========================================================

with tempfile.TemporaryDirectory(
    prefix=f"q2boots_{marker}_{metric}_",
    dir=scratch
) as temporary_directory:

    env = os.environ.copy()

    env["TMPDIR"] = temporary_directory
    env["TMP"] = temporary_directory
    env["TEMP"] = temporary_directory

    print("Temporary directory:", temporary_directory, flush=True)
    print("Running:", " ".join(command), flush=True)

    subprocess.run(
        command,
        env=env,
        check=True
    )

print(f"\nCompleted successfully: {output}", flush=True)

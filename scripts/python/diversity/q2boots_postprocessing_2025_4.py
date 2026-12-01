import argparse
import csv
import os
import shlex
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ALPHA = ("observed_features", "chao1", "shannon", "pielou_e", "faith_pd")
BETA = ("braycurtis", "jaccard", "unweighted_unifrac", "weighted_unifrac")
ALL = ALPHA + BETA + ("rpca",)


def run(cmd, dest=None, scratch=None, log=None):
    """Run exactly one action at a time, with its own disposable Linux temp directory."""
    if dest is not None and Path(dest).exists():
        print(f"[EXISTS] {dest}; skipped to protect existing outputs", flush=True)
        return
    print("\n$ " + shlex.join(str(a) for a in cmd), flush=True)
    if log is not None:
        with open(log, "a", encoding="utf-8") as f:
            f.write(shlex.join(str(a) for a in cmd) + "\n")
    if scratch is not None:
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="q2post_", dir=scratch) as tmp:
            env = dict(os.environ, TMPDIR=tmp, TMP=tmp, TEMP=tmp)
            subprocess.run([str(a) for a in cmd], check=True, env=env)
    else:
        subprocess.run([str(a) for a in cmd], check=True)


def build_metadata(original, target):
    """Preserve only sample ID and the Treatment variable, omitting DISCARD/5_3 control."""
    if not original.is_file():
        raise FileNotFoundError(f"Missing original metadata: {original}")
    with open(original, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f, delimiter="\t")
        try:
            header = next(reader)
        except StopIteration:
            raise RuntimeError(f"Empty metadata: {original}")
        header = [x.strip() for x in header]
        if "Treatment" not in header:
            raise RuntimeError(f"Treatment not in metadata header: {header}")
        col = header.index("Treatment")
        records = []
        for row in reader:
            if not row or not row[0].strip():
                continue
            sid = row[0].strip()
            if sid in {"#q2:types", "#q2:missing"}:
                continue
            if len(row) <= col:
                raise RuntimeError(f"Truncated metadata row for {sid}")
            if sid.upper().lstrip("S") == "5_3" or any(
                "DISCARD" in cell.upper() for cell in row
            ):
                continue
            records.append((sid, row[col].strip()))
    ids = [sid for sid, _ in records]
    if len(ids) != len(set(ids)):
        raise RuntimeError("Duplicate sample IDs in metadata")
    if len(records) != 11:
        raise RuntimeError(f"Expected 11 retained samples; metadata has {len(records)}: {ids}")
    groups = Counter(group for _, group in records)
    if sorted(groups.values()) != [2, 3, 3, 3]:
        raise RuntimeError(f"Expected group sizes 2,3,3,3; got {dict(groups)}")
    target.parent.mkdir(parents=True, exist_ok=True)
    expected = "#SampleID\tTreatment\n" + "".join(
        f"{sid}\t{tr}\n" for sid, tr in records
    )
    if target.exists() and target.read_text(encoding="utf-8") != expected:
        raise RuntimeError(f"Existing metadata differs from this run: {target}")
    target.write_text(expected, encoding="utf-8")
    print(f"Metadata: {len(records)} samples, group sizes: {dict(groups)}", flush=True)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("marker", choices=("16S", "18S"))
    parser.add_argument("metric", choices=ALL)
    parser.add_argument("--permutations", type=int, default=9999)
    parser.add_argument("--rpca-matrix", type=Path, default=None,
        help="Required only for rpca. Existing DEICODE DistanceMatrix .qza")
    args = parser.parse_args()

    if args.permutations < 99:
        parser.error("At least 99 permutations required")
    actual_env = os.environ.get("CONDA_DEFAULT_ENV")
    if actual_env != "qiime2-boots-2025.4":
        parser.error("Activate qiime2-boots-2025.4 before running this script "
                     f"(current: {actual_env!r})")
    base = Path.cwd()
    marker, metric = args.marker, args.metric
    source = base / "Q2_BOOTS_INDIVIDUAL_N100" / marker
    scratch = Path.home() / "qiime2_scratch"
    result_root = source / f"postprocessing_perm{args.permutations}"
    metadata = build_metadata(base / marker / "metadata.tsv",
                              result_root / "metadata-treatment.tsv")
    logfile = result_root / "commands.log"
    result_root.mkdir(parents=True, exist_ok=True)

    if metric in ALPHA:
        art = source / "alpha" / f"{metric}.qza"
        dest = result_root / "alpha" / metric
        dest.mkdir(parents=True, exist_ok=True)
        if not art.is_file():
            raise FileNotFoundError(f"Missing precomputed q2-boots alpha artifact: {art}")

        run(["qiime", "metadata", "tabulate",
             "--m-input-file", art,
             "--o-visualization", dest / f"{metric}_values.qzv"],
            dest=dest / f"{metric}_values.qzv", scratch=scratch, log=logfile)
        run(["qiime", "diversity", "alpha-group-significance",
             "--i-alpha-diversity", art,
             "--m-metadata-file", metadata,
             "--o-visualization", dest / f"{metric}_kruskal_wallis.qzv"],
            dest=dest / f"{metric}_kruskal_wallis.qzv", scratch=scratch, log=logfile)
        run(["qiime", "tools", "export",
             "--input-path", art,
             "--output-path", dest / "exported_alpha_values"],
            dest=dest / "exported_alpha_values", scratch=scratch, log=logfile)

    else:
        if metric == "rpca":
            if args.rpca_matrix is None:
                parser.error("rpca requires --rpca-matrix /path/to/existing-rpca.qza")
            art = args.rpca_matrix.expanduser().resolve()
            subfolder = "rpca"
        else:
            art = source / "beta" / f"{metric}.qza"
            subfolder = "beta"
        if not art.is_file():
            raise FileNotFoundError(f"Missing precomputed distance matrix: {art}")
        dest = result_root / subfolder / metric
        dest.mkdir(parents=True, exist_ok=True)
        if metric != "rpca":
            pcoa = dest / f"{metric}_pcoa.qza"
            run(["qiime", "diversity", "pcoa",
                 "--i-distance-matrix", art,
                 "--o-pcoa", pcoa],
                dest=pcoa, scratch=scratch, log=logfile)
            run(["qiime", "emperor", "plot",
                 "--i-pcoa", pcoa,
                 "--m-metadata-file", metadata,
                 "--o-visualization", dest / f"{metric}_emperor.qzv"],
                dest=dest / f"{metric}_emperor.qzv", scratch=scratch, log=logfile)
            run(["qiime", "tools", "export",
                 "--input-path", pcoa,
                 "--output-path", dest / "exported_pcoa"],
                dest=dest / "exported_pcoa", scratch=scratch, log=logfile)

        run(["qiime", "tools", "export",
             "--input-path", art,
             "--output-path", dest / "exported_distances"],
            dest=dest / "exported_distances", scratch=scratch, log=logfile)

        for method in ("permanova", "permdisp"):
            viz = dest / f"{metric}_{method}_global_pairwise_p{args.permutations}.qzv"
            run(["qiime", "diversity", "beta-group-significance",
                 "--i-distance-matrix", art,
                 "--m-metadata-file", metadata,
                 "--m-metadata-column", "Treatment",
                 "--p-method", method,
                 "--p-permutations", str(args.permutations),
                 "--p-pairwise",
                 "--o-visualization", viz],
                dest=viz, scratch=scratch, log=logfile)
    print(f"\nCOMPLETE: {marker} {metric}\nResults: {result_root}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        print(f"\nQIIME 2 action failed (exit code {e.returncode}). "
              "No further steps were started.", file=sys.stderr)
        sys.exit(e.returncode)

"""Reproduce the Day 16 KITTI coverage audit and duplicate checks."""

import argparse
import csv
import re
import subprocess
import sys
from collections import Counter, defaultdict
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from scipy.fft import dctn


ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
KITTI_ITEM = re.compile(
    r"\d{4}_\d{2}_\d{2}/(?P<drive>\d{4}_\d{2}_\d{2}_drive_(?P<number>\d{4}))"
    r"_sync/image_(?P<camera>0[23])/data/(?P<frame>\d+)\.png"
)
DEV_DRIVES = {"0001", "0002", "0005", "0009"}
THRESHOLDS = (4, 8, 12)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def perceptual_hash(path):
    with Image.open(path) as image:
        gray = image.convert("L").resize((32, 32), Image.Resampling.LANCZOS)
        pixels = np.asarray(gray, dtype=float)
    low_frequencies = dctn(pixels, norm="ortho")[:8, :8].ravel()[1:]
    median = np.median(low_frequencies)
    return sum(1 << i for i, value in enumerate(low_frequencies) if value > median)


def speed_cell(speed):
    if speed < 5:
        return "duoi_5_m_s"
    if speed < 10:
        return "tu_5_den_duoi_10_m_s"
    return "tu_10_m_s"


def load_samples():
    frames = read_csv(EVIDENCE / "kitti_frames.csv")
    speeds = {row["sample_id"]: float(row["speed_m_s"]) for row in frames}
    if len(speeds) != len(frames):
        raise ValueError("Duplicate sample IDs in kitti_frames.csv")
    samples = {}
    for row in read_csv(ROOT / "data_manifest.csv"):
        match = KITTI_ITEM.fullmatch(row["source_item_id"])
        sample_id = row["sample_id"]
        if row["source_name"] != "KITTI Raw" or not match or sample_id in samples:
            raise ValueError(f"Invalid KITTI manifest row for {sample_id}")
        drive = match["drive"]
        if row["group_id"] != f"kitti-{drive}":
            raise ValueError(f"Drive mismatch for {sample_id}")
        frame, camera = int(match["frame"]), int(match["camera"])
        image = ROOT / "data" / "images" / f"d{int(match['number']):04d}-{camera}-{frame:04d}.jpg"
        with image.open("rb") as file:
            checksum = file_digest(file, "sha256").hexdigest()
        if row["checksum"] != checksum:
            raise ValueError(f"SHA-256 mismatch for {sample_id}")
        samples[sample_id] = {
            "path": image,
            "scene_id": f"kitti-{drive}-frame-{frame:04d}",
            "cell_id": speed_cell(speeds[sample_id]),
            "split": "dev" if match["number"] in DEV_DRIVES else "test",
            "sha256": checksum,
            "phash": perceptual_hash(image),
        }
    if set(samples) != set(speeds):
        raise ValueError("Manifest and speed metadata contain different sample IDs")
    return samples


def group_phash(samples, split, threshold):
    representatives = {}
    groups = {}
    for sample_id, sample in sorted(samples.items()):
        if sample["split"] != split:
            continue
        hash_value = sample["phash"]
        nearest = min(
            ((hash_value ^ rep_hash).bit_count(), rep_id)
            for rep_id, rep_hash in representatives.items()
        ) if representatives else (threshold + 1, "")
        distance, rep_id = nearest
        if distance > threshold:
            rep_id = sample_id
            representatives[rep_id] = hash_value
        groups[sample_id] = rep_id
    return groups


def evaluate_pairs(pairs, is_grouped):
    counts = Counter()
    for row in pairs:
        predicted = is_grouped(row["left_id"], row["right_id"])
        actual = row["near_duplicate"] == "true"
        counts[predicted, actual] += 1
    tp, fp, fn, tn = (counts[True, True], counts[True, False],
                      counts[False, True], counts[False, False])
    f1 = 2 * tp / (2 * tp + fp + fn) if tp or fp or fn else 0.0
    return tp, fp, fn, tn, f1


def partition_pairs(rows, samples):
    splits = defaultdict(list)
    seen = set()
    for row in rows:
        left, right = row["left_id"], row["right_id"]
        key = tuple(sorted((left, right)))
        split = samples[left]["split"]
        if (left == right or key in seen or split != samples[right]["split"]
                or row["near_duplicate"] not in {"true", "false"}):
            raise ValueError(f"Invalid labeled pair {left}, {right}")
        seen.add(key)
        splits[split].append(row)
    if not splits["dev"] or not splits["test"]:
        raise ValueError("Both dev and test require at least one reviewed pair")
    return splits


def observations_for(samples):
    return [
        {"sample_id": sample_id, "cell_id": sample["cell_id"], "scene_id": sample["scene_id"]}
        for sample_id, sample in sorted(samples.items())
    ]


def coverage_by_cell(observations):
    images = Counter(row["cell_id"] for row in observations)
    scenes = defaultdict(set)
    for row in observations:
        scenes[row["cell_id"]].add(row["scene_id"])
    quotas = {row["cell_id"]: int(row["target"]) for row in read_csv(EVIDENCE / "quota.csv")}
    if set(images) - set(quotas) or any(target <= 0 for target in quotas.values()):
        raise ValueError("Every measured cell needs a positive quota")
    return [
        {"cell_id": cell, "images": images[cell], "verified_scenes": len(scenes[cell]),
         "target": target, "missing": max(0, target - len(scenes[cell]))}
        for cell, target in quotas.items()
    ]


def write_coverage_comparison(path, coverage, samples, poc_groups, threshold):
    # Use the representatives exported by the group's independent ImageHash tool.
    with TemporaryDirectory() as output:
        subprocess.run(
            [sys.executable, str(ROOT / "so_sanh_anh.py"), "--output", output,
             "--threshold", str(threshold)],
            cwd=ROOT, check=True, stdout=subprocess.DEVNULL,
        )
        hashes = read_csv(Path(output) / "anh_va_nhom.csv")
    if len(hashes) != len(samples) or {r["image_id"] for r in hashes} != set(samples):
        raise ValueError("ImageHash and the coverage audit must use the same sample IDs")

    methods = {
        "sha256_reps": {r["image_id"]: r["sha_representative"] for r in hashes},
        "poc_phash_reps": poc_groups,
        "imagehash_reps": {r["image_id"]: r["phash_representative"] for r in hashes},
    }
    rows = [row.copy() for row in coverage]
    for method, groups in methods.items():
        counts = Counter(samples[rep]["cell_id"] for rep in set(groups.values()))
        for row in rows:
            row[method] = counts[row["cell_id"]]
        mixed = {rep for member, rep in groups.items()
                 if samples[member]["cell_id"] != samples[rep]["cell_id"]}
        print(f"{method}: {len(set(groups.values()))} representatives, "
              f"{len(mixed)} cross-cell groups" + (f" ({', '.join(sorted(mixed))})" if mixed else ""))

    fields = ("cell_id", "images", *methods, "verified_scenes", "target", "missing")
    write_csv(path, fields, rows)
    print(f"Coverage comparison: {path}")


def print_metrics(name, stats):
    tp, fp, fn, tn, f1 = stats
    precision = f"{tp}/{tp + fp} ({tp / (tp + fp):.1%})" if tp + fp else "N/A (0 predictions)"
    recall = f"{tp}/{tp + fn} ({tp / (tp + fn):.1%})" if tp + fn else "N/A (0 positives)"
    print(f"{name}: TP={tp} FP={fp} FN={fn} TN={tn} | precision {precision} | recall {recall} | F1={f1:.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-evidence", action="store_true", help="Regenerate observations and grouping flags")
    parser.add_argument("--pair", nargs=2, metavar="SAMPLE_ID", help="Print paths for visual review")
    parser.add_argument("--coverage-csv", type=Path, metavar="PATH",
                        help="Export coverage with SHA-256 and both pHash representative counts")
    args = parser.parse_args()
    samples = load_samples()
    if args.pair:
        for sample_id in args.pair:
            print(f"{sample_id}: {samples[sample_id]['path'].relative_to(ROOT).as_posix()}")
        left, right = (samples[sample_id] for sample_id in args.pair)
        print(f"pHash Hamming distance: {(left['phash'] ^ right['phash']).bit_count()}")
        return

    observations = observations_for(samples)
    coverage = coverage_by_cell(observations)
    print("Coverage cell | images | verified scenes | target | missing")
    for row in coverage:
        print("{cell_id} | {images} | {verified_scenes} | {target} | {missing}".format(**row))
    all_scenes = {row["scene_id"] for row in observations}
    print(f"Total: {len(observations)} images, {len(all_scenes)} verified synchronized frames")
    pair_path = EVIDENCE / "pairs.csv"
    pairs = read_csv(pair_path)
    splits = partition_pairs(pairs, samples)
    scores = {}
    for candidate in THRESHOLDS:
        dev_groups = group_phash(samples, "dev", candidate)
        stats = evaluate_pairs(splits["dev"], lambda a, b: dev_groups[a] == dev_groups[b])
        scores[candidate] = stats[-1]
        print_metrics(f"Dev at Hamming <= {candidate}", stats)
    threshold = min(THRESHOLDS, key=lambda candidate: (-scores[candidate], candidate))
    print(f"Chosen threshold: {threshold}")

    groups = group_phash(samples, "dev", threshold) | group_phash(samples, "test", threshold)
    is_phash_grouped = lambda a, b: groups[a] == groups[b]
    print_metrics("Test SHA-256", evaluate_pairs(
        splits["test"], lambda a, b: samples[a]["sha256"] == samples[b]["sha256"]
    ))
    print_metrics("Test pHash", evaluate_pairs(splits["test"], is_phash_grouped))
    updated_pairs = [
        row | {"grouped": str(is_phash_grouped(row["left_id"], row["right_id"])).lower()}
        for row in pairs
    ]
    for row in updated_pairs:
        if samples[row["left_id"]]["split"] == "test" and row["grouped"] != row["near_duplicate"]:
            print(f"Test mismatch: {row['left_id']} / {row['right_id']}, grouped={row['grouped']}, "
                  f"near_duplicate={row['near_duplicate']}")
    obs_path = EVIDENCE / "observations.csv"
    if args.write_evidence:
        write_csv(obs_path, ("sample_id", "cell_id", "scene_id"), observations)
        write_csv(pair_path, ("left_id", "right_id", "grouped", "near_duplicate", "reference"), updated_pairs)
    elif observations != read_csv(obs_path) or pairs != updated_pairs:
        raise SystemExit("Saved evidence differs from the run. Use --write-evidence to regenerate it.")
    if args.coverage_csv:
        write_coverage_comparison(args.coverage_csv, coverage, samples, groups, threshold)


if __name__ == "__main__":
    main()

"""Chuẩn bị cặp kiểm chứng hoặc đánh giá sau khi gán nhãn bằng mắt."""
import argparse
import csv
import random
from collections import defaultdict
from pathlib import Path


def read(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, fields, rows):
    with Path(path).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def metrics(rows, method, threshold=0):
    tp = fp = fn = tn = 0
    for row in rows:
        actual = row["near_duplicate"].strip().lower() == "true"
        predicted = (row["sha256_giong_nhau"] == "true" if method == "SHA-256"
                     else int(row["khoang_cach_hamming"]) <= threshold)
        tp += actual and predicted
        fp += not actual and predicted
        fn += actual and not predicted
        tn += not actual and not predicted
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"method": method, "threshold": threshold if method == "pHash" else "", "n": len(rows),
            "positive": tp + fn, "negative": fp + tn, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": precision, "recall": recall, "f1": f1}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "evaluate"])
    args = parser.parse_args()
    out = Path("ket_qua")
    path = out / "cap_kiem_chung.csv"
    if args.action == "prepare":
        if path.exists():
            parser.error(f"{path} da ton tai; khong ghi de nhan da gan.")
        manifest = {r["sample_id"]: r for r in read("data_manifest.csv")}
        images = {r["image_id"]: r for r in read(out / "anh_va_nhom.csv")}
        # Cố định các chuyến vào hai tập, không để cùng chuyến xuất hiện ở cả hai.
        groups = sorted({r["group_id"] for r in manifest.values()})
        assignments = {group: ("calibration" if idx % 3 == 0 else "test") for idx, group in enumerate(groups)}
        buckets = defaultdict(list)
        for row in read(out / "so_sanh_cap.csv"):
            a, b = row["image_id_1"], row["image_id_2"]
            ga, gb = manifest[a]["group_id"], manifest[b]["group_id"]
            if assignments[ga] != assignments[gb]:
                continue
            d = int(row["khoang_cach_hamming"])
            bucket = "0-4" if d <= 4 else "5-8" if d <= 8 else "9-12" if d <= 12 else "13-64"
            buckets[(assignments[ga], bucket)].append(row)
        rng = random.Random(42)
        chosen = []
        for split, count in [("calibration", 3), ("test", 6)]:
            for bucket in ["0-4", "5-8", "9-12", "13-64"]:
                candidates = buckets[(split, bucket)]
                if len(candidates) < count:
                    parser.error(f"Khong du cap: {split} {bucket}")
                for row in rng.sample(candidates, count):
                    a, b = row["image_id_1"], row["image_id_2"]
                    chosen.append({"split": split, **row, "path_1": images[a]["path"], "path_2": images[b]["path"],
                                   "group_1": manifest[a]["group_id"], "group_2": manifest[b]["group_id"],
                                   "near_duplicate": "", "note": ""})
        write(path, ["split", "image_id_1", "image_id_2", "path_1", "path_2", "group_1", "group_2",
                     "sha256_giong_nhau", "khoang_cach_hamming", "phash_trong_nguong", "phash_cung_nhom", "near_duplicate", "note"], chosen)
        print(f"Prepared {len(chosen)} pairs in {path}; labels are blank.")
    else:
        rows = read(path)
        if len(rows) != 36 or any(r["near_duplicate"].strip().lower() not in {"true", "false"} for r in rows):
            parser.error("Can gan nhan true/false cho tat ca 36 cap truoc khi danh gia.")
        calibration = [r for r in rows if r["split"] == "calibration"]
        test = [r for r in rows if r["split"] == "test"]
        if len(calibration) != 12 or len(test) != 24:
            parser.error("Can 12 cap calibration va 24 cap test.")
        for split_rows in (calibration, test):
            if len({r["near_duplicate"].strip().lower() for r in split_rows}) != 2:
                parser.error("Moi tap can ca hai nhan true va false.")
        calibration_results = [metrics(calibration, "pHash", t) for t in (4, 8, 12)]
        best = min(calibration_results, key=lambda r: (-r["f1"], r["threshold"]))["threshold"]
        results = [{"split": "calibration", **r} for r in calibration_results]
        results += [{"split": "test", **metrics(test, method, best)} for method in ("SHA-256", "pHash")]
        write(out / "danh_gia.csv", ["split", "method", "threshold", "n", "positive", "negative", "tp", "fp", "fn", "tn", "precision", "recall", "f1"], results)
        print(f"Selected threshold: {best}; results: {out / 'danh_gia.csv'}")


if __name__ == "__main__":
    main()

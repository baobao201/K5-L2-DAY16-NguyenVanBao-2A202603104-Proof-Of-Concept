"""Tính SHA-256, pHash, so cặp và gom nhóm ảnh để thử nghiệm."""
import argparse
import csv
import hashlib
from itertools import combinations
from pathlib import Path

import imagehash
from PIL import Image, ImageOps, UnidentifiedImageError


EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/images"), help="Thư mục ảnh đầu vào")
    parser.add_argument("--manifest", type=Path, default=Path("data_manifest.csv"), help="Manifest chứa sample_id và checksum SHA-256")
    parser.add_argument("--output", type=Path, default=Path("ket_qua"), help="Thư mục chứa CSV kết quả")
    parser.add_argument("--threshold", type=int, default=8, help="Ngưỡng Hamming pHash (mặc định: 8, chỉ để thử)")
    args = parser.parse_args()
    if not 0 <= args.threshold <= 64:
        parser.error("Ngưỡng phải nằm trong khoảng 0–64.")
    if not args.input.is_dir():
        parser.error(f"Không tìm thấy thư mục ảnh: {args.input}")
    paths = sorted((p for p in args.input.rglob("*") if p.is_file() and p.suffix.lower() in EXTENSIONS),
                   key=lambda p: p.relative_to(args.input).as_posix())
    if not paths:
        parser.error("Không tìm thấy ảnh được hỗ trợ trong thư mục đầu vào.")

    try:
        with args.manifest.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            required = {"sample_id", "checksum", "rights_status", "role"}
            if not reader.fieldnames or not required.issubset(reader.fieldnames):
                parser.error("Manifest phải có cột sample_id, checksum, rights_status và role.")
            manifest = list(reader)
    except OSError as error:
        parser.error(f"Không đọc được manifest: {error}")
    selected = [row for row in manifest if row["rights_status"].strip().lower() == "allowed"
                and row["role"].strip().lower() != "excluded"]
    by_checksum = {}
    sample_ids = set()
    for row in selected:
        checksum, sample_id = row["checksum"].strip().lower(), row["sample_id"].strip()
        if not checksum or not sample_id or checksum in by_checksum or sample_id in sample_ids:
            parser.error("Manifest cần sample_id và checksum không rỗng, không trùng nhau trong các mẫu được chọn.")
        by_checksum[checksum] = row
        sample_ids.add(sample_id)
    images = []
    seen = set()
    for path in paths:
        try:
            with path.open("rb") as file:
                sha = hashlib.file_digest(file, "sha256").hexdigest()
            if sha not in by_checksum:
                continue
            if sha in seen:
                parser.error(f"Nhiều tệp ảnh có cùng checksum trong thư mục: {path}")
            with Image.open(path) as image:
                phash = imagehash.phash(ImageOps.exif_transpose(image))
        except (OSError, UnidentifiedImageError) as error:
            raise SystemExit(f"Không đọc được ảnh {path}: {error}") from error
        seen.add(sha)
        images.append({"id": by_checksum[sha]["sample_id"].strip(), "path": path.relative_to(args.input).as_posix(), "sha": sha, "phash": phash})
    missing = set(by_checksum) - seen
    if missing:
        parser.error(f"Không tìm thấy {len(missing)} ảnh được chọn trong manifest theo checksum.")
    if not images:
        parser.error("Không có ảnh được phép sử dụng trong manifest.")
    images.sort(key=lambda image: image["id"])

    sha_groups = {}
    phash_representatives = []
    for image in images:
        representative = sha_groups.setdefault(image["sha"], image)
        image["sha_rep"] = representative["id"]
        image["sha_group"] = f"sha_{list(sha_groups).index(image['sha']) + 1:03d}"
        candidates = [(image["phash"] - rep["phash"], index, rep)
                      for index, rep in enumerate(phash_representatives)]
        if candidates and min(candidates, key=lambda item: (item[0], item[1]))[0] <= args.threshold:
            _, index, rep = min(candidates, key=lambda item: (item[0], item[1]))
        else:
            index, rep = len(phash_representatives), image
            phash_representatives.append(image)
        image["phash_group"] = f"phash_{index + 1:03d}"
        image["phash_rep"] = rep["id"]

    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "anh_va_nhom.csv",
              ["image_id", "path", "sha256", "phash", "sha_group", "sha_representative", "phash_group", "phash_representative"],
              ({"image_id": i["id"], "path": i["path"], "sha256": i["sha"], "phash": str(i["phash"]),
                "sha_group": i["sha_group"], "sha_representative": i["sha_rep"],
                "phash_group": i["phash_group"], "phash_representative": i["phash_rep"]} for i in images))
    write_csv(args.output / "so_sanh_cap.csv",
              ["image_id_1", "image_id_2", "sha256_giong_nhau", "khoang_cach_hamming", "phash_trong_nguong", "phash_cung_nhom"],
              ({"image_id_1": a["id"], "image_id_2": b["id"],
                "sha256_giong_nhau": str(a["sha"] == b["sha"]).lower(),
                "khoang_cach_hamming": a["phash"] - b["phash"],
                "phash_trong_nguong": str(a["phash"] - b["phash"] <= args.threshold).lower(),
                "phash_cung_nhom": str(a["phash_group"] == b["phash_group"]).lower()}
               for a, b in combinations(images, 2)))
    print(f"Processed {len(images)} images, {len(images) * (len(images) - 1) // 2} pairs.")
    print(f"SHA-256 groups: {len(sha_groups)}; pHash groups: {len(phash_representatives)} (threshold {args.threshold}).")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()

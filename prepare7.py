"""Combine existing held-out splits with two new denominations in a separate tree."""
import csv
import random
import shutil
from prepare_data import ROOT, SPLIT, EXTENSIONS, prepare_one, hamming, SEED

BASE = ROOT / "data7"
OLD = {"coin_10", "note_50", "note_100", "note_500", "note_1000"}
NEW = {"note_2000", "note_5000"}


def prepare():
    subsets = ("train", "val", "test")
    for subset in subsets:
        for label in sorted(OLD):
            if not any((SPLIT / subset / label).glob("*.jpg")):
                raise SystemExit(f"Нет старых данных в data/split/{subset}/{label}. Восстановите исходное разбиение.")
    output = BASE / "split"
    marker = output / ".generated7"
    if output.exists() and not marker.exists() and any(output.iterdir()):
        raise SystemExit("В data7/split есть пользовательские файлы. Сохраните их отдельно.")
    if marker.is_file():
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)
    marker.touch()
    rows = []
    for subset in subsets:
        for label in sorted(OLD):
            src = SPLIT / subset / label
            dest = output / subset / label
            dest.mkdir(parents=True)
            for path in sorted(src.glob("*.jpg")):
                shutil.copyfile(path, dest / path.name)
                rows.append((label, subset, str(path.relative_to(ROOT)), path.name))
    for label in sorted(NEW):
        folder = BASE / "raw" / label
        hashes, samples, training_series = [], [], []
        for path in sorted(folder.iterdir() if folder.exists() else [],
                           key=lambda p: (p.name.startswith(("deeplens_", "extra_train_")), p.name)):
            if path.suffix.lower() not in EXTENSIONS:
                continue
            record, image = prepare_one(path, label)
            if image is None:
                print(path.name, record["reason"])
                continue
            key = int(record["dhash"], 16)
            if any(hamming(key, other) <= 4 for other in hashes):
                print("Пропуск похожего снимка", path.name)
                continue
            hashes.append(key)
            target = training_series if path.name.startswith(("deeplens_", "extra_train_")) else samples
            target.append((record, image))
        if len(samples) < 7:
            raise SystemExit(f"Недостаточно разных фото в {folder}. Распакуйте архив данных.")
        random.Random(SEED).shuffle(samples)
        size = round(len(samples) * 0.15)
        for i, (record, image) in enumerate(samples + training_series):
            subset = "test" if i < size else "val" if i < 2 * size else "train"
            dest = output / subset / label
            dest.mkdir(parents=True, exist_ok=True)
            filename = record["md5"] + ".jpg"
            image.save(dest / filename, quality=94)
            rows.append((label, subset, record["source"], filename))
        print(label, "train", len(samples)+len(training_series)-2*size, "val", size, "test", size)
    reports = BASE / "reports"
    reports.mkdir(exist_ok=True)
    with (reports / "split_manifest.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["class", "split", "source", "filename"])
        writer.writerows(rows)

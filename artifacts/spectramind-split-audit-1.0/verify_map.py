"""Independent streaming check of a fold map. python verify_map.py corpus assignment.csv"""
import csv
import hashlib
import sys
import unicodedata
from collections import Counter
from pathlib import Path


def check(folder, assignment):
    if not __debug__ or unicodedata.unidata_version != "15.0.0":
        raise SystemExit("Use Python 3.12 without -O")
    csv.field_size_limit(20_000_000)
    rows, lengths, owners = Counter(), Counter(), {}
    with assignment.open(encoding="utf8", newline="") as stream:
        coords = csv.DictReader(stream)
        for i in range(1, 11):
            name = folder / f"Spectramind_split_{i}_fixed.csv"
            with name.open(encoding="utf-8-sig", newline="") as f:
                for j, row in enumerate(csv.DictReader(f, strict=True), 1):
                    assert row["Content"] == row["text"]
                    key = " ".join(unicodedata.normalize("NFC", row["Content"]).split())
                    if not key:
                        continue
                    entry = next(coords)
                    assert int(entry["file_number"]) == i and int(entry["data_record"]) == j
                    fold = int(entry["fold"])
                    assert 1 <= fold <= 10
                    assert owners.setdefault(key, fold) == fold
                    rows[fold] += 1
                    lengths[fold] += len(key)
        assert next(coords, None) is None
    assert len(owners) == 261686
    assert sorted(rows.values()) == [58067]*10
    assert sorted(lengths.values()) == [6178602]*7 + [6178603]*3
    print("All keys have a single fold. Counts and lengths verified.")
    with assignment.open("rb") as stream:
        print("Map SHA-256", hashlib.file_digest(stream, "sha256").hexdigest())


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]))

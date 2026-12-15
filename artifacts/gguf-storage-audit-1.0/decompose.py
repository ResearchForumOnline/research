"""Exact Q4 budget decomposition from the three archived directory summaries."""
import argparse
import csv
from inspect_gguf import HERE, emit


def read(name):
    with (HERE/name).open(encoding="utf8", newline="") as stream:
        return {r["family"]: r for r in csv.DictReader(stream) if r["label"] == "Q4"}


def main(write):
    files = read("files.csv")
    largest = read("largest.csv")
    with (HERE/"storage.csv").open(encoding="utf8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["label"] == "Q4"]
    out = [["family", "component", "excess_bits", "pct_of_gap", "additive"]]
    for family in sorted(files):
        values = files[family]
        total = int(values["file_bytes"])*8 - int(values["elements"])*4
        account = {"header_and_padding": (int(values["header_bytes"])+int(values["padding"]))*8}
        for row in rows:
            if row["family"] == family:
                account[row["storage_type"]] = int(row["bytes"])*8 - int(row["elements"])*4
        assert sum(account.values()) == total
        for kind, bits in account.items():
            out.append([family, kind, bits, f"{bits*100/total:.6f}", "yes"])
        item = largest[family]
        extra = int(item["bytes"])*8 - int(item["elements"])*4
        assert 0 <= extra <= account[item["storage"]]
        out.append([family, "largest_tensor_only", extra, f"{extra*100/total:.6f}", "no"])
    emit("q4_gap.csv", out, write)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    main(ap.parse_args().write)

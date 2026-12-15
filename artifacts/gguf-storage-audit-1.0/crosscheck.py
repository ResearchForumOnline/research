"""Optional second reader for pinned directories. Requires gguf==0.19.0."""
import csv
import sys
from pathlib import Path
from math import prod
from importlib.metadata import version
from gguf import GGUFReader, GGMLQuantizationType, GGML_QUANT_SIZES
from inspect_gguf import HERE, parse, materialize


class DirectoryReader(GGUFReader):
    """Stop before mapping the weight arrays. Some inputs contain only the prefix."""
    def _build_tensors(self, start_offs, fields):
        self.header_end = int(start_offs)
        self.directory = []
        for record in fields:
            values = record.parts
            kind = GGMLQuantizationType(int(values[4][0]))
            block, width = GGML_QUANT_SIZES[kind]
            shape = tuple(int(x) for x in values[3])
            count = prod(shape)
            self.directory.append((int(values[5][0]), bytes(values[1]).decode("utf8"),
                                   shape, kind.name, count, count//block*width))


if __name__ == "__main__":
    if not __debug__ or version("gguf") != "0.19.0":
        raise SystemExit("Run without -O, using gguf 0.19.0.")
    folder = Path(sys.argv[1])
    total = 0
    with (HERE/"inputs.csv").open(encoding="utf8", newline="") as f:
        for row in csv.DictReader(f):
            path = materialize(folder, row, False)
            tensors, start, _, _ = parse(path, int(row["file_size"]))
            other = DirectoryReader(path)
            assert other.header_end == start and other.directory == tensors
            print(path.name, len(tensors), "matched", flush=True)
            total += len(tensors)
            del other
    print(total, "tensor entries agree")

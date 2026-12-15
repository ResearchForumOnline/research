"""Measure GGUF 3 tensor storage from pinned file beginnings. Standard library only."""
import argparse
import csv
import hashlib
import io
from filecmp import cmp
from math import prod
from pathlib import Path
import struct
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
TYPES = {0: ("F32", 1, 4), 1: ("F16", 1, 2), 8: ("Q8_0", 32, 34),
         12: ("Q4_K", 256, 144), 14: ("Q6_K", 256, 210), 30: ("BF16", 1, 2)}


def parse(path, file_size):
    with path.open("rb") as f:
        def unpack(fmt):
            return struct.unpack("<"+fmt, f.read(struct.calcsize("<"+fmt)))[0]

        def string():
            n = unpack("Q")
            if n > 2**24:
                raise ValueError("Unexpected string length")
            return f.read(n).decode("utf8")

        def value(t):
            if t == 8:
                return string()
            if t == 9:
                element = unpack("I")
                count = unpack("Q")
                if element == 9 or count > 2_000_000:
                    raise ValueError("Unexpected array")
                if element == 8:
                    for _ in range(count):
                        n = unpack("Q")
                        f.seek(n, 1)
                else:
                    f.seek(count*struct.calcsize("<"+fmt[element]), 1)
                return None
            return unpack(fmt[t])

        fmt = {0:"B", 1:"b", 2:"H", 3:"h", 4:"I", 5:"i", 6:"f", 7:"?",
               10:"Q", 11:"q", 12:"d"}
        if f.read(4) != b"GGUF" or unpack("I") != 3:
            raise ValueError("Expected little-endian GGUF v3")
        nt, nm = unpack("Q"), unpack("Q")
        meta = {}
        for _ in range(nm):
            key = string()
            meta[key] = value(unpack("I"))
        align = meta.get("general.alignment", 32)
        table = []
        for _ in range(nt):
            name = string()
            dims = tuple(unpack("Q") for _ in range(unpack("I")))
            kind, offset = unpack("I"), unpack("Q")
            label, block, width = TYPES[kind]
            n = prod(dims)
            assert dims[0] % block == 0 and offset % align == 0
            table.append((offset, name, dims, label, n, n//block*width))
        assert len(set(t[1] for t in table)) == nt
        header = ((f.tell()+align-1)//align)*align
    assert header <= path.stat().st_size
    cursor = padding = 0
    for start, name, dims, label, n, length in sorted(table):
        assert start == ((cursor+align-1)//align)*align, (name, start, cursor)
        padding += start-cursor
        cursor = start+length
    assert cursor <= file_size-header <= ((cursor+align-1)//align)*align
    padding += file_size-header-cursor
    return table, header, padding, meta


def emit(name, rows, write):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    p = HERE/name
    if write:
        p.write_bytes(buf.getvalue().encode())
    elif p.read_text(encoding="utf8") != buf.getvalue():
        raise SystemExit("Mismatch in " + name)
    print(name, len(rows)-1, "rows")


def materialize(folder, r, fetch):
    path = folder/(r["group"]+"_"+r["variant"]+".dat")
    size = int(r["sample_bytes"])
    if fetch and not path.exists():
        url = ("https://huggingface.co/shafire/"+r["repo"]+"/resolve/"
               +r["revision"]+"/"+r["filename"])
        headers = {} if size == int(r["file_size"]) else {"Range": f"bytes=0-{size-1}"}
        with urlopen(Request(url, headers=headers), timeout=180) as response:
            data = response.read(size)
        assert hashlib.sha256(data).hexdigest() == r["sample_sha256"]
        with path.open("xb") as f:
            f.write(data)
    assert path.stat().st_size == size
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == r["sample_sha256"]
    if size == int(r["file_size"]):
        assert r["sample_sha256"] == r["lfs_sha256"]
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--fetch", action="store_true", help="fetch any missing inputs")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    if not __debug__:
        raise SystemExit("Run without -O")
    if args.fetch:
        args.folder.mkdir(parents=True, exist_ok=True)
    with (HERE/"inputs.csv").open(encoding="utf8", newline="") as f:
        inputs = list(csv.DictReader(f))
    by_name = {}
    biggest = [["family","label","file_type","adapter_type","architecture","largest_tensor",
                "storage","elements","bytes","pct_file"]]
    table = [["family","label","tensors","elements","file_bytes","header_bytes",
              "padding","tensor_bytes","bits_per_element","shape_hash"]]
    counts = [["family","label","storage_type","tensors","elements","bytes"]]
    pairs = [["family","label","same_names_and_shapes","same_lfs_id","file_reduction_pct",
              "measured_bytes","predicted_bytes","error_pct_of_actual"]]
    for r in inputs:
        path = materialize(args.folder, r, args.fetch)
        nbytes = int(r["file_size"])
        tensors, header, padding, meta = parse(path, nbytes)
        name = r["group"], r["variant"]
        item = max(tensors, key=lambda t:t[5])
        biggest.append([*name,meta.get("general.type",""),meta.get("adapter.type",""),
                        meta.get("general.architecture",""),item[1],item[3],item[4],item[5],
                        f"{100*item[5]/nbytes:.6f}"])
        topology = sorted((t[1], t[2]) for t in tensors)
        fp = hashlib.sha256(repr(topology).encode()).hexdigest()
        n = sum(t[4] for t in tensors)
        payload = sum(t[5] for t in tensors)
        assert nbytes == payload+header+padding
        table.append([*name,len(tensors),n,nbytes,header,padding,payload,
                      f"{8*nbytes/n:.6f}",fp])
        for tp in sorted(set(t[3] for t in tensors)):
            subset = [t for t in tensors if t[3] == tp]
            counts.append([*name,tp,len(subset),sum(t[4] for t in subset),
                           sum(t[5] for t in subset)])
        by_name[name] = (topology, r["lfs_sha256"], nbytes, n)
    for (family, label), (shapes, ident, actual, n) in sorted(by_name.items()):
        if label == "F16":
            continue
        old, oid, size, _ = by_name[family, "F16"]
        bits = {"Q4":4, "Q8":8}[label]
        predicted = (n*bits+7)//8
        pairs.append([family, label, shapes == old, ident == oid,
                      f"{100*(1-actual/size):.5f}",actual,predicted,
                      f"{100*(actual-predicted)/actual:.5f}"])
    assert cmp(args.folder/"AgentZero_F16.dat", args.folder/"AgentZero_Q8.dat", shallow=False)
    for fn, rows in (("files",table),("storage",counts),("pairs",pairs),("largest",biggest)):
        emit(fn+".csv",rows,args.write)


if __name__ == "__main__":
    main()

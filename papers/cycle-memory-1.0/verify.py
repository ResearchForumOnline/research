"""Integrity of packaged files, followed optionally by exact replay comparison."""
from pathlib import Path
from hashlib import sha256
import sys
root=Path(__file__).resolve().parent
def digest(f):
    return sha256(f.read_bytes()).hexdigest() if f.is_file() else None
rows=[x.split("  ",1) for x in (root/"SHA256SUMS").read_text(encoding="utf8").splitlines()]
bad=[name for value,name in rows if digest(root/name)!=value]
if bad:raise SystemExit("Missing or changed files: "+str(bad))
print(len(rows),"published checksums verified")
if len(sys.argv)>1:
    folder=Path(sys.argv[1])
    checks=[name for value,name in rows if name.startswith("results/")]
    bad=[name for name in checks if digest(root/name)!=digest(folder/Path(name).name)]
    if bad:raise SystemExit("Missing or byte-different result files: "+str(bad))
    print(len(checks),"result files reproduced byte for byte")


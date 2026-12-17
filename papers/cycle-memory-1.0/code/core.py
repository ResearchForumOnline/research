"""Public-data and deterministic result helpers."""
from pathlib import Path
import csv, json, os

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("CYCLE_RESULTS", ROOT/"results"))
OUT.mkdir(exist_ok=True, parents=True)
if not __debug__:
    raise RuntimeError("Use Python without -O so assertion tests are active.")

def save(name, rows):
    with (OUT/(name+".csv")).open("w", encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def report(name, **data):
    s=json.dumps(data, sort_keys=True, indent=2, allow_nan=False)
    (OUT/(name+".json")).write_text(s+"\n",encoding="utf-8",newline="\n")
    print(name, s)


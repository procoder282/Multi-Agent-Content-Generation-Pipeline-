import json
import sys
from pathlib import Path

variant = sys.argv[1]
for p in ("outputs/benchmark_raw.jsonl", "outputs/benchmark_judged.jsonl"):
    f = Path(p)
    if not f.exists():
        continue
    keep = [l for l in f.read_text(encoding="utf-8").splitlines()
            if l.strip() and json.loads(l)["variant"] != variant]
    f.write_text("\n".join(keep) + ("\n" if keep else ""), encoding="utf-8")
    print(p, "kept", len(keep))
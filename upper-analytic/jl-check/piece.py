"""Recompute two of the five stored pieces with the unchanged kernel and compare.

Output: pieces.json.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import _kernel

ns = _kernel.load()
stored = json.loads((_kernel.WRAPPER.parent/"E3_PRIME_INTERVAL_CERTIFICATE.json").read_text())["pieces"]
out = []
for k in (1, 4):
    s = stored[k]
    v, n = ns["integral_piece"](s["start"], s["stop"], s["width"], s["grid"])
    out.append(dict(start=s["start"], stop=s["stop"], cells=n, recomputed=str(v), stored=s["upper"]))
    assert n == s["cells"] and str(v).split(" +/-")[0] == s["upper"].split(" +/-")[0], out[-1]
    print(json.dumps(out[-1]), flush=True)
(HERE/"pieces.json").write_text(json.dumps(out, indent=1)+"\n")

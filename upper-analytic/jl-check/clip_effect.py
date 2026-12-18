"""Slack added in Lean by clipping exponents at 65: J_L minus the exact unclipped maximum.

Output: clip_effect.json.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import jl_exact as L

clipped = L.slots
rows = []
for w in (0.0, 0.05, 0.1, 0.2, 0.3, 0.5):
    a = L.J_L(w)
    L.slots = lambda q, w: clipped(q, w)[:-1]     # true exponents only
    b = L.J_L(w)
    L.slots = clipped
    rows.append(dict(w=w, J_L=a, unclipped=b, increase=a-b))
    print(json.dumps(rows[-1]), flush=True)
(HERE/"clip_effect.json").write_text(json.dumps(rows, indent=1)+"\n")

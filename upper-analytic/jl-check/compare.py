"""Compare the independent J_L (jl_exact.py) with the stored kernel's cell bound J_*.

The kernel is evaluated on a cell of width 1e-9 at each frequency, with the
grid used by the stored certificate (600 below 0.3, none above).
Output: compare_points.json.
"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import jl_exact as L
import _kernel

ns = _kernel.load()
checks = dict(Z_lean=L.Z, two_pi_kappa_code=[1/ns["GAUSS_C"][1], 1/ns["GAUSS_C"][0]], g=[], P=[])
for q in (2, 3, 509):
    rec = [r for r in ns["records"] if r["q"] == q][0]
    for w in (0.0, 0.2, 7.0):
        checks["g"].append(dict(q=q, w=w, lean=L.majorant(q, w),
                                code_upper=float(ns["g_upper"](rec, np.array([w]))[0])))
    sl = L.slots(q, 0.2)
    Pc = ns["local_upper"](rec, np.array([0.2]), np.array([0.0]))
    checks["P"].append(dict(q=q, w=0.2, cut=rec["cutoff"],
                            max_lean_minus_code=max(sl[j][2]-float(Pc[j][0]) for j in range(len(Pc)))))

ws = [0, 1e-4, 1e-3, 0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.25,
      0.2999, 0.3, 0.4, 0.5]
rows = []
for w in ws:
    jl = L.J_L(w)
    lo, hi = np.array([float(w)]), np.array([float(w)+1e-9])
    simple = float(ns["single_and_coupled"](lo, hi, 0)[0])
    star = float(ns["single_and_coupled"](lo, hi, 600)[0]) if w < 0.3 else simple
    rows.append(dict(w=w, J_L=jl, J_star=star, ratio=jl/star, J_L_le_J_star=jl <= star))
    print(json.dumps(rows[-1]), flush=True)
assert all(r["J_L_le_J_star"] for r in rows)
assert all(c["lean"] <= c["code_upper"] for c in checks["g"])
assert all(c["max_lean_minus_code"] <= 0 for c in checks["P"])
(HERE/"compare_points.json").write_text(json.dumps(dict(checks=checks, points=rows), indent=1)+"\n")
print("all checks passed")

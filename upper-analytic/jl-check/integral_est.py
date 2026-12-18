"""Non-rigorous Simpson estimate of the integral of J_L on [0, 0.3] and [0.3, 0.5].

Output: J_L_samples_0_05.json (samples and the two estimates).
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.integrate import simpson
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import jl_exact as L

x1 = np.linspace(0, .3, 121); x2 = np.linspace(.3, .5, 41)
y1 = [L.J_L(float(w)) for w in x1]
y2 = [y1[-1]] + [L.J_L(float(w)) for w in x2[1:]]
res = dict(int_0_03=float(simpson(y1, x=x1)), int_03_05=float(simpson(y2, x=x2)),
           stored_upper_0_03=6789.557326375244, stored_upper_03_05=4.435781445913552)
print(json.dumps(res))
res.update(w=[float(w) for w in np.concatenate([x1, x2[1:]])], J_L=y1+y2[1:])
(HERE/"J_L_samples_0_05.json").write_text(json.dumps(res)+"\n")

"""Independent evaluation of the Lean envelope J_L = Mode.maximal.envelope.

Follows the Lean definitions literally (DivisorPowers, DivisorClip,
DivisorBoxes, DivisorEnvelope, GaussianBell, GaussianMajorant) and does
NOT reuse the stored interval code.  The maximum over admissible box
pairs is computed exactly (up to float64 rounding) by a dynamic program
over the odd primes in decreasing order that keeps every state which
could still be optimal: states dominated componentwise, or lying inside
the convex hull of the others, are dropped (the value function is
monotone, convex and symmetric under swapping the two sides).
"""
import math, sys, json, time
import numpy as np
from scipy.integrate import quad
from scipy.spatial import ConvexHull

A, H, MARG, C = 3/50, 11/125, 1/200, 1/1280000   # Mode.maximal: t=a, h=eta
CLIP = 65                                         # Box = Fin 512 -> Fin 66


def primes_below(n):
    s = bytearray([1])*n; s[0:2] = b"\0\0"
    for i in range(2, int(n**.5)+1):
        if s[i]: s[i*i::i] = bytearray(len(s[i*i::i]))
    return [i for i in range(n) if s[i]]


PR = primes_below(512)
assert len(PR) == 97
# GaussianBell.Z a = int_{-m}^{m} exp(a v) * sqrt(pi/c) exp(-v^2/(4c)) dv
Z = quad(lambda v: math.exp(A*v)*math.sqrt(math.pi/C)*math.exp(-v*v/(4*C)),
         -MARG, MARG, points=[0], epsabs=0, epsrel=1e-13, limit=200)[0]


def majorant(q, w):                 # GaussianMajorant.majorant a q w (q>0)
    lev = math.exp(A*(-math.log(q)-MARG))
    amp = min((math.exp(A*MARG)-lev)/A, (math.exp(A*MARG)+lev)/math.sqrt(A*A+w*w))
    return math.exp(-C*w*w)*amp/Z


def slots(q, w):
    """(F, N, P) for index 0..65 after clipping (DivisorClip)."""
    sig, z = q**(-H), q**(-A)*complex(math.cos(w*math.log(q)), math.sin(w*math.log(q)))
    P, s, zi = [], 0j, 1+0j
    for j in range(CLIP):           # P q j w = sigma^j |sum_{i<=j} wave^i|
        s += zi; zi *= z
        P.append(sig**j*abs(s))
    out = []
    for j in range(CLIP):
        F = q**(-(H+A)*j)
        N = 0.0 if j == 0 else sig*P[j-1]
        out.append((F, N, P[j]))
    out.append((q**(-(H+A)*CLIP), sig, 1.0))   # clipF uses F at 65, clipN, clipP
    return out


def undominated(tr):
    """Drop slots j>=1 dominated in (F,N,P) by another slot j>=1."""
    keep = []
    for i, a in enumerate(tr):
        if i == 0: continue
        if any(b[0] >= a[0] and b[1] >= a[1] and b[2] >= a[2] and b != a
               for k, b in enumerate(tr) if k and k != i):
            continue
        keep.append(a)
    return keep


def pareto(X):
    X = X[np.lexsort(X.T[::-1])[::-1]]
    keep = np.ones(len(X), bool)
    for i in range(len(X)):
        if not keep[i]: continue
        dom = np.all(X[i] >= X, axis=1) & np.any(X[i] > X, axis=1)
        dom[i] = False
        keep &= ~dom
    return X[keep]


def prune(X):
    # canonical side order (value is symmetric), exact duplicates, Pareto, hull
    swap = X[:, [2, 3, 0, 1]]
    X = np.where((X[:, 0] < X[:, 2])[:, None], swap, X)
    X = np.unique(X, axis=0)
    if len(X) > 6:
        try:
            X = X[ConvexHull(X).vertices]
        except Exception:
            pass
    return pareto(X)


def J_L(w, stats=None):
    X = np.array([[0.0, 1.0, 0.0, 1.0]])
    for q in PR[:0:-1]:                    # odd primes, decreasing
        g = majorant(q, w)
        tr = undominated(slots(q, w))
        new = [X]
        for F, N, P in tr:
            a = X.copy(); a[:, 0] = F*X[:, 0]+g*N*X[:, 1]; a[:, 1] = P*X[:, 1]
            new.append(a)
            b = X.copy(); b[:, 2] = F*X[:, 2]+g*N*X[:, 3]; b[:, 3] = P*X[:, 3]
            new.append(b)
        X = prune(np.vstack(new))
        if stats is not None: stats.append(len(X))
    g2, s2 = majorant(2, w), slots(2, w)
    F1, N1, _ = s2[1]
    one = lambda S, R: F1*S+g2*N1*R                       # index 1 at 2
    many = lambda S, R: np.max([F*S+g2*N*R for F, N, _ in s2[2:]], axis=0)  # index>=2
    val = np.maximum(one(X[:, 0], X[:, 1])+many(X[:, 2], X[:, 3]),
                     many(X[:, 0], X[:, 1])+one(X[:, 2], X[:, 3]))
    return float(val.max())


if __name__ == "__main__":
    ws = [float(x) for x in sys.argv[1:]] or [0.0]
    for w in ws:
        st = []; t0 = time.time()
        v = J_L(w, st)
        print(json.dumps(dict(w=w, J_L=v, max_states=max(st), secs=round(time.time()-t0, 2))), flush=True)

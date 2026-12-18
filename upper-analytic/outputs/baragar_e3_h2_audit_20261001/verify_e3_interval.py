"""E3 Fourier--Rankin enclosure.

Arb certifies all constants and infinite tails. Vector arithmetic uses outward
binary64 intervals, including polynomial (not libm) sin/cos and exp. No reference
file is changed. The result is an upper integral, not a midpoint estimate.
"""
from pathlib import Path
from fractions import Fraction as F
from math import factorial
import argparse
import json
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".exact_deps"))
import numpy as np
from flint import arb, ctx
ctx.prec = 192
np.seterr(over="raise", invalid="raise", divide="raise")
PIN, NIN = np.inf, -np.inf


def ar(x):
    x = F(x)
    return arb(x.numerator) / arb(x.denominator)


def down(x):
    return np.nextafter(x, NIN)


def up(x):
    return np.nextafter(x, PIN)


def bounds(x):
    """Certify the outward float conversion against exact binary rationals."""
    y = float(x)
    lo, hi = float(down(y)), float(up(y))
    assert ar(F(lo)) < x and ar(F(hi)) > x, (x, lo, hi)
    return lo, hi


def add(x, y):
    return down(x[0] + y[0]), up(x[1] + y[1])


def neg(x):
    return -x[1], -x[0]


def sub(x, y):
    return add(x, neg(y))


def mul(x, y):
    z = [x[0]*y[0], x[0]*y[1], x[1]*y[0], x[1]*y[1]]
    lo, hi = z[0], z[0]
    for v in z[1:]:
        lo, hi = np.minimum(lo, v), np.maximum(hi, v)
    return down(lo), up(hi)


def div(x, y):
    assert np.all(y[0] > 0)
    return mul(x, (down(1/y[1]), up(1/y[0])))


def square(x):
    a, b = x
    lo = np.where((a <= 0) & (b >= 0), 0, np.minimum(a*a, b*b))
    return np.maximum(0, down(lo)), up(np.maximum(a*a, b*b))


def root(x):
    assert np.all(x[1] >= 0)
    lower_target = np.maximum(0, x[0])
    lo = np.maximum(0, down(down(np.sqrt(lower_target))))
    hi = up(up(np.sqrt(x[1])))
    # Verify the square-root endpoints instead of relying only on libm accuracy.
    assert np.all((lo == 0) | (up(lo*lo) <= lower_target))
    assert np.all(down(hi*hi) >= x[1])
    return lo, hi


PI2 = bounds(arb.pi()/2)
LN2 = bounds(arb(2).log())
COS_COEF = [bounds(ar(F((-1)**j, factorial(2*j)))) for j in range(11)]
SIN_COEF = [bounds(ar(F((-1)**j, factorial(2*j+1)))) for j in range(11)]
EXP_COEF = [bounds(ar(F(1, factorial(j)))) for j in range(22)]
# Certify against the actual binary64 bounds and remainders used below.
assert ar(F(.8))**22 / factorial(22) < ar(F(1e-22))
assert ar(F(.8))**23 / factorial(23) < ar(F(1e-23))
assert ar(F(.71))**22 / factorial(22)*arb(1).exp() < ar(F(1e-23))


def poly(z, coefficients):
    value = coefficients[-1]
    for c in coefficients[-2::-1]:
        value = add(mul(value, z), c)
    return value


def cos_interval(x):
    # The chosen integer need not be nearest: the residual check is definitive.
    k = np.rint((x[0]/2 + x[1]/2) / (PI2[0]/2+PI2[1]/2))
    assert np.all(np.abs(k) < 2**52)
    r = sub(x, mul((k, k), PI2))
    assert np.all(np.maximum(np.abs(r[0]), np.abs(r[1])) < .8)
    z = square(r)
    c = add(poly(z, COS_COEF), (-1e-22, 1e-22))
    s = add(mul(r, poly(z, SIN_COEF)), (-1e-23, 1e-23))
    quadrant = k.astype(np.int64) % 4
    lo = np.select([quadrant == 0, quadrant == 1, quadrant == 2],
                   [c[0], -s[1], -c[1]], default=s[0])
    hi = np.select([quadrant == 0, quadrant == 1, quadrant == 2],
                   [c[1], -s[0], -c[0]], default=s[1])
    return np.maximum(-1, lo), np.minimum(1, hi)


def exp_interval(x):
    k = np.floor((x[0]/2+x[1]/2)/(LN2[0]/2+LN2[1]/2))
    r = sub(x, mul((k, k), LN2))
    assert np.all(np.maximum(np.abs(r[0]), np.abs(r[1])) < .71)
    value = add(poly(r, EXP_COEF), (-1e-23, 1e-23))
    scale = np.ldexp(np.ones_like(k), k.astype(np.int64))
    return mul(value, (scale, scale))


def primes_to(n):
    s = [True]*(n+1)
    s[:2] = [False, False]
    for q in range(2, n+1):
        if s[q]:
            for j in range(q*q, n+1, q):
                s[j] = False
    return [q for q in range(2, n+1) if s[q]]


t, eta, m, h = F(233,2500), F(17,250), F(1,200), F(1,800)
gamma = t+eta
at, ae, am, ah = map(ar, [t, eta, m, h])

# Gaussian majorant normalization, directly evaluated by Arb erf.
normal_mass = (((am+at*ah*ah)/(ah*arb(2).sqrt())).erf()
               + ((am-at*ah*ah)/(ah*arb(2).sqrt())).erf())/2
kappa = (at*at*ah*ah/2).exp()*normal_mass
C = 1/kappa
GAUSS_C = bounds(C/(2*arb.pi()))
T2 = bounds(at*at)
H2HALF = bounds(ah*ah/2)
assert arb(641)**(-ae)*(1+arb(641)**(-at)) < 1
# For q >= 641 the preceding decreasing function is < 1, so Psi = 1.
primes = primes_to(631)
records = []
for q in primes:
    aq = arb(q)
    logr = aq.log()
    r, sigma = aq**(-at), aq**(-ae)
    limit = 1
    while not sigma**limit/(1-r) < 1:
        limit += 1
    assert sigma**limit/(1-r) < 1
    assert limit < 128
    values = []
    rpot, total, deriv = arb(1), arb(1), arb(0)
    norm = arb(1)
    for e in range(limit+1):
        if e:
            rpot *= r
            norm *= sigma
            total += rpot
            deriv += e*logr*rpot
        values.append(dict(e=e, norm=bounds(norm),
                           rnext=bounds(rpot*r),
                           peak=bounds(norm*total), lip=bounds(norm*deriv),
                           F=bounds(aq**(-ar(gamma)*e))))
    # Nonfull a has N(a) = sigma*P(a-1), so include a = limit.
    gm = (at*am).exp()
    small = (-at*(logr+am)).exp()
    records.append(dict(q=q, logq=bounds(logr), r=bounds(r),
                        sigma=bounds(sigma), values=values, cutoff=limit,
                        ga=bounds((gm-small)/at),
                        gb=bounds(gm+small)))
two, odds = records[0], records[1:]
TAIL_CLASS = bounds(arb(2)**(-ar(gamma))+arb(2)**(-ar(2*gamma)))
assert ar(F(TAIL_CLASS[1])) < ar(F(7,4))


def g_upper(rec, left):
    denominator = root(add(T2, square((left, left))))
    ga = rec["ga"][1]
    gb = div(rec["gb"], denominator)[1]
    exponent = neg(mul(H2HALF, square((left, left))))
    gaussian = exp_interval(exponent)[1]
    return up(up(GAUSS_C[1]*np.minimum(ga, gb))*gaussian)


def local_upper(rec, center, radius):
    phase = mul((center, center), rec["logq"])
    cp = cos_interval(phase)
    r = rec["r"]
    denominator = sub(add((1,1), square(r)), mul(mul((2,2), r), cp))
    assert np.all(denominator[0] > 0)
    result = []
    for v in rec["values"]:
        e = v["e"]
        if e == 0:
            result.append(np.ones_like(center))
            continue
        ce = cos_interval(mul((e+1,e+1), phase))
        rn = v["rnext"]
        numerator = sub(add((1,1), square(rn)), mul(mul((2,2), rn), ce))
        abscenter = mul(v["norm"], root(div(numerator, denominator)))[1]
        upper = up(abscenter + up(v["lip"][1]*radius))
        result.append(np.minimum(upper, v["peak"][1]))
    return result


def single_and_coupled(left, right, grid_points):
    center = left/2+right/2
    # Grid endpoints are exactly represented floats; center rounding is covered.
    radius = up(np.maximum(up(center-left), up(right-center)))
    cell = []
    for rec in records:
        P = local_upper(rec, center, radius)
        psi = np.maximum.reduce(P)
        g = g_upper(rec, left)
        N = [up(rec["sigma"][1]*P[a-1]) for a in range(1, len(P))]
        cell.append((rec, P, psi, g, N))
    # One-sided backwards dynamic program over the odd primes.
    T = np.zeros_like(center)
    R = np.ones_like(center)
    thresholds, weights = [], []
    for rec, P, psi, g, N in cell[:0:-1]:
        threshold = up(psi*R)
        thresholds.append(threshold)
        weights.append(up(g*rec["sigma"][1]))
        old = T
        new = T.copy()
        for a, na in enumerate(N, 1):
            candidate = up(up(rec["values"][a]["F"][1]*old)
                           + up(up(g*na)*R))
            new = np.maximum(new, candidate)
        T = new
        R = threshold
    rec, P2, psi2, g2, N2 = cell[0]
    f1 = rec["values"][1]["F"][1]
    A = up(up(up(g2*rec["sigma"][1])*R)+up(f1*T))
    B = np.zeros_like(center)
    for a in range(2, len(P2)):
        candidate = up(up(rec["values"][a]["F"][1]*T)
                       + up(up(g2*N2[a-1])*R))
        B = np.maximum(B, candidate)
    # Infinite two-adic exponent tail. P(a-1)<=1 for a>=cutoff+1.
    tailF = rec["values"][-1]["F"][1]
    B = np.maximum(B, up(up(tailF*T)+up(up(g2*rec["sigma"][1])*R)))
    simple = up(A+B)
    if not grid_points:
        return simple
    # Chosen floating grids are not part of the proof of an approximation:
    # they are exact ordered endpoints covering [1, certified upper V].
    fractions = np.arange(grid_points+1, dtype=float)/grid_points
    vs = np.exp(np.log(R)[:,None]*fractions[None,:])
    vs[:,0], vs[:,-1] = 1, R
    assert np.all(vs[:,1:] >= vs[:,:-1])
    vl, vr = vs[:,:-1], vs[:,1:]
    Hv = np.zeros_like(vr)
    wb = up(R[:,None]/vl)
    Hw = np.zeros_like(wb)
    for threshold, weight in zip(thresholds, weights):
        Hv = up(Hv+up(weight[:,None]*np.minimum(threshold[:,None], vr)))
        Hw = up(Hw+up(weight[:,None]*np.minimum(threshold[:,None], wb)))
    AA = up(up(up(g2*rec["sigma"][1])[:,None]*vr)+up(f1*Hv))
    BB = np.zeros_like(vl)
    for a in range(2, len(P2)):
        coeff = up(g2*N2[a-1])
        BB = np.maximum(BB, up(up(coeff[:,None]*wb)
                               + up(rec["values"][a]["F"][1]*Hw)))
    tailcoeff = up(g2*rec["sigma"][1])
    BB = np.maximum(BB, up(up(tailcoeff[:,None]*wb)+up(tailF*Hw)))
    joined = up(AA+np.minimum(B[:,None], BB))
    coupled = np.max(joined, axis=1)
    return np.minimum(simple, coupled)


def integral_piece(start, stop, width, grid, batch=128):
    if not grid:
        batch=4096
    count = int(round((stop-start)/width))
    assert count*width == stop-start or abs(count*width-(stop-start)) < 1e-9
    # Endpoints are a chosen floating partition. Widths are individually enclosed.
    edges = np.linspace(start, stop, count+1)
    assert edges[0] == start and edges[-1] == stop
    total = arb(0)
    for i in range(0, count, batch):
        l, r = edges[i:min(i+batch,count)], edges[i+1:min(i+batch,count)+1]
        assert np.all(r>l)
        y = single_and_coupled(l,r,grid)
        terms = up(up(r-l)*y)
        # Pairwise sum is not trusted as exact. All terms are nonnegative:
        # A nonnegative reduction has lower factor >=(1-u)^(n-1)
        # >=1-(n-1)u, regardless of its pairwise addition order.
        n = len(terms)
        reduction = np.sum(terms)
        eps = ar(F(1,2**53))
        enclosed = ar(F(float(reduction)))/(1-(n-1)*eps)
        total += enclosed
        if (i//batch+1)%25 == 0:
            print("piece",start,stop,"cells",min(i+batch,count),"/",count,
                  "upper",str(total),flush=True)
    return total, count


def strict_arb_max(values):
    winner=max(range(len(values)),key=lambda i: values[i])
    for i,value in enumerate(values):
        if i!=winner:
            assert values[winner]>value, ("ambiguous maximum",winner,i)
    return values[winner]


def certified_ceiling(value):
    k=int(np.ceil(float(value)))
    if not arb(k)>value:
        k+=1
    assert arb(k)>value
    return k


def analytic_tail(W):
    # Forget oscillation only beyond W, using a supremum Euler DP.
    R,T = arb(1),arb(0)
    for rec in odds[::-1]:
        q = arb(rec["q"])
        r,sigma = q**(-at),q**(-ae)
        pq = [sigma**e*sum(r**j for j in range(e+1))
              for e in range(rec["cutoff"]+1)]
        psi = strict_arb_max(pq)
        ga = ar(F(rec["gb"][1]))*ar(F(GAUSS_C[1]))
        candidates = [T]
        for a in range(1,rec["cutoff"]+1):
            candidates.append(q**(-ar(gamma)*a)*T
                              +ga*sigma*pq[a-1]*R)
        T = strict_arb_max(candidates)
        R *= psi
    rec=two
    r,sigma=arb(2)**(-at),arb(2)**(-ae)
    pq=[sigma**e*sum(r**j for j in range(e+1))
        for e in range(rec["cutoff"]+1)]
    ga=ar(F(rec["gb"][1]))*ar(F(GAUSS_C[1]))
    A=ga*sigma*R+arb(2)**(-ar(gamma))*T
    candidates=[arb(2)**(-ar(gamma)*rec["cutoff"])*T+ga*sigma*R]
    for a in range(2,rec["cutoff"]+1):
        candidates.append(arb(2)**(-ar(gamma)*a)*T+ga*sigma*pq[a-1]*R)
    B=strict_arb_max(candidates)
    # g_q(w) <= ga_q exp(-h²w²/2)/w. DP is homogeneous in all g_q.
    # Integral_W^inf exp(-h²w²/2)/w <= exp(-h²W²/2)/(h²W²).
    return (A+B)*(-ah*ah*W*W/2).exp()/(ah*ah*W*W)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--quick",action="store_true")
    parser.add_argument("--piece",type=int,default=-1)
    parser.add_argument("--grid",type=int,default=600)
    parser.add_argument("--start",type=float)
    parser.add_argument("--stop",type=float)
    parser.add_argument("--width",type=float)
    parser.add_argument("--output")
    args=parser.parse_args()
    pieces=[(0,.3,1e-5,args.grid),(.3,.5,.001,0),
            (.5,5,1e-4,0),(5,1233.8,.004,0),
            (1233.8,6400,.04,0)]
    if args.quick:
        pieces=[(0,.3,.001,80),(.3,.5,.001,0),(.5,5,.005,0),
                (5,6400,.04,0)]
    if args.piece>=0:
        pieces=[pieces[args.piece]]
    if args.start is not None:
        assert args.stop is not None and args.width is not None
        pieces=[(args.start,args.stop,args.width,0)]
    results=[]
    uppers=[]
    began=time.time()
    for start,stop,width,grid in pieces:
        upper,cells=integral_piece(start,stop,width,grid)
        uppers.append(upper)
        results.append(dict(start=start,stop=stop,width=width,grid=grid,
                            cells=cells,upper=str(upper),
                            upper_ceiling=certified_ceiling(upper),
                            elapsed=time.time()-began))
        print("FINISHED",results[-1],flush=True)
    tail=analytic_tail(6400)
    summary=dict(method="Arb constants and outward IEEE binary64 intervals",
                 precision_bits=ctx.prec,t=str(t),eta=str(eta),m=str(m),h=str(h),
                 primes=len(records),pieces=results,analytic_tail=str(tail),
                 class_tail=str(ar(F(TAIL_CLASS[1]))),quick=args.quick)
    if args.piece<0 and args.start is None:
        upper=sum(uppers,arb(0))
        K=2*(upper+tail)+ar(F(TAIL_CLASS[1]))
        summary["K_upper"]=str(K)
        summary["certifies_346731"]=bool(K<346731)
        summary["certifies_346326"]=bool(K<346326)
        if not args.quick:
            coarse=sum(result["upper_ceiling"] for result in results)
            assert tail<ar(F(3,10**9))
            coarse_K=2*coarse+ar(F(7,4))+ar(F(6,10**9))
            assert coarse_K<346326
            summary["integer_piece_sum"]=coarse
            summary["integer_certificate_K"]=346326
        print("K_UPPER",K,"CERTIFIES",K<346731,flush=True)
    if args.output:
        # Printed JSON can be saved with the normal patch workflow, not here.
        raise ValueError("The verifier does not write files; capture printed JSON.")
    print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)


if __name__=="__main__":
    main()

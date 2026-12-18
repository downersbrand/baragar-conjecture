"""Rebuild E3-prime from the retained interval kernel with new exact exponents."""
from pathlib import Path
from fractions import Fraction as F
import argparse
import hashlib
import json
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "outputs/baragar_e3_h2_audit_20261001/verify_e3_interval.py"
REPLACEMENTS = [
    ("t, eta, m, h = F(233,2500), F(17,250), F(1,200), F(1,800)",
     "t, eta, m, h = F(3,50), F(11,125), F(1,200), F(1,800)"),
    ("assert arb(641)**(-ae)*(1+arb(641)**(-at)) < 1",
     "assert arb(512)**(-ae)*(1+arb(512)**(-at)) < 1"),
    ("primes = primes_to(631)", "primes = primes_to(511)"),
]


def kernel():
    original = SOURCE.read_text(encoding="utf-8")
    transformed = original
    for old, new in REPLACEMENTS:
        assert transformed.count(old) == 1, old
        transformed = transformed.replace(old, new)
    namespace = {"__name__": "e3prime_interval_kernel", "__file__": str(SOURCE)}
    exec(compile(transformed, str(SOURCE), "exec"), namespace)
    return namespace


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fine", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    ns = kernel()
    began = time.monotonic()
    prefix = (0, .3, 1e-5, 600) if args.fine else (0, .3, 1e-4, 200)
    specifications = [prefix, (.3, .5, .001, 0), (.5, 5, 1e-4, 0),
                      (5, 1233.8, .004, 0), (1233.8, 6400, .04, 0)]
    pieces = []
    values = []
    for start, stop, width, grid in specifications:
        value, cells = ns["integral_piece"](start, stop, width, grid)
        values.append(value)
        pieces.append(dict(start=start, stop=stop, width=width, grid=grid,
                           cells=cells, upper=str(value),
                           integer_upper=ns["certified_ceiling"](value)))
    tail = ns["analytic_tail"](6400)
    class_tail = ns["ar"](F(ns["TAIL_CLASS"][1]))
    upper = 2 * (sum(values, ns["arb"](0)) + tail) + class_tail
    integer_k = ns["certified_ceiling"](upper)
    result = dict(
        status="OUTWARD_INTERVAL_E3_PRIME",
        claim="M_x(p-1)+M_x(p+1) <= K x^(3/50) (p+1)^(11/125)",
        domain="Odd integers p>=3 and 0<x<p-1",
        a="3/50", eta="11/125", m="1/200", h="1/800",
        precision_bits=ns["ctx"].prec, prime_tail_start=512,
        finite_primes=len(ns["records"]),
        maximum_exponent_cutoff=max(r["cutoff"] for r in ns["records"]),
        pieces=pieces, frequency_tail=str(tail), class_tail=str(class_tail),
        K_upper=str(upper), certified_integer_K=integer_k,
        certifies_14293=bool(upper < 14293),
        source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        wrapper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        replacements=REPLACEMENTS, fine=args.fine,
        trust_base="Analytic class decomposition and coupled Euler bound; Arb and outward IEEE basic operations",
        not_proved=["K2", "All middle primes", "Uniform saturation", "External peer review"],
        seconds=time.monotonic()-began)
    if args.output:
        assert args.output.resolve().parent == HERE
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n",
                               encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

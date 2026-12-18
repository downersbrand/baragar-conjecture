"""All atom coefficients by monic Vieta trace elimination over Z[X,Y]."""
import argparse
import hashlib
import json
import os
import struct
import time
import uuid
from pathlib import Path
from math import comb

from flint import fmpz_poly as Poly


def trace_relations(n):
    # D_{2b} is the b-th Newton sum of z² and (xy-z)².
    x = Poly([0, 1])
    trace = [Poly([2])]
    previous = [Poly([0])]
    relations = [None]
    for b in range(1, n + 1):
        curr = [Poly([]) for _ in range(b + 1)]
        if b == 1:
            curr = [-2*x, x-2]
        else:
            for s, term in enumerate(trace):
                curr[s] -= 2*x*term
                curr[s+1] += (x-2)*term
            for s, term in enumerate(previous):
                curr[s] -= term.left_shift(2)
                curr[s+1] -= 2*term.left_shift(1)
                curr[s+2] -= term
        relations.append(curr[:-1] + [curr[-1]-2])
        previous, trace = trace, curr
    return relations


def atom_rows(n, relations):
    x4 = Poly([-4, 1])
    power = Poly([1])
    source = []
    for i in range(n + 1):
        weight = (-1)**i * (2*n*comb(n+i, n-i) // (n+i))
        source.append((power * weight).left_shift(n-i))
        power *= x4
    for a in range(n//2):
        coeff = [p.left_shift(a) for p in source]
        for b in range(n, 0, -1):
            relation = relations[b]
            quotient, remainder = divmod(coeff[b], relation[b])
            for s in range(b):
                # Phi(X^s Y^b)=Phi(X^b Y^s).
                p = coeff[s] - quotient*relation[s]
                p[b] += remainder[s]
                coeff[s] = p
        result = coeff[0]
        if result.degree() > n:
            raise ArithmeticError((n, a, result.degree()))
        yield [int(result[j]) for j in range(n+1)]


def wire_row(row):
    width = max(((v if v >= 0 else ~v).bit_length()+8)//8 for v in row)
    return struct.pack('<I',width) + b''.join(v.to_bytes(width,'little',signed=True) for v in row)


def file_hash(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def run_level(n, relations, expected, out=None):
    target = out / f'N{n:04d}.btca' if out else None
    if target and target.is_file() and expected and file_hash(target) == expected:
        return dict(n=n, sha256=expected, status='verified_existing')
    start = time.perf_counter()
    temp = target.with_suffix('.'+uuid.uuid4().hex+'.part') if target else None
    f = temp.open('xb') if temp else None
    h = hashlib.sha256()
    size = 0
    try:
        def put(data):
            nonlocal size
            size += len(data)
            h.update(data)
            if f:
                f.write(data)
        put(b'BTCA2\0\0\0' + struct.pack('<III',n,n//2,n+1))
        for row in atom_rows(n,relations):
            put(wire_row(row))
        if f:
            f.close()
        digest = h.hexdigest()
        if expected and digest != expected:
            raise ArithmeticError((n, 'sealed hash mismatch', digest, expected))
        if temp:
            os.replace(temp,target)
        return dict(n=n, sha256=digest, bytes=size, matched_sealed=bool(expected),
                    seconds=round(time.perf_counter()-start,4), status='generated')
    finally:
        if f:
            f.close()
        if temp and temp.exists():
            temp.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('levels',type=int,nargs='+')
    parser.add_argument('--index',type=Path)
    parser.add_argument('--out',type=Path)
    args = parser.parse_args()
    if min(args.levels)<3:
        parser.error('levels must be at least 3')
    if args.out:
        args.out.mkdir(parents=True,exist_ok=True)
    index = json.loads(args.index.read_bytes())['levels'] if args.index else {}
    start=time.perf_counter()
    relations=trace_relations(max(args.levels))
    print(json.dumps(dict(trace_setup_s=round(time.perf_counter()-start,4))),flush=True)
    for n in sorted(set(args.levels)):
        expected=index[str(n)]['sha256'] if args.index else None
        print(json.dumps(run_level(n,relations,expected,args.out)),flush=True)


if __name__=='__main__':
    main()

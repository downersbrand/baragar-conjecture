"""Independently assemble G6 matrices, in increasing (N,m) order, from BTCA2."""
import argparse
import hashlib
import json
import os
import struct
from functools import cache
from math import comb, isqrt
from pathlib import Path

from flint import fmpz_poly

SEAL = Path(os.environ.get("BARAGAR_G6_SEAL", "baragar_g6_20261118"))
MAGIC = b"BTCM2\0\0\0"


@cache
def divisors(n):
    ds = {d for d in range(1, isqrt(n) + 1) if n % d == 0}
    return sorted(ds | {n // d for d in ds})


@cache
def annihilator(n):
    # U_{n-1}(x/2), multiplied by x for even n, in the variable X=x*x.
    h = n // 2
    coeff = [0] * (h + 1)
    for j in range((n - 1) // 2 + 1):
        coeff[h-j] = (-1)**j * comb(n-1-j, j)
    return fmpz_poly(coeff)


@cache
def primitive(n):
    p = annihilator(n)
    for d in divisors(n)[1:-1]:
        p, remainder = divmod(p, primitive(d))
        if remainder:
            raise ArithmeticError((n, d))
    return p


def excluded(n, family, kind, t):
    return tuple(d for d in divisors(n)[1:] if
                 (family == "plus" and d == 2) or
                 (d % t == 0 and
                  (kind == "U" or d % 2 == 0 or divisors(d)[1] < t)))


def read_table(path, n, index):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != index[str(n)]["sha256"]:
        raise ValueError(f"atom bytes disagree with G6 at N={n}")
    if raw[:8] != b"BTCA2\0\0\0" or struct.unpack_from("<III", raw, 8) != (n, n//2, n+1):
        raise ValueError(f"invalid table at N={n}")
    table, pos = [], 20
    view = memoryview(raw)
    for _ in range(n//2):
        w, = struct.unpack_from("<I", raw, pos)
        pos += 4
        if w < 1 or pos + w*(n+1) > len(raw):
            raise ValueError(f"invalid row width at N={n}")
        table.append([int.from_bytes(view[offset:offset+w], "little", signed=True)
                      for offset in range(pos+3*w, pos+(n+1)*w, w)])
        pos += (n+1)*w
    if pos != len(raw):
        raise ValueError(f"trailing data at N={n}")
    return table


def block(n, missing, table):
    removed = fmpz_poly([1])
    for d in missing:
        removed *= primitive(d)
    count = removed.degree()
    g, rem = divmod(annihilator(n), removed)
    if rem or count + g.degree() != n//2:
        raise ArithmeticError(n)
    out = [[] for _ in range(count)]
    reverse = fmpz_poly(list(reversed(g.coeffs())))
    for col in zip(*table):
        cv = fmpz_poly(list(col)) * reverse
        for m, row in enumerate(out):
            row.append(int(cv[g.degree()+m]))
    return out


def encode(row, pad=0):
    w = max(((x if x >= 0 else ~x).bit_length()+8)//8 for x in row)
    return struct.pack("<I", w) + b"".join(x.to_bytes(w, "little", signed=True) for x in row) + bytes(pad*w)


def assemble(man, locations, index, output=None):
    k = man["K"]
    itinerary = []
    for n in range(3, k+1):
        missing = excluded(n, man["family"], man["kind"], man["param"])
        if missing:
            itinerary.append((n, missing))
    if [n for n, _ in itinerary] != man["levels"]:
        raise ValueError("selected levels differ")
    header = MAGIC + struct.pack("<III", k, man["rows"], k-2)
    digest = hashlib.sha256(header)
    mat = None
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        mat = output.with_suffix(".partial").open("wb")
        mat.write(header)
    try:
        nr = 0
        for n, missing in itinerary:
            fn = f"N{n:04d}.btca"
            file = next((p/fn for p in locations if (p/fn).is_file()), None)
            if file is None:
                raise FileNotFoundError(fn)
            table = read_table(file, n, index)
            for row in block(n, missing, table):
                encoded = encode(row, k-n)
                digest.update(encoded)
                if mat:
                    mat.write(encoded)
                nr += 1
        if (nr, digest.hexdigest()) != (man["rows"], man["matrix_sha256"]):
            raise ValueError(f"independent matrix differs for {man['id']}")
    finally:
        if mat:
            mat.close()
    if output:
        os.replace(output.with_suffix(".partial"), output)
    return dict(id=man["id"], levels=len(itinerary), rows=nr, columns=k-2, matrix_sha256=digest.hexdigest())


def read_matrix(path):
    with Path(path).open("rb") as f:
        if f.read(8) != MAGIC:
            raise ValueError("invalid BTCM2")
        k, nr, nc = struct.unpack("<III", f.read(12))
        if nc != k-2:
            raise ValueError("invalid header")
        for _ in range(nr):
            w, = struct.unpack("<I", f.read(4))
            buf = memoryview(f.read(w*nc))
            if w == 0 or len(buf) != w*nc:
                raise ValueError("invalid matrix row")
            yield [int.from_bytes(buf[j:j+w], "little", signed=True) for j in range(0, len(buf), w)]
        if f.read(1):
            raise ValueError("trailing matrix bytes")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--id", required=True)
    ap.add_argument("--atoms", type=Path, action="append", required=True)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    cert, = (SEAL/"certificates").glob(f"*/{args.id}/manifest.json")
    index = json.loads((SEAL/"evidence/source/ATOMS_EXACT_INDEX_1588.json").read_bytes())["levels"]
    print(json.dumps(assemble(json.loads(cert.read_bytes()), args.atoms, index, args.output)))

"""Read-only G6 inputs and independent construction of the five integer problems."""
import hashlib
import json
import math
import mmap
import struct
from functools import cache
from pathlib import Path

from flint import fmpz_poly


SEAL_HASH = "b3aeb63821695e7bdb908c966c9d65c2e7276fa2709ffba1d2ad14e03b5e6a09"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inventory(root):
    data = (root / "G6_SEAL.json").read_bytes()
    require(digest(data) == SEAL_HASH, "G6 seal digest")
    members = json.loads(data)["files"]

    def sealed(name):
        raw = (root / name).read_bytes()
        require(digest(raw) == members[name]["sha256"], name)
        return raw

    ledger = json.loads(sealed("G6_LEDGER.json"))["rows"]
    idx = json.loads(sealed("evidence/source/ATOMS_EXACT_INDEX_1588.json"))["levels"]
    types = {}
    for row in ledger:
        cid = row["certificate_id"]
        (p,) = root.glob("certificates/*/" + cid + "/manifest.json")
        m = json.loads(sealed(p.relative_to(root).as_posix()))
        require(m["id"] == cid and m["n"] == m["K"]-2, "certificate identity")
        types[cid] = (m, p.parent, row["independent_matrix_check"])
    return types, idx


def width(x):
    return ((x if x >= 0 else ~x).bit_length()+8)//8


def integers(folder, m):
    raw = (folder / "integers.bin").read_bytes()
    require(digest(raw) == m["integers_sha256"] and raw[:4] == struct.pack("<I", 5), "integers digest/header")
    pos = 4
    values = []
    for _ in range(5):
        w, = struct.unpack_from("<I", raw, pos)
        field = raw[pos+4:pos+4+w]
        x = int.from_bytes(field, "little", signed=True)
        require(width(x) == w == len(field), "noncanonical integer")
        values.append(x)
        pos += 4+w
    require(pos == len(raw), "trailing bytes")
    return values


@cache
def psi(e):
    if e == 2:
        return fmpz_poly([0, 1])
    # z^{-d} Phi_e(z) = c_d + sum c_{d+i} (z^i+z^-i), y=2+z+z^-1.
    c = fmpz_poly.cyclotomic(e)
    d = c.degree()//2
    t = fmpz_poly([-2, 1])
    u, v = fmpz_poly([2]), t
    ans = fmpz_poly([c[d]])
    for i in range(1, d+1):
        ans += c[d+i]*v
        u, v = v, t*v-u
    return ans


_single_even_rows = {}


def rows_from_atoms(m, atom_dir, idx):
    k = m["K"]
    factors = [[] for _ in range(k+1)]
    for e in range(2, k+1):
        for n in range(e, k+1, e):
            factors[n].append(e)
    t = m["param"]
    keep = {e for e in range(2,k+1) if
            (m["family"] != "plus" or e != 2) and
            (e % t or (m["kind"] == "R" and e % 2 and min(factors[e]) >= t))}
    rows, levels = [], []
    for n in range(3,k+1):
        missing = [e for e in factors[n] if e not in keep]
        if not missing:
            continue
        shared = (str(atom_dir),n,idx[str(n)]["sha256"]) if missing==[2] else None
        if shared in _single_even_rows:
            levels.append(n)
            rows.append(_single_even_rows[shared]+[0]*(k-n))
            continue
        g = fmpz_poly([1])
        for e in factors[n]:
            if e in keep:
                g *= psi(e)
        d = n//2 - g.degree()
        require(d > 0, "selector degree")
        levels.append(n)
        coeff = list(map(int, g.coeffs()))
        block = [[0]*(n-2) for _ in range(d)]
        with (atom_dir / f"N{n:04d}.btca").open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
            require(digest(data) == idx[str(n)]["sha256"], f"atom digest N={n}")
            require(data[:20] == b"BTCA2\0\0\0"+struct.pack("<III", n, n//2, n+1), "BTCA shape")
            pos = 20
            for a in range(n//2):
                w, = struct.unpack_from("<I", data, pos)
                pos += 4
                row = [int.from_bytes(data[pos+j*w:pos+(j+1)*w], "little", signed=True)
                       for j in range(3,n+1)]
                pos += (n+1)*w
                for i in range(max(0,a+1-len(coeff)), min(a+1,d)):
                    v = coeff[a-i]
                    if v:
                        block[i] = [x+v*y for x,y in zip(block[i],row)]
            require(pos == len(data), "atom length")
        if shared is not None:
            require(d==1,"single missing degree")
            _single_even_rows[shared] = block[0]
        rows.extend(r+[0]*(k-n) for r in block)
    require(levels == m["levels"] and len(rows) == m["rows"], "level list")
    return rows


def matrix_problem(m, rows):
    n = m["n"]
    h = hashlib.sha256(b"BTCM2\0\0\0"+struct.pack("<III",m["K"],len(rows),n))
    for r in rows:
        w = max(map(width,r))
        h.update(struct.pack("<I",w))
        h.update(b"".join(x.to_bytes(w,"little",signed=True) for x in r))
    require(h.hexdigest()==m["matrix_sha256"], "constructed matrix digest")
    js = set(m["J"])
    require(sorted(js)==m["J"] and len(js)==n and min(js)>=0 and max(js)<len(rows), "basis rows")
    base = [rows[i] for i in m["J"]]
    other = [r for i,r in enumerate(rows) if i not in js]
    cols = m["border_columns"]
    require(len(cols)==2 and all(len(c)==n for c in cols), "border columns")
    zs = []
    for coeff in m["border_row_coefficients"]:
        require(len(coeff)==len(other), "border coefficients")
        z = [0]*n
        for a,r in zip(coeff,other):
            z = [x+a*y for x,y in zip(z,r)]
        zs.append(z)
    require(len(zs)==2, "border rows")
    # Compute all five Hadamard bounds with the same common scale.
    shifts = m["column_shifts"]
    bs = m["border_column_shift"]
    top = max(max(shifts),bs)
    exps = [2*(top-b) for b in shifts]
    norm = lambda row: sum((v*v)<<e for v,e in zip(row,exps) if v)
    norms = list(map(norm,base))
    correction = sum(shifts)-top*n
    # Original H for base used max(shifts); changing top shifts row bit lengths by 2 delta.
    require(all(norms), "zero basis row")
    H = [(1+sum(x.bit_length() for x in norms))//2+correction]
    for z in zs:
        nz = norm(z)
        require(nz, "zero border")
        for c in cols:
            s = sum((v+((u*u)<<(2*(top-bs)))).bit_length() for v,u in zip(norms,c))
            H.append((1+s+nz.bit_length())//2+correction+bs-top)
    require(H==m["H"], "five shifted Hadamard bounds")
    # All five determinants have one entry from each original column.
    cg = [math.gcd(*col) for col in zip(*base,*zs)]
    require(all(cg), "zero column")
    base = [[x//g for x,g in zip(r,cg)] for r in base]
    zs = [[x//g for x,g in zip(r,cg)] for r in zs]
    rg = [math.gcd(*r) for r in base]
    # Border expansion can omit exactly one original row factor.
    rowproduct = math.prod(rg)
    common = math.prod(cg) * (rowproduct // math.lcm(*rg))
    # Keep row factors in the GPU matrix, but remove column factors outright.
    B = [r + [cols[0][i],cols[1][i]] for i,r in enumerate(base)]
    B.extend(z+[0,0] for z in zs)
    return B, math.prod(cg), common, H

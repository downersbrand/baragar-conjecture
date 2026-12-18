"""Recover signed integer atoms from independently generated lower and upper data."""
import argparse
import hashlib
import json
import os
import struct
import time
from functools import cache
from math import comb, isqrt, prod
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

from assemble import SEAL, encode
from upper.upper_character import upper_rows

OUT = Path(os.environ.get("BARAGAR_G6_WORK", "baragar_g6_235_20261118"))


@cache
def prime(p):
    return 2 < p < 2**31 and p%2 == 1 and all(p%d for d in range(3,isqrt(p)+1,2))


def bound(n):
    return 9**(n+n//2-1) * sum(13**i * (comb(n+i,2*i) +
        (comb(n+i-1,2*i) if n+i-1>=2*i else 0)) for i in range(n+1))


class Combination:
    def __init__(self, moduli):
        if len(set(moduli)) != len(moduli) or not all(map(prime,moduli)):
            raise ValueError("the CRT moduli are not distinct primes")
        self.moduli = moduli
        self.M = prod(moduli)
        length = (self.M.bit_length()+31+len(moduli).bit_length()+15)//16 + 1
        coeff = []
        for p in moduli:
            co = self.M//p
            b = (co*pow(co,-1,p)).to_bytes(2*length,"little")
            coeff.append(np.frombuffer(b,dtype="<u2"))
        self.digits = np.asarray(coeff,dtype=np.float64)
        if (2**16-1)**2 * len(moduli) >= 2**52:
            raise ArithmeticError("the summation would exceed exact FP64 integers")

    def recover(self, residues):
        # Each nonnegative summand and each intermediate dot product is < 2^52.
        lo = np.asarray(residues & 65535,dtype=np.float64) @ self.digits
        hi = np.asarray(residues >> 16,dtype=np.float64) @ self.digits
        words = lo.astype(np.uint64)
        words[:,1:] += hi[:,:-1].astype(np.uint64)
        for k in range(words.shape[1]-1):
            words[:,k+1] += words[:,k] >> 16
            words[:,k] &= 65535
        if (hi[:,-1] != 0).any() or (words[:,-1] > 65535).any():
            raise ArithmeticError("CRT packing overflow")
        result = []
        for raw in words.astype("<u2"):
            x = int.from_bytes(raw.tobytes(),"little")%self.M
            result.append(x if 2*x < self.M else x-self.M)
        return result


@cache
def receipt(path):
    rec=json.loads(path.read_bytes())
    data=path.with_suffix(".u32")
    if data.stat().st_size != 4*rec["entries"]:
        raise ValueError(f"incomplete modular tape {path}")
    with data.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest() != rec["sha256"]:
            raise ValueError(f"damaged modular tape {path}")
    return rec


def upper(n, is_d2only):
    h=n//2
    if is_d2only:
        yield from upper_rows(n)
        return
    path=OUT/"upper"/f"U{n:04}.btcu"
    rec=json.loads(path.with_suffix(".json").read_bytes())
    digest=hashlib.sha256()
    with path.open("rb") as f:
        head=f.read(20)
        if head != b"BTCU1\0\0\0"+struct.pack("<III",n,h,n-h):
            raise ValueError("bad upper-half header")
        digest.update(head)
        for _ in range(h):
            wb=f.read(4)
            w,=struct.unpack("<I",wb)
            row=f.read(w*(n-h))
            if w==0 or len(row)!=w*(n-h):
                raise ValueError("bad upper-half row")
            digest.update(wb+row)
            yield [int.from_bytes(row[k:k+w],"little",signed=True) for k in range(0,len(row),w)]
        if f.read(1) or digest.hexdigest()!=rec["upper_sha256"]:
            raise ValueError("upper payload differs from its receipt")


def join(n, folder, plan, expected, d2only):
    h=n//2
    m=plan["needs"][str(n)]
    ps=plan["primes"][:m]
    crt=Combination(ps)
    B=bound(n)
    if crt.M<=2*B:
        raise ValueError("insufficient modulus for this level")
    tapes=[]
    for k,p in enumerate(ps):
        name=folder/f"p{k:04d}_{p}.json"
        rec=receipt(name)
        if (rec["p"],rec["k"]) != (p,k):
            raise ValueError("mislabeled modular tape")
        tapes.append(np.memmap(name.with_suffix(".u32"),mode="r",dtype="<u4",
                    offset=4*rec["offsets"][str(n)],shape=(h,h+1)))
    dest=OUT/"fresh_atoms"/f"N{n:04d}.btca"
    dest.parent.mkdir(exist_ok=True)
    tmp=dest.with_suffix(".assembling")
    digest=hashlib.sha256()
    t=time.monotonic()
    with tmp.open("wb") as f:
        head=b"BTCA2\0\0\0"+struct.pack("<III",n,h,n+1)
        f.write(head)
        digest.update(head)
        for a,hi in enumerate(upper(n,d2only)):
            residues=np.stack([tape[a] for tape in tapes],axis=1)
            lo=crt.recover(residues)
            if max(map(abs,lo))>B:
                raise ArithmeticError(f"lower bound failed at {(n,a)}")
            row=encode(lo+list(hi))
            f.write(row)
            digest.update(row)
    if digest.hexdigest()!=expected:
        raise ArithmeticError(f"atom table differs at N={n}, actual {digest.hexdigest()}, expected {expected}")
    os.replace(tmp,dest)
    meta={"N":n,"sha256":expected,"bytes":dest.stat().st_size,"lower_entries":h*(h+1),
          "upper_entries":h*(n-h),"count_moduli":m,"bound_bits":B.bit_length(),
          "modulus_bits":crt.M.bit_length(),"tape":folder.name,"seconds":round(time.monotonic()-t,2)}
    path=dest.with_suffix(".json")
    temp=path.with_suffix(".pending")
    temp.write_text(json.dumps(meta,indent=1)+"\n",encoding="utf8")
    os.replace(temp,path)


def run(args):
    index={int(k):v["sha256"] for k,v in json.loads((SEAL/"evidence/source/ATOMS_EXACT_INDEX_1588.json").read_bytes())["levels"].items()}
    d2={int(k[1:5]):v["sha256"] for k,v in json.loads((SEAL/"evidence/D2_atoms/INDEX.json").read_bytes())["levels"].items()}
    seen=0
    while True:
        todo=0
        for plan_file in sorted((OUT/"lower_tape").glob("*/plan.json")):
            plan=json.loads(plan_file.read_bytes())
            for n in plan["levels"]:
                if not args.lo<=n<=args.hi:
                    continue
                if (OUT/"fresh_atoms"/f"N{n:04d}.json").exists():
                    continue
                todo+=1
                m=plan["needs"][str(n)]
                p=plan["primes"][m-1]
                if not (plan_file.parent/f"p{m-1:04d}_{p}.json").is_file():
                    continue
                if n in index and not (OUT/"upper"/f"U{n:04d}.json").is_file():
                    continue
                join(n,plan_file.parent,plan,index[n] if n in index else d2[n],n not in index)
                seen+=1
                if seen%10==0 or seen==1:
                    print(f"joined {seen} levels; latest N={n}",flush=True)
        if not args.watch or (not todo and (OUT/"lower_tape"/args.last_band/"plan.json").is_file()):
            break
        time.sleep(8)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lo",type=int,default=3)
    parser.add_argument("--hi",type=int,default=1588)
    parser.add_argument("--watch",action="store_true")
    parser.add_argument("--last-band",default="1201-1588")
    run(parser.parse_args())

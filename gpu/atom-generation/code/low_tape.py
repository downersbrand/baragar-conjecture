"""Generate restartable prime-major exact modular input for lower-half CRT."""
import argparse
import gc
import hashlib
import json
import os
import time
from math import prod
from pathlib import Path

import numpy as np
import torch
from lower.pair_gpu import PairPlan, level_bound, primes_for

SEAL = Path(os.environ.get("BARAGAR_G6_SEAL", "baragar_g6_20261118"))
OUT = Path(os.environ.get("BARAGAR_G6_WORK", "baragar_g6_235_20261118"))


def specification():
    a = json.loads((SEAL/"evidence/source/ATOMS_EXACT_INDEX_1588.json").read_bytes())["levels"]
    d2 = json.loads((SEAL/"evidence/D2_atoms/INDEX.json").read_bytes())["levels"]
    result = {int(k):v["sha256"] for k,v in a.items()}
    for name, row in d2.items():
        n = int(name[1:5])
        if result.setdefault(n,row["sha256"]) != row["sha256"]:
            raise ValueError(f"D2 and G6 disagree at N={n}")
    return result


def atomic(path, obj):
    tmp = path.with_suffix(".pending")
    tmp.write_text(json.dumps(obj,indent=1)+"\n", encoding="utf8")
    os.replace(tmp,path)


def signature():
    root = Path(__file__).parent
    return {f:hashlib.sha256((root/f).read_bytes()).hexdigest()
            for f in ("low_tape.py","lower/pair_gpu.py","lower/pair_kernels.cu")}


def make(lo, hi, lanes):
    all_levels = specification()
    rates = OUT/"lower_tape"/f"{lo:04d}-{hi:04d}"
    rates.mkdir(parents=True,exist_ok=True)
    planpath = rates/"plan.json"
    if planpath.exists():
        planinfo = json.loads(planpath.read_bytes())
        levels = planinfo["levels"]
    else:
        levels = [n for n in sorted(all_levels) if lo<=n<=hi and
                  not any((OUT/k/f"N{n:04d}.btca").is_file()
                          for k in ("literal_small_atoms","fresh_atoms"))]
        if not levels:
            return
        planinfo = {"levels":levels,"primes":list(primes_for(max(levels))),
                    "needs":{str(n):len(primes_for(n)) for n in levels},
                    "source_sha256":signature()}
        atomic(planpath,planinfo)
    if not levels:
        return
    if planinfo["source_sha256"] != signature():
        raise ValueError("the generation code changed after the plan was committed")
    moduli = planinfo["primes"]
    for n in levels:
        req = planinfo["needs"][str(n)]
        if tuple(moduli[:req]) != primes_for(n) or not prod(moduli[:req]) > 2*level_bound(n):
            raise ValueError(f"insufficient modulus product at N={n}")
    plan = PairPlan(levels)
    for k,p in enumerate(moduli):
        needed = [n for n in levels if k<planinfo["needs"][str(n)]]
        offsets, end = {}, 0
        for n in needed:
            offsets[n] = end
            end += (n//2)*(n//2+1)
        filename = rates/f"p{k:04d}_{p}.u32"
        record = filename.with_suffix(".json")
        if record.exists():
            meta = json.loads(record.read_bytes())
            with filename.open("rb") as f:
                if meta["sha256"] != hashlib.file_digest(f,"sha256").hexdigest() or filename.stat().st_size != 4*end:
                    raise ValueError(f"damaged modular tape {filename.name}")
            continue
        work = filename.with_suffix(".writing")
        tape = np.memmap(work,mode="w+",dtype="<u4",shape=(end,))
        t = time.monotonic()
        for j in range(0,max(needed)//2+1,lanes):
            result = plan.residues(p,j,lanes)
            if result.min()<0 or result.max()>=p:
                raise ArithmeticError(f"noncanonical residue modulo {p}")
            for n in needed:
                h = n//2
                w = min(lanes,h+1-j)
                if w > 0:
                    start = offsets[n]
                    tape[start:start+h*(h+1)].reshape(h,h+1)[:,j:j+w] = result[plan.offsets[n]:plan.offsets[n]+h,:w]
        tape.flush()
        del tape
        os.replace(work,filename)
        with filename.open("rb") as f:
            digest = hashlib.file_digest(f,"sha256").hexdigest()
        atomic(record,{"p":p,"k":k,"entries":end,"sha256":digest,"offsets":offsets,"seconds":round(time.monotonic()-t,3)})
        if (k+1)%10==0 or k in (0,len(moduli)-1):
            print(f"N={lo}..{hi}: {k+1}/{len(moduli)} moduli, {time.monotonic()-t:.2f}s for last",flush=True)
    del plan
    gc.collect()
    torch.cuda.empty_cache()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bands",type=int,nargs="+",required=True)
    ap.add_argument("--from-N",type=int,default=3)
    ap.add_argument("--lanes",type=int,default=32)
    args=ap.parse_args()
    lo=args.from_N
    for hi in args.bands:
        if hi<lo:
            raise ValueError("bands must increase")
        make(lo,hi,args.lanes)
        lo=hi+1

"""Baragar review: regenerate smoke atoms on CUDA, then run frozen GPU/CRT."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
PROD = ROOT / "production"
SMOKE = ROOT / "smoke"
ATOM = ROOT / "atom-generation" / "code" / "lower"
CASE = "minus_R3_K48"
PROD_HASH = "76099390348d5c8839f5246bbd1df78a3d0187784db5b15bf49c930bc5420d3c"

def check(ok, message):
    if not ok:
        raise RuntimeError(message)

def inspect_deps():
    import flint
    import numpy as np
    import torch
    check(torch.cuda.is_available(), "NVIDIA CUDA device required; no CPU mode")
    check(torch.cuda.get_device_capability() >= (8,0), "NVIDIA compute capability >= 8.0 required")
    check(hasattr(torch.cuda,"_compile_kernel"), "PyTorch CUDA runtime lacks _compile_kernel")
    check(hasattr(torch,"_int_mm"), "PyTorch CUDA runtime lacks signed int8 matmul")
    print(f"CUDA {torch.version.cuda}; {torch.cuda.get_device_name()}; "
          f"torch {torch.__version__}; numpy {np.__version__}; python-flint {flint.__version__}",flush=True)
    return torch

def matrix_inputs():
    import source
    root=SMOKE/"seal"
    digest=lambda x:hashlib.sha256(x).hexdigest()
    blob=(root/"G6_SEAL.json").read_bytes()
    check(digest(blob)==source.SEAL_HASH,"parent seal")
    members=json.loads(blob)["files"]
    def checked(relative):
        data=(root/relative).read_bytes()
        check(digest(data)==members[relative]["sha256"],relative)
        return data
    ledger=json.loads(checked("G6_LEDGER.json"))["rows"]
    check(sum(x["certificate_id"]==CASE for x in ledger)==1,"representative not unique in ledger")
    idx=json.loads(checked("evidence/source/ATOMS_EXACT_INDEX_1588.json"))["levels"]
    (folder,)=root.glob("certificates/*/"+CASE)
    m=json.loads(checked((folder/"manifest.json").relative_to(root).as_posix()))
    check(m["id"]==CASE and m["n"]==m["K"]-2,"case identity")
    checked((folder/"integers.bin").relative_to(root).as_posix())
    return m, folder, idx

def atom_bytes(N,rows):
    check(len(rows)==N//2,"atom row count")
    data=bytearray(b"BTCA2\0\0\0"+struct.pack("<III",N,N//2,N+1))
    for row in rows:
        check(len(row)==N+1,"atom column count")
        w=max(((v if v>=0 else ~v).bit_length()+8)//8 for v in row)
        data.extend(struct.pack("<I",w))
        for v in row:
            data.extend(v.to_bytes(w,"little",signed=True))
    return data

def regenerate(out,levels,index):
    import numpy as np
    sys.path.insert(0,str(ATOM))
    from pair_gpu import PairPlan, level_bound, primes_for
    plan=PairPlan(levels)
    width=plan.n+1
    primes=primes_for(plan.n)
    total=math.prod(primes)
    check(total>2*max(level_bound(n) for n in levels),"atom CRT product too small")
    values=np.zeros((plan.rows,width),dtype=object)
    mod=1
    for p in primes:
        inv=pow(mod,-1,p)
        for j in range(0,width,32):
            stop=min(j+32,width)
            r=plan.residues(p,j,stop-j).astype(object)
            old=values[:,j:stop]
            old[:]=old+mod*((r-old)*inv%p)
        mod*=p
    check(mod==total,"atom modulus mismatch")
    values=np.where(2*values>mod,values-mod,values)
    out.mkdir()
    for n in levels:
        off=plan.offsets[n]
        tail=values[off:off+n//2,n+1:]
        check(not np.any(tail),f"N={n} degrees above N")
        rows=values[off:off+n//2,:n+1].tolist()
        check(all(abs(v)<=level_bound(n) for row in rows for v in row),f"N={n} coefficient range")
        data=atom_bytes(n,rows)
        check(hashlib.sha256(data).hexdigest()==index[str(n)]["sha256"],f"N={n} does not match sealed BTCA2")
        (out/f"N{n:04d}.btca").write_bytes(data)
    print(f"PASS regenerated {len(levels)} atom levels with CUDA DP/NTT and signed CRT; "
          f"{len(primes)} prime fields; all BTCA2 hashes match",flush=True)
    return len(primes)

def smoke(use_archived,batch,cache,out):
    sys.path.insert(0,str(PROD))
    import run as frozen
    torch=inspect_deps()
    check(frozen.verify_sources()==PROD_HASH,"production source fingerprint")
    m,folder,index=matrix_inputs()
    import types
    def compute(atoms,regen_primes):
        args=types.SimpleNamespace(matrices=None,atoms=atoms,all_moduli=True,sample=0,
                 conversion="int8",tile=32,batch=batch,cache_gib=cache,code_digest=PROD_HASH)
        result=frozen.verify(m,folder,index,frozen.prime_table(),frozen.Panel(),args)
        check(result["signed_equal"]==5 and result["fallback_primes"]==0,
              "smoke must recover five integers with no per-prime CPU fallback")
        result["mode"]="archived-atoms" if use_archived else "regenerated-atoms"
        result["atom_prime_fields"]=regen_primes
        result["input"]="bundled BTCA2 rows" if use_archived else "temporary fresh CUDA DP/NTT atom rows"
        result["compute_capability"]=list(torch.cuda.get_device_capability())
        if out:
            frozen.write(out,result)
        print(f"PASS {CASE}: {result['verified_moduli']} GPU prime fields, "
              f"5 signed integers from full CRT, 0 CPU fallback primes; "
              f"SHA-256 {result['reconstructed_integers_sha256']}",flush=True)
        return result
    if use_archived:
        compute(SMOKE/"atoms",0)
    else:
        with TemporaryDirectory(prefix="baragar-gpu-") as d:
            atoms=Path(d)/"fresh"
            k=regenerate(atoms,m["levels"],index)
            compute(atoms,k)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    s=sub.add_parser("smoke")
    s.add_argument("--archived-atoms",action="store_true",help="skip CUDA atom generation, not CUDA determinant work")
    s.add_argument("--out",type=Path)
    s.add_argument("--batch",type=int,default=24)
    s.add_argument("--cache-gib",type=float,default=.25)
    f=sub.add_parser("full")
    f.add_argument("--seal",required=True,type=Path)
    src=f.add_mutually_exclusive_group(required=True)
    src.add_argument("--atoms",type=Path)
    src.add_argument("--matrices",type=Path)
    f.add_argument("--out",required=True,type=Path)
    f.add_argument("--id",action="append",required=True)
    f.add_argument("--batch",type=int,default=24)
    f.add_argument("--cache-gib",type=float,default=.25)
    a=parser.parse_args()
    check(a.batch>0 and a.cache_gib>=0,"batch/cache")
    if a.action=="smoke":
        smoke(a.archived_atoms,a.batch,a.cache_gib,a.out)
        return 0
    inspect_deps()
    mode="--atoms" if a.atoms else "--matrices"
    data=(a.atoms or a.matrices).resolve(strict=True)
    check(data.is_dir(),"input directory expected")
    seal=a.seal.resolve(strict=True)
    output=a.out.resolve()
    check(all(not output.is_relative_to(p) for p in (data,seal,PROD)),"use a separate output directory")
    check(not output.exists(),"use a new output directory; no receipts will be reused")
    flags=[mode,str(data),"--seal",str(seal),"--out",str(output),"--batch",str(a.batch),
           "--cache-gib",str(a.cache_gib),"--conversion","int8"]
    for cid in a.id:
        flags+=["--id",cid]
    return subprocess.run([sys.executable,"-B",str(PROD/"run.py"),*flags]).returncode

if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    raise SystemExit(main())


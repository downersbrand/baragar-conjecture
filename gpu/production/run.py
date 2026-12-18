"""G6 independent all-moduli comparison. The default selection is all 235 open types."""
import argparse
import hashlib
import json
import math
import os
import time
import tempfile
from pathlib import Path

import flint
import numpy as np
import torch
from flint import fmpz

from device import Digits, Engine, Panel, direct
from packed import PackedDigits
from source import SEAL_HASH, digest, integers, inventory, matrix_problem, require, rows_from_atoms
from backend import tc_residues
import full_crt

HERE = Path(__file__).resolve().parent
BASE = Path("E:/claudecode/research_outputs/baragar_g6_235_20261118")
SEAL = BASE.with_name("baragar_g6_20261118")
CODE_FILES=("source.py","device.py","panel.cu","run.py","packed.py","backend.py","mma.cu","full_crt.py")


def prime_table():
    hi = 1<<23
    s = np.ones(hi//2,dtype=np.bool_)
    s[0] = False
    for i in range(1,math.isqrt(hi)//2+1):
        if s[i]:
            p = 2*i+1
            s[p*p//2::p] = False
    return (2*np.flatnonzero(s[(hi//4):][::-1])*-1 + hi-1).astype(np.int64)


def product_tree(ps):
    levels = [[fmpz(int(p)) for p in ps]]
    while len(levels[-1])>1:
        v = levels[-1]
        levels.append([v[i]*v[i+1] if i+1<len(v) else v[i] for i in range(0,len(v),2)])
    return levels


def sufficient(table,common,H,whole):
    h = max(H)+1
    f = fmpz(1 if whole else common)
    count = max(1,(h-f.bit_length()+2+21)//22)
    while count<=len(table):
        lv = product_tree(table[:count])
        q = lv[-1][0]
        combined = (q//q.gcd(f))*f
        if combined >= fmpz(1)<<h:
            return lv,count,combined.bit_length()
        count += max(1,(h-combined.bit_length()+23)//22)
    raise ArithmeticError("prime interval exhausted")


def remainders(values,levels):
    result = []
    for x in values:
        r = [fmpz(x)%levels[-1][0]]
        for lev in reversed(levels[:-1]):
            r = [r[i//2]%p for i,p in enumerate(lev)]
        result.append(list(map(int,r)))
    return np.array(result,dtype=np.int64).T


def source_digest():
    h = hashlib.sha256()
    for name in CODE_FILES:
        h.update((HERE/name).read_bytes())
    return h.hexdigest()


def verify_sources():
    manifest=json.loads((HERE/"SOURCE_MANIFEST.json").read_bytes())
    members={name:digest((HERE/name).read_bytes()) for name in CODE_FILES}
    code=source_digest()
    require(manifest["code_sha256"]==code and manifest["order"]==list(CODE_FILES)
            and manifest["files_sha256"]==members,"candidate source binding")
    return code


def write(path,rec):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile("wb",dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write((json.dumps(rec,indent=2)+"\n").encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
            f.close()
            if os.name=="nt":
                os.rename(tmp,path)  # Windows fails atomically if the destination exists.
            else:
                os.link(tmp,path)
        finally:
            f.close()
            tmp.unlink(missing_ok=True)


def read_btcm(path,m):
    import struct
    with path.open("rb") as f:
        require(f.read(20)==b"BTCM2\0\0\0"+struct.pack("<III",m["K"],m["rows"],m["n"]),"BTCM header")
        rows = []
        for _ in range(m["rows"]):
            w, = struct.unpack("<I",f.read(4))
            require(0<w<65536,"BTCM width")
            b = f.read(w*m["n"])
            require(len(b)==w*m["n"],"BTCM truncated")
            rows.append([int.from_bytes(b[j:j+w],"little",signed=True) for j in range(0,len(b),w)])
        require(not f.read(1),"BTCM length")
    return rows


def verify(m,folder,idx,table,panel,args):
    t0 = time.monotonic()
    rows = (read_btcm(args.matrices/(m["id"]+".btcm"),m) if args.matrices else
            rows_from_atoms(m,args.atoms,idx))
    B,col,common,H = matrix_problem(m,rows)
    del rows
    values = integers(folder,m)
    require(all(abs(x)<1<<h and x%common==0 for x,h in zip(values,H)),"integer range or content")
    require(args.all_moduli and args.sample==0,"full product required")
    lv,count,combined_bits = sufficient(table,common,H,True)
    expected = remainders([x//col for x in values],lv)
    requested_product = lv[-1][0]
    bits = requested_product.bit_length()
    del lv
    converter = PackedDigits if args.conversion=="int8" else Digits
    eng = Engine(B,panel,args.tile,args.batch,args.cache_gib,converter)
    prep = time.monotonic()-t0
    failures = 0
    transcript = hashlib.sha256()
    taken = count
    batch_proofs=[]
    for start in range(0,taken,eng.batch):
        primes = table[start:min(start+eng.batch,taken)]
        actual, fallback = tc_residues(eng,primes,fused=True)
        require(actual.shape==(len(primes),5) and np.all(actual>=0)
                and np.all(actual<primes[:,None]),"noncanonical GPU output")
        if not np.array_equal(actual,expected[start:start+len(primes)]):
            i,j = np.argwhere(actual!=expected[start:start+len(primes)])[0]
            raise ArithmeticError(f"{m['id']} prime {primes[i]}, component {j}, got {actual[i,j]}, expected {expected[start+i,j]}")
        failures += fallback
        batch_proofs.append(full_crt.batch(primes,actual))
        transcript.update(np.column_stack([primes,actual]).astype("<u4").tobytes())
        if start==0:
            # Independent direct checks including row order, both border signs and conversion.
            for i in sorted({0,len(primes)-1}):
                require(list(actual[i])==direct(B,int(primes[i])),"direct FLINT check")
        if start and start%(eng.batch*128)==0:
            print(m["id"],start,"/",taken,flush=True)
    proof=full_crt.reconstruct(batch_proofs,requested_product,max(H),col,values)
    require(proof["reconstructed_integers_sha256"]==m["integers_sha256"],"canonical five digest")
    require(verify_sources()==args.code_digest,"source changed during proof")
    elapsed = time.monotonic()-t0
    rec = dict(id=m["id"],seal_sha256=SEAL_HASH,code_sha256=args.code_digest,matrix_sha256=m["matrix_sha256"],
               integers_sha256=m["integers_sha256"],input=str(args.matrices or args.atoms),
               input_condition="Matrix arithmetic only. Match reconstructed atom receipts by level SHA-256.",
               original_atom_sha256={str(n):idx[str(n)]["sha256"] for n in m["levels"]},
               dimensions=[m["rows"],m["n"]],H=H,common_divisor_bits=common.bit_length(),
               column_content_bits=col.bit_length(),column_content_sha256=digest(col.to_bytes((col.bit_length()+7)//8,"big")),
               full_product_requested=args.all_moduli,required_moduli=count,verified_moduli=taken,
               first_prime=int(table[0]),last_checked_prime=int(table[taken-1]),
               signed_equal=5 if taken==count else 0,required_product_bits=bits,required_lcm_bits=combined_bits,
               transcript_prime_and_five_scaled_u32_sha256=transcript.hexdigest(),fallback_primes=failures,
               conversion=args.conversion,batch=eng.batch,tile=args.tile,active_row_ends=eng.last,seconds_preparation=round(prep,3),
               seconds_modular=round(elapsed-prep,3),seconds_total=round(elapsed,3),
               hardware=torch.cuda.get_device_name(),torch=torch.__version__,flint=flint.__version__)
    rec.update(schur_backend="fused_int8_3x3",column_content_hex=format(col,"x"),**proof)
    return rec


def verify_resume(r,m,folder,idx,table,args):
    """Reuse only this candidate's full receipt; recheck its entire transcript on CPU."""
    require(r["id"]==m["id"] and r["seal_sha256"]==SEAL_HASH and r["code_sha256"]==args.code_digest
            and r["schur_backend"]=="fused_int8_3x3" and r["conversion"]==args.conversion
            and r["input"]==str(args.matrices or args.atoms),"resume identity")
    require(r["matrix_sha256"]==m["matrix_sha256"] and r["dimensions"]==[m["rows"],m["n"]]
            and r["integers_sha256"]==r["reconstructed_integers_sha256"]==m["integers_sha256"]
            and r["original_atom_sha256"]=={str(n):idx[str(n)]["sha256"] for n in m["levels"]},
            "resume input binding")
    values=integers(folder,m)
    col=int(r["column_content_hex"],16)
    require(col>0 and all(v%col==0 and abs(v)<1<<h for v,h in zip(values,m["H"]))
            and col.bit_length()==r["column_content_bits"]
            and digest(col.to_bytes((col.bit_length()+7)//8,"big"))==r["column_content_sha256"],
            "resume column scale")
    levels,count,bits=sufficient(table,1,m["H"],True)
    q=int(levels[-1][0])
    require(r["H"]==m["H"] and r["full_product_requested"] is True and r["signed_equal"]==5
            and count==r["verified_moduli"]==r["required_moduli"]
            and bits==r["required_product_bits"]==r["required_lcm_bits"]
            and q>1<<(max(m["H"])+1) and digest(q.to_bytes((q.bit_length()+7)//8,"big"))==r["full_product_sha256"]
            and (int(table[0]),int(table[count-1]))==(r["first_prime"],r["last_checked_prime"]),
            "resume full product")
    actual=remainders([v//col for v in values],levels)
    transcript=np.column_stack([table[:count],actual]).astype("<u4").tobytes()
    require(digest(transcript)==r["transcript_prime_and_five_scaled_u32_sha256"]
            and [digest(full_crt.signed_field(v)) for v in values]==r["signed_field_sha256"],
            "resume five signed values or transcript")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seal",type=Path,default=SEAL)
    src = p.add_mutually_exclusive_group()
    src.add_argument("--atoms",type=Path,default=BASE/"fresh_atoms")
    src.add_argument("--matrices",type=Path)
    p.add_argument("--id",action="append")
    p.add_argument("--min-k",type=int,default=0)
    p.add_argument("--available",action="store_true",help="Select the existing complete inputs and record which selected types still lack inputs.")
    p.add_argument("--out",type=Path,default=HERE/"results")
    p.add_argument("--tile",type=int,default=32)
    p.add_argument("--batch",type=int,default=96)
    p.add_argument("--cache-gib",type=float,default=4)
    p.add_argument("--conversion",choices=("int8","fp64"),default="int8")
    p.add_argument("--all-moduli",action="store_true",default=True,help="Always use the full uniqueness modulus.")
    p.add_argument("--sample",type=int,choices=(0,),default=0,help="Full verification only.")
    p.add_argument("--shard",nargs=2,type=int,metavar=("INDEX","TOTAL"),default=(0,1))
    p.add_argument("--resume",action="store_true",help="Reuse complete per-type receipts from the same code, matrix and input path.")
    args = p.parse_args()
    args.code_digest = verify_sources()
    require(args.sample>=0 and 0<=args.shard[0]<args.shard[1],"sample/shard")
    types,idx = inventory(args.seal)
    ids = sorted(args.id or [k for k,v in types.items() if v[2]=="historical_two_prime_check" and v[0]["K"]>=args.min_k],
                 key=lambda k:(types[k][0]["K"],k))[args.shard[0]::args.shard[1]]
    table,panel = prime_table(),Panel()
    missing = []
    for cid in ids:
        m,folder,_ = types[cid]
        path = args.out/(cid+(".sample" if args.sample else "")+".json")
        if path.exists():
            require(args.resume,"receipt already exists: "+str(path))
            r = json.loads(path.read_bytes())
            verify_resume(r,m,folder,idx,table,args)
            continue
        unavailable = ([str(args.matrices/(cid+".btcm"))] if args.matrices and not (args.matrices/(cid+".btcm")).is_file() else [])
        if not args.matrices:
            unavailable = [str(n) for n in m["levels"] if not (args.atoms/f"N{n:04d}.btca").is_file()]
        if unavailable:
            missing.append(dict(id=cid,missing=unavailable))
            continue
        r = verify(m,folder,idx,table,panel,args)
        write(path,r)
        print(cid,r["verified_moduli"],r["signed_equal"],r["seconds_total"],flush=True)
    if missing:
        if args.available:
            print("missing inputs:",len(missing),"of",len(ids),flush=True)
            return
        print(json.dumps(dict(missing=missing)),flush=True)
        raise SystemExit(2)


if __name__=="__main__":
    main()

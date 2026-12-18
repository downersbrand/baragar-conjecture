"""Self-contained verifier of the arithmetic cover, reading only the archived files.
Use Python 3.10+ without -O. Default reproduces G6_COVER.json; --route p assumes p prime.
"""
from bisect import bisect_left,bisect_right
from collections import Counter
import gzip
import hashlib
import json
from math import gcd,isqrt,lcm,prod
from pathlib import Path
import sys
if not __debug__: raise SystemExit("run without -O")
ROOT=Path(__file__).resolve().parent
ODD=[q for q in range(3,398,2) if all(q%d for d in range(2,isqrt(q)+1))]
LO=10**72
HI=887*10**156
MODULI={"minus":1124388064800,"plus":74801040398884800}
D2=ROOT/"evidence/theory/D2"
def types():
    data=json.loads((ROOT/"evidence/source/WORKLIST_209.json").read_bytes())["types"]
    out={(x["family"],x["kind"],x["param"]):x["id"] for x in data}
    assert len(data)==len(out)==258
    return out
def family_params(family):
    m=MODULI[family]
    sep=[q for q in ODD if m%q==0]
    two=16 if family=="minus" else 32
    assert 2*two*27*25*49*prod(q for q in sep if q>7)==m
    return two,sep
def d2_files(family):
    records={}
    for path in D2.iterdir():
        if not path.name.startswith(("UNIVERSAL_","primepower_")): continue
        raw=path.read_bytes()
        m=json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw)
        if m.get("family",m.get("fam"))!=family: continue
        d=m["D"]
        assert d not in records
        records[d]={"D":d,"K":m["K"],"path":f"evidence/theory/D2/{path.name}",
                    "sha256":hashlib.sha256(raw).hexdigest()}
    two,sep=family_params(family)
    assert set(records)==set([two,27,25,49]+[2*q for q in sep]+([16] if family=="plus" else []))
    return records
def choose_d2(p,family,eps):
    even=(p-eps)//2
    odd=(p+eps)//2
    two,sep=family_params(family)
    if even%two: return two
    for d in (27,25,49):
        if (p*p-1)%d: return d
    for q in sep:
        if even%q:
            # All preceding odd primes in the root are on the even side.
            assert all(odd%s for s in ODD if s<q)
            return 2*q
    assert (p-eps)%MODULI[family]==0
    return None
def subset_sums(terms,mod):
    result=[0]
    for v in terms:
        result += [(s+v)%mod for s in result]
    return sorted(result)
def enumerate_omissions(family,table):
    eps=1 if family=="minus" else -1
    m=MODULI[family]
    common=lcm(m,prod(ODD))
    assert common>HI and 4*prod(ODD)>HI+1
    u=sorted(q for side,k,q in table if side==family and k=="U")
    used_r=sorted(q for side,k,q in table if side==family and k=="R")
    assert u==ODD[1:] and set(used_r)<=set(ODD)
    omitted=[q for q in ODD if q not in used_r]
    def flip(q):
        v=common//q
        assert gcd(v,q)==1 and m%q
        return (-2*eps*v*pow(v,-1,q))%common
    exceptional=[]
    classes=0
    for r in omitted:
        if m%r==0: continue
        free=[q for q in ODD if q>r and m%q]
        classes+=2**len(free)
        a0=(eps+flip(r))%common
        half=len(free)//2
        a=subset_sums([flip(q) for q in free[:half]],common)
        b=subset_sums([flip(q) for q in free[half:]],common)
        for av in a:
            start=(a0+av)%common
            for add in (0,common):
                lower=bisect_right(b,LO-start+add)
                upper=bisect_right(b,HI-start+add)
                for bv in b[lower:upper]:
                    n=(start+bv)%common
                    assert LO<n<=HI and n%m==eps%m
                    assert all((n*n-1)%q==0 for q in ODD)
                    assert next(q for q in ODD if (n+eps)%(2*q)==0)==r
                    for base in range(2,50):
                        residue=pow(base,n-1,n)
                        if residue!=1 and base<n: break
                    else: raise ValueError(("unexcluded integer",n))
                    exceptional.append({"r":r,"integer":str(n),"base":base,"fermat_remainder":str(residue)})
    assert len(exceptional)==len({x["integer"] for x in exceptional})
    return {"root_modulus":m,"root_residue":eps,"U":u,"R":used_r,"omitted_R":omitted,
            "crt_modulus":str(common),"crt_sign_assignments":classes,
            "composite_witnesses":sorted(exceptional,key=lambda x:(x["r"],int(x["integer"])))}
def route(p):
    assert LO<p<=HI and p%2
    side,eps=("minus",1) if p%4==1 else ("plus",-1)
    table=types()
    d=choose_d2(p,side,eps)
    if d is not None: return d2_files(side)[d]
    for q in ODD[1:]:
        if (p*p-1)%q: return table[side,"U",q]
    r=next(q for q in ODD if (p+eps)%(2*q)==0)
    if (side,"R",r) in table: return table[side,"R",r]
    out=json.loads((ROOT/"G6_COVER.json").read_bytes())
    return next(x for x in out["families"][side]["composite_witnesses"] if x["integer"]==str(p))
def main():
    if len(sys.argv)==3 and sys.argv[1]=="--route":
        print(json.dumps(route(int(sys.argv[2])))); return
    table=types()
    # Proves the rational upper envelope strictly contains the approved real endpoint.
    assert 887**250000>10**736891
    families={f:enumerate_omissions(f,table) for f in MODULI}
    d2={f:sorted(d2_files(f).values(),key=lambda x:x["D"]) for f in families}
    assert [len(d2[f]) for f in MODULI]==[12,16]
    d2_replay=json.loads((ROOT/"D2_EXACT_REPLAY.json").read_bytes())
    assert d2_replay["exact_signed_determinants"]==56
    assert {(r["side"],r["D"],r["K"],r["sha256"]) for r in d2_replay["rows"]}=={
        (f,r["D"],r["K"],r["sha256"]) for f,rs in d2.items() for r in rs}
    assert [len(families[f]["composite_witnesses"]) for f in MODULI]==[18,45]
    j={"claim":"Arithmetic routing to D2 or a certified U/R selector",
       "domain":{"lower_strict":str(LO),"upper_inclusive_for_integer_audit":str(HI),
                 "upper_real_join":"10^(39736891/250000)"},
       "families":families,"D2":d2,"worklist_size":len(table),
       "enumerated_composites":63,"unrouted_primes":0,"bare_258_cover":False,
       "certificates":"G6_LEDGER.json","D2_minor_replay":"D2_EXACT_REPLAY.json",
       "bare_counterexample":"DIRECT_258_COUNTEREXAMPLE.json","point_replay":"COUNTEREXAMPLE_POINT_TCP.json"}
    path=ROOT/"G6_COVER.json"
    if sys.argv[1:]==["--write"]:
        path.write_bytes((json.dumps(j,indent=1)+"\n").encode())
    else: assert not sys.argv[1:] and json.loads(path.read_bytes())==j
    print("D2 28; U/R 258; omitted candidates 18 + 45; all composite")
if __name__=="__main__": main()

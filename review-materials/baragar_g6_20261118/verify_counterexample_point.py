"""A direct finite-field certificate for the prime missed by every G6 U/R selector."""
import json
import sys
from pathlib import Path
if not __debug__: raise SystemExit("use normal Python")
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"lane5"))
import literal_exact as literal
from literal_258_witness import witness
def compute():
    data=witness()  # verifies the Pocklington certificate as well
    p=int(data["prime"])
    assert p%32==5
    orders=lambda e: ((p-1)//2)%e==0 or ((p+1)//2)%e==0
    # D=4, h=phi(4)/2=1. At N=4j the band contains [3j+1,4j].
    # For j>=3 these intervals touch, so every c>=10 is covered.
    assert not orders(4)
    all_rows=[]
    for n in range(3,53):
        poly=[1]
        for d in literal.divisors(n):
            if d>=2 and orders(d): poly=literal.mul(poly,literal.psi(d))
        deficiency=n//2+1-len(poly)
        if deficiency:
            tbl=literal.atom(n)
            for i in range(deficiency):
                row=[sum(c*tbl[i+k][j] for k,c in enumerate(poly))%p for j in range(3,n+1)]
                all_rows.append((n,i,row))
        if n<10 or len(all_rows)<n-2: continue
        # Row additions and normalizations leave independent row indices.
        basis={}; chosen=[]; pivots=[]
        for lev,idx,values in all_rows:
            row=values+[0]*(n-lev)
            for j in sorted(basis):
                if row[j]:
                    t=row[j]
                    row=[(a-t*b)%p for a,b in zip(row,basis[j])]
            j=next((k for k,v in enumerate(row) if v),None)
            if j is None: continue
            pivot=row[j]
            inv=pow(pivot,-1,p)
            basis[j]=[v*inv%p for v in row]
            chosen.append([lev,idx])
            pivots.append([j,str(pivot)])
        if len(basis)==n-2:
            return {"p":str(p),"K":n,"shape":[len(all_rows),n-2],"rank_mod_p":len(basis),
                    "actual_row_indices_N_m":chosen,"successive_pivots_column_and_value":pivots,
                    "tail_D":4,"all_degrees_covered_from":10,"uncovered_degrees_at_most":9}
    raise RuntimeError("No finite-field witness before K=52")
if __name__=="__main__":
    result=compute()
    path=ROOT/"COUNTEREXAMPLE_POINT_TCP.json"
    if sys.argv[1:]==["--write"]:
        path.write_bytes((json.dumps(result,indent=1)+"\n").encode())
    else: assert not sys.argv[1:] and json.loads(path.read_bytes())==result
    print(result["K"],result["shape"],result["rank_mod_p"])

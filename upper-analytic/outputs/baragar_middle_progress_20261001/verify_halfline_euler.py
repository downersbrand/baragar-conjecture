"""Independent-exponent all-divisor Gaussian half-line certificate.

Uses only the read-only E3 interval arithmetic primitives. All local maxima,
infinite prime/exponent tails, finite frequency cells, and the Gaussian tail
are enclosed. This script proves a number-theoretic bound, not all-prime
Baragar or all-level arithmetic saturation.
"""
from pathlib import Path
from fractions import Fraction as F
import argparse
import importlib.util
import json
import time

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "baragar_e3_h2_audit_20261001" / "verify_e3_interval.py"
spec = importlib.util.spec_from_file_location("certified_e3_primitives",SOURCE)
e3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e3)
np, arb, ar = e3.np, e3.arb, e3.ar


def constants_and_records(b,zeta):
    assert b>0 and zeta>0
    ab, az = ar(b), ar(zeta)
    am, ah = ar(F(1,200)), ar(F(1,800))
    assert arb(512)**(-az)*(1+arb(512)**(-ab)) < 1
    assert arb(2)**(-64*az)/(1-arb(2)**(-ab)) < 1
    mass = (((am+ab*ah*ah)/(ah*arb(2).sqrt())).erf()
            +((am-ab*ah*ah)/(ah*arb(2).sqrt())).erf())/2
    kappa = (ab*ab*ah*ah/2).exp()*mass
    Cgm = (ab*am).exp()/(2*arb.pi()*kappa)
    records=[]
    product_peak=arb(1)
    beta_peak=None
    checked=0
    for q in e3.primes_to(511):
        aq=arb(q)
        r, sigma = aq**(-ab), aq**(-az)
        term,total,deriv,norm=arb(1),arb(1),arb(0),arb(1)
        values=[]
        peaks=[arb(1)]
        for exponent in range(1,64):
            term*=r
            total+=term
            deriv+=exponent*aq.log()*term
            norm*=sigma
            peak=norm*total
            checked+=1
            if peak>1:
                values.append(dict(e=exponent,norm=e3.bounds(norm),
                    rnext=e3.bounds(term*r),peak=e3.bounds(peak),
                    lip=e3.bounds(norm*deriv)))
                peaks.append(peak)
            else:
                assert peak<1
            if q==2 and exponent==1:
                beta_peak=peak
        if values:
            records.append(dict(q=q,logq=e3.bounds(aq.log()),
                                r=e3.bounds(r),values=values))
        if len(peaks)>1:
            product_peak*=e3.strict_arb_max(peaks)
    assert records[0]["q"]==2
    assert any(v["e"]==1 for v in records[0]["values"])
    return dict(b2=e3.bounds(ab*ab),Cgm=e3.bounds(Cgm),
        gaussian_half=e3.bounds(ah*ah/2),h=ah,Cgm_arb=Cgm,
        joint_peak=product_peak+beta_peak,records=records,
        finite_peak_checks=checked)


def kernel_upper(left, data):
    denominator=e3.root(e3.add(data["b2"],e3.square((left,left))))
    ratio=e3.div(data["Cgm"],denominator)[1]
    exponent=e3.neg(e3.mul(data["gaussian_half"],e3.square((left,left))))
    return e3.up(ratio*e3.exp_interval(exponent)[1])


def integrand_upper(left,right,data):
    center=left/2+right/2
    radius=e3.up(np.maximum(e3.up(center-left),e3.up(right-center)))
    product=np.ones_like(center)
    beta=None
    for rec in data["records"]:
        vals=e3.local_upper(rec,center,radius)
        psi=np.maximum(1.,np.max(vals,axis=0))
        product=e3.up(product*psi)
        if rec["q"]==2:
            index=next(i for i,v in enumerate(rec["values"]) if v["e"]==1)
            beta=vals[index]
    assert beta is not None
    joint=e3.up(product+beta)
    return e3.up(kernel_upper(left,data)*joint)


def integral_piece(start,stop,width,data,batch=4096):
    count=int(round((stop-start)/width))
    assert abs(count*width-(stop-start))<1e-9
    edges=np.linspace(start,stop,count+1)
    assert edges[0]==start and edges[-1]==stop
    total=arb(0)
    eps=ar(F(1,2**53))
    for i in range(0,count,batch):
        l=edges[i:min(i+batch,count)]
        r=edges[i+1:min(i+batch,count)+1]
        assert np.all(r>l)
        terms=e3.up(e3.up(r-l)*integrand_upper(l,r,data))
        total+=ar(F(float(np.sum(terms))))/(1-(len(terms)-1)*eps)
        if (i//batch+1)%10==0:
            print("certified cells",min(i+batch,count),"/",count,
                  "range",start,stop,"upper",str(total),flush=True)
    return total,count


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--b",default="777/10000")
    parser.add_argument("--zeta",default="807/10000")
    parser.add_argument("--fine",action="store_true")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    start_time=time.time()
    b,zeta=F(args.b),F(args.zeta)
    data=constants_and_records(b,zeta)
    pieces=[(0.,.3,.00001 if args.fine else .0001),
            (.3,5.,.001),(5.,100.,.01),(100.,6400.,.04)]
    results=[]
    for start,stop,width in pieces:
        value,cells=integral_piece(start,stop,width,data)
        results.append(dict(start=start,stop=stop,width=width,cells=cells,
                            upper=str(value),ceiling=e3.certified_ceiling(value)))
        print("piece complete",json.dumps(results[-1]),flush=True)
    W=arb(6400)
    # g_inf <= Cgm * exp(-h^2*omega^2/2)/omega, joint <= joint_peak.
    tail=data["Cgm_arb"]*data["joint_peak"]*(-data["h"]**2*W**2/2).exp()/(data["h"]**2*W**2)
    finite_sum=sum(result["ceiling"] for result in results)
    K=2*(finite_sum+tail)
    exact_tail_ceiling=F(1,10**6)
    assert tail<ar(exact_tail_ceiling)
    K_integer=2*finite_sum+1
    assert K<K_integer
    report=dict(claim="D_x(p-1)+D_x(p+1) <= K_D x^b (p+1)^zeta",
        domain="All odd integers p >= 3 and all real x > 0",
        method="Gaussian half-line, full Euler product, disjoint odd supports",
        b=str(b),zeta=str(zeta),a=str(b),eta=str(zeta),
        precision_bits=e3.ctx.prec,prime_tail_start=512,
        exponent_tail_start=64,active_primes=len(data["records"]),
        finite_peak_checks=data["finite_peak_checks"],pieces=results,
        finite_integer_sum=finite_sum,
        one_sided_frequency_tail_upper=str(tail),
        one_sided_frequency_tail_upper_rational=str(exact_tail_ceiling),
        joint_peak_upper=str(data["joint_peak"]),K_D_upper=str(K),
        K_D_integer_ceiling=K_integer,fine=args.fine,
        elapsed_seconds=time.time()-start_time,
        trust_basis=["Elementary half-line Fourier reduction",
                     "Correct IEEE basic operations and Arb execution"],
        limits=["Not a standalone graph theorem",
                "Does not prove all-level arithmetic saturation"])
    if args.output:
        assert args.output.parent.resolve()==HERE
        args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)


if __name__=="__main__":
    main()

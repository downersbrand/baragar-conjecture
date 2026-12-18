"""Signed-int8 Tensor Core modular Schur products; compatible with multimod.Engine."""
import os
from functools import cache
from pathlib import Path

import numpy as np
import torch


@cache
def kernel(name):
    os.environ.setdefault("CUDA_HOME",str(Path(__file__).resolve().parent))
    src=Path(__file__).with_name("mma.cu").read_text(encoding="ascii")
    return torch.cuda._compile_kernel(src,name)


def pack(x,p,is_a):
    batch,rows,cols=x.shape
    outer,inner=(rows,cols) if is_a else (cols,rows)
    count=(outer+(15 if is_a else 7))//(16 if is_a else 8)
    ks=(inner+31)//32
    frag=4 if is_a else 2
    out=torch.empty((batch,count,ks,3,frag,32),device=x.device,dtype=torch.int32)
    bs,rs,cs=x.stride()
    os_,is_=(rs,cs) if is_a else (cs,rs)
    kernel("pack_operand")(grid=((count+3)//4,ks,batch),block=(128,1,1),
                           args=[x,out,p,outer,inner,bs,os_,is_,int(is_a)])
    return out


def dot(left,right,p,mu,out=None):
    """Compute L*R mod p, or in-place out -= L*R mod p. K <= 64."""
    batch,rows,k=left.shape
    cols=right.shape[2]
    if not 1<=k<=64 or tuple(right.shape[:2])!=(batch,k):
        raise ValueError("incompatible tensor core dot shape")
    if tuple(p.shape)!=(batch,) or tuple(mu.shape)!=(batch,) or p.dtype!=torch.int32 or mu.dtype!=torch.int64:
        raise ValueError("field parameter layout")
    if not p.is_cuda or p.device!=mu.device or not p.is_contiguous() or not mu.is_contiguous():
        raise ValueError("field parameter device or stride")
    subtract=out is not None
    if out is None:
        out=torch.empty((batch,rows,cols),dtype=torch.float64,device=left.device)
    if tuple(out.shape)!=(batch,rows,cols):
        raise ValueError("invalid Schur output shape")
    for x in (left,right,out):
        if x.dtype!=torch.float64 or not x.is_cuda or x.device!=p.device:
            raise ValueError("expected CUDA f64 residue tensors on the same device")
        if max(x.stride())>=1<<31 or min(x.stride())<0:
            raise ValueError("unsupported matrix stride")
    la,rb=pack(left,p,True),pack(right,p,False)
    kernel("product")(grid=((cols+31)//32,(rows+31)//32,batch),block=(256,1,1),
                      args=[la,rb,out,p,mu,rows,cols,(k+31)//32,*out.stride(),int(subtract),rows,0])
    return out


def field_parameters(primes,device="cuda"):
    primes=np.asarray(primes,dtype=np.int64)
    if primes.ndim!=1 or not len(primes) or not np.all((primes>2**22)&(primes<2**23)):
        raise ValueError("expected 23-bit fields")
    p=torch.tensor(primes,dtype=torch.int32,device=device)
    mu=torch.tensor([(1<<64)//int(q) for q in primes],dtype=torch.int64,device=device)
    return p,mu


def fused_update(a,inv,p,mu,n,k,end,last):
    active=last-end
    rows,cols=active+2,n+2-end
    inner=end-k
    ks=(inner+31)//32
    gap=n-last
    batch=len(p)
    la=torch.empty((batch,(rows+15)//16,ks,3,4,32),device=a.device,dtype=torch.int32)
    kernel("leftpack")(grid=((rows+63)//64,ks,batch),block=(128,1,1),
                       shared_mem=(inner*inner+64*inner)*4,
                       args=[a[:,end:,k:end],inv,la,p,mu,active,gap,inner,a.stride(0),a.stride(1)])
    rb=pack(a[:,k:end,end:],p,False)
    out=a[:,end:,end:]
    kernel("product")(grid=((cols+31)//32,(rows+31)//32,batch),block=(256,1,1),
                      args=[la,rb,out,p,mu,rows,cols,ks,*out.stride(),1,active,gap])


def tc_residues(engine,primes,*,hybrid=False,fused=False):
    """Drop-in for engine.residues; reuses converter, row order, panel and FLINT fallback."""
    from device import direct
    primes=np.asarray(primes,dtype=np.int64)
    p,mu=field_parameters(primes)
    a=engine.digits.convert(primes)
    det,bad=torch.ones_like(p),torch.zeros_like(p)
    mod=p.to(torch.float64)[:,None,None]
    n=engine.n
    for t,k in enumerate(range(0,n,engine.tile)):
        end=min(n,k+engine.tile)
        inv=engine.panel(a,p,det,bad,k,end-k)
        if fused:
            fused_update(a,inv,p,mu,n,k,end,engine.last[t])
            continue
        right=a[:,k:end,end:]
        for lo,hi in ((end,engine.last[t]),(n,n+2)):
            if lo>=hi:
                continue
            rows=a[:,lo:hi,k:end]
            target=a[:,lo:hi,end:]
            if hybrid and (hi-lo<16 or target.shape[-1]<16):
                left=torch.bmm(rows,inv).remainder_(mod)
                target.sub_(torch.bmm(left,right)).remainder_(mod)
            else:
                left=torch.bmm(rows,inv).remainder_(mod) if hybrid else dot(rows,inv,p,mu)
                dot(left,right,p,mu,target)
    ds=(engine.sign*det.to(torch.int64))%p
    z=(-ds[:,None,None]*a[:,n:,n:].to(torch.int64))%p[:,None,None]
    results=torch.cat((ds[:,None],z.flatten(1)),dim=1).cpu().numpy()
    failures=np.flatnonzero(bad.cpu().numpy())
    for i in failures:
        results[i]=direct(engine.original,int(primes[i]))
    return results,len(failures)

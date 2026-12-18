"""Independent modular Phi in pair-sum coordinates, with exact NTT assembly."""
import math
import sys
from ctypes import c_int, c_longlong, c_uint, c_ulonglong
from functools import cache
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'baragar_int8_plan_20261104'/'1_gpu_runtime'))
from gpu_rt import Kernel  # only compilation, kernel launch, and generic CUDA bindings


@cache
def level_bound(n):
    a = 2
    total = 2
    for i in range(n):
        # |alpha_{i+1}| / |alpha_i| from the factorial formula.
        a = a * (n+i)*(n-i)//((2*i+1)*(2*i+2))
        total += a * 13**(i+1)
    return 9**(n+n//2-1)*total


@cache
def is_prime(n):
    return n>=2 and all(n%d for d in range(2,math.isqrt(n)+1))


@cache
def primes_for(n):
    product = 1
    primes = []
    for k in range(((1<<31)-2)//16384,0,-1):
        p=16384*k+1
        if is_prime(p):
            primes.append(p)
            product *= p
            if product > 2*level_bound(n):
                return tuple(primes)
    raise ValueError('prime supply exhausted')


def root_of_order(p, length):
    if not (2<p<2**31 and is_prime(p) and (p-1)%length==0):
        raise ValueError('unsupported NTT prime')
    for candidate in range(2,p):
        root=pow(candidate,(p-1)//length,p)
        if pow(root,length//2,p)!=1:
            return root
    raise ArithmeticError('root not found')


def device(array):
    return torch.from_numpy(np.ascontiguousarray(array,dtype=np.int32)).to('cuda')


class PairPlan:
    def __init__(self, levels):
        self.levels=tuple(sorted(set(levels)))
        if not self.levels or self.levels[0]<3:
            raise ValueError('expected nonempty levels >=3')
        n=self.n=self.levels[-1]
        self.u=n+n//2-1
        self.length=1<<(self.u+n).bit_length()
        if self.length>16384:
            raise ValueError('level beyond supported prime orders')
        self.offsets={}
        level_rows=[]
        argument_rows=[]
        for current in self.levels:
            self.offsets[current]=len(level_rows)
            level_rows.extend([current]*(current//2))
            argument_rows.extend(range(current//2))
        self.rows=len(level_rows)
        self.level_rows=device(level_rows)
        self.argument_rows=device(argument_rows)
        source=(HERE/'pair_kernels.cu').read_text(encoding='utf-8')
        for name in ('pairlayer','scramble','butterfly','multiply_kernel','assemble'):
            setattr(self,name,Kernel(source,name))
        self.last_p=None

    def prepare(self,p):
        if self.last_p==p:
            return
        n,L=self.n,self.length
        root=root_of_order(p,L)
        powers=np.empty(L,dtype=np.int64)
        powers[0]=1
        for k in range(1,L):
            powers[k]=int(powers[k-1])*root%p
        self.roots=(device(powers),device(powers[(-np.arange(L))%L]))
        multipliers=(1-4*powers)%p
        spectrum=np.empty((n+1,L),dtype=np.int32)
        current=np.full(L,pow(L,-1,p),dtype=np.int64)
        for i in range(n+1):
            spectrum[i]=current
            current=current*multipliers%p
        self.spectrum=device(spectrum)
        fact=np.ones(2*n+1,dtype=np.int64)
        invfact=np.ones_like(fact)
        for k in range(1,2*n+1):
            fact[k]=int(fact[k-1])*k%p
        invfact[-1]=pow(int(fact[-1]),-1,p)
        for k in range(2*n,0,-1):
            invfact[k-1]=int(invfact[k])*k%p
        alpha=np.zeros((n+1,n+1),dtype=np.int32)
        for N in self.levels:
            i=np.arange(N+1)
            co=(fact[N+i-1]*invfact[2*i]%p)*invfact[N-i]%p
            co=co*(2*N)%p
            co[1::2]=(-co[1::2])%p
            alpha[N,:N+1]=co
        self.alpha=device(alpha)
        self.last_p=p

    def residues(self,p,j0,lanes=32):
        """Host int32 [offset[N]+A, lane], coefficient j=j0+lane mod p."""
        if j0<0 or not (1<=lanes<=256):
            raise ValueError('invalid column block')
        self.prepare(p)
        n,u,L=self.n,self.u,self.length
        mod,inv=c_uint(p),c_ulonglong((1<<64)//p)
        cn,cu,cl,cc=c_int(n),c_int(u),c_int(L),c_int(lanes)
        block=256
        shape=(n+1,u+1,lanes)
        prev=torch.empty(shape,dtype=torch.int32,device='cuda')
        cur=torch.empty_like(prev)
        face=torch.zeros((n+1,L,lanes),dtype=torch.int32,device='cuda')
        def sync():
            torch.cuda.synchronize()
            return perf_counter()
        start=sync()
        for d in range(2*(n+u)+1):
            # ceil(d/2)-p <= q <= u; p <= q <= r.
            p0=max(0,(d+1)//2-u)
            p1=min(n,d//3)
            if p0<=p1:
                # max_p (floor((d-p)/2)-max(p,ceil(d/2)-p)) <= ceil(d/8)
                # (peak at p=d/4). Also always <= u-p0.
                span=min((d+7)//8+1,u-p0+1)
                self.pairlayer(((span*lanes+block-1)//block,p1-p0+1),(block,),
                    [cur,prev,face,c_int(d),cn,cu,cl,cc,c_int(j0),mod,c_int(p0)])
            cur,prev=prev,cur
        end_dp=sync()
        del cur,prev
        count=face.numel()
        def call(kernel,total,args):
            kernel(((total+block-1)//block,), (block,), [*args,c_longlong(total)])
        for direction in (0,1):
            if direction:
                call(self.multiply_kernel,count,[face,self.spectrum,cc,mod,inv])
            call(self.scramble,count,[face,cl,cc,c_int(L.bit_length()-1)])
            half=1
            while half<L:
                call(self.butterfly,count//2,[face,self.roots[direction],cl,cc,
                                              c_int(half),mod,inv])
                half*=2
        end_transform=sync()
        out=torch.empty((self.rows,lanes),dtype=torch.int32,device='cuda')
        call(self.assemble,out.numel(),[face,self.alpha,self.level_rows,self.argument_rows,
                                        out,cn,cl,cc,mod,inv])
        result=out.cpu().numpy()
        self.timing={'dp_s':round(end_dp-start,5),'ntt_s':round(end_transform-end_dp,5),
                     'assemble_copy_s':round(perf_counter()-end_transform,5)}
        return result

"""Exact INT8 device GEMM for reduction of signed integers into many distinct fields."""
from collections import defaultdict
from functools import cache

import numpy as np
import torch

from source import require,width


@cache
def bias(w):
    return 128*((1<<(8*w))-1)//255


class PackedDigits:
    def __init__(self,matrix,cache_bytes):
        self.size = len(matrix)
        groups = defaultdict(lambda:(bytearray(),[]))
        self.chunks = []
        self.resident = self.streamed = 0
        def flush(w,raw,indices):
            used = len(indices)
            # CUDA _int_mm needs more than 16 rows. Keep padding out of pos.
            count = max(32, (used+15)//16*16)
            raw.extend(bytes((count-used)*w))
            digits = np.frombuffer(raw,dtype=np.uint8)^128
            a = torch.from_numpy(digits.view(np.int8).reshape(count,w))
            pos = torch.tensor(indices,device="cuda",dtype=torch.long)
            if self.resident+a.numel()<=cache_bytes:
                a = a.cuda()
                self.resident += a.numel()
            else:
                self.streamed += a.numel()
            self.chunks.append((w,a,pos))
            raw.clear()
            indices.clear()
        for i,row in enumerate(matrix):
            for j in range(0,self.size,64):
                r = row[j:j+64]
                if not any(r):
                    continue
                w = ((max(map(width,r))+16)//16)*16
                # Adding the bias and decoding unsigned bytes minus 128 gives
                # a signed-digit expansion of the integer, including negatives.
                require(w*128**2 < 2**31,"signed INT8 accumulation bound")
                raw,indices = groups[w]
                raw.extend(b"".join((x+bias(w)).to_bytes(w,"little") for x in r))
                indices.extend(range(i*self.size+j,i*self.size+j+len(r)))
                if len(indices)>=32768:
                    flush(w,raw,indices)
        for w,(raw,indices) in groups.items():
            if indices:
                flush(w,raw,indices)

    def convert(self,primes):
        n,s = len(primes),self.size
        padded = (n+15)//16*16
        wmax = max(v[0] for v in self.chunks)
        p = np.resize(primes,padded)
        powers = np.empty((wmax,3*padded),dtype=np.int8)
        v = np.ones(padded,dtype=np.int64)
        for k in range(wmax):
            v0 = np.where(v>p//2,v-p,v)
            d0 = (v0+128)%256-128
            v1 = (v0-d0)//256
            d1 = (v1+128)%256-128
            d2 = (v1-d1)//256
            powers[k,:padded],powers[k,padded:2*padded],powers[k,2*padded:] = d0,d1,d2
            v = (v*256)%p
        # Contiguous transpose supplies column-major B to the device GEMM.
        weights = torch.from_numpy(powers.T.copy()).cuda().T
        mod = torch.as_tensor(primes,device="cuda",dtype=torch.int64)
        result = torch.zeros((n,s*s),device="cuda",dtype=torch.float64)
        for w,a,indices in self.chunks:
            dot = torch._int_mm(a if a.is_cuda else a.cuda(),weights[:w])[:len(indices)]
            hi = dot[:,2*padded:2*padded+n].to(torch.int64)
            hi.mul_(256).add_(dot[:,padded:padded+n])
            hi.mul_(256).add_(dot[:,:n]).remainder_(mod)
            result[:,indices] = hi.T.to(torch.float64)
        return result.view(n,s,s)

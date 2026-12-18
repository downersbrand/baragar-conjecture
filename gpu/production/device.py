"""New right-to-left finite-field block elimination using exact binary64 GEMMs."""
import ctypes as ct
import math
import os
from pathlib import Path

import numpy as np
import torch
from flint import nmod_mat

from source import require, width


class Panel:
    def __init__(self):
        # NVRTC is a compiler; all arithmetic kernels are in this directory.
        torch.empty(1,device="cuda")
        lib = Path(torch.__file__).parent/"lib"
        if os.name == "nt":
            rtc = ct.CDLL(str(next(lib.glob("nvrtc64_*_0.dll"))))
            self.driver = ct.CDLL("nvcuda.dll")
        else:
            import glob
            import sys
            names = [p for d in sys.path for p in glob.glob(str(Path(d)/"nvidia/*/lib/libnvrtc.so*"))]
            rtc = ct.CDLL(names[0] if names else "libnvrtc.so")
            self.driver = ct.CDLL("libcuda.so.1")
        def check(rc):
            if rc:
                raise RuntimeError(f"CUDA/NVRTC status {rc}")
        self.check = check
        src = Path(__file__).with_name("panel.cu").read_bytes()
        prog = ct.c_void_p()
        check(rtc.nvrtcCreateProgram(ct.byref(prog),src,b"panel.cu",0,None,None))
        major, minor = torch.cuda.get_device_capability()
        opts = (ct.c_char_p*1)(f"--gpu-architecture=compute_{major}{minor}".encode())
        rc = rtc.nvrtcCompileProgram(prog,1,opts)
        size = ct.c_size_t()
        if rc:
            rtc.nvrtcGetProgramLogSize(prog,ct.byref(size))
            log = ct.create_string_buffer(size.value)
            rtc.nvrtcGetProgramLog(prog,log)
            raise RuntimeError(log.value.decode())
        check(rtc.nvrtcGetPTXSize(prog,ct.byref(size)))
        ptx = ct.create_string_buffer(size.value)
        check(rtc.nvrtcGetPTX(prog,ptx))
        check(rtc.nvrtcDestroyProgram(ct.byref(prog)))
        self.mod, self.fn = ct.c_void_p(), ct.c_void_p()
        check(self.driver.cuModuleLoadData(ct.byref(self.mod),ptx))
        check(self.driver.cuModuleGetFunction(ct.byref(self.fn),self.mod,b"panel"))

    def __call__(self, a, p, det, bad, k, b):
        tmp = torch.empty((len(p),b,b),device="cuda",dtype=torch.float64)
        args = [ct.c_void_p(x.data_ptr()) for x in (a,tmp,p,det,bad)]
        args.extend(ct.c_int(x) for x in (a.shape[-1],a.shape[-1]-2,k,b))
        argv = (ct.c_void_p*len(args))(*(ct.addressof(x) for x in args))
        self.check(self.driver.cuLaunchKernel(self.fn,len(p),1,1,256,1,1,8*b*b,
                   ct.c_void_p(torch.cuda.current_stream().cuda_stream),argv,None))
        return tmp


def order(matrix):
    n = len(matrix)-2
    # Reverse both axes to expose the level staircase. Pivot on a private pilot field.
    for p in (65521,65519,65497):
        a = np.array([[v%p for v in reversed(r[:n])] for r in reversed(matrix[:n])],dtype=np.int64)
        perm = list(range(n-1,-1,-1))
        sign = 1
        for j in range(n):
            found = np.flatnonzero(a[j:,j])
            if not len(found):
                break
            r = j+int(found[0])
            if r != j:
                a[[j,r]] = a[[r,j]]
                perm[j],perm[r] = perm[r],perm[j]
                sign = -sign
            active = np.flatnonzero(a[j+1:,j])+j+1
            if len(active):
                v = (a[active,j]*pow(int(a[j,j]),-1,p))%p
                a[active,j+1:] = (a[active,j+1:] - v[:,None]*a[j,j+1:])%p
        else:
            return perm,sign
    # No fixed-block invertibility assumption is necessary for correctness.
    return list(range(n-1,-1,-1)),1


class Digits:
    """Signed 16-bit top word and unsigned lower words, per rectangle."""
    def __init__(self, matrix, cache_bytes):
        self.size = len(matrix)
        self.rect = []
        remaining = cache_bytes
        for i in range(0,self.size,48):
            for j in range(0,self.size,128):
                rows = [r[j:j+128] for r in matrix[i:i+48]]
                if not any(any(r) for r in rows):
                    continue
                w = (max(width(x) for r in rows for x in r)+1)//2
                require(w*65535*(2**23-1) < 2**53, "digit GEMM bound")
                raw = b"".join(x.to_bytes(2*w,"little",signed=True) for r in rows for x in r)
                words = np.frombuffer(raw,dtype="<u2").reshape(-1,w)
                data = torch.from_numpy(words.copy())
                # Cache doubles when they fit; otherwise keep the compact representation on host.
                need = 8*data.numel()
                if need <= remaining:
                    data = self.expand(data)
                    remaining -= need
                self.rect.append((i,j,len(rows),len(rows[0]),w,data))

    @staticmethod
    def expand(data):
        f = data.to(device="cuda",dtype=torch.float64)
        top = f[:,-1]
        top.sub_(65536*(top>=32768))
        return f

    def convert(self, primes):
        s = self.size
        a = torch.zeros((len(primes),s,s),device="cuda",dtype=torch.float64)
        wmax = max(v[4] for v in self.rect)
        powers = np.empty((wmax,len(primes)),dtype=np.int64)
        powers[0] = 1
        for i in range(1,wmax):
            powers[i] = (powers[i-1]*65536)%primes
        pw = torch.as_tensor(powers,device="cuda",dtype=torch.float64)
        mod = torch.as_tensor(primes,device="cuda",dtype=torch.float64)
        for i,j,h,l,w,data in self.rect:
            f = data if data.is_cuda else self.expand(data)
            vals = (f @ pw[:w]).remainder_(mod)
            a[:,i:i+h,j:j+l] = vals.T.reshape(len(primes),h,l)
        return a


def direct(matrix,p):
    n = len(matrix)-2
    mats = [([*range(n)],[*range(n)])]
    mats += [(list(range(n))+[n+i],list(range(n))+[n+j]) for i in range(2) for j in range(2)]
    out = []
    for rows,cols in mats:
        d = int(nmod_mat([[matrix[i][j]%p for j in cols] for i in rows],p).det())
        out.append(d if not out else -d%p)
    return out


class Engine:
    def __init__(self, matrix, panel, tile, batch, cache_gib, converter=Digits):
        require(tile in (16,32,48,64) and batch>=1,"tile/batch")
        self.panel,self.tile = panel,tile
        self.original = matrix
        n = self.n = len(matrix)-2
        perm,self.sign = order(matrix)
        rows = [matrix[i] for i in perm]+matrix[n:]
        rows = [r[:n][::-1]+r[n:] for r in rows]
        # A row whose original prefix is zero is never touched before its first panel.
        first = [next((i for i,v in enumerate(r[:n]) if v),n) for r in rows[:n]]
        self.last = [max([k+min(tile,n-k)]+[i+1 for i,v in enumerate(first) if v<k+tile])
                     for k in range(0,n,tile)]
        free,_ = torch.cuda.mem_get_info()
        headroom = int(0.7*free)
        self.batch = min(batch,max(1,headroom//(32*(n+2)**2)))
        cache = max(0,min(int(cache_gib*2**30),headroom-self.batch*32*(n+2)**2))
        self.digits = converter(rows,cache)

    def residues(self,primes):
        primes = np.asarray(primes,dtype=np.int64)
        require(np.all((primes>2**22)&(primes<2**23)),"prime size")
        a = self.digits.convert(primes)
        p = torch.as_tensor(primes,device="cuda",dtype=torch.int32)
        mod = p.to(torch.float64)[:,None,None]
        det = torch.ones_like(p)
        bad = torch.zeros_like(p)
        n = self.n
        for t,k in enumerate(range(0,n,self.tile)):
            end = min(n,k+self.tile)
            inv = self.panel(a,p,det,bad,k,end-k)
            right = a[:,k:end,end:]
            for lo,hi in ((end,self.last[t]),(n,n+2)):
                if lo>=hi:
                    continue
                left = torch.bmm(a[:,lo:hi,k:end],inv).remainder_(mod)
                out = a[:,lo:hi,end:]
                out.sub_(torch.bmm(left,right)).remainder_(mod)
        ds = (self.sign*det.to(torch.int64))%p
        z = (-ds[:,None,None]*a[:,n:,n:].to(torch.int64))%p[:,None,None]
        results = torch.cat((ds[:,None],z.flatten(1)),dim=1).cpu().numpy()
        failures = np.flatnonzero(bad.cpu().numpy())
        for i in failures:
            results[i] = direct(self.original,int(primes[i]))
        return results,len(failures)

"""gpu_rt: no-install GPU building blocks for exact modular linear algebra on Windows + torch 2.14 (cu130).

Uses only DLLs that already ship with torch (torch/lib) and the NVIDIA driver (nvcuda.dll):
  - NVRTC (nvrtc64_130_0.dll)  : compile CUDA C++ source -> CUBIN for sm_120 at runtime
  - CUDA driver API (nvcuda.dll): load the CUBIN, launch kernels on torch's current stream
  - cuBLAS (cublas64_13.dll)   : cublasGemmStridedBatchedEx with INT8 inputs / INT32 output (CUBLAS_COMPUTE_32I),
                                  called on torch's own cuBLAS handle (torch.cuda.current_blas_handle())
All memory is owned by torch tensors; kernels receive tensor.data_ptr().

Exactness model (crt31, Ozaki Scheme II style):
  p < 2^31, residues kept non-negative in [0, p) as int32.
  X = A @ B (balanced lift, |X| <= K ((p-1)/2)^2) is recovered from t INT8 GEMMs modulo small m_i <= 256
  with prod m_i = M > 4 K ((p-1)/2)^2; the CRT carry q = round(sum u_i / m_i) is exact in float32.
"""
import ctypes, math, os, hashlib
from ctypes import c_void_p, c_int, c_uint, c_size_t, c_char_p, c_longlong, c_float, POINTER, byref
from pathlib import Path
import torch

_LIB = Path(torch.__file__).parent / 'lib'
_nvrtc = ctypes.CDLL(str(_LIB / 'nvrtc64_130_0.dll'))
_cuda = ctypes.CDLL('nvcuda.dll')
_cublas = ctypes.CDLL(str(_LIB / 'cublas64_13.dll'))

for name, args in (('nvrtcCreateProgram', [POINTER(c_void_p), c_char_p, c_char_p, c_int, c_void_p, c_void_p]),
                   ('nvrtcCompileProgram', [c_void_p, c_int, POINTER(c_char_p)]),
                   ('nvrtcGetProgramLogSize', [c_void_p, POINTER(c_size_t)]),
                   ('nvrtcGetProgramLog', [c_void_p, c_char_p]),
                   ('nvrtcGetCUBINSize', [c_void_p, POINTER(c_size_t)]),
                   ('nvrtcGetCUBIN', [c_void_p, c_char_p]),
                   ('nvrtcDestroyProgram', [POINTER(c_void_p)])):
    getattr(_nvrtc, name).argtypes = args
    getattr(_nvrtc, name).restype = c_int
_nvrtc.nvrtcGetErrorString.restype = c_char_p
_nvrtc.nvrtcGetErrorString.argtypes = [c_int]

for name, args in (('cuInit', [c_uint]),
                   ('cuCtxGetCurrent', [POINTER(c_void_p)]),
                   ('cuDevicePrimaryCtxRetain', [POINTER(c_void_p), c_int]),
                   ('cuCtxSetCurrent', [c_void_p]),
                   ('cuModuleLoadData', [POINTER(c_void_p), c_void_p]),
                   ('cuModuleGetFunction', [POINTER(c_void_p), c_void_p, c_char_p]),
                   ('cuFuncSetAttribute', [c_void_p, c_int, c_int]),
                   ('cuFuncGetAttribute', [POINTER(c_int), c_int, c_void_p]),
                   ('cuLaunchKernel', [c_void_p, c_uint, c_uint, c_uint, c_uint, c_uint, c_uint, c_uint, c_void_p,
                                       POINTER(c_void_p), POINTER(c_void_p)]),
                   ('cuGetErrorString', [c_int, POINTER(c_char_p)])):
    getattr(_cuda, name).argtypes = args
    getattr(_cuda, name).restype = c_int

_f = _cublas.cublasGemmStridedBatchedEx
_f.restype = c_int
_f.argtypes = [c_void_p, c_int, c_int, c_int, c_int, c_int, c_void_p,
               c_void_p, c_int, c_int, c_longlong,
               c_void_p, c_int, c_int, c_longlong,
               c_void_p, c_void_p, c_int, c_int, c_longlong,
               c_int, c_int, c_int]
_g = _cublas.cublasGemmEx
_g.restype = c_int
_g.argtypes = [c_void_p, c_int, c_int, c_int, c_int, c_int, c_void_p,
               c_void_p, c_int, c_int, c_void_p, c_int, c_int, c_void_p, c_void_p, c_int, c_int, c_int, c_int]

CUBLAS_OP_N, CUBLAS_OP_T = 0, 1
CUDA_R_8I, CUDA_R_32I, CUDA_R_16F, CUDA_R_32F = 3, 10, 2, 0
CUBLAS_COMPUTE_32I, CUBLAS_COMPUTE_32F = 72, 68
CUBLAS_GEMM_DEFAULT = -1


def _cu_check(err, what):
    if err != 0:
        s = c_char_p()
        _cuda.cuGetErrorString(err, byref(s))
        raise RuntimeError(f'{what}: CUDA driver error {err} {s.value}')


def ensure_context():
    torch.zeros(1, device='cuda')          # torch creates / binds the primary context
    ctx = c_void_p()
    _cu_check(_cuda.cuCtxGetCurrent(byref(ctx)), 'cuCtxGetCurrent')
    if not ctx.value:
        _cu_check(_cuda.cuDevicePrimaryCtxRetain(byref(ctx), torch.cuda.current_device()), 'retain')
        _cu_check(_cuda.cuCtxSetCurrent(ctx), 'setcurrent')
    return ctx.value


_CUBIN_CACHE = {}


def nvrtc_compile(src, name='k.cu', arch='sm_120', extra_opts=()):
    key = hashlib.sha1((src + arch + ' '.join(extra_opts)).encode()).hexdigest()
    if key in _CUBIN_CACHE:
        return _CUBIN_CACHE[key]
    prog = c_void_p()
    err = _nvrtc.nvrtcCreateProgram(byref(prog), src.encode(), name.encode(), 0, None, None)
    if err:
        raise RuntimeError('nvrtcCreateProgram ' + _nvrtc.nvrtcGetErrorString(err).decode())
    opts = [f'--gpu-architecture={arch}', '--std=c++17', '-default-device'] + list(extra_opts)
    copts = (c_char_p * len(opts))(*[o.encode() for o in opts])
    err = _nvrtc.nvrtcCompileProgram(prog, len(opts), copts)
    n = c_size_t()
    _nvrtc.nvrtcGetProgramLogSize(prog, byref(n))
    log = ctypes.create_string_buffer(n.value)
    _nvrtc.nvrtcGetProgramLog(prog, log)
    if err:
        _nvrtc.nvrtcDestroyProgram(byref(prog))
        raise RuntimeError('NVRTC compile failed:\n' + log.value.decode(errors='replace'))
    _nvrtc.nvrtcGetCUBINSize(prog, byref(n))
    buf = ctypes.create_string_buffer(n.value)
    _nvrtc.nvrtcGetCUBIN(prog, buf)
    _nvrtc.nvrtcDestroyProgram(byref(prog))
    _CUBIN_CACHE[key] = (buf, log.value.decode(errors='replace'))
    return _CUBIN_CACHE[key]


class Kernel:
    """A CUDA kernel compiled with NVRTC and launched through the driver API on torch's current stream."""

    def __init__(self, src, fname, extra_opts=(), max_dyn_smem=0):
        ensure_context()
        self.cubin, self.log = nvrtc_compile(src, extra_opts=extra_opts)
        self.mod = c_void_p()
        _cu_check(_cuda.cuModuleLoadData(byref(self.mod), ctypes.cast(self.cubin, c_void_p)), 'cuModuleLoadData')
        self.fn = c_void_p()
        _cu_check(_cuda.cuModuleGetFunction(byref(self.fn), self.mod, fname.encode()), 'cuModuleGetFunction')
        if max_dyn_smem:
            _cu_check(_cuda.cuFuncSetAttribute(self.fn, 8, max_dyn_smem), 'set max dyn smem')

    def attr(self, a):
        v = c_int()
        _cu_check(_cuda.cuFuncGetAttribute(byref(v), a, self.fn), 'cuFuncGetAttribute')
        return v.value

    @property
    def regs(self):
        return self.attr(4)        # CU_FUNC_ATTRIBUTE_NUM_REGS

    @property
    def local_bytes(self):
        return self.attr(3)        # CU_FUNC_ATTRIBUTE_LOCAL_SIZE_BYTES (spills)

    def __call__(self, grid, block, args, shmem=0):
        cargs = []
        for a in args:
            if isinstance(a, torch.Tensor):
                cargs.append(c_void_p(a.data_ptr()))
            elif isinstance(a, ctypes._SimpleCData):
                cargs.append(a)
            else:
                raise TypeError(f'kernel arg must be a tensor or a ctypes scalar, got {type(a)}')
        params = (c_void_p * len(cargs))(*[ctypes.addressof(c) for c in cargs])
        g = tuple(grid) + (1,) * (3 - len(grid))
        b = tuple(block) + (1,) * (3 - len(block))
        stream = torch.cuda.current_stream().cuda_stream
        _cu_check(_cuda.cuLaunchKernel(self.fn, g[0], g[1], g[2], b[0], b[1], b[2], shmem, c_void_p(stream),
                                       params, None), 'cuLaunchKernel')


# ---------------------------------------------------------------- cuBLAS batched INT8 GEMM
_ONE_I32, _ZERO_I32 = c_int(1), c_int(0)
_ONE_F32, _ZERO_F32 = c_float(1.0), c_float(0.0)


def i8_gemm_batched(A, Bt, C=None, beta_one=False):
    """C[b] = A[b] @ Bt[b]^T exactly (int32), all batches in ONE cublasGemmStridedBatchedEx call.
    A: [batch, M, K] int8, Bt: [batch, N, K] int8 (both K-contiguous = the fast 'TN' IMMA layout), C: [batch, M, N] int32.
    Rows may be strided (A.stride(1) = lda >= K) but the K axis must be contiguous; batch stride is any multiple of 4.
    Keep K % 16 == 0 and N % 16 == 0 (cuBLASLt IMMA alignment); zero padding is exact."""
    assert A.dtype == torch.int8 and Bt.dtype == torch.int8
    batch, M, K = A.shape
    _, N, K2 = Bt.shape
    assert K == K2 and A.stride(2) == 1 and Bt.stride(2) == 1
    if C is None:
        C = torch.empty((batch, M, N), dtype=torch.int32, device=A.device)
    assert C.stride(2) == 1
    h = torch.cuda.current_blas_handle()            # torch binds its current stream + workspace to this handle
    beta = _ONE_I32 if beta_one else _ZERO_I32
    st = _f(c_void_p(h), CUBLAS_OP_T, CUBLAS_OP_N, N, M, K, byref(_ONE_I32),
            c_void_p(Bt.data_ptr()), CUDA_R_8I, Bt.stride(1), Bt.stride(0) if batch > 1 else N * K,
            c_void_p(A.data_ptr()), CUDA_R_8I, A.stride(1), A.stride(0) if batch > 1 else M * K,
            byref(beta), c_void_p(C.data_ptr()), CUDA_R_32I, C.stride(1), C.stride(0) if batch > 1 else M * N,
            batch, CUBLAS_COMPUTE_32I, CUBLAS_GEMM_DEFAULT)
    if st != 0:
        raise RuntimeError(f'cublasGemmStridedBatchedEx status {st} (M={M}, N={N}, K={K}, batch={batch})')
    return C


def i8_gemm_batched_nn(A, B, C=None):
    """same product but with B given row-major [batch, K, N] (N contiguous) - the slow layout, for comparison"""
    batch, M, K = A.shape
    N = B.shape[2]
    if C is None:
        C = torch.empty((batch, M, N), dtype=torch.int32, device=A.device)
    h = torch.cuda.current_blas_handle()
    st = _f(c_void_p(h), CUBLAS_OP_N, CUBLAS_OP_N, N, M, K, byref(_ONE_I32),
            c_void_p(B.data_ptr()), CUDA_R_8I, N, K * N,
            c_void_p(A.data_ptr()), CUDA_R_8I, K, M * K,
            byref(_ZERO_I32), c_void_p(C.data_ptr()), CUDA_R_32I, N, M * N,
            batch, CUBLAS_COMPUTE_32I, CUBLAS_GEMM_DEFAULT)
    if st != 0:
        raise RuntimeError(f'cublasGemmStridedBatchedEx NN status {st}')
    return C


def f16_gemm_batched(A, Bt, C=None):
    """fp16 inputs (exact small integers), fp32 output, CUBLAS_COMPUTE_32F (no reduced-precision mode), TN layout"""
    batch, M, K = A.shape
    N = Bt.shape[1]
    if C is None:
        C = torch.empty((batch, M, N), dtype=torch.float32, device=A.device)
    h = torch.cuda.current_blas_handle()
    st = _f(c_void_p(h), CUBLAS_OP_T, CUBLAS_OP_N, N, M, K, byref(_ONE_F32),
            c_void_p(Bt.data_ptr()), CUDA_R_16F, K, N * K,
            c_void_p(A.data_ptr()), CUDA_R_16F, K, M * K,
            byref(_ZERO_F32), c_void_p(C.data_ptr()), CUDA_R_32F, N, M * N,
            batch, CUBLAS_COMPUTE_32F, CUBLAS_GEMM_DEFAULT)
    if st != 0:
        raise RuntimeError(f'cublasGemmStridedBatchedEx f16 status {st}')
    return C


# ---------------------------------------------------------------- crt31 constants
SMALL_MODULI = [256, 255, 253, 251, 247, 241, 239, 233, 229, 227, 223, 211, 199, 197, 193, 191, 181, 179, 173, 167]


def moduli_for(pmax, K):
    """smallest prefix of SMALL_MODULI with M > 4 K ((pmax-1)/2)^2 (exact CRT window) and K 128^2 < 2^31"""
    assert K * 128 * 128 < 2 ** 31
    bound = 4 * K * ((pmax - 1) // 2) ** 2
    M = 1
    for i, m in enumerate(SMALL_MODULI):
        M *= m
        if M > bound:
            return SMALL_MODULI[:i + 1]
    raise ValueError('not enough small moduli')


def prime_table(primes, ms, device='cuda'):
    """per-prime constants, int64 [P, t+3]: c_i = (M/m_i) mod p (i<t), d = M mod p, p, float32 bits of 1/p"""
    M = math.prod(ms)
    rows = []
    for p in primes:
        pinv_bits = int.from_bytes(torch.tensor([1.0 / p], dtype=torch.float32).numpy().tobytes(), 'little')
        rows.append([(M // m) % p for m in ms] + [M % p, p, pinv_bits])
    return torch.tensor(rows, dtype=torch.int64, device=device)


# ---------------------------------------------------------------- kernels (source generators)
def crt_update_src(ms, vec=4):
    """fused post-processing: t int32 GEMM outputs -> X mod p, then C <- X | C - X | C + X (mod p), one pass.
    T: [t][B][M][N] int32 contiguous; C: element (b,r,c) at C[b*cbs + r*ldc + c], int32 in [0,p).
    Each thread handles `vec` consecutive columns (N % vec == 0 required)."""
    t = len(ms)
    M = math.prod(ms)
    w = [pow((M // m) % m, -1, m) for m in ms]
    body = []
    for i, (m, wi) in enumerate(zip(ms, w)):
        body.append(f"""
      {{ const int* Ti = T + {i}LL * tstride + off;
        #pragma unroll
        for (int v = 0; v < {vec}; v++) {{
          int x = Ti[v]; int r = x % {m}; r += (r < 0) ? {m} : 0; int u = (r * {wi}) % {m};
          acc[v] += (long long)u * cc[{i}]; s[v] = fmaf((float)u, {repr(float(torch.tensor(1.0 / m, dtype=torch.float32)))}f, s[v]); }} }}""")
    return f"""
extern "C" __global__ void __launch_bounds__(256) crt_update(const int* __restrict__ T, int* __restrict__ C,
    const long long* __restrict__ tab, int B, int M, int N, long long cbs, int ldc, int mode)
{{
  const int b = blockIdx.z, r = blockIdx.y;
  const int c0 = (blockIdx.x * blockDim.x + threadIdx.x) * {vec};
  if (c0 >= N) return;
  const long long tstride = (long long)B * M * N;
  const long long off = ((long long)b * M + r) * N + c0;
  const long long* tb = tab + (long long)b * {t + 3};
  long long cc[{t}];
  #pragma unroll
  for (int i = 0; i < {t}; i++) cc[i] = tb[i];
  const long long d = tb[{t}], p = tb[{t + 1}];
  const float pinv = __int_as_float((int)tb[{t + 2}]);
  long long acc[{vec}]; float s[{vec}];
  #pragma unroll
  for (int v = 0; v < {vec}; v++) {{ acc[v] = 0; s[v] = 0.f; }}
  {''.join(body)}
  int* Cp = C + (long long)b * cbs + (long long)r * ldc + c0;
  #pragma unroll
  for (int v = 0; v < {vec}; v++) {{
    long long q = (long long)__float2int_rn(s[v]);
    long long x = acc[v] - q * d;                       // == X (mod p), |x| < 2^44
    long long e = (long long)floorf((float)x * pinv);
    long long y = x - e * p;
    while (y < 0) y += p;
    while (y >= p) y -= p;                              // y = X mod p
    if (mode == 0) Cp[v] = (int)y;
    else if (mode == 1) {{ long long z = (long long)Cp[v] - y; if (z < 0) z += p; Cp[v] = (int)z; }}
    else {{ long long z = (long long)Cp[v] + y; if (z >= p) z -= p; Cp[v] = (int)z; }}
  }}
}}
"""


def split_src(ms):
    """pre-processing: int32 residues in [0,p) (strided) -> t planes of balanced int8 residues mod m_i (strided)."""
    t = len(ms)
    body = []
    for i, m in enumerate(ms):
        h = (m + 1) // 2
        body.append(f"  {{ int r = x % {m}; r += (r < 0) ? {m} : 0; r -= (r >= {h}) ? {m} : 0; out[{i}LL * ots + o] = (signed char)r; }}")
    nl = '\n'
    return f"""
extern "C" __global__ void __launch_bounds__(256) split_residues(const int* __restrict__ X, signed char* __restrict__ out,
    const long long* __restrict__ tab, int R, int Cn,
    long long xbs, long long xrs, long long xcs, long long ots, long long obs, long long ors, long long ocs)
{{
  const int b = blockIdx.z, r = blockIdx.y;
  const int c = blockIdx.x * blockDim.x + threadIdx.x;
  if (c >= Cn) return;
  const int p = (int)tab[(long long)b * {t + 3} + {t + 1}];
  int x = X[b * xbs + r * xrs + c * xcs];
  x -= (x > (p - 1) / 2) ? p : 0;                       // balanced lift in [-(p-1)/2, (p-1)/2]
  const long long o = b * obs + r * ors + c * ocs;
{nl.join(body)}
}}
"""


class CRT31:
    """batched (A @ B) mod p for a batch of primes, crt31 route:
       split (1 kernel) -> t*B INT8 GEMMs (1 cuBLAS call) -> fused CRT + update (1 kernel)."""

    def __init__(self, primes, Kmax, vec=4):
        self.primes = list(primes)
        self.ms = moduli_for(max(self.primes), Kmax)
        self.t = len(self.ms)
        self.Kmax = Kmax
        self.tab = prime_table(self.primes, self.ms)
        self.vec = vec
        self.k_crt = Kernel(crt_update_src(self.ms, vec), 'crt_update')
        self.k_split = Kernel(split_src(self.ms), 'split_residues')

    def split(self, X, out, transpose=False):
        """X: [B, R, C] int32 view; out: [t, B, R, C] (or [t, B, C, R] if transpose) int8 contiguous"""
        Bn, R, Cn = X.shape
        if transpose:
            ots, obs, ocs, ors = out.stride(0), out.stride(1), out.stride(2), out.stride(3)
        else:
            ots, obs, ors, ocs = out.stride(0), out.stride(1), out.stride(2), out.stride(3)
        self.k_split(((Cn + 255) // 256, R, Bn), (256,),
                     [X, out, self.tab, c_int(R), c_int(Cn), c_longlong(X.stride(0)), c_longlong(X.stride(1)),
                      c_longlong(X.stride(2)), c_longlong(ots), c_longlong(obs), c_longlong(ors), c_longlong(ocs)])

    def crt(self, T, C, mode):
        """T: [t, B, M, N] int32 contiguous; C: [B, M, N] int32 view with unit column stride"""
        t, Bn, M, N = T.shape
        assert t == self.t and N % self.vec == 0 and C.stride(2) == 1
        nthr = N // self.vec
        bx = 256 if nthr >= 256 else max(32, 1 << (nthr - 1).bit_length())
        self.k_crt(((nthr + bx - 1) // bx, M, Bn), (bx,),
                   [T, C, self.tab, c_int(Bn), c_int(M), c_int(N), c_longlong(C.stride(0)), c_int(C.stride(1)), c_int(mode)])

    def modmul(self, A, Bm, C=None, mode=0, work=None):
        """A: [B, M, K] int32 in [0,p), Bm: [B, K, N] int32 in [0,p) -> C (mode 0: A@B mod p; 1: C - A@B; 2: C + A@B)"""
        Bn, M, K = A.shape
        N = Bm.shape[2]
        assert K <= self.Kmax
        dev = A.device
        A8 = torch.empty((self.t, Bn, M, K), dtype=torch.int8, device=dev)
        B8 = torch.empty((self.t, Bn, N, K), dtype=torch.int8, device=dev)
        self.split(A, A8)
        self.split(Bm, B8, transpose=True)
        T = torch.empty((self.t, Bn, M, N), dtype=torch.int32, device=dev)
        i8_gemm_batched(A8.view(self.t * Bn, M, K), B8.view(self.t * Bn, N, K), T.view(self.t * Bn, M, N))
        if C is None:
            C = torch.empty((Bn, M, N), dtype=torch.int32, device=dev)
        self.crt(T, C, mode)
        return C

// Pair sums p <= q <= r, depth d=p+q+r. The terminal face is r=p+q.
extern "C" __global__ void pairlayer(int *cur, const int *prev, int *face,
    int d, int n, int u, int len, int lanes, int j0, unsigned mod, int p0) {
    const int p=p0+blockIdx.y, rmin=max(p,(d+1)/2-p);
    const int t=blockIdx.x*blockDim.x+threadIdx.x, lane=t%lanes;
    const int q=rmin+t/lanes, r=d-p-q;
    if(q>u || r<q) return;
    const long long pos=((long long)p*(u+1)+q)*lanes+lane;
    unsigned v;
    if(p==0) v=(q==j0+lane);
    else if(r==p+q) {
        v=2u*(unsigned)prev[pos];
        if(v>=mod) v-=mod;
    } else {
        unsigned a=prev[pos-(u+1)*lanes];
        unsigned b=(p==q)?a:prev[pos-lanes];
        unsigned c=(r==q)?b:prev[pos];
        v=a+b;
        if(v>=mod) v-=mod;
        v+=c;
        if(v>=mod) v-=mod;
    }
    cur[pos]=v;
    if(r==p+q) {
        face[((long long)p*len+q)*lanes+lane]=v;
        if(p!=q && q<=n) face[((long long)q*len+p)*lanes+lane]=v;
    }
}

__device__ __forceinline__ unsigned reduce(unsigned long long t, unsigned mod,
                                           unsigned long long inv) {
    unsigned long long v=t-__umul64hi(t,inv)*mod;
    return (unsigned)(v>=mod?v-mod:v);
}
extern "C" __global__ void scramble(int *a, int len, int lanes, int loglen, long long count) {
    long long t=(long long)blockIdx.x*blockDim.x+threadIdx.x;
    if(t>=count) return;
    unsigned k=(t/lanes)%len;
    unsigned rev=__brev(k)>>(32-loglen);
    if(k<rev) {
        long long h=t+(long long)(rev-k)*lanes;
        int tmp=a[t]; a[t]=a[h]; a[h]=tmp;
    }
}
extern "C" __global__ void butterfly(int *a, const int *roots, int len, int lanes,
    int half, unsigned mod, unsigned long long inv, long long count) {
    long long t=(long long)blockIdx.x*blockDim.x+threadIdx.x;
    if(t>=count) return;
    long long k=t/lanes, i=k%half, pos=(k/half*2*half+i)*lanes+t%lanes;
    unsigned x=a[pos], y=reduce((unsigned long long)(unsigned)a[pos+half*lanes]*
                                (unsigned)roots[i*(len/(2*half))],mod,inv);
    unsigned plus=x+y,minus=x+mod-y;
    a[pos]=(plus>=mod?plus-mod:plus);
    a[pos+half*lanes]=(minus>=mod?minus-mod:minus);
}
extern "C" __global__ void multiply_kernel(int *a, const int *spectrum,
                                          int lanes, unsigned mod,
                                          unsigned long long inv, long long count) {
    long long t=(long long)blockIdx.x*blockDim.x+threadIdx.x;
    if(t<count) a[t]=reduce((unsigned long long)(unsigned)a[t]*(unsigned)spectrum[t/lanes],mod,inv);
}
extern "C" __global__ void assemble(const int *face, const int *alpha, const int *lev,
    const int *arg, int *output, int n, int len, int lanes, unsigned mod,
    unsigned long long inv, long long count) {
    long long t=(long long)blockIdx.x*blockDim.x+threadIdx.x;
    if(t>=count) return;
    int row=t/lanes, j=t%lanes, N=lev[row], u=N+arg[row];
    unsigned sum=0;
    for(int i=0;i<=N;) {
        unsigned long long w=sum;
        for(int k=0;k<4 && i<=N;++k,++i)
            w+=(unsigned long long)(unsigned)face[((long long)i*len+u)*lanes+j]*
                (unsigned)alpha[(long long)N*(n+1)+i];
        sum=reduce(w,mod,inv);
    }
    output[t]=sum;
}

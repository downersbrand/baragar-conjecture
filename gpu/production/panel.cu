// One independent finite field per block. Invert a diagonal tile over F_p.
// Tile pivoting is local. A singular tile flags the entire prime for direct CPU replay.
typedef unsigned int u32;
typedef unsigned long long u64;
__device__ u32 mulmod(u32 a, u32 b, u32 p) { return (u64)a*b % p; }
__device__ u32 inverse(u32 a, u32 p) {
    u32 v=1, e=p-2;
    while(e) {
        if(e&1) v=mulmod(v,a,p);
        a=mulmod(a,a,p);
        e>>=1;
    }
    return v;
}
extern "C" __global__ void panel(const double *matrix, double *out,
        const int *primes, int *det, int *failed, int size, int n, int k, int b) {
    extern __shared__ u32 s[];
    __shared__ u32 inv, pivot, determinant;
    __shared__ int swap;
    int f=blockIdx.x, t=threadIdx.x, stride=blockDim.x, w=2*b;
    u32 p=primes[f];
    const double *a=matrix+(u64)f*size*size+k*size+k;
    double *result=out+(u64)f*b*b;
    for(int ix=t;ix<b*w;ix+=stride) {
        int i=ix/w, j=ix%w;
        s[ix]=j<b ? (u32)a[i*size+j] : (u32)(j-b==i);
    }
    if(!t) determinant=det[f];
    __syncthreads();
    for(int j=0;j<b;j++) {
        if(!t) {
            swap=j;
            while(swap<b && !s[swap*w+j]) swap++;
            if(swap<b) {
                pivot=s[swap*w+j];
                inv=inverse(pivot,p);
                determinant=mulmod(determinant,pivot,p);
                if(swap!=j && determinant) determinant=p-determinant;
            } else failed[f]=1;
        }
        __syncthreads();
        if(swap==b) {
            for(int ix=t;ix<b*b;ix+=stride) result[ix]=0;
            return;
        }
        if(swap!=j) for(int c=t;c<w;c+=stride) {
            u32 tmp=s[j*w+c]; s[j*w+c]=s[swap*w+c]; s[swap*w+c]=tmp;
        }
        __syncthreads();
        for(int c=t;c<w;c+=stride) s[j*w+c]=mulmod(s[j*w+c],inv,p);
        __syncthreads();
        // Preserve the elimination multipliers in column j throughout the update.
        for(int ix=t;ix<b*w;ix+=stride) {
            int i=ix/w, c=ix%w;
            if(i!=j && c!=j) {
                u32 d=mulmod(s[i*w+j],s[j*w+c],p);
                u32 x=s[ix]; s[ix]=x>=d ? x-d : x+p-d;
            }
        }
        __syncthreads();
        for(int i=t;i<b;i+=stride) if(i!=j) s[i*w+j]=0;
        __syncthreads();
    }
    for(int ix=t;ix<b*b;ix+=stride) result[ix]=s[(ix/b)*w+b+ix%b];
    if(!t) det[f]=determinant;
}

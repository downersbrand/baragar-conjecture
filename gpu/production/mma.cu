// One 23-bit field per batch. Inputs are canonical residues held exactly as doubles.
typedef unsigned int u32;
typedef unsigned long long u64;
typedef long long i64;

__device__ __forceinline__ void put_digits(u32 (&regs)[3], int x, int p, int offset) {
    x -= x>p/2 ? p : 0;
    const int lo = (signed char)x;
    const int mid = (signed char)((x-lo)/256);
    const int hi = ((x-lo)/256-mid)/256;
    regs[0] |= (u32)(unsigned char)lo << offset;
    regs[1] |= (u32)(unsigned char)mid << offset;
    regs[2] |= (u32)(unsigned char)hi << offset;
}

// A tile stores [digit,4,lane]; B tile stores [digit,2,lane]. Each
// register already has the exact layout consumed by mma.m16n8k32.
extern "C" __global__ void pack_operand(const double *x, u32 *y, const int *p,
        int outer, int inner, int fstride, int ostride, int istride, int is_a) {
    const int q=blockIdx.z, lane=threadIdx.x%32, g=lane/4, t=lane%4;
    const int fragments=is_a ? 4:2;
    const int per=is_a ? 16:8;
    const int warp=threadIdx.x/32;
    const int tile=blockIdx.x*(blockDim.x/32)+warp;
    const int tiles=(outer+per-1)/per;
    if(tile>=tiles) return;
    const int k=blockIdx.y, ks=(inner+31)/32;
    const double *base=x+(i64)q*fstride;
    u32 *dst=y+(((i64)q*tiles+tile)*ks+k)*3*fragments*32;
    for(int frag=0;frag<fragments;++frag) {
        const int row=tile*per+g+(is_a && (frag&1) ? 8 : 0);
        const int col=k*32+4*t+16*(is_a ? frag/2 : frag);
        u32 regs[3]={0,0,0};
        #pragma unroll
        for(int j=0;j<4;++j)
            if(row<outer && col+j<inner)
                put_digits(regs,(int)base[row*ostride+(col+j)*istride],p[q],8*j);
        #pragma unroll
        for(int d=0;d<3;++d) dst[(d*fragments+frag)*32+lane]=regs[d];
    }
}

__device__ __forceinline__ void mma(int *d, const u32 *a, const u32 *b) {
    asm volatile("mma.sync.aligned.m16n8k32.row.col.s32.s8.s8.s32 "
                 "{%0,%1,%2,%3}, {%4,%5,%6,%7}, {%8,%9}, {%0,%1,%2,%3};"
        : "+r"(d[0]),"+r"(d[1]),"+r"(d[2]),"+r"(d[3])
        : "r"(a[0]),"r"(a[1]),"r"(a[2]),"r"(a[3]),"r"(b[0]),"r"(b[1]));
}

extern "C" __global__ void product(const u32 *left,const u32 *right,double *out,
        const int *primes,const u64 *recip,int rows,int cols,int ks,
        int bs,int rs,int cs,int subtract,int active,int gap) {
    const int lane=threadIdx.x%32,warp=threadIdx.x/32,q=blockIdx.z;
    const int tr=blockIdx.y*2+warp/4,tc=blockIdx.x*4+warp%4;
    const int nr=(rows+15)/16,nc=(cols+7)/8;
    if(tr>=nr || tc>=nc) return;
    int s[5][4]={};
    const u32 *l=left+((i64)q*nr+tr)*ks*384+lane;
    const u32 *r=right+((i64)q*nc+tc)*ks*192+lane;
    for(int k=0;k<ks;++k,l+=384,r+=192) {
        u32 a[3][4], b[3][2];
        #pragma unroll
        for(int d=0;d<3;++d) {
            #pragma unroll
            for(int i=0;i<4;++i) a[d][i]=l[(4*d+i)*32];
            #pragma unroll
            for(int i=0;i<2;++i) b[d][i]=r[(2*d+i)*32];
        }
        #pragma unroll
        for(int i=0;i<3;++i) {
            #pragma unroll
            for(int j=0;j<3;++j) mma(s[i+j],a[i],b[j]);
        }
    }
    const u64 p=primes[q],mu=recip[q];
    #pragma unroll
    for(int i=0;i<4;++i) {
        const int row=16*tr+lane/4+(i/2)*8,col=8*tc+2*(lane%4)+i%2;
        if(row<rows && col<cols) {
            i64 value=s[4][i];
            #pragma unroll
            for(int d=3;d>=0;--d) value=value*256+s[d][i];
            double *addr=out+(i64)q*bs+(row+(row>=active ? gap:0))*rs+col*cs;
            if(subtract) value=(i64)*addr-value;
            // |dot| <= 64*(2^22)^2. The bias is a positive multiple of p.
            u64 x=(u64)(value+(i64)(p<<30));
            u64 residue=x-__umul64hi(x,mu)*p;
            if(residue>=p) residue-=p;
            *addr=(double)residue;
        }
    }
}

// Compute the thin left panel times its inverse, reduce, and write MMA-ready
// signed digits directly. All active rows and the two borders share one launch.
extern "C" __global__ void leftpack(const double *x,const double *inv,u32 *dst,
        const int *primes,const u64 *recip,int active,int gap,int b,int xs,int xr) {
    extern __shared__ u32 buf[];
    u32 *iv=buf,*xx=buf+b*b;
    const int q=blockIdx.z,tid=threadIdx.x,lane=tid%32,w=tid/32;
    const int rows=active+2,tiles=(rows+15)/16,ks=(b+31)/32;
    const int base=blockIdx.x*64,tile=blockIdx.x*4+w;
    const int p=primes[q];
    const u64 mu=recip[q];
    for(int i=tid;i<b*b;i+=128) iv[i]=(u32)inv[(i64)q*b*b+i];
    for(int i=tid;i<64*b;i+=128) {
        int row=base+i/b;
        xx[i]=row<rows ? (u32)x[(i64)q*xs+(row+(row>=active?gap:0))*xr+i%b] : 0;
    }
    __syncthreads();
    if(tile>=tiles) return;
    u32 *dest=dst+(((i64)q*tiles+tile)*ks+blockIdx.y)*384+lane;
    #pragma unroll
    for(int f=0;f<4;f++) {
        const int row=w*16+lane/4+8*(f&1);
        const int col=blockIdx.y*32+(lane%4)*4+16*(f/2);
        u64 sums[4]={};
        for(int i=0;i<b;i++){
            const u32 l=xx[row*b+i];
            #pragma unroll
            for(int j=0;j<4;j++)
                if(col+j<b) sums[j]+=(u64)l*iv[i*b+col+j];
        }
        u32 regs[3]={};
        #pragma unroll
        for(int j=0;j<4;j++) {
            u64 v=sums[j]-__umul64hi(sums[j],mu)*p;
            if(v>=p) v-=p;
            put_digits(regs,(int)v,p,8*j);
        }
        #pragma unroll
        for(int d=0;d<3;d++) dest[(d*4+f)*32]=regs[d];
    }
}

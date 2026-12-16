// Read every sliding six-piece span once per permutation, preserving overlap.
// All indices and weights supplied by shared_scan.py. Sentinels checked there.
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>

namespace {
struct Piece { int left, right; };
inline uint64_t pick(std::mt19937_64& rng, uint64_t n) {
    const uint64_t k = (uint64_t(0)-n)%n;
    for (;;) {
        const uint64_t u=rng();
        if (u>=k) return u%n;
    }
}
}
extern "C" void frames(int n, int trials, uint64_t seed,
    const int* outgoing, const int* incoming, const int* weights,
    const int* remote, int* max_all, int* max_remote, int* first,
    int* can_read, int* sample_order) {
    std::mt19937_64 rng(seed);
    std::vector<Piece> perm(n);
    std::vector<int> order(n);
    for(int r=0; r<=trials; r++){
        std::iota(order.begin(), order.end(), 0);
        if(r) {
            for(int j=n-1; j>0; --j)
                std::swap(order[j], order[pick(rng, j+1)]);
        }
        if (r==1) std::copy(order.begin(),order.end(),sample_order);
        for(int j=0; j<n; j++) perm[j]={outgoing[order[j]],incoming[order[j]]};
        int one=max_all[r],two=max_remote[r];
        for (int j=0;j<n-5;j++){
            auto w=perm.data()+j;
            // An inherited edge is represented by a sentinel and contributes zero.
            // Of the 20 directed edges possible with fixed endpoints,
            // each appears in six of the 24 orders of the four middle pieces.
            int straight=0,total=0,best=0,run=0;
            for(int a=0;a<5;a++){
                auto row=weights+w[a].left;
                for(int b=1;b<6;b++){
                    if(a==b || (a==0 && b==5)) continue;
                    const int x=row[w[b].right];
                    const bool fresh=x!=INT32_MIN;
                    if(fresh) total+=x;
                    if(b==a+1){
                        run=fresh?run+1:0;
                        best=std::max(best,run);
                        if(fresh)straight+=x;
                    }
                }
            }
            const int value=6*(4*straight-total);
            if(r==0){first[j]=value; can_read[j]=(best>=3);}
            if(best>=3){
                one=std::max(one,value);
                if(remote[j])two=std::max(two,value);
            }
        }
        max_all[r]=one;max_remote[r]=two;
    }
}

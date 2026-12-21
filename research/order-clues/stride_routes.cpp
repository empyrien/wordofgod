// Exhaustive evaluation of the fully specified routes in stride_model.py.
// Native signed 32-bit records are exchanged only within the same local run.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using I = std::int32_t;
using U = std::uint64_t;
constexpr int length = 15;
constexpr int floor_value = -100000000;
using Row = std::array<I, 7>; // id, cue index (0 if none), AR, FA, next 6/7/8 scores
using Itin = std::array<I, length>;

struct Peak {
    I tried = 0;
    I best = floor_value;
    I start = 0;
    I ties = 0;
    void add(int score, int i) {
        ++tried;
        if (score > best) { best = score; start = i + 1; ties = 1; }
        else if (score == best) ++ties;
    }
};
struct Group { Peak raw, speech; };
static_assert(sizeof(Group)==8*sizeof(I));
using ByLanguage = std::array<Group,3>;
using Maxima = std::array<I,4>;

bool allowed(const Row *s, const Itin &p) {
    U left=0,right=0;
    for(int j=0;j<7;++j) left |= U(1)<<s[p[j]][1];
    if ((left & ~U(1))==0) return false;
    for(int j=8;j<15;++j) right |= U(1)<<s[p[j]][1];
    if ((right & ~U(1))==0) return false;
    const U all=left|right|(U(1)<<s[p[7]][1]);
    if (__builtin_popcountll(all & ~U(1))<3) return false;
    // A low bit count can be due to collisions. Resolve those exactly.
    U sig=0;
    for(int j=0;j<length;++j) sig |= U(1)<<(s[p[j]][0]&63);
    if (__builtin_popcountll(sig)>=10) return true;
    I distinct[length];
    int n=0;
    for(int j=0;j<length;++j) {
        const I word=s[p[j]][0];
        int u=0;
        while(u<n && word!=distinct[u]) ++u;
        if (u==n) distinct[n++]=word;
        if(n>=10) return true;
        if(n+length-1-j<10) return false;
    }
    return false;
}

template<typename T> void get(std::istream &s,T &v){
    if(!s.read(reinterpret_cast<char *>(&v),sizeof(T))) throw std::runtime_error("input size");
}

int main(int argc,char **argv) {
    if(argc!=4) return 2;
    std::ifstream input(argv[1],std::ios::binary);
    std::ofstream stats(argv[2],std::ios::binary),dist(argv[3],std::ios::binary);
    I nr,nd,first_drift;
    get(input,nr);get(input,nd);get(input,first_drift);
    if(nr!=159 || nd<1 || nd>100000 || first_drift!=131) return 3;
    std::vector<Itin> paths(nr);
    for(auto &p:paths) {
        get(input,p);
        if(p[0]!=0) return 4;
        for(int j=1;j<length;++j) if(p[j]-p[j-1]<6||p[j]-p[j-1]>8) return 5;
    }
    for(int d=0;d<nd;++d){
        I n;get(input,n);
        if(n<0||n>5000000) return 6;
        std::vector<Row> w(n);
        std::vector<I> a(n+1),f(n+1);
        std::vector<Maxima> tally(n,Maxima{floor_value,floor_value,floor_value,floor_value});
        for(int j=0;j<n;++j){
            get(input,w[j]); if(w[j][1]<0||w[j][1]>=64) return 7;
            a[j+1]=a[j]+w[j][2]; f[j+1]=f[j]+w[j][3];
        }
        for(int k=0;k<nr;++k) {
            const Itin &p=paths[k];
            const int width=p.back()+1;
            std::array<int,length-1> col{};
            for(int j=0;j<length-1;++j) col[j]=p[j+1]-p[j]-2;
            ByLanguage out{};
            for(int i=0;i+width<=n;++i) {
                const int ar=1000*(a[i+width]-a[i]),fa=1000*(f[i+width]-f[i]);
                const int g=ar>=75*width&&fa<30*width?0:fa>=75*width&&ar<50*width?1:2;
                const Row *s=&w[i];
                I sum=0;
                for(int j=0;j<length-1;++j) sum+=s[p[j]][col[j]];
                const bool good=allowed(s,p);
                out[g].raw.add(sum,i);
                if(good) out[g].speech.add(sum,i);
                if(k==0||k>=first_drift) {
                    const int z=k==0?0:2;
                    auto &v=tally[i];
                    v[z]=std::max(v[z],sum);
                    if(good) v[z+1]=std::max(v[z+1],sum);
                }
            }
            stats.write(reinterpret_cast<const char *>(&out),sizeof(out));
        }
        dist.write(reinterpret_cast<const char *>(tally.data()),n*sizeof(Maxima));
    }
    if (input.peek()!=std::char_traits<char>::eof() || !stats.good() || !dist.good()) return 8;
}

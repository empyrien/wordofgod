// Count 4-token matches in two outside corpora. Query and document tokens
// must differ at every corresponding position. All inputs are local int32.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using I = std::int32_t;
using Row = std::array<I,4>;

template<class T> void get(std::vector<T>& a) {
    if (!std::cin.read(reinterpret_cast<char*>(a.data()),sizeof(T)*a.size()))
        throw std::runtime_error("short input");
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::vector<I> header(5);
    get(header);
    const I v=header[0],n=header[1],n0=header[2],n1=header[3],nt=header[4];
    if(v<1||v>1000000||n<1||n>100000||n0<0||n1<0||
       n0>3000000||n1>3000000||nt<1||nt>1500) return 1;
    std::vector<Row> asks(n),src(n0+n1),numbers(n),result(n);
    get(asks);get(src);
    for (auto p:{&asks,&src})for(auto& a:*p)for(I x:a)if(x<0 || x>=v)return 2;
    I slots=1024;
    while(slots<n*4)slots*=2;
    std::vector<I> full(slots),mod(19*19*19*19),link(n),link19(n),val(v),r(v);
    const auto cell=[&](I a,I b,I c,I d) {
        // A coarse directory only. Compare all four actual values below.
        return static_cast<I>((a*93031u+b*45007u+c*26959u+d*331u)&(slots-1));
    };
    for(I draw=0;draw<nt;draw++){
        get(val);
        for(I k=0;k<v;k++){if(val[k]<0||val[k]>100000)return 3;r[k]=val[k]%19;}
        std::fill(full.begin(),full.end(),-1);
        std::fill(mod.begin(),mod.end(),-1);
        for(I i=0;i<n;i++){
            result[i].fill(0);
            auto w=asks[i];
            auto& q=numbers[i];
            for(I j=0;j<4;j++)q[j]=val[w[j]];
            auto& f=full[cell(q[0],q[1],q[2],q[3])];
            link[i]=f;f=i;
            auto& m=mod[6859*r[w[0]]+361*r[w[1]]+19*r[w[2]]+r[w[3]]];
            link19[i]=m;m=i;
        }
        for(I i=0;i<n0+n1;i++){
            const Row& w=src[i];
            const I a=w[0],b=w[1],c=w[2],d=w[3],group=i>=n0;
            const I A=val[a],B=val[b],C=val[c],D=val[d];
            auto different=[&](I j){
                const Row& z=asks[j];
                return (a!=z[0])&(b!=z[1])&(c!=z[2])&(d!=z[3]);
            };
            for(I j=full[cell(A,B,C,D)];j>=0;j=link[j]){
                const Row& z=numbers[j];
                if((A==z[0])&(B==z[1])&(C==z[2])&(D==z[3])&&different(j))
                    result[j][group]++;
            }
            for(I j=mod[6859*r[a]+361*r[b]+19*r[c]+r[d]];j>=0;j=link19[j]){
                if(different(j))result[j][2+group]++;
            }
        }
        std::cout.write(reinterpret_cast<const char*>(result.data()),sizeof(Row)*n);
        std::cout.flush();
    }
}

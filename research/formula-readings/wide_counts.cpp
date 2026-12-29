// Match the numerical neighbours of one word in two outside corpora.
// Input and output are native int32 arrays from wide.py.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using I=std::int32_t;
using Triple=std::array<I,3>;
using Pair=std::array<I,2>;
using Request=std::array<I,5>;

template<class T> void get(std::vector<T>& a) {
    if(!std::cin.read(reinterpret_cast<char*>(a.data()),sizeof(T)*a.size()))
        throw std::runtime_error("short input");
}
int main(){
    std::ios::sync_with_stdio(false);std::cin.tie(nullptr);
    std::vector<I> header(6);get(header);
    I v=header[0],n=header[1],n0=header[2],n1=header[3],total=header[4],draws=header[5];
    if(v<1||v>1000000||n<1||n>100000||n0<0||n1<0||n0>3000000||
       n1>3000000||total<1||total>100000000||draws<1||draws>1100)return 1;
    std::vector<Triple> src(n0+n1);
    std::vector<Request> q(n);
    std::vector<Pair> result(n);
    std::vector<I> candidates(total),values(v),spelling(v);
    get(src);get(q);get(candidates);
    for(auto& a:src)for(I x:a)if(x<0||x>=v)return 2;
    for(auto x:candidates)if(x<0||x>=v)return 2;
    for(auto& z:q)if(z[0]<0||z[0]>=v||z[1]<0||z[1]>=v||z[2]<0||z[2]>2||
                     z[3]<0||z[4]<=z[3]||z[4]>total)return 2;
    const I buckets=1<<18;
    std::vector<I> directory(buckets),next(n);
    std::vector<I> by_number(100001);
    std::vector<std::vector<I>> occurrences(n);
    auto where=[](I x,I y){return (x*3323u+y*19937u)&(buckets-1);};
    for(I draw=0;draw<draws;draw++){
        get(values);
        for(auto x:values)if(x<0||x>100000)return 3;
        std::fill(directory.begin(),directory.end(),-1);
        for(I j=0;j<n;j++){
            const auto& z=q[j];occurrences[j].clear();
            auto& d=directory[where(values[z[0]],values[z[1]])];
            next[j]=d;d=j;
        }
        for(I i=0;i<n0+n1;i++){
            const auto& tri=src[i];
            const I g=(i>=n0);
            const I a=tri[0],b=tri[2],l=values[a],r=values[b];
            for(I j=directory[where(l,r)];j>=0;j=next[j]){
                const auto& z=q[j];
                if(g!=z[2] && a!=z[0] && b!=z[1] &&
                   l==values[z[0]] && r==values[z[1]])occurrences[j].push_back(tri[1]);
            }
        }
        for(I j=0;j<n;j++){
            const auto& list=occurrences[j];const auto& z=q[j];
            for(I x:list){by_number[values[x]]++;spelling[x]++;}
            I best=0,top=0;
            if(list.size())for(I k=z[3];k<z[4];k++){
                const I u=candidates[k];
                const I s=by_number[values[u]]-spelling[u];
                if(s>top){top=s;best=k-z[3];}
            }
            result[j]={best,top};
            for(I x:list){by_number[values[x]]=0;spelling[x]=0;}
            // Release the long, nonrepresentative arrays from the length case.
            if(list.size()>8000)std::vector<I>().swap(occurrences[j]);
        }
        std::cout.write(reinterpret_cast<const char*>(result.data()),sizeof(Pair)*n);
        std::cout.flush();
    }
}

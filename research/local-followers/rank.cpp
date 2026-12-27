// Save both complete-language totals for each window in the original enumeration.
// c++ -O3 -std=c++17 rank.cpp -o PRIVATE/rank && cd PRIVATE && ./rank second
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <vector>
#include <string>
#include <iostream>
using namespace std;
using U=uint32_t;
using I=int32_t;
using L=uint64_t;
template<class T>vector<T> read(const string& name){
    ifstream f(name,ios::binary|ios::ate);
    assert(f.good());
    size_t n=f.tellg();
    assert(n>0&&n%sizeof(T)==0);
    vector<T>a(n/sizeof(T));
    f.seekg(0);
    f.read(reinterpret_cast<char*>(a.data()),n);
    assert(f.good());return a;
}
struct Row { U id,value,mask; array<U,24> pos; };
int main(int argc,char **argv) {
    assert(argc==2);
    string folder=string(argv[1])+"/";
    auto word=read<U>("source.u32");
    auto key=read<L>("pairs.u64");
    auto ar=read<I>(folder+"pair-ar.i32"),fa=read<I>(folder+"pair-fa.i32");
    assert(ar.size()==key.size()&&fa.size()==key.size());
    vector<U> ix((1<<18)+1);
    for(L i=0,j=0;i<ix.size();i++){
        while(j<key.size()&&key[j]<(i<<18))j++;
        ix[i]=U(j);
    }
    assert(ix.back()==key.size());
    for(string mode:{"words","letters"}){
        ifstream rows(mode+".loc",ios::binary);
        ofstream file(folder+mode+"-scores.i32",ios::binary);
        Row r;
        L total=0;
        while(rows.read(reinterpret_cast<char*>(&r),sizeof(r))){
            array<I,2> v{};
            for(int k=0;k<15;k++)if(r.mask&(1<<(14-k))){
                U x=word[r.pos[k]+1],y=word[r.pos[k+1]+1];
                L z=(L(x)<<18)|y;
                U p=lower_bound(key.begin()+ix[x],key.begin()+ix[x+1],z)-key.begin();
                assert(p<key.size()&&key[p]==z);
                v[0]+=ar[p];v[1]+=fa[p];
            }
            file.write(reinterpret_cast<const char*>(&v),sizeof(v));total++;
        }
        assert(total>0&&rows.eof()&&rows.gcount()==0);
        file.close();assert(file.good());
        cout<<folder<<mode<<' '<<total<<" scores"<<endl;
    }
}

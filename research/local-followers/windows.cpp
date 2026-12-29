// Enumerate *all* qualifying 24-site windows. Keep only positions in private storage.
// c++ -O3 -std=c++17 windows.cpp -o PRIVATE/windows
// cd PRIVATE && ./windows words && ./windows letters
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using U=uint32_t;
struct Doc { U id,s,t; };
struct Track { U prev,count,mask; };
struct Row { U id,value,mask; array<U,24> pos; };
static_assert(sizeof(Row)==27*sizeof(U));
template<class T>void read(ifstream& f,vector<T>& data) {
    f.read(reinterpret_cast<char*>(data.data()),sizeof(T)*data.size());
    assert(f.good());
}
int main(int argc,char **argv) {
    assert(argc==2||argc==3);
    string family=argv[1];
    assert(family=="words"||family=="letters");
    U vocab,total,ndoc,maps;
    ifstream meta("dimensions.txt");
    meta>>vocab>>total>>ndoc>>maps;
    vector<Doc> docs(ndoc);
    for(auto& d:docs){meta>>d.id>>d.s>>d.t;assert(d.s>0&&d.t<=total&&d.s<d.t);}
    assert(meta.good());
    if(argc>2)maps=min(maps,U(stoul(argv[2])));
    vector<U> w(total),prev(total);
    vector<uint8_t> end(total);
    vector<uint16_t> weights(vocab);
    vector<Track> state(65536);
    ifstream source("source.u32",ios::binary),cut("end.u8",ios::binary);
    read(source,w);read(cut,end);
    ifstream input(family+".u16",ios::binary);
    ofstream out(family+".loc",ios::binary),idx(family+"-counts.csv");
    idx<<"family,map,offset,windows,works\n";
    uint64_t offset=0;
    for(U k=0;k<maps;k++){
        read(input,weights);
        fill(state.begin(),state.end(),Track{});
        U kept=0,works=0;
        for(const auto& d:docs){
            U was=kept;
            for(U i=d.s;i<d.t;i++){
                U n=weights[w[i]];
                if(!n)continue;
                auto& a=state[n];
                if(end[i]){a=Track{};continue;}
                if(a.prev<d.s){a={i,1,0};continue;}
                U j=a.prev;
                prev[i]=j;
                a.prev=i;
                a.mask=(a.mask<<1)|U((i-j)>=30&&w[i]!=w[j]);
                if(++a.count<24)continue;
                U used=(a.mask>>8)&32767;
                if(__builtin_popcount(used)<12)continue;
                Row r{d.id,n,used,{}};
                r.pos[23]=i;
                for(int z=22;z>=0;--z)r.pos[z]=prev[r.pos[z+1]];
                assert(r.pos[0]>=d.s&&r.pos[23]+1<d.t);
                out.write(reinterpret_cast<const char*>(&r),sizeof(r));
                kept++;
            }
            works+=(was<kept);
        }
        idx<<family<<','<<k<<','<<offset<<','<<kept<<','<<works<<'\n';
        offset+=kept;
        if(k==0||(k+1)%100==0){
            cout<<family<<' '<<k+1<<" maps, "<<kept<<" in latest, "<<offset<<" windows"<<endl;
            idx.flush();assert(out&&idx);
        }
    }
    out.close();idx.close();assert(out&&idx);
}

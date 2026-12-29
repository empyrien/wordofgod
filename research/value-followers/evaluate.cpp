// Score each map on its own qualified cells. Keep exact counts in millionths until division.
// c++ -O3 -std=c++17 evaluate.cpp -o "$PRIVATE/eval-joins"
// cd "$PRIVATE" && ./eval-joins . && ./eval-joins fixed
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <cmath>
#include <iomanip>
#include <string>
#include <sstream>
#include <vector>
using namespace std;
using U=uint32_t;
constexpr U M=1000000, vocab=171621;
template<class T> vector<T> get(const string& path) {
    ifstream f(path,ios::binary|ios::ate);
    assert(f.good());
    size_t bytes=f.tellg();
    assert(bytes%sizeof(T)==0);
    vector<T> v(bytes/sizeof(T));
    f.seekg(0);f.read(reinterpret_cast<char*>(v.data()),bytes);
    assert(f.good());
    return v;
}
struct Lookup {
    vector<uint64_t> ids;
    vector<int32_t> values;
    vector<U> start;
    Lookup(const string& lang):ids(get<uint64_t>("pairs-"+lang+".u64")),
        values(get<int32_t>("dir-"+lang+".i32")),start(vocab+1) {
        assert(ids.size()==values.size());
        U a=0;
        for(U i=0;i<=vocab;i++){
            while(a<ids.size()&&ids[a]<(uint64_t(i)<<18))a++;
            start[i]=a;
        }
        assert(a==ids.size());
    }
    int score(U x,U y) const {
        if(x==y)return 0;
        U i=min(x,y);
        uint64_t key=(uint64_t(i)<<18)|max(x,y);
        auto it=lower_bound(ids.begin()+start[i],ids.begin()+start[i+1],key);
        assert(it!=ids.end()&&*it==key);
        int v=values[it-ids.begin()];
        return x<y?v:-v;
    }
};
struct Link {U i,j;};
struct Acc {U n=0; double sum=0;};

int main(int argc,char** argv) {
    assert(argc==2);
    string dir=string(argv[1])+"/";
    auto w=get<U>("word.u32");
    auto other=get<array<U,4>>("other.u32");
    Lookup ar("ar"),fa("fa");
    vector<Acc> acc(vocab);
    vector<U> used;
    auto links=get<Link>(dir+"links.u32");
    ifstream indexes(dir+"offsets.csv");
    ofstream totals(dir+"tested.csv");
    ofstream detail(dir+"adj.i32",ios::binary);
    totals<<setprecision(17);
    totals<<"key,side,value,offset,links,pairs,works,raw,expected,mean,statistic,drop_min\n";
    string line;
    getline(indexes,line);
    int stages=0;
    while(getline(indexes,line)){
        replace(line.begin(),line.end(),',',' ');
        istringstream in(line);
        U k,g,v,off,n,np,works,peak,ok;
        in>>k>>g>>v>>off>>n>>np>>works>>peak>>ok;
        assert(in&&off+n<=links.size()&&g<4);
        const auto& lookup=g<2?ar:fa;
        U counted=0;
        double raw=0,expected=0,sum=0;
        used.clear();
        for(U it=off;it<off+n;){
            U a=w[links[it].i],b=w[links[it].j],first=it;
            int64_t d=0,bg=0;
            while(it<off+n&&w[links[it].i]==a&&w[links[it].j]==b){
                auto z=links[it++];
                int x=lookup.score(w[z.i+1],w[z.j+1]);
                int y=0;
                for(U r=0;r<4;r++)
                    y+=lookup.score(w[other[z.i][r]+1],w[other[z.j][r]+1]);
                int32_t adj=4*x-y;
                detail.write(reinterpret_cast<char*>(&adj),sizeof(adj));
                d+=x;bg+=y;
            }
            counted++;
            double denom=double(it-first)*M;
            double delta=(4*d-bg)/(4*denom);
            raw+=d/denom;expected+=bg/(4*denom);sum+=delta;
            for(U t:{a,b}){
                if(!acc[t].n)used.push_back(t);
                acc[t].n++;acc[t].sum+=delta;
            }
        }
        assert(counted==np);
        double low=3;
        for(U t:used){
            if(acc[t].n<np)low=min(low,(sum-acc[t].sum)/(np-acc[t].n));
            acc[t]=Acc{};
        }
        if(!ok)continue;
        assert(low<=2&&np>=20);
        totals<<k<<','<<g<<','<<v<<','<<off<<','<<n<<','<<np<<','<<works<<','
              <<raw/np<<','<<expected/np<<','<<sum/np<<','<<sum/sqrt(double(np))<<','<<low<<'\n';
        if(k/100>U(stages)){stages++;cout<<dir<<" scored "<<k<<" reassignments"<<endl;}
    }
    assert(size_t(detail.tellp())==links.size()*sizeof(int32_t));
    totals.close();detail.close();assert(totals&&detail);
}

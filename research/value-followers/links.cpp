// Enumerate links in the real assignment and each reassignment.
// c++ -std=c++17 -O3 links.cpp -o "$TMP/links"
// cd "$TMP" && ./links 1000
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <tuple>
using namespace std;
using U=uint32_t;
struct Form {
    vector<int> sorted,letters;
    U value(const array<U,28>& mapping) const {
        U n=0;
        for(int ch:letters)n+=mapping[ch];
        return n;
    }
};
struct Doc {U group,s,t;};
struct Link {U i,j;};
struct Set {
    vector<Link> edges;
    U used_in=0, last_start=0, pairs=0, top=0;
    bool pass() const{
        return pairs>=20 && used_in>=5 && top*2<=pairs;
    }
};
template<class T> vector<T> get(const char* path,U n) {
    vector<T> v(n);
    ifstream f(path,ios::binary);
    f.read(reinterpret_cast<char*>(v.data()),n*sizeof(T));
    assert(f.good()&&f.peek()==EOF);
    return v;
}
bool different(const vector<int>& a,const vector<int>& b) {
    if(a==b)return false;
    U i=0,j=0,k=0;
    while(i<a.size()&&j<b.size()){
        if(a[i]==b[j]){
            if(++k>=3)return false;
            i++;j++;
        }else if(a[i]<b[j])i++;
        else j++;
    }
    return true;
}
int main(int argc,char** argv) {
    assert(argc==2);
    int total=stoi(argv[1]);
    assert(total>=1&&total<=1000);
    U n,q,k;
    ifstream meta("docs.txt"),forms("encoded-forms.txt");
    meta>>n>>q;forms>>k;
    vector<Doc> docs(q);
    for(auto& d:docs){
        meta>>d.group>>d.s>>d.t;
        assert(d.group<4 && d.s<d.t && d.t<=n);
    }
    vector<Form> vocab(k);
    for(auto& f:vocab){
        U t;forms>>t;
        f.sorted.resize(t);
        for(auto& x:f.sorted)forms>>x;
        forms>>t;f.letters.resize(t);
        for(auto& x:f.letters){forms>>x;assert(x>=0&&x<28);}
    }
    assert(meta&&forms);
    auto mapping=get<array<U,28>>("assign.u32",1000);
    auto w=get<U>("word.u32",n);
    auto valid=get<uint8_t>("site.u8",n);
    vector<U> value(k), count(k);
    ofstream out("links.u32",ios::binary), index("offsets.csv");
    uint64_t offset=0;
    index<<"key,side,value,offset,links,pairs,works,peak,eligible\n";
    for(int h=0;h<total;h++){
        for(U x=0;x<k;x++)value[x]=vocab[x].value(mapping[h]);
        array<array<Set,362>,4> data;
        for(auto d:docs){
            array<U,362> last{};
            auto& side=data[d.group];
            for(U i=d.s;i<d.t;i++){
                U a=w[i],v=value[a];
                if(v<1||v>361)continue;
                U p=last[v];last[v]=i+1;
                if(!p || i+1-p<10 || !valid[i] || !valid[p-1])continue;
                U b=w[p-1];
                if(a==b||!different(vocab[a].sorted,vocab[b].sorted))continue;
                auto& item=side[v];
                if(item.last_start!=d.s+1){item.used_in++;item.last_start=d.s+1;}
                item.edges.push_back({p-1,i});
            }
        }
        for(auto& side:data)for(auto& item:side){
            if(item.edges.empty())continue;
            auto key=[&](Link x){return (uint64_t(w[x.i])<<32)|w[x.j];};
            sort(item.edges.begin(),item.edges.end(),[&](Link a,Link b){
                auto x=key(a),y=key(b);
                return x<y || (x==y&&a.i<b.i);
            });
            uint64_t prev=0;
            for(auto z:item.edges){
                if(key(z)==prev)continue;
                prev=key(z);item.pairs++;
                item.top=max({item.top,++count[w[z.i]],++count[w[z.j]]});
            }
            for(auto z:item.edges)count[w[z.i]]=count[w[z.j]]=0;
        }
        for(U g=0;g<4;g++)for(U v=1;v<=361;v++){
            auto& a=data[g][v];
            bool active=a.pass() && data[g^1][v].pass();
            if(!active&&h>0)continue;
            index<<h<<','<<g<<','<<v<<','<<offset<<','<<a.edges.size()<<','<<a.pairs<<','<<a.used_in<<','<<a.top<<','<<active<<'\n';
            if(!a.edges.empty())
                out.write(reinterpret_cast<const char*>(a.edges.data()),a.edges.size()*sizeof(Link));
            offset+=a.edges.size();
        }
        if(h%100==0||h+1==total)cout<<h+1<<" assignments, "<<offset<<" saved links"<<endl;
        assert(out&&index);
    }
    out.close();index.close();assert(out&&index);
}

// Filter by multiset overlap of contiguous triples. Score all end boundaries
// with unit Levenshtein distance. full.py provides compact letter IDs.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;
using U=uint64_t;
using Byte=unsigned char;
struct Query {
    string q;
    int n,limit,need,shared=0,pos=-1;
    array<U,256> mask{};
    explicit Query(string s):q(s),n(int(s.size())),limit(4*n/3),need(n) {
        assert(n>=14 && n<64);
        for (int t=n;t<=limit;++t) need=min(need,t-2-3*(t/4));
        assert(need>0);
        for (int t=0;t<n;++t) mask[Byte(q[t])]|=(U(1)<<t);
    }
};
struct Gram{
    vector<pair<int,int>> postings;
    int count=0;
};
struct Best{
    int edits=100000, len=1, start=0,stop=0;
    void offer(int d,int l,int a,int b) {
        if(4*d>l)return;
        // Starts and ends arrive in lexicographic order.
        if(d*len<edits*l || (d*len==edits*l && d<edits))
            *this=Best{d,l,a,b};
    }
};
unsigned triple(const string& s,int i) {
    return (unsigned(Byte(s[i]))<<16)|(unsigned(Byte(s[i+1]))<<8)|Byte(s[i+2]);
}
vector<Query> queries;
unordered_map<unsigned,Gram> index3;
vector<int> active;
int width=0;
bool emit_all=false;
long long windows=0,examined=0;

void adjust(Gram* g,int delta) {
    if(!g)return;
    int was=g->count;
    g->count+=delta;
    int lower=min(was,g->count);
    assert(lower>=0);
    for(auto [id,m]:g->postings) {
        if(m<=lower)continue;
        Query& q=queries[id];
        q.shared+=delta;
        if(q.pos<0 && q.shared>=q.need){
            q.pos=int(active.size()); active.push_back(id);
        }else if(q.pos>=0 && q.shared<q.need){
            int k=active.back();
            active[q.pos]=k; queries[k].pos=q.pos;
            active.pop_back(); q.pos=-1;
        }
    }
}

// Myers bit-vector recurrence for the unit-cost edit distance from q to
// successive prefixes starting at a fixed word boundary. No free leading gap.
void score(const Query& q,const string& s,const vector<int>& off,int u,Best& best,
           const string& label,int id) {
    int i=off[u],d=q.n;
    const int last=i+q.limit;
    const U high=U(1)<<(q.n-1);
    U plus=~U(0),minus=0;
    for(int j=u+1;j<int(off.size()) && off[j]<=last;++j){
        while(i<off[j]){
            U eq=q.mask[Byte(s[i++])],v=eq|minus;
            U h=(((eq&plus)+plus)^plus)|eq;
            U p=minus|~(h|plus),m=plus&h;
            d+=int(bool(p&high))-int(bool(m&high));
            p=(p<<1)|1; m<<=1;
            plus=m|~(v|p); minus=p&v;
        }
        int span=max(q.n,i-off[u]);
        if(emit_all && 4*d<=span)
            cout<<label<<" "<<id<<" "<<u+1<<" "<<j<<" "<<d<<" "<<span<<"\n";
        best.offer(d,span,u+1,j);
    }
}
void scan(const string& label,const string& s,const vector<int>& off) {
    int total=int(s.size())-2;
    if(total<1)return;
    vector<Gram*> grams(total,nullptr);
    for(int i=0;i<total;++i) {
        auto it=index3.find(triple(s,i));
        if(it!=index3.end())grams[i]=&it->second;
    }
    vector<Best> best(queries.size());
    int l=0,r=0;
    for(int u=0;u+1<int(off.size());++u){
        int stop=min(total,off[u]+width-2);
        while(r<stop)adjust(grams[r++],1);
        while(l<min(total,off[u]))adjust(grams[l++],-1);
        ++windows; examined+=active.size();
        for(int id:active)score(queries[id],s,off,u,best[id],label,id);
    }
    while(l<r)adjust(grams[l++],-1);
    assert(active.empty());
    for(int i=0;i<int(best.size());++i){
        auto b=best[i];
        if(!emit_all && b.start)cout<<label<<" "<<i<<" "<<b.start<<" "<<b.stop<<" "<<b.edits<<" "<<b.len<<"\n";
    }
}

int main(int argc,char** argv){
    assert(argc==1 || (argc==2 && string(argv[1])=="--all"));
    emit_all=argc==2;
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string line;
    while(getline(cin,line) && !line.empty()){
        int id=int(queries.size());
        queries.emplace_back(line);
        width=max(width,queries.back().limit);
        for(int i=0;i+2<int(line.size());++i){
            auto& p=index3[triple(line,i)].postings;
            if(p.empty()||p.back().first!=id)p.emplace_back(id,0);
            p.back().second++;
        }
    }
    assert(!queries.empty());
    while(getline(cin,line)){
        istringstream in(line);
        string label,w,s;
        vector<int> off{0};
        in>>label;
        while(in>>w){
            if(w!="-")s+=w;
            off.push_back(int(s.size()));
        }
        scan(label,s,off);
    }
    cerr<<"word starts "<<windows<<" candidates "<<examined<<"\n";
}

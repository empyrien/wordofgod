// c++ -std=c++17 -O3 scan.cpp -o scan
// ./scan RAW/records.tsv NEW_DIR
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

using namespace std;
using Words = vector<int>;
struct Para {
    string pin, family;
    int no;
    Words w;
};
struct Location {
    uint64_t key;
    int p, j;
    bool operator<(const Location &o) const {
        return tie(key,p,j)<tie(o.key,o.p,o.j);
    }
};
struct Jump { int start, length; };
enum Stop { END, NONE, FORWARD, REPEAT, BACKWARD };
const char* why[] = {"boundary","no_return","several_returns","shared_end","several_departures"};

bool pair_at(const Words &v, int x, const Words &w, int y) {
    return v[x]==w[y] && v[x+1]==w[y+1];
}

// a is intact. b is the receiving text. Offsets are zero-based internally.
Stop trace(const Words &a, int i, const Words &b, int j, vector<Jump> &gaps, int &shared) {
    int na = a.size(), nb = b.size(), first = i;
    gaps.clear();
    for (;;) {
        while(i<na && j<nb && a[i]==b[j]) { ++i; ++j; }
        shared=i-first;
        if(i+1>=na || j+2>=nb) return END;
        int r=-1;
        for(int d=1; d<=8 && j+d+1<nb; d++) {
            if(!pair_at(a,i,b,j+d)) continue;
            if(r>=0) return FORWARD;
            r=j+d;
        }
        if(r<0) return NONE;
        if(a[i-1]==b[r-1]) return REPEAT;
        for(int d=1; d<=8 && r-d>=2; d++)
            if(r-d!=j && pair_at(a,i-2,b,r-d-2)) return BACKWARD;
        gaps.push_back({j,r-j});
        j=r;
    }
}

void selfcheck() {
    vector<Jump> g;
    int shared;
    Words a={1,2,3,4,5,6,7,8,9};
    assert(trace(a,0,{1,2,3,10,11,4,5,12,13,6,7,14,15,8,9},0,g,shared)==END);
    assert(g.size()==3 && g[0].start==3 && g[2].start==11 && shared==9);
    assert(trace(a,0,{1,2,3,7,4,5,4,5},0,g,shared)==FORWARD && g.empty());
    assert(trace(a,0,{1,2,3,7,3,4,5},0,g,shared)==REPEAT && g.empty());
    assert(trace(a,0,{1,2,3,7,2,3,6,4,5},0,g,shared)==BACKWARD && g.empty());
    assert(trace(a,0,{1,2,3,7,7,7,7,7,7,7,7,4,5},0,g,shared)==END && g.size()==1);
    assert(trace(a,0,{1,2,3,7,7,7,7,7,7,7,7,7,4,5},0,g,shared)==NONE && g.empty());
}
using Count = uint64_t;
struct Flow {
    Count pairs=0, internal=0, starts=0, pass=0;
    map<pair<int,int>,Count> counts;
};
int main(int argc,char **argv) {
    selfcheck();
    const bool copies=argc==4 && string(argv[3])=="--all-copies";
    if(argc!=3 && !copies) throw runtime_error("usage: scan RAW/records.tsv NEW_DIR [--all-copies]");
    ifstream input(argv[1]);
    string dir=argv[2];
    ofstream out(dir+"/paths.tsv"), tab(dir+"/funnel.tsv"), end(dir+"/stops.tsv"), data(dir+"/inventory.tsv");
    if(!(input && out && tab && end && data)) throw runtime_error("file error");
    vector<Para> v;
    vector<Location> loc;
    loc.reserve(8500000);
    string line;
    int works=0;
    while(getline(input,line)) {
        istringstream row(line);
        string pin,fam,lang;
        int split,n,sz;
        if(!(row>>pin>>fam>>lang>>split>>n)) throw runtime_error("record");
        if((!copies && pin!=fam) || fam=="BH00002" || fam=="BH00012" || fam=="BH00031" || fam=="BH10307") continue;
        vector<int> edges(n+1);
        for(int x=1;x<=n;x++) row>>edges[x];
        row>>sz;
        assert(sz==edges[n]);
        works++;
        for(int x=1;x<=n;x++) {
            Words w(edges[x]-edges[x-1]);
            for(int &t:w) {
                row>>t;
                assert(row && t>0 && t<(1<<18));
            }
            for(int j=0; j+2<int(w.size()); j++) {
                uint64_t key=(uint64_t(w[j])<<36) | (uint64_t(w[j+1])<<18) | w[j+2];
                loc.push_back({key,int(v.size()),j});
            }
            v.push_back({pin,fam,x,std::move(w)});
        }
    }
    sort(loc.begin(),loc.end());
    map<pair<string,string>,Flow> funnel;
    Count unique=0, common=0, commonpos=0;
    out<<"ref\trp\tri\ttarget\ttp\tti\tshared\tstop\tgaps\n";
    vector<Jump> g;
    for(size_t x=0,y; x<loc.size(); x=y) {
        y=x+1;
        while(y<loc.size() && loc[y].key==loc[x].key) ++y;
        ++unique;
        if(y-x>128) { ++common; commonpos+=y-x; continue; }
        if(y-x<2) continue;
        for(size_t s=x;s<y;s++) {
            auto &a=v[loc[s].p];
            int i=loc[s].j;
            for(size_t t=x;t<y;t++) {
                auto &b=v[loc[t].p];
                int j=loc[t].j;
                if(a.family==b.family) continue;
                auto &f=funnel[{a.pin.substr(0,2),b.pin.substr(0,2)}];
                ++f.pairs;
                if(i>0 && j>0 && a.w[i-1]==b.w[j-1]) {++f.internal;continue;}
                ++f.starts;
                int shared;
                Stop stop=trace(a.w,i,b.w,j,g,shared);
                ++f.counts[{int(g.size()),stop}];
                if(g.size()<3 || g[0].length+g[1].length+g[2].length<6) continue;
                ++f.pass;
                out<<a.pin<<'\t'<<a.no<<'\t'<<i+1<<'\t'<<b.pin<<'\t'<<b.no<<'\t'<<j+1<<'\t'<<shared<<'\t'<<why[stop]<<'\t';
                for(size_t u=0; u<g.size(); u++) {
                    if(u) out<<',';
                    out<<g[u].start+1<<':'<<g[u].length;
                }
                out<<'\n';
            }
        }
    }
    data<<"works\tparagraphs\ttriples\tdistinct\texcluded_types\texcluded_tokens\n"
        <<works<<'\t'<<v.size()<<'\t'<<loc.size()<<'\t'<<unique<<'\t'<<common<<'\t'<<commonpos<<'\n';
    tab<<"ref\ttarget\tdirected_pairs\tinside_match\tstarts\tge1\tge2\tge3\teligible\n";
    end<<"ref\ttarget\tgaps\tstop\tstarts\n";
    for(auto &p:funnel) {
        auto &f=p.second;
        string tag=p.first.first+"\t"+p.first.second;
        tab<<tag<<'\t'<<f.pairs<<'\t'<<f.internal<<'\t'<<f.starts;
        array<Count,4> c{};
        for(auto &k:f.counts) {
            for(int u=0;u<=min(k.first.first,3);u++) c[u]+=k.second;
            end<<tag<<'\t'<<k.first.first<<'\t'<<why[k.first.second]<<'\t'<<k.second<<'\n';
        }
        assert(c[0]==f.starts && f.starts+f.internal==f.pairs);
        tab<<'\t'<<c[1]<<'\t'<<c[2]<<'\t'<<c[3]<<'\t'<<f.pass<<'\n';
    }
    if(!(input.eof() && out && tab && end && data)) throw runtime_error("read or write error");
}

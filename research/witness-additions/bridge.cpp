#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

// Input: one tab-separated ID, family, space-separated sequence of already encoded letters per line.
// Positions are zero-based, end-exclusive, measured both in letters and complete words.
constexpr int K=14, STRIDE=4, MAX_OCC=64, MAX_BRIDGE=60, MAX_OVERLAP=90;
constexpr int MIN_ADD=12, MAX_ADD=600, MAX_SOURCE_LOSS=4;
constexpr uint64_t BASE=131;
struct Doc {string id,family,text; vector<int> b{0};};
vector<Doc> load(const string& path) {
    ifstream f(path); if(!f) throw runtime_error("cannot read "+path);
    string line; vector<Doc> docs;
    while(getline(f,line)) {
        size_t a=line.find('\t'), z=line.find('\t',a+1);
        if(a==string::npos||z==string::npos) throw runtime_error("expected id, family, tokens");
        Doc d; d.id=line.substr(0,a); d.family=line.substr(a+1,z-a-1);
        istringstream in(line.substr(z+1)); string w;
        while(in>>w) {d.text+=w; d.b.push_back((int)d.text.size());}
        if(!d.text.empty()) docs.push_back(std::move(d));
    }
    return docs;
}
int ceilword(const Doc& d,int x) {return lower_bound(d.b.begin(),d.b.end(),x)-d.b.begin();}
int floorword(const Doc& d,int x) {return int(upper_bound(d.b.begin(),d.b.end(),x)-d.b.begin())-1;}
int complete(const Doc& d,int a,int b) {return max(0,floorword(d,b)-ceilword(d,a));}
int touched(const Doc& d,int a,int b) {return a==b?0:ceilword(d,b)-floorword(d,a);}
string reversed(string s) {reverse(s.begin(),s.end());return s;}
vector<uint64_t> hashes(const string& s,int k){
    if((int)s.size()<k) return {};
    uint64_t x=0,power=1;
    for(int i=0;i<k;++i){x=x*BASE+static_cast<unsigned char>(s[i]);if(i+1<k)power*=BASE;}
    vector<uint64_t> r; r.reserve(s.size()-k+1);r.push_back(x);
    for(int i=k;i<(int)s.size();++i){x=(x-static_cast<unsigned char>(s[i-k])*power)*BASE+static_cast<unsigned char>(s[i]);r.push_back(x);}
    return r;
}
struct Seed {uint64_t h; uint32_t doc,pos;};
struct Anchor {int a,b,x,y;};
struct SeedIndex {
    vector<Seed> seeds;
    explicit SeedIndex(const vector<Doc>& docs) {
        size_t estimated=0;for(auto& d:docs)estimated+=d.text.size()/STRIDE+1;seeds.reserve(estimated);
        for(int v=0;v<(int)docs.size();++v){auto hs=hashes(docs[v].text,K);for(int p=0;p<(int)hs.size();p+=STRIDE)seeds.push_back({hs[p],uint32_t(v),uint32_t(p)});}
        sort(seeds.begin(),seeds.end(),[](const Seed& a,const Seed& b){return a.h<b.h;});
        // Keep over-common keys absent, and do not count collisions as exact matches at retrieval.
        size_t write=0,discard=0;
        for(size_t a=0;a<seeds.size();){size_t b=a+1;while(b<seeds.size()&&seeds[b].h==seeds[a].h)++b;
            if(b-a<=MAX_OCC){for(size_t i=a;i<b;++i)seeds[write++]=seeds[i];}else discard+=b-a;a=b;}
        seeds.resize(write);cerr<<"indexed_seeds="<<write<<" high_frequency_occurrences_removed="<<discard<<'\n';
    }
    vector<vector<Anchor>> find(const Doc& q,const vector<Doc>& refs) const {
        vector<vector<Anchor>> matches(refs.size());
        // Each diagonal remembers the end of its last maximal exact match.
        vector<unordered_map<int,int>> seen(refs.size());
        auto hs=hashes(q.text,K);
        for(int i=0;i<(int)hs.size();++i){
            auto it=lower_bound(seeds.begin(),seeds.end(),hs[i],[](const Seed& a,uint64_t h){return a.h<h;});
            for(;it!=seeds.end()&&it->h==hs[i];++it){
                int v=it->doc,j=it->pos,diag=j-i;const string& t=refs[v].text;
                auto old=seen[v].find(diag);if(old!=seen[v].end()&&old->second>=i+K)continue;
                if(q.text.compare(i,K,t,j,K)!=0)continue;
                int a=i,b=i+K;
                while(a>0&&a+diag>0&&q.text[a-1]==t[a+diag-1])--a;
                while(b<(int)q.text.size()&&b+diag<(int)t.size()&&q.text[b]==t[b+diag])++b;
                seen[v][diag]=b;
                if(b-a>=K)matches[v].push_back({a,b,a+diag,b+diag});
            }
        }
        return matches;
    }
};
using Matrix=vector<vector<int>>;
Matrix dp(const string& a,const string& b){
    Matrix d(a.size()+1,vector<int>(b.size()+1));
    for(int j=0;j<=(int)b.size();++j)d[0][j]=j;
    for(int i=1;i<=(int)a.size();++i){d[i][0]=i;for(int j=1;j<=(int)b.size();++j)d[i][j]=min({d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]!=b[j-1])});}
    return d;
}
int edgecost(const string& a,const string& b,int budget){
    if(b.size()>=a.size()&&b.compare(0,a.size(),a)==0)return 0;
    auto d=dp(a,b);int low=max(0,(int)a.size()-budget),hi=min((int)b.size(),(int)a.size()+budget),best=budget+1;
    for(int j=low;j<=hi;++j)best=min(best,d.back()[j]);return best;
}
int flank(const Doc& q,const Doc& t,int p,int x,bool left,int minwords){
    int pw=left?floorword(q,p):ceilword(q,p);int want=minwords+3;
    int begin=left?q.b[max(0,pw-want)]:p;
    int end=left?p:q.b[min((int)q.b.size()-1,pw+want)];
    if(complete(q,begin,end)<minwords||end-begin<max(30,minwords*3))return -1;
    int n=end-begin,budget=n*18/100;
    string a=q.text.substr(begin,n),b;
    if(left){int start=max(0,x-n-budget);b=reversed(t.text.substr(start,x-start));a=reversed(a);}
    else b=t.text.substr(x,n+budget);
    if((int)b.size()<n-budget)return -1;
    int cost=edgecost(a,b,budget);return cost<=budget?cost:-1;
}
struct Choice {int q1,q2,t1,t2,cost;};
struct Lead {int q1min,q1max,q2min,q2max,t1min,t1max,t2min,t2max,cost,leftcost,rightcost,minadd,maxadd,minnet,maxnet,choices,anchorLeft,anchorRight;};
vector<pair<int,int>> rowChoices(const Matrix& d,int i,int budget){
    // Keep every possible endpoint with feasible edit count. Fine-grained seam near ties are visible.
    vector<pair<int,int>> out;
    for(int j=max(0,i-budget);j<=(int)d[i].size()-1&&j<=i+budget;++j)if(d[i][j]<=budget)out.emplace_back(j,d[i][j]);
    return out;
}
bool propose(const Doc& q,const Doc& t,const Anchor& l,const Anchor& r,int minwords,Lead& out){
    if(l.a>=r.a||l.b>=r.b||l.x>=r.x||l.y>=r.y)return false;
    if(r.a-l.b>MAX_BRIDGE||l.b-r.a>MAX_OVERLAP)return false;
    int dl=l.x-l.a,dr=r.x-r.a;
    if(dr-dl<18||dr-dl>12000)return false;
    int qb=min(l.b,r.a),qe=max(l.b,r.a);
    if(qb-l.a<K||r.b-qe<K)return false;
    int tb=qb+dl,te=qe+dr;
    if(tb<0||te>(int)t.text.size()||tb>=te)return false;
    if(complete(t,tb,te)<MIN_ADD||complete(t,tb,te)>MAX_ADD+MAX_BRIDGE)return false;
    int lc=flank(q,t,qb,tb,true,minwords),rc=flank(q,t,qe,te,false,minwords);
    if(lc<0||rc<0)return false;
    int span=qe-qb,budget=min(30,10+span*2/3);
    int cap=min(te-tb,span+budget);
    auto forward=dp(q.text.substr(qb,span),t.text.substr(tb,cap));
    auto backward=dp(reversed(q.text.substr(qb,span)),reversed(t.text.substr(te-cap,cap)));
    int best=numeric_limits<int>::max();vector<Choice> choices;
    for(int i=0;i<=span;++i){
        auto left=rowChoices(forward,i,budget);
        for(int j=i;j<=span && j-i<=30;++j){
            if(touched(q,qb+i,qb+j)>MAX_SOURCE_LOSS)continue;
            int lost=j-i;auto right=rowChoices(backward,span-j,budget);
            for(auto [x,ex]:left)for(auto [y,ey]:right){
                int score=ex+ey+lost; if(score>best||score>budget)continue;
                int a=tb+x,b=te-y;if(a>=b)continue;
                if(score<best){best=score;choices.clear();}
                choices.push_back({qb+i,qb+j,a,b,score});
            }
        }
    }
    if(choices.empty())return false;
    int minadd=100000,maxadd=0,minnet=100000,maxnet=-100000;
    auto first=choices[0];out={first.q1,first.q1,first.q2,first.q2,first.t1,first.t1,first.t2,first.t2,best,lc,rc,0,0,0,0,(int)choices.size(),qb-l.a,r.b-qe};
    for(auto c:choices){int n=complete(t,c.t1,c.t2),net=n-touched(q,c.q1,c.q2);
        minadd=min(minadd,n);maxadd=max(maxadd,n);minnet=min(minnet,net);maxnet=max(maxnet,net);
        out.q1min=min(out.q1min,c.q1);out.q1max=max(out.q1max,c.q1);out.q2min=min(out.q2min,c.q2);out.q2max=max(out.q2max,c.q2);
        out.t1min=min(out.t1min,c.t1);out.t1max=max(out.t1max,c.t1);out.t2min=min(out.t2min,c.t2);out.t2max=max(out.t2max,c.t2);
    }
    out.minadd=minadd;out.maxadd=maxadd;out.minnet=minnet;out.maxnet=maxnet;
    return maxadd>=MIN_ADD&&minadd<=MAX_ADD&&maxnet>=MIN_ADD;
}
int main(int argc,char** argv){
    if(argc<4||argc>5){cerr<<"usage: bridge records.tsv witnesses.tsv leads.tsv [min_flank_words]\n";return 2;}
    int minwords=argc==5?stoi(argv[4]):12;
    auto records=load(argv[1]),refs=load(argv[2]); SeedIndex index(refs);
    ofstream o(argv[3]);
    o<<"record\tfamily\twitness\tq1_min\tq1_max\tq2_min\tq2_max\tt1_min\tt1_max\tt2_min\tt2_max\tcore_word_begin\tcore_word_end\tunion_word_begin\tunion_word_end\tmin_added\tmax_added\tmin_net\tmax_net\tseam_cost\tleft_cost\tright_cost\tchoices\tleft_seed_letters\tright_seed_letters\n";
    long long pairs=0,reported=0;
    for(auto& q:records){if((int)q.b.size()-1<2*minwords)continue;auto by=index.find(q,refs);
        for(int v=0;v<(int)refs.size();++v){auto& aa=by[v];auto& t=refs[v];sort(aa.begin(),aa.end(),[](auto a,auto b){return tie(a.a,a.b,a.x)<tie(b.a,b.b,b.x);});
            set<tuple<int,int,int,int,int,int>> done;
            for(auto l:aa){auto it=lower_bound(aa.begin(),aa.end(),l.b-MAX_OVERLAP,[](auto a,int x){return a.a<x;});
                for(;it!=aa.end()&&it->a<=l.b+MAX_BRIDGE;++it){++pairs;Lead x;
                    if(!propose(q,t,l,*it,minwords,x))continue;
                    auto key=make_tuple(x.q1min,x.q2max,x.t1min,x.t1max,x.t2min,x.t2max);if(!done.insert(key).second)continue;
                    ++reported;o<<q.id<<'\t'<<q.family<<'\t'<<t.id<<'\t'<<x.q1min<<'\t'<<x.q1max<<'\t'<<x.q2min<<'\t'<<x.q2max<<'\t'<<x.t1min<<'\t'<<x.t1max<<'\t'<<x.t2min<<'\t'<<x.t2max<<'\t'<<ceilword(t,x.t1max)<<'\t'<<floorword(t,x.t2min)<<'\t'<<ceilword(t,x.t1min)<<'\t'<<floorword(t,x.t2max)<<'\t'<<x.minadd<<'\t'<<x.maxadd<<'\t'<<x.minnet<<'\t'<<x.maxnet<<'\t'<<x.cost<<'\t'<<x.leftcost<<'\t'<<x.rightcost<<'\t'<<x.choices<<'\t'<<x.anchorLeft<<'\t'<<x.anchorRight<<'\n';
                }
            }
        }
    }
    cerr<<"records="<<records.size()<<" witnesses="<<refs.size()<<" anchor_pairs="<<pairs<<" leads="<<reported<<'\n';
}

// Faster scoring of insertions.py, with externally supplied position permutations.
// Each training work, site and permutation is length-prefixed or has a known length.
#include <iostream>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <iomanip>
#include <cmath>
#include <cassert>
#include <cstdint>
using namespace std;
using Seq=vector<int>;
static Seq seq() {
    int n; cin>>n; assert(cin && n>0);
    Seq s(n);
    for(auto &w:s)cin>>w;
    return s;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int words,works,exclude;
    if(!(cin>>words>>works>>exclude))return 2;
    // IDs in descending training frequency, first in training text breaking ties.
    int side=min(2048,words);
    vector<int> dense(side*side);
    vector<unordered_map<int,int>> tail(words);
    vector<int> one(words);
    int total=0,maxpair=0;
    for(int k=0;k<works;++k){
        auto x=seq();
        for(int i=0;i<(int)x.size();++i){
            int a=x[i];assert(0<=a && a<words);
            ++one[a];++total;
            if(a<exclude)continue;
            for(int j=i+2;j<=i+20 && j<(int)x.size();++j){
                int b=x[j];if(b<exclude)continue;
                int &v=(a<side && b<side)?dense[a*side+b]:tail[a][b];
                maxpair=max(maxpair,++v);
            }
        }
    }
    assert(is_sorted(one.rbegin(),one.rend()));
    vector<double> logv(maxpair+1);
    for(int i=0;i<=maxpair;++i)logv[i]=log(double(i+1));
    vector<int> ix(words);vector<int> count;
    for(int i=0;i<words;++i){
        if(count.empty()||one[i]!=count.back())count.push_back(one[i]);
        ix[i]=int(count.size())-1;
    }
    int levels=count.size();
    vector<double> norm(levels*levels);
    double rate=19.0/total;
    for(int a=0;a<levels;++a)
        for(int b=0;b<levels;++b)norm[a*levels+b]=log(rate*count[a]*count[b]+1.0);
    auto cell=[&](int a,int b){
        int n=0;
        if(a<side && b<side)n=dense[a*side+b];
        else if(one[a] && one[b]){
            auto it=tail[a].find(b);
            if(it!=tail[a].end())n=it->second;
        }
        return logv[n]-norm[ix[a]*levels+ix[b]];
    };
    cout<<setprecision(16);
    int n,m,draws;
    while(cin>>n>>m>>draws){
        assert(n>0 && m>0 && n<5000 && draws>=0);
        vector<Seq> w(2*n);for(auto &x:w)x=seq();
        vector<pair<int,int>> pairs(m);
        for(auto &[i,j]:pairs)cin>>i>>j;
        vector<double> cache(4*n*n,NAN);
        auto link=[&](int u,int v){
            double &memo=cache[u*(2*n)+v];
            if(!isnan(memo))return memo;
            const auto &x=w[u],&y=w[v];
            double sum=0;int ct=0;
            for(int i=0;i<min(20,int(x.size()));++i){
                int a=x[x.size()-1-i];
                if(a<exclude)continue;
                for(int j=(i==0);j<min(20-i,int(y.size()));++j){
                    int b=y[j];
                    if(b<exclude)continue;
                    ++ct;sum+=cell(a,b);
                }
            }
            memo=sum/max(ct,1);
            return memo;
        };
        double actual=0,other=0;
        for(auto [a,b]:pairs){
            actual+=link(a,b);other+=link(a+n,b+n);
        }
        int high=0,high2=0;
        Seq p(n),f(n);
        for(int k=0;k<draws;++k){
            for(int &a:p)cin>>a;
            for(int &a:f)cin>>a;
            assert(cin);
            double perm=0,left=0,right=0;
            for(auto [a,b]:pairs){
                perm+=link(p[a],p[b]);
                left+=link(a+f[a]*n,b+f[b]*n);
                right+=link(a+(1-f[a])*n,b+(1-f[b])*n);
            }
            high+=perm>=actual-1e-9;
            high2+=left-right>=actual-other-1e-9;
        }
        cout<<actual<<' '<<other<<' '<<high<<' '<<high2;
        for(auto [a,b]:pairs)cout<<' '<<link(a,b)<<' '<<link(a+n,b+n);
        cout<<'\n'<<flush;
    }
}

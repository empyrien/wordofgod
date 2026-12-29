// Compare paired flanks of length 60 to each document. A query supplies
// only the flanks, never the value or a model of the intervening letters.
// Output every pair of bounds with <=12 edits on each flank and gap [0,40].
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using U=uint64_t;
using V=vector<pair<int,int>>;
constexpr int L=60, K=12, G=40;

struct Flank {
    U match[128]={};
    explicit Flank(const string&s) {
        assert(int(s.size())==L);
        for(int i=0;i<L;i++)match[(unsigned char)s[i]]|=U(1)<<i;
    }
    // Bit-vector Levenshtein with a free prefix and each target end fixed.
    V hits(const string& t,const vector<int>& regions) const {
        int n=int(t.size());
        V out;
        for(int i=0;i<int(regions.size());){
            int low=regions[i]-K,high=regions[i]+K;
            ++i;
            while(i<int(regions.size())&&regions[i]-K<=high+1){
                high=regions[i]+K;++i;
            }
            low=max(low,L-K); high=min(high,n);
            if(low>high)continue;
            // Earlier letters cannot take part in a passing match here.
            int start=max(0,low-(L+K));
            U plus=~U(0),minus=0;int d=L;
            for(int k=start;k<high;k++){
                U a=match[(unsigned char)t[k]],v=a|minus;
                U h=((((a&plus)+plus)^plus)|a);
                U hp=minus|~(h|plus),hm=plus&h;
                d+=int((hp>>(L-1))&1)-int((hm>>(L-1))&1);
                hp<<=1;hm<<=1;
                plus=hm|~(v|hp);minus=hp&v;
                if(k+1>=low&&d<=K)out.emplace_back(k+1,d);
            }
        }
        return out;
    }
};

// Thirteen disjoint blocks of lengths four and five. Twelve unit edits
// cannot spoil all of them. A surviving exact block implies an end within
// twelve positions of its unedited end. This loses no qualifying flanks.
struct Seeds {
    unordered_map<U,vector<pair<int,int>>> bins;
    vector<Flank> flanks;
    vector<vector<int>> bounds;
    void add(const string& q){
        int id=int(flanks.size());
        flanks.emplace_back(q);bounds.emplace_back();
        for(int i=0;i<K+1;i++){
            int a=i*L/(K+1),b=(i+1)*L/(K+1);
            U key=0;
            for(int j=b-1;j>=a;--j)key=(key<<8)|(unsigned char)q[j];
            bins[key].emplace_back(id,L-a);
        }
    }
    void collect(const string& t){
        for(auto& v:bounds)v.clear();
        U key=0;
        for(int i=int(t.size())-1;i>=0;--i){
            key=(key<<8)|(unsigned char)t[i];
            for(U mask:{U(0xffffffff),U(0xffffffffff)}){
                auto it=bins.find(key&mask);
                if(it==bins.end())continue;
                for(auto [id,d]:it->second)bounds[id].push_back(i+d);
            }
        }
        for(auto& v:bounds)sort(v.begin(),v.end());
    }
};

int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int total;cin>>total;
    Seeds left,right;
    for(int k=0;k<total;k++){
        string a,b;cin>>a>>b;
        left.add(a);reverse(b.begin(),b.end());right.add(b);
    }
    string id,t;
    while(cin>>id>>t){
        int m=int(t.size());if(m<2*(L-K))continue;
        string rt(t.rbegin(),t.rend());
        left.collect(t);right.collect(rt);
        for(int k=0;k<total;k++){
            auto &u=left.bounds[k],&v=right.bounds[k];
            if(u.empty()||v.empty())continue;
            vector<int> aa,bb;
            // Keep only endpoints whose intervals could form a pair.
            for(int x:u){
                auto it=lower_bound(v.begin(),v.end(),m-x-G-2*K);
                if(it!=v.end()&&*it<=m-x+2*K)aa.push_back(x);
            }
            if(aa.empty())continue;
            V a=left.flanks[k].hits(t,aa);
            if(a.empty())continue;
            for(int y:v){
                auto it=lower_bound(aa.begin(),aa.end(),m-y-G-2*K);
                if(it!=aa.end()&&*it<=m-y+2*K)bb.push_back(y);
            }
            V b=right.flanks[k].hits(rt,bb);
            reverse(b.begin(),b.end());
            size_t s=0;
            for(auto [i,di]:a){
                while(s<b.size()&&m-b[s].first<i)++s;
                for(size_t j=s;j<b.size()&&m-b[j].first<=i+G;++j)
                    cout<<id<<' '<<k<<' '<<i<<' '<<m-b[j].first<<' '<<di<<' '<<b[j].second<<'\n';
            }
        }
    }
}

// Find identical flanks of a word-level insertion. C++17. IDs are local.
#include <iostream>
#include <array>
#include <vector>
#include <cstdint>
#include <algorithm>
#include <cassert>
using namespace std;
struct Para { int group, archive; vector<int> w; };
struct Entry {
    uint64_t l, r;
    int p, i;
    bool operator<(const Entry &o) const {
        if (l != o.l) return l<o.l;
        if (r != o.r) return r<o.r;
        return p!=o.p ? p<o.p : i<o.i;
    }
};
static uint64_t key(const vector<int> &w, int j) {
    return (uint64_t(w[j])<<40) | (uint64_t(w[j+1])<<20) | uint64_t(w[j+2]);
}
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if(!(cin>>n))return 2;
    vector<Para> text(n);
    vector<Entry> cuts;
    for(int p=0;p<n;++p){
        int size;
        Para &v=text[p];
        cin>>v.group>>v.archive>>size;
        v.w.resize(size);
        for(auto &a:v.w) {
            cin>>a;
            assert(a>=0 && a<(1<<20));
        }
        if (size>=9)
            for(int i=3;i+3<=size;++i)
                cuts.push_back(Entry{key(v.w,i-3),key(v.w,i),p,i});
    }
    assert(!cin.fail());
    sort(cuts.begin(),cuts.end());
    for(int q=0;q<n;++q){
        const auto &u=text[q];
        const auto &b=u.w;
        int m=int(b.size());
        if(m<13)continue;
        for(int j=3;j+7<=m;++j){
            auto l=key(b,j-3);
            auto first=lower_bound(cuts.begin(),cuts.end(),Entry{l,0,-1,-1});
            if(first==cuts.end() || first->l!=l)continue;
            auto last=lower_bound(first,cuts.end(),Entry{l+1,0,-1,-1});
            for(int t=j+4;t<=min(m-3,j+60);++t){
                auto r=key(b,t);
                auto it=lower_bound(first,last,Entry{l,r,-1,-1});
                for(;it!=last && it->r==r;++it){
                    const auto &v=text[it->p];
                    if (v.group==u.group || !(u.archive||v.archive))continue;
                    const auto &a=v.w;
                    int i=it->i,L=3,R=3;
                    while(i>L && j>L && a[i-1-L]==b[j-1-L])++L;
                    while(i+R<int(a.size()) && t+R<m && a[i+R]==b[t+R])++R;
                    if(L+R<9)continue;
                    cout<<it->p<<' '<<i<<' '<<q<<' '<<j<<' '<<t<<' '<<L<<' '<<R<<'\n';
                }
            }
        }
    }
}

// Same word stream and one alphabet per iteration. The broad comparison
// permits short words, either direction, and all nontrivial permutations.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
struct Slot { int offset,a,b; };
struct Frame {
    int anchor,gap,rule;
    vector<Slot> slots;
};
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int k,n,m,d;
    if (!(cin>>k>>n>>m>>d)) return 2;
    vector<vector<int>> forms(k);
    for (auto &w:forms) {
        int count; cin >> count;
        for (int j=0;j<count;j++) {
            int b;cin>>b;w.push_back(b);
        }
    }
    vector<Frame> frames(n);
    for (auto &r:frames) {
        int count;cin>>r.anchor>>r.gap>>r.rule>>count;
        assert(r.gap>=5 && r.gap<100 && count<=97);
        r.slots.resize(count);
        for (auto &s:r.slots) cin>>s.offset>>s.a>>s.b;
    }
    vector<int> weights(m),v(k);
    for (int z=0;z<d;z++) {
        for (int &u:weights) cin>>u;
        if (!cin) return 3;
        for (int i=0;i<k;i++) {
            int total=0;
            for (int a:forms[i]) total+=weights[a];
            v[i]=total;
        }
        // per minimum length, direction, distance scope (20/full)
        array<int,16> bound;
        bound.fill(101);
        for (int i=0;i<n;++i) {
            auto &f=frames[i];
            int nhit=0;
            array<Slot,99> hits;
            int target=v[f.anchor];
            for (const auto &r:f.slots) {
                if (v[r.a]+v[r.b]!=target) continue;
                for (int j=0;j<nhit;j++) {
                    const auto &p=hits[j];
                    if (r.offset<p.offset+2 || r.a==p.a || r.a==p.b || r.b==p.a || r.b==p.b) continue;
                    bool strict=min({forms[p.a].size(),forms[p.b].size(),forms[r.a].size(),forms[r.b].size()})>=3;
                    for (int base=0;base<=(f.rule?8:0);base+=8) for (int b=0;b<=int(strict);b++) {
                        int k=base+b*4;
                        bool fromLeft=(r.offset+1<=20),fromRight=(f.gap-p.offset<=20);
                        bound[k]=min(bound[k],f.gap+1);
                        if (fromLeft) bound[k+1]=min(bound[k+1],f.gap+1);
                        bound[k+2]=min(bound[k+2],f.gap+1);
                        if (fromRight) bound[k+3]=min(bound[k+3],f.gap+1);
                    }
                    if (!z) cout<<"O "<<i<<" "<<p.offset<<" "<<r.offset<<" "<<strict<<"\n";
                }
                hits[nhit++]=r;
            }
        }
        cout<<"S";
        for (int b:bound) cout<<" "<<b;
        cout<<"\n";
    }
}

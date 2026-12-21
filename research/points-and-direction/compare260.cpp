// Compare fixed frames under shared alternative abjad assignments.
// One draw is one alphabet across *all* test cases, never one per phrase.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
struct Slot {
    int s, a, b;
};
struct Frame {
    int modes, order, anchor;
    vector<Slot> slots;
};
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t, n, k, m;
    if (!(cin >> t >> n >> k >> m)) return 2;
    vector<vector<unsigned char>> words(t);
    for (auto &w:words) {
        int l; cin >> l;
        for (int i=0;i<l;++i) {
            int a; cin >> a; assert(a>=0 && a<k);
            w.push_back(a);
        }
    }
    vector<Frame> frames(n);
    for (auto &f:frames) {
        int l;
        cin >> f.modes >> f.order >> f.anchor >> l;
        assert(f.anchor>=0 && f.anchor<t && f.order>=0 && f.order<5 && l<=38);
        f.slots.resize(l);
        for (auto &s:f.slots) {
            cin >> s.s >> s.a >> s.b;
            assert(s.s>=1 && s.s<=37 && s.a>=0 && s.b>=0 && s.a<t && s.b<t);
        }
    }
    vector<int> alphabet(k), values(t);
    for (int z=0;z<m;++z) {
        for (int &a:alphabet) cin >> a;
        if (!cin) return 3;
        for (int i=0;i<t;++i) {
            int total=0;
            for (int c:words[i]) total+=alphabet[c];
            values[i]=total;
        }
        uint32_t close=0, wide=0;
        int n_tight=0, n_wide=0;
        for (int u=0;u<n;++u) {
            auto &f=frames[u];
            int target=values[f.anchor], nhit=0;
            array<Slot,38> seen;
            for (auto &r:f.slots) {
                if (values[r.a]+values[r.b]!=target) continue;
                bool found=false;
                for (int j=0;j<nhit;++j) {
                    auto &p=seen[j];
                    if (r.s>=p.s+2 && r.a!=p.a && r.a!=p.b && r.b!=p.a && r.b!=p.b) {
                        found=true;
                        break;
                    }
                }
                if (!found) {
                    seen[nhit++]=r;
                    continue;
                }
                uint32_t hit=0;
                for (int s=0;s<3;++s)
                    if (f.modes & (1<<s)) hit |= 1u<<(5*s+f.order);
                bool tight=r.s+1<=20;
                if (z==0) cout << "OBS " << u << " " << tight << "\n";
                if (tight) { close|=hit; ++n_tight; }
                wide|=hit; ++n_wide;
                break;
            }
        }
        cout << z << " " << close << " " << wide << " " << n_tight << " " << n_wide << "\n";
    }
}

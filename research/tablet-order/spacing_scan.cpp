// Read title placements with forward and backward distances. For a proposed
// step n, candidates start exactly n minus the remaining distance away.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, h, rounds;
    if (!(cin >> n >> h >> rounds)) return 1;
    vector<int> gold(n);
    vector<vector<pair<int,int>>> tail(n);
    vector<vector<vector<int>>> head(h);
    for (int i=0; i<n; ++i) {
        int m;
        cin >> gold[i] >> m;
        while (m--) {
            int t, f, b;
            cin >> t >> f >> b;
            assert(t>=0 && t<h && f>=0 && b>0);
            if (int(head[t].size())<=f) head[t].resize(f+1);
            head[t][f].push_back(i);
            tail[i].emplace_back(t,b);
        }
        sort(tail[i].begin(),tail[i].end());
    }
    vector<int> dist(h), last(n,-1), tally(n), touched;
    vector<int> path(n), seen(n,-1);
    for (int r=0; r<rounds; ++r) {
        for (auto& x : dist) cin >> x;
        assert(cin);
        long long once=0, many=0, three=0, forced=0, two=0, hits=0, agreements=0, any=0;
        int maximum=0;
        vector<vector<int>> log;
        #ifdef CONVERGENCE
        vector<int> matches;
        #endif
        for (int i=0; i<n; ++i) {
            touched.clear();
            for (auto [t,b] : tail[i]) {
                const int d=dist[t]-b;
                if (d<0 || d>=int(head[t].size())) continue;
                for (int j : head[t][d]) {
                    if (j==i || last[j]==t) continue;
                    last[j]=t;
                    if (!tally[j]) touched.push_back(j);
                    ++tally[j];
                }
            }
            int top=0, winner=-1;
            for (int j : touched) {
                int m=tally[j];
                assert(m>0);
                ++once;
                many+=m>=2;
                three+=m>=3;
                if (top<m) {
                    top=m;
                    winner=j;
                } else if (top==m) winner=-1;
                if (j==gold[i]) {
                    agreements+=m;
                    ++any;
                }
                if (r==0 && m>=2) log.push_back({0,i,j,m});
                tally[j]=0;
                last[j]=-1;
            }
            maximum=max(maximum,top);
            if (winner>=0) {
                if (r==0) log.push_back({1,i,winner,top});
                ++forced;
                if (top>=2) ++two;
                if (winner==gold[i]) {
                    ++hits;
                    #ifdef CONVERGENCE
                    matches.push_back(i);
                    #endif
                }
            }
            path[i]=(top>=2 ? winner : -1);
        }
        fill(seen.begin(),seen.end(),-1);
        #ifdef WINDOWS
        log.clear();
        #endif
        int longest=0;
        for (int i=0; i<n; ++i) {
            if (path[i]<0) continue;
            int count=0;
            for (int j=i; j>=0 && seen[j]!=i; j=path[j]) {
                seen[j]=i;
                ++count;
            }
            longest=max(longest,count);
            #ifdef WINDOWS
            if (count>=6) {
                int j=i;
                for (int k=0;k<6;++k,j=path[j]) log.push_back({3,r,i,j});
            }
            #endif
        }
        #ifdef CONVERGENCE
        log.clear();
        for (int q : matches) log.push_back({2,r,q,0});
        #endif
        cout << once << " " << many << " " << three << " " << maximum << " "
             << forced << " " << two << " " << longest << " " << hits << " "
             << agreements << " " << any << " " << log.size() << "\n";
        for (const auto& e : log)
            cout << e[0] << " " << e[1] << " " << e[2] << " " << e[3] << "\n";
    }
}

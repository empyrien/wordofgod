// Every exact A...B...C...B...A in 250, restricted to eligible roots.
// Values are integer counts of written letters, not a fitting parameter.
// For fixed i,j hold only the LAST possible outer and inner occurrences.
// These bound exactly the union of eligible center positions. The earliest
// possible completion is reconstructed separately for the greedy detector.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <map>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

using namespace std;
using Triple = array<int, 3>;

struct Frame {
    int i, j, last_inner, last_outer;
};

struct Hit {
    int doc, family, i, j, h, inner, outer;
    bool updown, downup;
};

struct Document {
    int family, length;
    vector<int> type, up, down, next;
    vector<Frame> frames;
    void read(int types) {
        cin >> family >> length;
        assert(length >= 0);
        type.resize(length);
        next.resize(length, length);
        up.resize(length + 1, 0);
        down.resize(length + 1, 0);
        map<int, int> seen;
        for (int i = 0; i < length; ++i) {
            int word, a, b;
            cin >> word >> a >> b;
            assert(cin && word >= 0 && word < types);
            type[i] = word;
            up[i + 1] = up[i] + a;
            down[i + 1] = down[i] + b;
            if (word && seen.count(word)) next[seen[word]] = i;
            if (word) seen[word] = i;
        }
        for (int i = 0; i < length; ++i) {
            if (next[i] >= length || next[i] - i >= 250) continue;
            int last = next[i];
            while (next[last] < length && next[last] - i < 250) last = next[last];
            for (int j = i + 1; j + 2 < last; ++j) {
                if (next[j] >= last || type[j] == type[i]) continue;
                int b = next[j];
                while (next[b] < last) b = next[b];
                if (b > j + 1) frames.push_back({i,j,b,last});
            }
        }
    }
    Hit observation(int d, int i, int j, int h, int b, int a) const {
        return {d, family, i, j, h, b, a,
                up[h] > up[i+1] && down[a] > down[h+1],
                down[h] > down[i+1] && up[a] > up[h+1]};
    }
};

using Results = map<Triple, vector<Hit>>;
using Summary = array<int,10>;

Summary describe(const Results &hits, int sample, int greedy) {
    // Count type triples, rather than the number of overlapping matches.
    Summary tally{};
    for (const auto &entry : hits) {
        const auto &triple = entry.first;
        const auto &rows = entry.second;
        ++tally[0];
        tally[1] += rows.size();
        bool shared=false, different=false, opposite=false, unambiguous=false;
        bool opp_family=false, pure_family=false, signal=false, signal_pair=false;
        for (const auto &a : rows) {
            signal |= a.updown;
            if (!sample) {
                cout << "H " << greedy << " " << a.doc << " " << triple[0] << " "
                     << triple[1] << " " << triple[2] << " " << a.i << " " << a.j
                     << " " << a.h << " " << a.inner << " " << a.outer << " "
                     << a.updown << " " << a.downup << "\n";
            }
            if (rows.front().doc == rows.back().doc) continue;
            shared=true;
            different |= a.family != rows.front().family;
            if (!a.updown) continue;
            for (const auto &b : rows) {
                if (a.doc == b.doc) continue;
                signal_pair |= b.updown;
                if (!b.downup) continue;
                opposite = true;
                opp_family |= (a.family != b.family);
                if (a.downup || b.updown) continue;
                unambiguous=true;
                pure_family |= (a.family != b.family);
            }
        }
        tally[2] += shared;
        tally[3] += different;
        tally[4] += opposite;
        tally[5] += unambiguous;
        tally[6] += opp_family;
        tally[7] += pure_family;
        tally[8] += signal;
        tally[9] += signal_pair;
    }
    return tally;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int ntypes, nbooks, nletters, draws;
    cin >> ntypes >> nbooks >> nletters >> draws;
    assert(ntypes>0 && nletters==29 && draws>1);
    vector<vector<int>> letters(ntypes);
    for (auto &term : letters) {
        int n; cin >> n;
        term.resize(n);
        for (auto &c : term) {
            cin >> c;
            assert(c>=0 && c<nletters);
        }
    }
    vector<Document> books(nbooks);
    size_t nframes=0;
    for (auto &doc : books) {
        doc.read(ntypes);
        nframes += doc.frames.size();
    }
    cout << "N " << nframes << "\n";
    vector<int> value(ntypes), alphabet(nletters);
    for (int sample=0; sample<draws; ++sample) {
        for (int &c : alphabet) cin >> c;
        assert(cin);
        for (int i=0; i<ntypes; ++i) {
            int sum=0;
            for (int c : letters[i]) sum += alphabet[c];
            value[i]=sum;
        }
        Results hits[2];
        for (int d=0; d<nbooks; ++d) {
            const auto &doc=books[d];
            const auto &w=doc.type;
            for (auto f : doc.frames) {
                int i=f.i, j=f.j;
                int x=value[w[i]], y=value[w[j]];
                if (y < 2*x || y > 19*x || y%x) continue;
                int z=y*(y/x);
                bool first=true;
                for (int h=j+1; h<f.last_inner; ++h) {
                    if (value[w[h]]!=z) continue;
                    Triple base={w[i],w[j],w[h]};
                    hits[0][base].push_back(doc.observation(d,i,j,h,f.last_inner,f.last_outer));
                    if (!first) continue;
                    first=false;
                    bool nearest=true;
                    for (int t=i+1; t<j; ++t) {
                        if (value[w[t]]==y) {nearest=false; break;}
                    }
                    if (!nearest) continue;
                    int b=doc.next[j];
                    while (b<=h) b=doc.next[b];
                    int a=doc.next[i];
                    while (a<=b) a=doc.next[a];
                    assert(a<=f.last_outer && a-i<250);
                    hits[1][base].push_back(doc.observation(d,i,j,h,b,a));
                }
            }
        }
        for (int greedy=0; greedy<=1; ++greedy) {
            auto summary=describe(hits[greedy],sample,greedy);
            cout << "S " << sample << " " << greedy;
            for (int t : summary) cout << " " << t;
            cout << "\n";
        }
    }
}

// Global unit-cost Levenshtein distance for folded text in the private
// one-byte-per-letter alphabet. Only return pairs meeting d/max(m,n) <= .30.
// Myers bit-vector recurrence, with carries at machine word boundaries.
#include <algorithm>
#include <stdexcept>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

using U = std::uint64_t;
using std::vector;
using std::string;

struct Pattern {
    std::size_t len, width;
    vector<U> equal, plus, minus_;
    explicit Pattern(const string& x):
        len(x.size()), width((len+63)/64),
        equal(128*width), plus(width), minus_(width) {
        for (std::size_t i=0; i<len; ++i) {
            unsigned c = static_cast<unsigned char>(x[i]);
            if (c>127) throw std::runtime_error("Use the folded input");
            equal[c*width+(i>>6)] |= U(1)<<(i&63);
        }
    }

    int match(const string& y, int limit) {
        int score = static_cast<int>(len);
        U last = U(1)<<((len-1)&63);
        std::fill(plus.begin(),plus.end(),~U(0));
        std::fill(minus_.begin(),minus_.end(),U(0));
        int remaining = static_cast<int>(y.size());
        for (unsigned char c : y) {
            if (c>127) throw std::runtime_error("Use the folded input");
            const U* eq = &equal[c*width];
            U add=0, cp=1, cm=0, hp=0, hm=0;
            for (std::size_t j=0; j<width; ++j) {
                U p=plus[j], n=minus_[j], a=eq[j], v=a|n;
                U sum, tmp;
                bool c1 = __builtin_add_overflow(a&p, p, &tmp);
                bool c2 = __builtin_add_overflow(tmp, add, &sum);
                add = U(c1 | c2);
                U h = (sum^p)|a;
                hp = n|~(h|p);
                hm = p&h;
                U sp = (hp<<1)|cp, sm = (hm<<1)|cm;
                cp = hp>>63;
                cm = hm>>63;
                plus[j] = sm|~(v|sp);
                minus_[j] = sp&v;
            }
            score += int((hp&last)!=0)-int((hm&last)!=0);
            --remaining;
            if (score-remaining>limit) return limit+1;
        }
        return score;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::size_t n,m;
    while (std::cin>>n>>m) {
        string line;
        std::getline(std::cin,line);
        vector<string> x(n),y(m);
        for (auto& s:x) if (!std::getline(std::cin,s)) return 2;
        for (auto& s:y) if (!std::getline(std::cin,s)) return 2;
        std::ostringstream results;
        for (std::size_t i=0; i<n; ++i) {
            auto a=x[i].size();
            if (!a) continue;
            bool ready=false;
            Pattern p("");
            for (std::size_t j=0; j<m; ++j) {
                auto b=y[j].size(), longer=std::max(a,b);
                int limit=static_cast<int>(3*longer/10);
                if (!b || longer-std::min(a,b)>static_cast<std::size_t>(limit)) continue;
                if (!ready) {
                    p=Pattern(x[i]);
                    ready=true;
                }
                int d=p.match(y[j],limit);
                if (d<=limit) results<<i<<' '<<j<<' '<<d<<' '<<longer<<'\n';
            }
        }
        std::cout<<results.str()<<".\n"<<std::flush;
    }
    return 0;
}

// Compare six consecutive pieces and all single *internal* omissions from seven.
// Each six has a fixed-endpoint centered score and its own eligibility flag.
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>
namespace {
struct Piece { int outgoing, incoming; };
inline uint64_t pick(std::mt19937_64& rng, uint64_t n) {
    const uint64_t k = (uint64_t(0) - n) % n;
    for (;;) {
        const uint64_t x = rng();
        if (x >= k) return x % n;
    }
}
inline bool valid(int mask) {
    return (mask & (mask >> 1) & (mask >> 2)) != 0;
}
}
extern "C" void omitted(int n, int trials, uint64_t seed,
    const int* outgoing, const int* incoming, const int* weights,
    int* max_plain, int* max_skip, int* first, int* eligible, int* sample) {
    std::mt19937_64 rng(seed);
    std::vector<int> order(n);
    std::vector<Piece> v(n);
    for (int trial = 0; trial <= trials; ++trial) {
        std::iota(order.begin(), order.end(), 0);
        if (trial) for (int k = n - 1; k > 0; --k)
            std::swap(order[k], order[pick(rng, k + 1)]);
        if (trial == 1) std::copy(order.begin(), order.end(), sample);
        for (int i = 0; i < n; ++i) v[i] = {outgoing[order[i]], incoming[order[i]]};
        int base = max_plain[trial], skip = max_skip[trial];
        for (int j = 0; j <= n - 6; ++j) {
            const auto w = v.data() + j;
            const int end = j < n - 6 ? 6 : 5;
            int total = 0, short_total = 0;
            int touch[7] = {}, near[6] = {}, jump[5] = {};
            int straight = 0, mask = 0, mask2 = 0;
            // Every possible edge of any one six occurs 6 times in its 24 orders.
            // For a seven we remove the row and column of the skipped position.
            for (int a = 0; a < end; ++a) {
                const auto row = weights + w[a].outgoing;
                for (int b = 1; b <= end; ++b) {
                    if (a == b || (a == 0 && b == end)) continue;
                    const int x = row[w[b].incoming];
                    if (x == INT32_MIN) continue;
                    total += x;
                    touch[a] += x;
                    touch[b] += x;
                    if (a < 5 && b < 6 && (a != 0 || b != 5)) short_total += x;
                    if (b == a + 1) {
                        straight += x;
                        near[a] = x;
                        mask |= 1 << a;
                    } else if (b == a + 2) {
                        jump[a] = x;
                        mask2 |= 1 << a;
                    }
                }
            }
            const int raw = 6 * (4 * (straight - near[5]) - short_total);
            const bool ok = valid(mask & 31);
            if (ok) base = std::max(base, raw);
            if (!trial) { first[j * 6] = raw; eligible[j * 6] = ok; }
            if (end < 6) continue;
            for (int k = 1; k <= 5; ++k) {
                const int kept = straight - near[k-1] - near[k] + jump[k-1];
                const int score = 6 * (4 * kept - (total - touch[k]));
                const int edges = (mask & ((1 << (k-1)) - 1))
                               | (mask2 & (1 << (k-1)))
                               | ((mask >> (k+1)) << k);
                const bool support = valid(edges);
                if (support) skip = std::max(skip, score);
                if (!trial) { first[j*6+k] = score; eligible[j*6+k] = support; }
            }
        }
        max_plain[trial] = base;
        max_skip[trial] = skip;
    }
}

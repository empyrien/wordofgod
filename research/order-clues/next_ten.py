"""Predict the ten remaining slots without inspecting any word beyond the opening."""

from collections import Counter, defaultdict
import sys
from eleven_calls import gather, FIRST
from number_lookup import write


def follow(pool, restrict, chain):
    transitions = defaultdict(Counter)
    freq = Counter()
    for u in pool:
        for a, b in zip(u, u[1:]):
            freq[b] += 1
            transitions[a][b] += 1
    weight = sum(freq.values())
    possible = {w for w in freq if (not restrict or len(w) == 8) and w != FIRST}
    last = FIRST
    calls = []
    for i in range(10):
        counts = transitions[last] if chain else Counter()
        candidates = sorted(possible, key=lambda w: (-counts[w] * weight - freq[w], w))
        if not candidates:
            calls.append([None, 0, 0, 0])
            continue
        best = candidates[0]
        calls.append([best, counts[best], freq[best], len(candidates)])
        last = best
        possible.remove(best)
    return dict(weight=weight, calls=calls)


def run(cache):
    g = gather(cache)
    return {
        s: {
            k: follow(g[s], r, c)
            for k, r, c in [
                ("order8", True, True),
                ("order", False, True),
                ("frequency8", True, False),
                ("frequency", False, False),
            ]
        }
        for s in ("other_any", "earlier_any")
    }


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])

"""Contact score for unvowelled Arabic/Persian: is b the very next word after a?

Evidence.  True neighbours (cases) are contrasted with near misses from the same
paragraphs (controls): forward pairs with one to four words omitted and, for about a
fifth of the controls, neighbours in reversed order.  A pair therefore gains nothing
from shared topic, common words or forward order alone; it must look like contact
rather than a gap, and like a-b rather than b-a:

    score ~ log [ P(a, b | adjacent) / P(a, b | near miss) ]

Model.  Most pairs in a new author are unseen, so the log-odds are a sum of terms
from general to specific, each finer one shrunk to zero unless its counts support it:

    class x class  +  word x class  +  class x word  +  word x word

Classes are learned from the same contrast.  Rare and unseen words are represented by
their affixes, which carry much of the syntax in unvowelled spelling.

The constants are a-priori choices, not tuned or validated on any corpus: check
calibration on held-out text by another author before reading scores as odds.
"""
from array import array
from collections import Counter
from itertools import chain, islice
from math import exp, log, tanh

GAPS = (2, 3, 4, 5)  # distances of the forward controls: one to four omitted words
K = 64               # word classes on each side of the join
SWEEPS = 8           # rounds of class refinement
OWN = 8              # occurrences that earn a word parameters of its own
BORROW = 20          # pseudo-occurrences a word borrows from words of like affixes


def shapes(w):
    """Affix signatures of w, finest first, each leaving at least two stem letters."""
    n = len(w)
    for p, s in ((3, 3), (3, 2), (2, 3), (2, 2), (3, 1), (1, 3), (2, 1), (1, 2), (1, 1), (0, 1)):
        if n >= p + s + 2:
            yield f"{w[:p]}~{w[n - s:]}"
    yield str(n)


def prob(z):
    """Logistic function, kept strictly inside (0, 1)."""
    return 1 / (1 + exp(-max(-9.0, min(9.0, z))))


def make_join(train):
    """Learn from normalized paragraphs; return score(a, b) in [-4, 4].

    Positive scores favour adjacency; negative ones favour a gap or the wrong order.
    """
    # 1. Units.  Frequent words stand for themselves; rare ones are pooled by affix
    #    signature, which is also how words unseen in training will be treated.
    ids, text = {}, []
    for t in train:
        text.append([ids.setdefault(w, len(ids)) for w in t.split()])
    V, freq = len(ids), Counter(chain.from_iterable(text))
    rare = [w for w, v in ids.items() if freq[v] < OWN]
    size = Counter(s for w in rare for s in shapes(w))
    floor = min(40, 2 + len(rare) // 500)  # word types a signature must cover
    sig = {"": 0}
    for w in rare:
        sig.setdefault(next((s for s in shapes(w) if size[s] >= floor), ""), len(sig))

    def shape(w):
        return next((sig[s] for s in shapes(w) if s in sig), 0)

    S = len(sig)
    parent, unit = list(range(S)), {}  # units 0..S-1 are signatures, the rest words
    for w, v in ids.items():
        unit[w] = shape(w)
        if freq[v] >= OWN:
            parent.append(unit[w])
            unit[w] = len(parent) - 1
    N, item = len(parent), list(unit.values())

    # 2. Evidence.  Each distinct word pair votes once per relation (near, far), so a
    #    set phrase cannot pass for grammar.  Its frequency, in paragraphs, is credited
    #    to that pair alone (hits, miss).
    near, far = ([[[] for _ in parent] for _ in range(2)] for _ in range(2))
    hits, miss, mass = {}, {}, [0, 0]
    for d in (1, *GAPS, -1):
        seen = Counter()
        for p in text:
            seen.update({a * V + b for a, b in (zip(p, p[d:]) if d > 0 else zip(p[1:], p))})
        (after, before), exact = (near, hits) if d == 1 else (far, miss)
        mass[d != 1] += seen.total()
        for k, n in seen.items():
            a, b = divmod(k, V)
            i, j = item[a], item[b]
            after[i].append(j)
            before[j].append(i)
            k = i * N + j
            exact[k] = exact.get(k, 0) + n
    G = mass[0] / max(1, mass[1])  # weight that balances controls against cases

    def views(side, i, other):
        """Votes of unit i by class of the other word: [cases, weighted controls]."""
        return [{c: n * g for c, n in Counter(map(other.__getitem__, v[side][i])).items()}
                for v, g in ((near, 1.0), (far, G))]

    # 3. Classes, by coordinate ascent on the likelihood of case versus control.
    def sweep(side, own, other, fit):
        """Move each unit to the class that best tells its neighbours from its controls.

        fit holds log P(case) and log P(control) as [other class][own class]; the refit
        is returned as [own class][other class], ready for the opposite side.
        """
        count = [[[2.0] * K for _ in range(K)] for _ in range(2)]  # two pseudo-votes
        new, lean = [], []
        for i in range(N):
            votes, k = views(side, i, other), own[i]
            if fit:
                s = [0.0] * K if i < S else lean[parent[i]]
                for table, vote in zip(fit, votes):
                    for c, n in vote.items():
                        s = [t + n * u for t, u in zip(s, table[c])]
                if i < S:  # mean evidence per occurrence: a prior for like-shaped words
                    g = BORROW / (1 + len(near[side][i]))
                    lean.append([t * g for t in s])
                k = s.index(max(s))
            new.append(k)
            for table, vote in zip(count, votes):
                for c, n in vote.items():
                    table[k][c] += n
        total = [[u + v for u, v in zip(*r)] for r in zip(*count)]
        return new, [[[log(u / t) for u, t in zip(*r)] for r in zip(table, total)]
                     for table in count]

    heavy = sorted(range(N), key=lambda i: -len(near[0][i]))[:K - 1]
    seed = {i: c for c, i in enumerate(heavy)}  # the best attested units found classes
    A = B = [seed.get(i, seed.get(p, K - 1)) for i, p in enumerate(parent)]
    fit = None
    for _ in range(SWEEPS):
        A, fit = sweep(0, A, B, fit)  # class as left word: what follows it?
        B, fit = sweep(1, B, A, fit)  # class as right word: what precedes it?

    # 4. Log-odds tables, general to specific.
    def shrink(cells, table):
        """Fill table with each cell's log-odds beyond its prior probability p.

        x cases and y controls update a beta prior with mean p and mass m.  The mass
        maximizes leave-one-out likelihood, then is doubled, because the habits of one
        author are weaker evidence about another.
        """
        probe = list(islice(cells(), 0, None, 4))

        def loo(m):
            return sum((x and x * log((x - 1 + m * p) / (x + y - 1 + m)))
                       + (y and y * log((y - G + m * (1 - p)) / (x + y - G + m)))
                       for _, x, y, p in probe)

        m = 2 * max((1, 2, 4, 8, 16, 32, 64, 128), key=loo)
        for k, x, y, p in cells():
            r = log((x + m * p) / (y + m * (1 - p)) * (1 - p) / p)
            if abs(r) > 0.03:
                table[k] = r
        return table

    def rows(side, other, slot):
        """Cells of unit x opposite class, with the class x class term as prior."""
        def cells():
            for i in range(N):
                x, y = views(side, i, other)
                for c in x.keys() | y.keys():
                    yield i * K + c, x.get(c, 0.0), y.get(c, 0.0), prob(T0[slot(i, c)])
        return cells

    def base(i, j):
        """Expected log-odds of contact before looking at the exact pair."""
        a, b = A[i], B[j]
        return T0[a * K + b] + T1[i * K + b] + T2[j * K + a]

    def pairs():
        """Exact pairs; one met only once, as a control, is left to the general terms."""
        for k, n in miss.items():
            if n > 1 or k in hits:
                yield k, hits.get(k, 0), n * G, prob(base(*divmod(k, N)))
        for k, n in hits.items():
            if k not in miss:
                yield k, n, 0, prob(base(*divmod(k, N)))

    T0 = array("f", (fit[0][b][a] - fit[1][b][a] for a in range(K) for b in range(K)))
    T1 = shrink(rows(0, B, lambda i, c: A[i] * K + c), array("f", bytes(4 * N * K)))
    T2 = shrink(rows(1, A, lambda j, c: c * K + B[j]), array("f", bytes(4 * N * K)))
    T3 = shrink(pairs, {})

    def score(a, b):
        """Shrunken log-odds of contact, squashed smoothly into [-4, 4].

        Cost: identify the two units, then read three small arrays and one pair table.
        """
        i = unit[a] if a in unit else shape(a)
        j = unit[b] if b in unit else shape(b)
        return 4 * tanh((base(i, j) + T3.get(i * N + j, 0.0)) / 4)

    return score


if __name__ == "__main__":
    from random import Random

    # Toy grammar: clauses "preposition al-noun" and "wa-verb noun-hu" in free order.
    rng = Random(1)
    prepositions = ("في", "من", "على")

    def clause():
        x, y = ("".join(rng.choices("جحخدذرزشصضطظعغق", k=3)) for _ in range(2))
        return rng.choice((f"{rng.choice(prepositions)} ال{x}", f"و{x} {y}ه"))

    score = make_join([" ".join(clause() for _ in range(12)) for _ in range(1000)])

    # The root of the test words never occurs in training, so only affixes can help.
    tests = (
        ("في", "القنع", 1),     # possible neighbours
        ("وقنع", "قنعه", 1),
        ("في", "وقنع", -1),     # right order, but only ever with a word omitted
        ("القنع", "قنعه", -1),
    )
    for a, b, sign in tests:
        value = score(a, b)
        print(f"{a} {b}: {value:+.2f}")
        assert 0 < sign * value <= 4
    print("toy test passed")

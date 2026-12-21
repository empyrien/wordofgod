"""Reflection forecasts with the four discovery positions and center removed.
See epistle-reflection-plan.md. Scores never choose an axis after seeing results.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations
from difflib import SequenceMatcher
import sys
from number_lookup import write
from epistle_openings import letters
from nine_frame import books

ALL = tuple(range(1, 20))
PRIOR = (2, 8, 10, 12, 18)
MAIN = tuple(i for i in ALL if i not in PRIOR)


def axis(c=10, universe=ALL):
    allow = set(universe)
    pairs = []
    for i in sorted(allow):
        j = (2 * c - i - 1) % 19 + 1
        if j > i and j in allow:
            pairs.append((i, j))
    return pairs


def exclusive(docs, width):
    idx = defaultdict(lambda: defaultdict(list))
    for i in ALL:
        w = docs[i]["body"]
        for q in range(len(w) - width + 1):
            idx[w[q : q + width]][i].append(q)
    scores = Counter()
    coverage = defaultdict(set)
    for row in idx.values():
        if len(row) != 2:
            continue
        ids = tuple(sorted(row))
        scores[ids] += 1
        for i, positions in row.items():
            for t in positions:
                coverage[ids].update((i, t + k) for k in range(width))
    return scores, {k: len(v) for k, v in coverage.items()}


def term(w, v):
    return v == w or v == "و" + w


def titles(body, pair):
    where = [[i + 1 for i, t in enumerate(body) if term(w, t)] for w in pair]
    z = sum(term(pair[0], t) and term(pair[1], v) for t, v in zip(body, body[1:]))
    return where, z


def rank(docs, i):
    cand = []
    for j in ALL:
        if i == j:
            continue
        p = docs[j]["pair"]
        where, z = titles(docs[i]["body"], p)
        count = len({w for w, seen in zip(p, where) if seen})
        if count:
            cand.append((-count, -z, min(t for xs in where for t in xs), p, j))
    return min(cand)[-1] if cand else None


def titlescores(docs):
    scores = defaultdict(Counter)
    where = {}
    choices = {i: rank(docs, i) for i in ALL}
    for i in ALL:
        for j in ALL:
            if i == j:
                continue
            pair = docs[j]["pair"]
            ids = tuple(sorted((i, j)))
            if j == 20 - i:
                pos, z = titles(docs[i]["body"], pair)
                where[i] = dict(
                    body_id=docs[i]["id"],
                    target=j,
                    terms=pair,
                    positions=pos,
                    adjacent=z,
                    chosen=choices[i],
                    predicted=docs[choices[i]]["pair"] if choices[i] else None,
                    same=titles(docs[i]["body"], docs[i]["pair"])[0],
                )
            scores["chosen"][ids] += int(choices[i] == j)
            for name, cut in [
                ("names", slice(None)),
                ("front", slice(30)),
                ("end", slice(-30, None)),
            ]:
                pos, z = titles(docs[i]["body"][cut], pair)
                scores[name][ids] += len({t for t, v in zip(pair, pos) if v})
                if name == "names":
                    for k, label in enumerate(("first", "second")):
                        scores[label][ids] += int(bool(pos[k]))
                    scores["ordered"][ids] += int(z > 0)
    return scores, dict(sorted(where.items()))


def exact(vec, who):
    @lru_cache(None)
    def counts(u):
        if not u:
            return {0: 1}
        d = Counter()
        for r in range(1, len(u)):
            add = vec.get((u[0], u[r]), 0)
            for score, c in counts(u[1:r] + u[r + 1 :]).items():
                d[score + add] += c
        return d

    distr = counts(who)
    n = sum(distr.values())
    expected = 1
    for k in range(1, len(who), 2):
        expected *= k
    assert n == expected
    assert sum(q * v for q, v in distr.items()) * (len(who) - 1) == n * sum(
        vec.get(p, 0) for p in combinations(who, 2)
    )
    counts.cache_clear()
    return distr


def report(vec, who):
    pairs = axis(10, who)
    assert len(pairs) * 2 == len(who)

    def score(pairs):
        return sum(vec.get(x, 0) for x in pairs)

    obs = score(pairs)
    freq = exact(vec, who)
    n = sum(freq.values())
    ge = sum(v for t, v in freq.items() if t >= obs)
    assert freq[obs] > 0
    out = dict(
        n=n,
        observed=obs,
        mean=sum(t * v for t, v in freq.items()) / n,
        ge=ge,
        upper=ge / n,
        pair_contributions=[vec.get(k, 0) for k in pairs],
    )
    if who == MAIN:
        out["distribution"] = dict(sorted(freq.items()))
        f = Counter(score(zip(who[:7], turn)) for turn in permutations(who[7:]))
        out["across_halves"] = dict(
            total=sum(f.values()),
            ge=sum(v for t, v in f.items() if t >= obs),
            mean=sum(t * v for t, v in f.items()) / sum(f.values()),
        )
        # Compare neighbors within the surviving sequence, and only truly consecutive pairs.
        out["neighbors_disjoint"] = score(zip(who[::2], who[1::2]))
    return out


def compare(vec):
    full = {k: sum(vec.get(p, 0) for p in axis(k)) for k in ALL}
    top = max(axis(10, MAIN), key=lambda p: vec.get(p, 0))
    nd = [vec.get((i, i + 1), 0) for i in range(1, 19)]
    return dict(
        main=report(vec, MAIN),
        whole=report(vec, tuple(i for i in ALL if i != 10)),
        inner17=report(vec, tuple(i for i in range(2, 19) if i != 10)),
        excluded_top=top,
        without_top=report(vec, tuple(i for i in MAIN if i not in top)),
        neighbors=nd,
        axis_scores=full,
        axes_reaching_observed=sum(v >= full[10] for v in full.values()),
    )


def fullmatches(docs):
    out = []
    for i, j in axis():
        a, b = docs[i]["body"], docs[j]["body"]
        match = SequenceMatcher(None, a, b, autojunk=False).find_longest_match(
            0, len(a), 0, len(b)
        )
        out.append(
            dict(
                pair=(i, j),
                main=i in MAIN,
                start=[match.a + 1, match.b + 1],
                n=match.size,
                sample=a[match.a : match.a + min(4, match.size)],
            )
        )
    return out


def wide(t, base):
    return any(
        t == u + base
        for u in ("", "ال", "و", "وال", "ء", "وء", "الء", "والء", "ب", "بال", "ل", "لل")
    )


def nearby(paths):
    by = defaultdict(Counter)
    for k, w, at in books(paths):
        places1 = [z for z, t in enumerate(w) if term("الازل", t)]
        places2 = [z for z, t in enumerate(w) if term("الابد", t)]
        if not places1 or not places2:
            continue
        for x, y, name in [
            (places1, places2, "azal_before_abad"),
            (places2, places1, "abad_before_azal"),
        ]:
            # Ordered positions, at most 30 tokens apart.
            z = [b - a for a in x for b in y if 0 < b - a <= 30]
            if z:
                q = by[k[:2] + "." + name]
                q["works"] += 1
                q["pairs"] += len(z)
                q["adjacent"] += z.count(1)
                q["within_5"] += sum(v <= 5 for v in z)
    return by


def lexical(docs):
    out = {}
    for i, target in [(2, "الابد"), (18, "الازل")]:
        w = docs[i]["body"]
        loc = [j + 1 for j, t in enumerate(w) if term(target, t)]
        broader = [(j + 1, t) for j, t in enumerate(w) if wide(t, target[2:])]
        out[i] = dict(
            target=target,
            exact=loc,
            front=[j for j in loc if j <= 30],
            broader=broader,
            same=[(j + 1, t) for j, t in enumerate(w) if wide(t, docs[i]["pair"][0][2:])],
        )
    return out


def main(paths):
    docs = letters(paths)
    mats, where = titlescores(docs)
    for n in range(1, 6):
        x, y = exclusive(docs, n)
        mats["words" + str(n)] = x
        if n == 3:
            mats["union"] = y
            mats["nonempty"] = {k: 1 for k, v in x.items() if v}
    return dict(
        main=axis(10, MAIN),
        primary=["words3", "names"],
        comparisons={k: compare(c) for k, c in mats.items()},
        all_pairs=[
            dict(pair=p, **{k: vec.get(p, 0) for k, vec in mats.items()})
            for p in combinations(ALL, 2)
        ],
        words=where,
        shared=fullmatches(docs),
        eternity=lexical(docs),
        context=nearby(paths),
    )


if __name__ == "__main__":
    write(main(sys.argv[1:4]), sys.argv[4])

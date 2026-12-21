"""Ordinary pair preferences and tests of the next ordered pair. See usage-plan.md."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import pairwise
from math import comb
from pathlib import Path
import sys
import numpy as np

from patterns import index, verify
from materials import LEX, family, holm, cache, save
from refrains import tanzil, cleanq

SEED = 612221
DRAWS = 9999


def fresh(p):
    return sum(map(len, p)) != 9


def preferred(source, target):
    # Unique orientation in each inventory, no filter on roles of the two titles.
    return sorted(
        p
        for p in source
        if p[::-1] not in source and (p in target) != (p[::-1] in target)
    )


def tail(a, n, b, m):
    """P[X>=a] in a draw of n from n+m with a+b successes."""
    return sum(
        comb(n, i) * comb(m, a + b - i) for i in range(a, min(n, a + b) + 1)
    ) / comb(n + m, a + b)


def contrasts(hits, omit=False):
    src = hits["BB"]
    tg = set(hits["BH"]["B_right"])
    first = {x for x, y in tg}
    last = {y for x, y in tg}

    def pick(key):
        return {
            p
            for p, sites in src[key].items()
            if fresh(p) and (not omit or any(k != "BB00004" for k, n, w in sites))
        }

    marked = pick("B_left")
    others = pick("bare") - marked - {p[::-1] for p in marked}

    def cataloged(p):
        return all("ال" + x in LEX for x in p)

    def counts(s, mode):
        if mode == "direction":
            s = preferred(s, tg)
        if mode == "roles":
            s = {p for p in s if p[0] in first and p[1] in last}
        return [sum(p in tg for p in s), len(s)]

    result = {}
    for lab, keep in [("all", lambda p: True), ("titles", cataloged)]:
        row = {}
        for mode in ["direct", "roles", "direction"]:
            a, n = counts({p for p in marked if keep(p)}, mode)
            b, m = counts({p for p in others if keep(p)}, mode)
            row[mode] = dict(
                marked=[a, n], other=[b, m], p=tail(a, n, b, m) if n and m else None
            )
        result[lab] = row
    return result


def tables(pairs):
    base = {}
    for x, y in pairs:
        for a, b in [(x, y), (y, x)]:
            for p, tag in [
                ((a, b), "bare"),
                ((a + "ا", b + "ا"), "ending"),
                (("ال" + a, "ال" + b), "articles"),
            ]:
                assert p not in base
                base[p] = (a, b), tag
    return base


def occurrences(original, related, path, hits, pairs):
    lookup = tables(pairs)
    out = defaultdict(lambda: defaultdict(list))

    def scan(k, n, text, keys):
        for i, (a, b) in enumerate(pairwise(text.split()), 1):
            tag = lookup.get((a, b))
            extra = False
            if tag is None and a.startswith("و"):
                tag = lookup.get((a[1:], b))
                extra = True
            if tag is None:
                continue
            p, form = tag
            for lab in keys:
                out[lab][p].append((k, n, i, form, extra))

    tanzil(path)
    for line in Path(path).read_text(encoding="utf8").splitlines():
        if line[:1].isdigit():
            c, n, t = line.split("|")
            scan(int(c), int(n), cleanq(t), ["Q"])
    omit = {
        (k, n)
        for sides in hits.values()
        for tag in ["B_left", "B_right"]
        for arr in sides[tag].values()
        for k, n, w in arr
    }
    groups = {family(k) for k, n in omit}
    skips = defaultdict(Counter)
    for special, data in enumerate([original, related]):
        for k, n, t in cache(data, bool(special)):
            lab = k[:2]
            skips[lab]["all"] += 1
            if (k, n) in omit:
                continue
            skips[lab]["paragraph"] += 1
            tags = [lab]
            if family(k) not in groups:
                skips[lab]["family"] += 1
                tags.append(lab + "_work")
            scan(k, n, t, tags)
    return out, dict(skips)


def conditional(chances, score):
    # probability-generating polynomial with exact integer coefficients
    v = [1]
    for a, n in chances:
        assert n > 0 and 0 <= a <= n
        v = [(n - a) * x + a * y for x, y in zip(v + [0], [0] + v)]
    chance = Fraction(sum(v[score:]), sum(v))
    return dict(
        score=score,
        n=len(chances),
        expected=sum(a / n for a, n in chances),
        p=float(chance) if chances else None,
        exact=[chance.numerator, chance.denominator],
        distribution=[c / sum(v) for c in v],
    )


def scoring(pairs, tg, records, wa=False):
    def frequency(z):
        return sum(1 for r in records.get(z, []) if wa or not r[-1])

    rows = {}
    scores = Counter()
    chances = []
    observed = 0
    for p in pairs:
        a, b = frequency(p), frequency(p[::-1])
        direct = p in tg
        rows[" ".join(p)] = [a, b]
        if a + b:
            chances.append((a if direct else b, a + b))
            observed += direct
        scores[
            "ties"
            if a == b and a > 0
            else "absent"
            if not (a + b)
            else "same"
            if a > b
            else "opposite"
        ] += 1
        if a != b:
            scores["voted"] += 1
            scores["agree_BH"] += int((a > b) == direct)
    return dict(counts=rows, summary=scores, conditional=conditional(chances, observed))


def streams(lookup, types):
    records = defaultdict(list)
    for p, sites in lookup.items():
        if p in types:
            for k, n, w in sites:
                records[k].append((n, w, types[p]))
    return {k: sorted(vals) for k, vals in sorted(records.items())}


def collect(sequences, width):
    ans = defaultdict(list)
    for k, events in sequences.items():
        for i in range(len(events) - width + 1):
            segment = events[i : i + width]
            labels = tuple(v[-1] for v in segment)
            if all(x != y for x, y in pairwise(labels)):
                ans[labels].append([k, [[n, w] for n, w, j in segment]])
    return ans


def test_runs(aa, bb, rng):
    src = {}
    observed = {}
    tgt = {}
    for w in (2, 3):
        src[w] = collect(aa, w)
        tgt[w] = collect(bb, w)
        observed[w] = sorted(src[w].keys() & tgt[w].keys())
    # Draw the entire stream, including repetitions. Singletons cannot make transitions.
    values = [
        np.array([c for n, i, c in row], dtype=np.int32)
        for row in aa.values()
        if len(row) > 1
    ]
    null = {w: Counter() for w in (2, 3)}
    for j in range(DRAWS):
        found = set()
        longer = set()
        for v in values:
            z = rng.permutation(v).tolist()
            for a, b in pairwise(z):
                if (a, b) in tgt[2]:
                    found.add((a, b))
            if tgt[3]:
                for t in zip(z, z[1:], z[2:]):
                    if t in tgt[3]:
                        longer.add(t)
        null[2][len(found)] += 1
        null[3][len(longer)] += 1
    result = {}
    for w in (2, 3):
        score = len(observed[w])
        result[w] = dict(
            source=len(src[w]),
            target=len(tgt[w]),
            matches=score,
            runs=[
                dict(labels=m, source=src[w][m], target=tgt[w][m]) for m in observed[w]
            ],
            null=dict(sorted(null[w].items())),
            mean=sum(k * v for k, v in null[w].items()) / DRAWS,
            p=(1 + sum(n for k, n in null[w].items() if k >= score)) / (DRAWS + 1),
        )
    return result


def sequence(s, t):
    rng = np.random.default_rng(SEED)
    eligible = {p for p in s.keys() | t.keys() if fresh(p)}
    codes = {p: i for i, p in enumerate(sorted(eligible), 1)}
    out = {}
    pv = {}
    for lab, keep in [("all", eligible), ("common", eligible & s.keys() & t.keys())]:
        types = {p: codes[p] for p in keep}
        aa = streams(s, types)
        bb = streams(t, types)
        result = test_runs(aa, bb, rng)
        for w, k in result.items():
            pv[lab + str(w)] = k["p"]
        out[lab] = dict(types=len(types), source=aa, target=bb, counts=result)
    return dict(
        seed=SEED, draws=DRAWS, vocabulary=list(codes), streams=out, holm=holm(pv)
    )


def tests():
    verify()
    assert tail(1, 1, 0, 1) == 0.5
    assert conditional([(1, 2), (1, 2)], 1)["p"] == 0.75
    x = ("لطيف", "خبير")
    y = ("علي", "كبير")
    z = ("غني", "حميد")
    assert preferred({x, y, z}, {x, y[::-1], z, z[::-1]}) == sorted([x, y])
    assert (
        scoring([x, y], {x, y[::-1]}, {x: [[False]], y[::-1]: [[False]]})["summary"][
            "agree_BH"
        ]
        == 2
    )
    assert set(
        collect({"a": [(1, 1, 1), (2, 1, 2), (2, 4, 3)], "b": [(1, 1, 4)]}, 3)
    ) == {(1, 2, 3)}
    assert set(collect({"a": [(1, 1, 1), (2, 1, 1), (2, 4, 3)]}, 2)) == {(1, 3)}
    assert not collect({"a": [(1, 1, 1), (2, 1, 1), (2, 4, 3)]}, 3)


def run(original, related, path):
    tests()
    hits = index(original, related)
    s, t = hits["BB"]["B_left"], hits["BH"]["B_right"]
    pairs = preferred({p for p in s if fresh(p)}, t)
    assert len(pairs) == 15 and sum(p in t for p in pairs) == 14
    counts, skips = occurrences(original, related, path, hits, pairs)
    return dict(
        comparisons=dict(with_all=contrasts(hits), omit_BB00004=contrasts(hits, True)),
        pairs=[
            dict(words=p, left=s[p], right=t[p if p in t else p[::-1]], same=p in t)
            for p in pairs
        ],
        paragraphs=skips,
        exact={lab: scoring(pairs, t, data) for lab, data in counts.items()},
        conjunction={
            lab: scoring(pairs, t, data, True) for lab, data in counts.items()
        },
        locations={
            lab: {" ".join(p): v for p, v in sorted(data.items())}
            for lab, data in counts.items()
        },
        next_pair=sequence(s, t),
    )


if __name__ == "__main__":
    save(Path(sys.argv[4]) / "usage.json.gz", run(*sys.argv[1:4]))

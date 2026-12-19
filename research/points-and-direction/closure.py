"""Check arithmetic in each direction and the *paired* final swap."""

from collections import Counter, defaultdict, deque
from itertools import chain
import json
import sys
from comparison import quantity
from factors import RIVERS
from sources import HERE, works, pack, scripture, article, save, table


def parallels(w):
    history = {}
    for i, t in enumerate(w[:-1]):
        k = article(t)
        q = history.get(k)
        if q is None or i - q[-1] > 12:
            q = history[k] = deque(maxlen=4)
        q.append(i)
        if len(q) == 4:
            yield k, tuple(j + 1 for j in q)


def transforms(v):
    for label, t in (("ahead", v), ("back", v[::-1])):
        for k in range(4):
            yield label + str(k), t[k:] + t[:k]


def main(collection, extra, simple):
    counted = defaultdict(Counter)
    pairs, hits = [], []
    flipped = {}
    denominators = Counter()
    data = chain(
        works(collection, extra), (pack("Q." + r, [(1, " ".join(w))]) for r, w in scripture(simple))
    )
    for x in data:
        for stem, ps in parallels(x.w):
            tokens = tuple(x.w[i] for i in ps)
            for drop in ("full", "bare"):
                terms = [quantity(t, drop == "bare") for t in tokens]
                if None in terms:
                    continue
                forms, v0, v1 = zip(*terms)
                if len(set(forms)) != 4:
                    continue
                denominators[x.author + "/parallel/" + drop + "/windows"] += 1
                # Keep all instances of each ordered set. Only strata,
                # positions and qualifying words go into the public tables.
                rows = flipped.setdefault((drop, forms), [])
                rows.append((x.key, stem, x.refs(ps)))
                for h, v in enumerate((v0, v1)):
                    tag = drop + "/h" + str(h)
                    unique = len(set(v)) == 4
                    for name, (d, c, a, b) in transforms(v):
                        ref = counted[tag + "/" + name]
                        ref["n"] += 1
                        ref["distinct_values"] += unique
                        if a <= 0 or c <= 0 or d <= 0 or b <= 0:
                            ref["zero"] += 1
                            continue
                        if c * (a + b) % a == 0:
                            ref["any_integer"] += 1
                            if c * (a + b) == 50 * a:
                                ref["integer50"] += 1
                        if a != 20 * c and a * d != c * (a + b) and d != 50:
                            continue
                        ref["first50"] += d == 50
                        ref["ratio20"] += a == 20 * c
                        if a * d == c * (a + b):
                            ref["actual"] += 1
                            ref["actual_unique"] += unique
                            ref["actual50"] += d == 50
                            ref["actual20"] += a == 20 * c
                            ref["both"] += d == 50 and a == 20 * c
                            if name == "ahead0" or (d == 50 and a == 20 * c):
                                hits.append(
                                    [
                                        x.key,
                                        x.refs(ps),
                                        stem,
                                        tag,
                                        name,
                                        " ".join(forms),
                                        d,
                                        c,
                                        a,
                                        b,
                                        int(unique),
                                    ]
                                )
    recorded = json.loads((HERE / "coincidences.json").read_text())
    assert all(recorded[k]["windows"] == v for k, v in denominators.items())
    assert (
        sum(v["windows"] for k, v in recorded.items() if k.endswith("/parallel/full/windows"))
        == counted["full/h1/ahead0"]["n"]
    )
    for (drop, f), sites in flipped.items():
        other = f[:2] + f[2:][::-1]
        if f > other or (drop, other) not in flipped:
            continue
        opposite = flipped[drop, other]
        for h in (0, 1):
            v = tuple(quantity(t, False)[h + 1] for t in f)
            a, _, b, c = v

            # Compare both choices of the first endpoint with the
            # opposite endpoint, preserving which pair is exchanged.
            def measured(b, c):
                return " ".join(
                    str(z) for z in (a + c, a, b, int(b > 0 and a == 20 * b), int(a + c == 1000))
                )

            for k, t, p in sites:
                for u, s, q in opposite:
                    pairs.append(
                        [
                            drop,
                            h,
                            " ".join(f),
                            " ".join(map(str, v)),
                            k,
                            p,
                            u,
                            q,
                            int(k != u),
                            int(t == s),
                            int(set(f) == set(RIVERS)),
                            measured(b, c),
                            measured(c, b),
                        ]
                    )
    table(
        "exchange.csv.gz",
        "form hamza words values id loc alt pos different same_pre rivers first second",
        pairs,
    )
    table("equalities.csv", "id loc opener mode order words d c a b distinct", hits)
    save("closure.json", dict(counts=counted, eligible=denominators))
    print(len(pairs), len(hits), dict(counted["full/h1/ahead0"]))


if __name__ == "__main__":
    main(*sys.argv[1:])

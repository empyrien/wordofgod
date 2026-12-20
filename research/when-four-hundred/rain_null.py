"""Hold the two following nouns fixed. Vary only the second candidate in its own stratum."""

from collections import Counter, defaultdict
import random
from corpus import corpora, position, write, save
from four_places import value
from rain import KNOWN, TOPICS, label
from hearing import arguments


def key(t):
    tag = t.endswith("ت")
    root = t[:-1] if tag else t
    return tag, root, value(root)


def match(a, b):
    u, x, p = a
    v, y, q = b
    if u == v or p is None or q is None or p != q:
        return ""
    return "same" if x == y else "different"


def extract(source):
    counts = defaultdict(Counter)
    limited = []
    full = []
    for g, k, ps, lang in source:
        if g == "BB":
            continue
        panel = label(g, k)
        marked = False
        for n, w in ps.items():
            for i in range(len(w) - 6):
                if w[i + 3] != "و":
                    continue
                x, y = w[i], w[i + 4]
                a, b = w[i + 1], w[i + 5]
                subset = a in TOPICS and b in TOPICS
                status = ""
                counts[panel]["all"] += 1
                if x.endswith("ت") != y.endswith("ت"):
                    status = match(key(x), key(y))
                    counts[panel]["opposite"] += 1
                    if status:
                        counts[panel][status] += 1
                if not (status or subset):
                    continue
                observation = dict(
                    panel=panel,
                    group=g,
                    id=k,
                    start=position(n, i),
                    selected=int(subset),
                    first=int(subset and not marked),
                    a=x,
                    noun=a,
                    b=y,
                    noun2=b,
                    delta=400 * (-1 if x.endswith("ت") else 1) if status else "",
                    test=status,
                )
                if status:
                    full.append(observation)
                if subset:
                    limited.append(observation)
                    marked = True

    def order(r):
        return (r["id"], tuple(map(int, r["start"].split("."))))

    return sorted(limited, key=order), sorted(full, key=order), dict(counts)


def tally(marked):
    # Marked pairs have a unique non-t-ending candidate and a t-ending one.
    both = defaultdict(lambda: [0, 0])
    pos = 0
    for (x, y), n in marked.items():
        if x.endswith("ت"):
            both[(y, x)][1] += n
        else:
            both[(x, y)][0] += n
        pos += n
    peak = max((sum(vals) for vals in both.values() if min(vals)), default=0)
    return pos, peak, sum(both.get(("ماج", "هطلت"), [0, 0]))


def simulate(rows, draws=9999):
    rng = random.Random(4444)
    groups = defaultdict(list)
    for r in rows:
        groups[r["noun2"]].append((r["a"], r["b"]))
    # Ignore strata in simulations if no available combination could ever match.
    # This has no effect on the estimands or their null law.
    vocab = {v: key(v) for r in rows for v in (r["a"], r["b"])}
    possible = 0
    tuples = []
    observed = Counter()
    free = 0
    for noun, cells in sorted(groups.items()):
        a = [x for x, y in cells]
        b = [y for x, y in cells]
        if len(set(b)) > 1:
            free += len(b)
        works = {
            x: {y for y in set(b) if match(vocab[x], vocab[y]) == "different"}
            for x in set(a)
        }
        if any(works.values()):
            possible += len(b)
            tuples.append((a, b, works))
            observed.update((x, y) for x, y in cells if y in works[x])
    scores = tally(observed)
    hist = [Counter(), Counter(), Counter()]
    for repeat in range(draws):
        pairs = Counter()
        for a, b, info in tuples:
            rng.shuffle(b)
            pairs.update((x, y) for x, y in zip(a, b) if y in info[x])
        for v, result in zip(hist, tally(pairs), strict=True):
            v[result] += 1
    result = dict(
        n=len(rows),
        works=len({r["id"] for r in rows}),
        free=free,
        potential_strata_sites=possible,
        same_base=sum(r["test"] == "same" for r in rows),
        different_bases=sum(r["test"] == "different" for r in rows),
        matches={" ".join(k): v for k, v in observed.items()},
    )
    for name, dist, y in zip(
        ("all_pairs", "max_two_way", "sea_rain"), hist, scores, strict=True
    ):
        exceed = sum(n for z, n in dist.items() if z >= y)
        result[name] = dict(
            observed=y,
            expected=sum(n * z for z, n in dist.items()) / draws,
            exceed=exceed,
            draws=draws,
            tail=(exceed + 1) / (draws + 1),
            histogram=dict(dist),
        )
    return result


def main(a):
    lex, all_pairs, total = extract(corpora(a.base, a.update))
    write(a.out / "nature.csv", lex)
    write(a.out / "equal-bases.csv", all_pairs)
    results = dict(unrestricted=total)
    for name, rows in (
        ("all", lex),
        ("without_examples", [r for r in lex if r["id"] not in KNOWN]),
    ):
        for suffix, cells in (("", rows), ("_first", [r for r in rows if r["first"]])):
            outcome = simulate(cells)
            results[name + suffix] = outcome
            print(
                name + suffix,
                outcome["n"],
                outcome["matches"],
                [
                    (x, outcome[x]["tail"])
                    for x in ["all_pairs", "max_two_way", "sea_rain"]
                ],
            )
    save(a.out / "nature.json", results)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main(arguments())

"""Can two reversed, double-spaced triples recover an intact five-term row?
The full row must be found in a fifth family for the conditional test.
"""

from collections import defaultdict, Counter
from itertools import permutations, product
from functools import lru_cache
from math import prod
import sys, numpy as np
from intact_spans import save, load
from read_streams import family
from three_ends import BOOK, LETTER, LABELS
from five_links import TARGET
from number_lookup import write

SEED = 1722621
TRIALS = 9999
GROUPS = {k: {k} for k in LABELS}
GROUPS.update(both={"BB", "BH"}, all=set(LABELS))
RULES = ("reverse_double", "any_double", "reverse_any")
VERSIONS = ("inventory", "single_edit", "published", "without_letter", "held")
MODES = ("plain", "waw")
PERMS = list(permutations(range(3)))


def rank(seq):
    s = sorted(seq)
    return PERMS.index(tuple(s.index(x) for x in seq))


def acceptable(arr, src, waw, exclude):
    return arr[0][:2] in src and arr[1] not in exclude and (waw or set(arr[-1]) <= set("ba"))


def pool(data, fives, version, waw, group):
    exclude = (
        {family(LETTER)}
        if version == "without_letter"
        else {family(BOOK), family(LETTER)}
        if version == "held"
        else set()
    )
    m = version if version in ("inventory", "single_edit") else "published"
    src = GROUPS[group]
    pairs = []
    for label, order, a, b in data[m + ("_waw" if waw else "_plain")]:
        if all(acceptable(z, src, waw, exclude) for z in (a, b)):
            pairs.append((order == "321", 2 * a[3] == b[3], a, b))
    rows = []
    for label, book in fives.items():
        if book["pin"] == LETTER and label != m:
            continue
        for item in book["forms"]:
            rec = [book["pin"], book["family"]] + item
            if acceptable(rec, src, waw, exclude):
                rows.append(rec)
    return pairs, rows


def pathscan(links, rows, rule):
    records = []
    seen = set()
    socc = Counter()
    matched = set()
    distinct = set()
    idx = defaultdict(list)
    for q, r in enumerate(rows):
        idx[tuple(r[4])].append(q)
    first = defaultdict(list)
    for i, (rev, dbl, a, b) in enumerate(links):
        if (rev or rule == "any_double") and (dbl or rule == "reverse_any"):
            first[a[4][0]].append(i)
    eligible = set()
    for items in first.values():
        for i in items:
            u, v = links[i][2:]
            for j in first.get(u[4][2], []):
                p, q = links[j][2:]
                row = tuple(u[4] + p[4][1:])
                if len(set(row)) < 5:
                    continue
                fams = {t[1] for t in (u, v, p, q)}
                seen.add(row)
                socc[len(fams)] += 1
                if len(fams) == 4:
                    eligible.add(row)
                which = idx.get(row, [])
                complete = [a for a in which if len(fams) == 4 and rows[a][1] not in fams]
                if which:
                    matched.add(row)
                if complete:
                    distinct.add(row)
                records.append([i, j, row, which, complete, idx.get(row[::-1], [])])
    stats = dict(
        pairs=sum(map(len, first.values())),
        paths=len(records),
        families=socc,
        sequences=len(seen),
        independent_four=len(eligible),
        complete=len(matched),
        independent_five=len(distinct),
        instances=sum(len(r[4]) for r in records),
        backward=len({r[2] for r in records if r[-1]}),
        target=[int(TARGET in x) for x in [seen, eligible, matched, distinct]],
    )
    return stats, records, distinct


def possible(links, rows):
    idx = defaultdict(list)
    for i, (_, dbl, x, y) in enumerate(links):
        if dbl:
            idx[tuple(sorted(x[4]))].append(i)
    for q, r in enumerate(rows):
        key = tuple(r[4])
        left = key[:3]
        right = key[2:]
        for i, j in product(idx[tuple(sorted(left))], idx[tuple(sorted(right))]):
            items = links[i][2:] + links[j][2:]
            if len({t[1] for t in items + (r,)}) == 5:
                yield key, (i, j, q), items, (left, left[::-1], right, right[::-1])


@lru_cache(None)
def orders(tag):
    # Independent deterministic streams per occurrence. Every use of the
    # same occurrence, including in the narrower scan, shares its reassignment.
    from hashlib import sha256

    h = sha256((str(SEED) + "/" + repr(tag)).encode()).hexdigest()
    return np.random.default_rng(int(h[:32], 16)).integers(0, 6, TRIALS, dtype=np.int8)


def conditional(links, rows, baseline):
    trials = defaultdict(lambda: np.zeros(TRIALS, dtype=np.bool_))
    by_gap = defaultdict(lambda: defaultdict(lambda: np.zeros(TRIALS, dtype=np.bool_)))
    real = set()
    real_gap = defaultdict(set)
    candidates = []
    for seq, where, items, desired in possible(links, rows):
        obs = all(tuple(x[4]) == z for x, z in zip(items, desired))
        if obs:
            real.add(seq)
        ok = np.ones(TRIALS, dtype=np.bool_)
        for x, z in zip(items, desired):
            tag = tuple(x[:4]) + tuple(sorted(x[4]))
            ok &= orders(tag) == rank(z)
        trials[seq] |= ok
        gaps = tuple(x[3] for x in items) + (rows[where[-1]][3],)
        by_gap[gaps][seq] |= ok
        if obs:
            real_gap[gaps].add(seq)
        candidates.append([where, seq, gaps, obs, int(ok.sum())])
    assert real == baseline
    a = np.zeros(TRIALS, dtype=np.int32)
    high = a.copy()
    for v in trials.values():
        a += v
    for x in by_gap.values():
        high = np.maximum(high, sum(x.values()))

    def score(v, obs):
        ge = int((v >= obs).sum())
        return dict(
            observed=obs,
            any=int((v > 0).sum()),
            ge=ge,
            tail=(ge + 1) / (TRIALS + 1),
            hist=Counter(map(int, v)),
        )

    return dict(
        possible=len(candidates),
        possible_sequences=len(trials),
        target_possible=TARGET in trials,
        total=score(a, len(real)),
        max_by_gap=score(high, max([0] + list(map(len, real_gap.values())))),
    ), dict(options=candidates, totals=a.tolist(), maximum=high.tolist())


def audit():
    assert sorted(rank(x) for x in permutations("abc")) == list(range(6))

    def dummy(key, d, r):
        return [key, key, 1, d, list(r), "b" * len(r)]

    a, b, c, d = (
        dummy("BB1", 2, "abc"),
        dummy("BB2", 4, "cba"),
        dummy("BB3", 3, "cde"),
        dummy("BB4", 6, "edc"),
    )
    e = dummy("BB5", 8, "abcde")
    links = [(True, True, a, b), (True, True, c, d)]
    assert pathscan(links, [e], "reverse_double")[2] == {tuple("abcde")}
    assert len(list(possible(links, [e]))) == 1
    e[1] = "BB2"
    assert not pathscan(links, [e], "reverse_double")[2]
    assert not list(possible(links, [e]))


def exact_local(items):
    # Probability in the simple one-triad-per-arm model, not used for overlapping cases.
    return prod(1 - (5 / 6) ** n for n in items)


def run(save_to):
    audit()
    data = load("three-ends-details.json.gz")["pairs"]
    assert max(map(len, data.values())) < 30000
    fives = load("five-ledger.json.gz")
    report = {}
    details = {}
    for version, mode, group in product(VERSIONS, MODES, GROUPS):
        key = "/".join((version, mode, group))
        links, rows = pool(data, fives, version, mode == "waw", group)
        t = dict(five=len(rows), eligible_pairs=len(links))
        s = dict(rows=rows, links=links)
        for rule in RULES:
            t[rule], s[rule], ok = pathscan(links, rows, rule)
            if rule == "reverse_double":
                t["null"], s["null"] = conditional(links, rows, ok)
        report[key] = t
        details[key] = s
    save(details, save_to)
    return dict(seed=SEED, trials=TRIALS, report=report)


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])

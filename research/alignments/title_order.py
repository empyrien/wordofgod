"""Paired reversals, ambiguity under a grid rule, and two tests away from the quotation."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import factorial
from pathlib import Path
import sys

import numpy as np

from chart import UNIQUE, TARGET, WORD, VALUE, NBR, build, point, path, eligible
from omissions import address_list, digest, wordsums, EXPOSED
from greatest import SIX, SEVEN
from nineteen_titles import ROW, STOP, segments
from mean import encode, diagnostics
from two_means import THREE, A
from six_orders import sets
from refrain_factor import keys
from materials import family
from sentences import save

SEVEN_MAP = (2, 1, 6, 7, 8, 10, 9)
SIX_MAP = (2, 6, 7, 8, 10, 9)
ORDERS = {6: SIX_MAP, 7: SEVEN_MAP}
SKIP = {family(k) for k in "BB00011 BB00171 BB00016 BH00033 BH01036".split()}
IGNORE = SKIP | {family(k) for k in "BH00696 BH05930 BH00778 AB10854".split()}
EXTRA = {
    frozenset(SIX),
    frozenset(("الله", *THREE, *A)),
    frozenset("المعطي المقتدر العزيز الكريم الرحمان الرحيم".split()),
}
TAILS = ("الاقدر", "الانور", "الاطهر")
HEADS = {w: ("الابدع", "الاظهر", w) for w in TAILS}


def collect(rows):
    raw, other = defaultdict(list), defaultdict(list)
    probes = defaultdict(list)
    for key, n, t in rows:
        if "ال" not in t:
            continue
        words = t.split()
        for d, end in ((raw, STOP), (other, STOP | {"الله"})):
            for i, v in segments(words, end):
                d[v].append((key, n, i + 1))
        if "الابدع" in words or ("العلي" in words and "الاعلي" in words):
            for i, w in enumerate(words):
                if w == "الابدع":
                    z = tuple(words[i : i + 3])
                    for h, seq in HEADS.items():
                        if z == seq:
                            probes[h].append(
                                (key, n, i + 1, tuple(words[i + 3 : i + 5]) == A)
                            )
                if w == "العلي" and tuple(words[i : i + 2]) == A and i >= 3:
                    prev = words[i - 3 : i]
                    if all(
                        len(w) > 2 and w.startswith("ال") and w not in STOP
                        for w in prev
                    ):
                        probes["before"].append((key, n, i - 2, digest(prev)))
    return raw, other, probes


def take(ten, n):
    return tuple(ten[i - 1] for i in ORDERS[n])


def within(rows):
    coverage = {}
    for n, need in ((6, SIX), (7, SEVEN)):
        output = []
        for t, loc in rows.items():
            if set(need) <= set(t):
                index = [[i for i, x in enumerate(t, 1) if x == v] for v in need]
                output.append(
                    dict(
                        length=len(t),
                        sites=loc,
                        indices=index,
                        ways=list(product(*index)),
                    )
                )
        coverage[n] = output
    trios = {k: [] for k in HEADS}
    before = []
    for t, loc in rows.items():
        if len(t) >= 5 and t[-2:] == A:
            before.append((len(t), loc, digest(t[-5:-2])))
        for h, seq in HEADS.items():
            if t[:3] == seq:
                trios[h].append((len(t), loc, t[3:5] == A))
    return dict(coverage=coverage, heads=trios, before=before)


def usable(v, excluded):
    return [site for site in v if family(site[0]) not in excluded]


def sources(series, last):
    found = defaultdict(list)
    for row, loc in series.items():
        if len(row) < 10:
            continue
        loc = usable(loc, SKIP)
        if not loc:
            continue
        for i in range(len(row) - 10, len(row) - 9) if last else range(len(row) - 9):
            block = row[i : i + 10]
            v = take(block, 7)
            if len(set(v)) < 7:
                continue
            if any(frozenset(take(block, n)) in EXPOSED for n in (6, 7)):
                continue
            found[block].extend((k, n, a + i) for k, n, a in loc)
    return found


def catalog_runs(raw, window):
    y = defaultdict(list)
    for t, loc in raw.items():
        loc = usable(loc, SKIP)
        if not loc:
            continue
        for n in (6, 7):
            if len(t) < n or (not window and len(t) != n):
                continue
            for i in range(len(t) - n + 1):
                v = t[i : i + n]
                if frozenset(v) in EXPOSED:
                    continue
                y[v].extend((k, m, a + i) for k, m, a in loc)
    return y


def compare(first, second):
    changes = []
    summary = Counter()
    for block, loc in first.items():
        exact = set()
        predicts = {n: take(block, n) for n in (6, 7)}
        for target, occ in second.items():
            n = len(target)
            predicted = predicts[n]
            wrong = [j for j, (a, b) in enumerate(zip(target, predicted), 1) if a != b]
            if len(wrong) > 1 and set(target) != set(predicted):
                continue
            if not any(family(a[0]) != family(b[0]) for a, b in product(loc, occ)):
                continue
            kind = "other_order" if len(wrong) > 1 else ("near" if wrong else "exact")
            summary[kind + str(n)] += 1
            if not wrong:
                exact.add(n)
            changes.append(
                dict(
                    length=n,
                    kind=kind,
                    pos=wrong,
                    start=loc,
                    end=occ,
                    source=digest(block),
                    target=digest(target),
                )
            )
        if len(exact) == 2:
            summary["both"] += 1
    return dict(counts=summary, pairs=changes)


def orders(raw):
    inputs = {
        ("last" if b else "every"): {k: sources(d, b) for k, d in raw.items()}
        for b in (False, True)
    }
    goals = {
        ("windows" if b else "whole"): {k: catalog_runs(d, b) for k, d in raw.items()}
        for b in (False, True)
    }
    tasks = {}
    for a, starts in inputs.items():
        for b, stops in goals.items():
            tasks[a + "-" + b] = {
                p + "-" + q: compare(s, t)
                for p, s in starts.items()
                for q, t in stops.items()
            }
    return dict(
        starts={
            a: {
                k: [dict(start=loc, sig=digest(seq)) for seq, loc in d.items()]
                for k, d in group.items()
            }
            for a, group in inputs.items()
        },
        ends={
            b: {k: dict(Counter(map(len, d))) for k, d in group.items()}
            for b, group in goals.items()
        },
        matches=tasks,
    )


def completions():
    fixed = [frozenset(z) for z in build(UNIQUE, 6)]
    counts = {}
    for rule in ("any", "lengths", "initial"):
        for need_path in (False, True):
            choices = {
                name: dict(sets=0, orders=0, details=[])
                for name in ("none", "penult", "last", "both")
            }
            gaps = [[] for _ in range(6)]
            n = 0
            for z in sorted(tuple(sorted(t)) for t in fixed):
                if rule != "any" and sorted(len(WORD[j]) for j in z) != [
                    3,
                    3,
                    4,
                    4,
                    4,
                    4,
                ]:
                    continue
                if rule == "initial" and not eligible(z, "exact"):
                    continue
                if need_path and not path(z):
                    continue
                n += 1
                total = sum(VALUE[j] for j in z)
                ok = [p for p in z if VALUE[p] * 6 == total]
                if not ok:
                    continue
                for mode, record in choices.items():
                    if mode in ("last", "both") and TARGET[-1] not in z:
                        continue
                    pen = [
                        x
                        for x in ok
                        if (x == TARGET[-2] or mode not in ("penult", "both"))
                        and (x != TARGET[-1] or mode not in ("last", "both"))
                    ]
                    if not pen:
                        continue
                    # The shape selects a set. Every permutation preserving the supplied
                    # positions is possible. 'lengths' refers to the multiset of lengths.
                    ways = len(pen) * factorial(4 if mode in ("last", "both") else 5)
                    record["sets"] += 1
                    record["orders"] += ways
                    record["details"].append((z, pen))
                for i in range(6):
                    remaining = set(TARGET[:i] + TARGET[i + 1 :])
                    if not remaining.issubset(z):
                        continue
                    (missing,) = set(z) - remaining
                    if (missing if i == 4 else TARGET[-2]) in ok:
                        gaps[i].append(missing)
            assert all(TARGET[i] in gaps[i] for i in range(6))
            counts[rule + ("-path" if need_path else "")] = dict(
                connected=n, gaps=gaps, choices=choices
            )
    return counts


def reduce_sets(entries):
    # One row per set of spellings. Preserve every observed order and its sites.
    unique = defaultdict(dict)
    for d in entries:
        for v, loc in d.items():
            if len(v) > 19 or len(set(v)) != len(v) or frozenset(v) in EXTRA:
                continue
            if filtered := usable(loc, IGNORE):
                unique[tuple(sorted(v))].setdefault(v, []).extend(filtered)
    out = defaultdict(list)
    for members, obs in sorted(unique.items()):
        out[len(members)].append((members, obs))
    return out


def counts(lists, alphabet, seed):
    rng = np.random.default_rng(seed)
    sims = np.zeros(len(alphabet), np.int32)
    ranks = np.zeros(len(alphabet))
    totals = np.zeros(len(alphabet))
    total_ranks = np.zeros(len(alphabet))
    info = {}
    for n, groups in sorted(lists.items()):
        rows = []
        scores = np.zeros(len(alphabet), np.int32)
        places = Counter()
        checks = []
        local = np.zeros(len(alphabet))
        good = 0
        for v, orders in groups:
            mat = encode(v)
            weight = wordsums(v)
            assert weight == (mat @ alphabet[0]).tolist()
            pen = sorted({u[-2] for u in orders})
            for w in pen:
                rows.append(mat.sum(axis=0, dtype=np.int32) - n * mat[v.index(w)])
            match = [w for w, x in zip(v, weight) if sum(weight) == n * x]
            if not match:
                continue
            good += 1
            m = len(pen)
            wins = len(set(match) & set(pen))
            # In each randomization within a set, move every observed penultimate
            # word by one common random permutation. The number that hit is
            # hypergeometric. Each set carries unit weight, including tied forms.
            local[0] += wins / m
            if m == n:
                local[1:] += len(match) / n
            else:
                local[1:] += (
                    rng.hypergeometric(len(match), n - len(match), m, len(alphabet) - 1)
                    / m
                )
            positions = []
            for j in range(n):
                seen = {w[j] for w in orders}
                h = len(seen & set(match))
                places[j + 1] += Fraction(h, len(seen))
                positions.append((h, len(seen)))
            checks.append(
                dict(
                    values=weight,
                    sig=digest(v),
                    positions=positions,
                    sites=[dict(key=digest(t), loc=s) for t, s in orders.items()],
                )
            )
        for start in range(0, len(rows), 256):
            scores += (alphabet @ np.stack(rows[start : start + 256]).T == 0).sum(
                axis=1, dtype=np.int32
            )
        assert scores[0] == sum(c["positions"][-2][0] for c in checks)
        assert abs(local[0] - float(places[n - 1])) < 1e-9
        info[n] = dict(
            sets=len(groups),
            types=len(rows),
            valid=good,
            matches=checks,
            positions=[float(places[i]) for i in range(1, n + 1)],
            alphabet=diagnostics(scores),
            reorder=diagnostics(np.round(local, 10)),
        )
        if n != 6:
            sims += scores
            ranks += local
        totals += scores
        total_ranks += local
    return dict(
        sizes=info,
        other=diagnostics(sims),
        reorder=diagnostics(np.round(ranks, 10)),
        all=diagnostics(totals),
        all_reorder=diagnostics(np.round(total_ranks, 10)),
    )


def fixed_sequences(ts):
    return {tuple(sorted(pair)) for s in ts for pair in zip(s, s[1:])}


def random_chart(n):
    rng = np.random.default_rng(182651)
    key = np.tile(np.arange(362, dtype=np.int32), (n + 1, 1))
    bins = defaultdict(list)
    for a in sorted(UNIQUE):
        bins[point(a)[0], len(WORD[a])].append(a)
    for group in bins.values():
        if len(group) > 1:
            key[1:, group] = rng.permuted(key[1:, group], axis=1)
        assert np.all(np.sort(key[:, group], axis=1) == group)
    return key


def score_pairs(rows, key):
    relation = np.zeros((362, 362), bool)
    for i, neighbors in NBR.items():
        relation[i, sorted(neighbors)] = True
    taboo = fixed_sequences((ROW, SIX, SEVEN))
    banned = set(ROW) | set(SEVEN) | set(SIX)
    by_list = {}
    pair_counts = Counter()
    expectation = Fraction()
    obs = 0
    all_observed = 0
    all_expected = Fraction()
    for v, loc in sorted(rows.items()):
        p = address_list(v)
        if not p:
            continue
        sites = usable(loc, IGNORE)
        if not sites:
            continue
        pairs = [tuple(sorted((i, j))) for i, j in zip(p, p[1:])]
        kept = [
            pair
            for pair in pairs
            if tuple(sorted("ال" + WORD[i] for i in pair)) not in taboo
        ]
        pair_counts.update(kept)
        by_list[digest(v)] = dict(row=p, loc=sites, kept=kept)
        unit = Fraction(2, len(v))
        for a, b in combinations(p, 2):
            if b not in NBR[a]:
                continue
            all_expected += unit
            if tuple(sorted(("ال" + WORD[a], "ال" + WORD[b]))) not in taboo:
                expectation += unit
        obs += sum(1 for a, b in kept if b in NBR[a])
        all_observed += sum(1 for a, b in pairs if b in NBR[a])

    hits = {
        z: relation[key[:, z[0]], key[:, z[1]]].astype(np.int32)
        for z in sorted(pair_counts)
    }

    def total(which, weighted=False):
        vals = np.zeros(len(key), dtype=np.int32)
        for pair in which:
            vals += hits[pair] * (pair_counts[pair] if weighted else 1)
        return vals

    summed = total(hits)
    weighted = total(hits, True)
    assert obs == weighted[0]
    no_overlap = [z for z in hits if not any("ال" + WORD[i] in banned for i in z)]
    return dict(
        lists=by_list,
        distinct=len(hits),
        steps=sum(pair_counts.values()),
        remaining=len(no_overlap),
        real=diagnostics(summed),
        pairs=diagnostics(weighted),
        unseen=diagnostics(total(no_overlap)),
        comparison=dict(
            observed=obs,
            average=float(expectation),
            all_observed=all_observed,
            all_average=float(all_expected),
        ),
        remove=[
            dict(
                pair=z,
                lists=pair_counts[z],
                actual=int(arr[0]),
                expected=float(arr[1:].mean()),
                without=diagnostics(summed - arr),
            )
            for z, arr in hits.items()
        ],
    )


def validate():
    assert take(ROW[-10:], 7) == SEVEN and take(ROW[-10:], 6) == SIX
    temp = tuple("الض" + x for x in "ابجدهوزحطي")
    one = take(temp, 6)
    two = take(temp, 7)
    samples = [
        ("A", 1, " ".join(temp)),
        ("B", 2, " ".join(one)),
        ("C", 3, " ".join(two)),
        ("D", 4, " ".join(one[::-1])),
        ("E", 5, " ".join((*two[:-1], "السابع"))),
    ]
    raw = collect(samples)[0]
    q = compare(sources(raw, True), catalog_runs(raw, False))
    assert q["counts"] == dict(exact6=1, exact7=1, other_order6=1, near7=1, both=1)
    assert not compare(sources(raw, True), catalog_runs({one: [("A", 2, 1)]}, False))[
        "pairs"
    ]
    assert not sources({ROW: [("A", 1, 1)]}, True)
    assert not catalog_runs({SIX: [("A", 1, 1)]}, True)
    assert all(w == i for i, w in enumerate(random_chart(2)[0]))
    assert sum(1 for a, b in combinations(TARGET, 2) if b in NBR[a]) == 5


def run(folder, original, related, path_q, rep=9999):
    validate()
    data = {
        name: collect(rows)
        for name, rows in sets(folder, original, related, path_q)
        if name != "BRL"
    }
    raw = {k: d[0] for k, d in data.items()}
    forms = orders(raw)
    local = {k: dict(runs=within(d[0]), near=d[2]) for k, d in data.items()}
    alphabet = keys(rep, 182650, True)
    summary = {}
    for part, tag in enumerate(("old", "end")):
        summary[tag] = {}
        for no, collection in enumerate(("BB BH", "BB", "BH", "AB", "Q")):
            rows = reduce_sets([data[k][part] for k in collection.split()])
            summary[tag][collection] = counts(rows, alphabet, 182652 + part * 5 + no)
    key = random_chart(rep)
    adj = {k: score_pairs(rows, key) for k, rows in raw.items()}
    p = {
        "mean": summary["old"]["BB BH"]["other"]["upper"],
        "adjacency": adj["BH"]["real"]["upper"],
    }
    low, high = sorted(p, key=p.get)
    adjp = {low: min(1, 2 * p[low]), high: min(1, max(2 * p[low], p[high]))}
    return dict(
        orders=forms,
        coverage=local,
        cover=completions(),
        mean=summary,
        pairs=adj,
        p=p,
        holm=adjp,
    )


if __name__ == "__main__":
    save(Path(sys.argv[5]) / "title-order.json.gz", run(*sys.argv[1:5]))

"""BH recurrence and phrase-level controls for the eye and heart.
A shared initial letter is a loose grammar proxy. This is not a parser.
"""

from collections import defaultdict, Counter
from itertools import groupby
from functools import lru_cache
import csv
import numpy as np
import sys

from sources import HERE, works, table, save
from nine import raw_weight
from ladder import ABC
from tears import SIGHT
from balance260 import distinct, suffixes, pairs


@lru_cache(maxsize=300000)
def small(t):
    try:
        return sum(ABC[c] for c in t)
    except KeyError:
        return 0


def marker(t):
    t = t[1:] if t.startswith(("و", "ف")) else t
    return (len(t) >= 3 and t[0] in "تين" and not t.startswith("يا")) or t in SIGHT


def match(i, j, w):
    return w[i], w[i + 1], w[j], w[j + 1]


def contact(x, rows, streams, stats, targets):
    w = x.w
    weights = [raw_weight(t) for t in w]
    sums = pairs(weights)
    for i, n in enumerate(sums):
        if n and w[i] != w[i + 1]:
            for j in range(i + 2, min(i + 9, len(sums))):
                if n != sums[j] or not distinct(i, j, w):
                    continue
                a = match(i, j, w)
                targets[a].append((x.key, x.loc(i), x.loc(j), j - i))
                stats["near"]["equal"] += 1
                stats["near"]["y"] += int(suffixes(i, j, w))
    for i, t in enumerate(w):
        if t != "و" and not t.startswith("و"):
            continue
        z = i + int(t == "و")
        if i < 3 or z + 2 >= len(w):
            continue
        start = i - 3
        # Ignore direct object syntax. Positions are [candidate verb, A, B, and, verb, C, D].
        if not marker(w[start]) or (t != "و" and not marker(t[1:])) or (t == "و" and not marker(w[z])):
            continue
        a, b = start + 1, z + 1
        v = match(a, b, w)
        if len(set(v)) < 4:
            continue
        for mode, func in [("strict", raw_weight), ("short", small)]:
            nums = list(map(func, v))
            if not all(nums):
                continue
            outcome = sum(nums[:2]) == sum(nums[2:])
            metrics = stats[mode]
            metrics["total"] += 1
            metrics["hits"] += int(outcome)
            poss = suffixes(a, b, w)
            metrics["poss"] += int(poss)
            metrics["hits_poss"] += int(outcome and poss)
            if mode == "strict":
                streams["all"].append((x.key, v))
                if poss:
                    streams["poss"].append((x.key, v))
            if outcome:
                rows["parallel"].append(
                    [
                        x.key,
                        mode,
                        x.loc(start),
                        x.loc(z),
                        w[start],
                        w[z],
                        " ".join(v),
                        sum(nums[:2]),
                        int(poss),
                    ]
                )
    for k, i, j in read_sites.get(x.key, []):
        a = x.at.index(i)
        b = x.at.index(j)
        if b - a < 3 or b + 2 >= len(w):
            continue
        terms = match(a + 1, b + 1, w)
        if len(set(terms)) < 4:
            continue
        for key in [k, "all"]:
            for mode, func in [("strict", raw_weight), ("short", small)]:
                nums = list(map(func, terms))
                if not all(nums):
                    continue
                s = stats["senses_" + mode + "_" + key]
                s["eligible"] += 1
                s["hits"] += int(sum(nums[:2]) == sum(nums[2:]))
                if mode == "strict":
                    streams["senses_" + key].append((x.key, terms))


def other(path, targets, rows, stats):
    wanted = set()
    for a, b, c, d in targets:
        wanted.add((a, b))
        wanted.add((c, d))
    opposite = defaultdict(list)
    direct = defaultdict(list)
    for a, b, c, d in targets:
        opposite[c, d].append((a, b))
        direct[a, b].append((c, d))
    for x in works(path):
        if x.author != "BH":
            continue
        s = defaultdict(list)
        for i, k in enumerate(zip(x.w, x.w[1:])):
            if k in wanted:
                s[k].append(i)
        for role, index in (("opposite", opposite), ("same", direct)):
            for k, places in s.items():
                for other_pair in index[k]:
                    if other_pair not in s:
                        continue
                    shortest = min(
                        ((j - i, i, j) for i in places for j in s[other_pair] if j >= i + 2),
                        default=None,
                    )
                    if not shortest:
                        continue
                    d, i, j = shortest
                    source = other_pair + k if role == "opposite" else k + other_pair
                    sites = targets[source]
                    for key, p, q, gap in sites:
                        if key == x.key:
                            continue
                        rows["repeat"].append(
                            [
                                key,
                                p,
                                q,
                                gap,
                                role,
                                x.key,
                                x.loc(i),
                                x.loc(j),
                                d,
                                " ".join(source),
                                sum(map(raw_weight, k)),
                                int(source[1].endswith("ي") and source[3].endswith("ي")),
                            ]
                        )
                        stats["near"][role] += 1
    stats["near"]["types"] = len(targets)


def shuffle(name, items, rng):
    n = len(items)
    values = np.asarray([[raw_weight(t) for t in words] for _, words in items])
    first = values[:, 0] + values[:, 1]
    second = values[:, 2] + values[:, 3]
    words = {}
    ids = np.asarray([[words.setdefault(t, len(words)) for t in terms] for _, terms in items])
    target = int((first == second).sum())
    counts = Counter()
    N = 9999
    for label in ("phrase", "within", "length_final"):
        blocks = defaultdict(list)
        if label == "length_final":
            for i, (_, terms) in enumerate(items):
                for j, t in enumerate(terms):
                    blocks[len(t), t[-1]].append(i * 4 + j)
            v = values.reshape(-1)
        else:
            for i, (key, _) in enumerate(items):
                blocks["" if label == "phrase" else key].append(i)
            v = second
        which = [r for r in blocks.values() if len(r) > 1]
        movable = sum(len(r) for r in which if len(set(v[r])) > 1)
        result = []
        # Permute within equal-sized groups in batches. Preserve groups of one.
        by_size = [np.asarray(list(group)) for k, group in groupby(sorted(which, key=len), len)]
        for start in range(0, N, 128):
            m = min(128, N - start)
            a = np.tile(np.arange(len(v)), (m, 1))
            for block in by_size:
                a[:, block] = rng.permuted(a[:, block], axis=2)
            if label == "length_final":
                q = v[a].reshape(m, n, 4)
                distinct = ids.reshape(-1)[a].reshape(m, n, 4)
                hit = (q[:, :, 0] + q[:, :, 1]) == (q[:, :, 2] + q[:, :, 3])
                for d in range(4):
                    for g in range(d):
                        hit &= distinct[:, :, d] != distinct[:, :, g]
            else:
                hit = v[a] == first
                for d in (0, 1):
                    for g in (2, 3):
                        hit &= ids[a, g] != ids[:, d]
            result.extend(hit.sum(axis=1).tolist())
        counts[label] = dict(
            movable=movable,
            at_least=sum(r >= target for r in result),
            mean=round(sum(result) / N, 6),
            distribution=dict(sorted(Counter(result).items())),
        )
    return dict(eligible=n, hits=target, draws=N, comparison=counts)


read_sites = defaultdict(list)


def main(path):
    with (HERE / "tears-verbs.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["panel"] == "BH":
                read_sites[r["source"]].append(
                    (
                        r["person"],
                        tuple(map(int, r["at"].split("."))),
                        tuple(map(int, r["to"].split("."))),
                    )
                )
    rows = defaultdict(list)
    streams = defaultdict(list)
    stats = defaultdict(Counter)
    targets = defaultdict(list)
    for x in works(path):
        if x.author == "BH":
            contact(x, rows, streams, stats, targets)
    other(path, targets, rows, stats)
    for t, sites in targets.items():
        for k, i, j, g in sites:
            rows["near"].append(
                [
                    k,
                    i,
                    j,
                    g,
                    " ".join(t),
                    raw_weight(t[0]) + raw_weight(t[1]),
                    int(t[1].endswith("ي") and t[3].endswith("ي")),
                ]
            )
    rng = np.random.default_rng(60619)
    nulls = {
        name: shuffle(name, streams[name], rng) for name in ("all", "poss", "senses_all", "senses_2")
    }
    save("phrases.json", dict(observed=stats, shuffle=nulls))
    for k, h in {
        "parallel": "source rule at to a b phrases amount both_y",
        "repeat": "source left right gap direction partner at to distance phrases amount both_y",
        "near": "source left right gap phrases amount both_y",
    }.items():
        table("phrases-" + k + (".csv.gz" if k == "repeat" else ".csv"), h, rows[k])
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])

"""Ordered, intact prayer groups under the length and endpoint hypotheses."""

from collections import defaultdict, Counter
from materials import family, val, save, documents, holm, stable
from prayer_pool import flags
from language import packet
from linear_path import mandatory, best
from random import Random
import numpy as np
import sys


def selected(D, mode):
    return {
        k: d
        for k, d in sorted(D.items())
        if d.runs
        and family(k) == k
        and not d.marked
        and (mode in ("all", "pmp") or d.part == mode)
        and (flags(d)[0] if mode == "pmp" else any(flags(d)))
    }


def grouped(D, how):
    f = {
        "completed": lambda n: n // 30,
        "started": lambda n: (n + 29) // 30,
        "exact": lambda n: n,
    }[how]
    groups = defaultdict(list)
    for k, d in sorted(D.items()):
        groups[d.code, f(d.letters)].append(k)
    return {
        f"{lang}/{bin}": xs
        for (lang, bin), xs in sorted(groups.items())
        if len(xs) >= 6
    }


def endpoint(D, x):
    words = D[x].names()
    return [*words[:2], *words[-2:]]


def matrices(D, group):
    sequence = [endpoint(D, k) for k in group]
    spelling = np.array(sequence)
    numbers = np.array([list(map(val, w)) for w in sequence])
    return [
        (seq[:, None, 2:] == seq[None, :, :2]).sum(axis=2, dtype=np.int32)
        for seq in (numbers, spelling)
    ]


def distinct(g):
    a = g.copy()
    np.fill_diagonal(a, 0)
    return a


def chains(edges):
    graph = {x: y for x, y in edges}
    roots = sorted(set(graph) - set(graph.values()))
    paths = []
    for x in roots:
        p = [x]
        while x in graph:
            x = graph[x]
            p.append(x)
        paths.append(p)
    assert sum(len(p) - 1 for p in paths) == len(edges)
    return paths


def examine(work, records):
    score, order, forced = mandatory(work)
    paths = chains(forced)
    ix = sorted(range(len(work)), key=lambda i: records[i][1])
    return dict(
        maximum=score,
        possible_points=int(work.sum()),
        positive=int((work > 0).sum()),
        witness=order,
        forced=sorted(forced),
        paths=paths,
        longest=max([1] + [len(q) for q in paths]),
        length_score=int(work[ix[:-1], ix[1:]].sum()),
        length_ties=len(ix) - len({x[1] for x in records}),
    )


def basic(D, groups):
    data = {}
    inputs = []
    for label, xs in groups.items():
        weights, exact = matrices(D, xs)
        inputs.append(weights)
        w = distinct(weights)
        e = distinct(exact)
        assert np.all(w >= e)
        records = [[k, D[k].letters, *endpoint(D, k)] for k in xs]
        data[label] = dict(
            records=records,
            edges=[
                [int(i), int(j), int(w[i, j]), int(e[i, j])]
                for i, j in zip(*np.nonzero(w))
            ],
            abjad=examine(w, records),
            spelling=examine(e, records),
        )
    summary = {"groups": len(data), "works": sum(map(len, groups.values()))}
    for key in ["abjad", "spelling"]:
        result = [d[key] for d in data.values()]
        summary[key] = dict(
            total=sum(r["maximum"] for r in result),
            available=sum(r["possible_points"] for r in result),
            links=sum(r["positive"] for r in result),
            forced=sum(len(r["forced"]) for r in result),
            distribution=Counter(len(w) for r in result for w in r["paths"]),
            longest=max((r["longest"] for r in result), default=0),
            increasing=sum(r["length_score"] for r in result),
            ties=sum(r["length_ties"] for r in result),
        )
    addition = Counter()
    for item in data.values():
        f = set(item["spelling"]["forced"])
        for x, y, w, e in item["edges"]:
            if w > e:
                addition["edges"] += 1
                if (x, y) in item["abjad"]["forced"]:
                    addition["with_numerical_change"] += 1
            if (x, y) in item["abjad"]["forced"] and (x, y) not in f:
                addition["extra_forced"] += 1
        addition["change_in_maximum"] += int(
            item["abjad"]["maximum"] > item["spelling"]["maximum"]
        )
    summary["added"] = addition
    return summary, data, inputs


def trials(weights, rng):
    values = []
    for i in range(1000):
        score = available = 0
        for w in weights:
            a = w if not i else w[rng.sample(range(len(w)), len(w))]
            x = distinct(a)
            score += best(x)[0]
            available += int(x.sum())
        values.append([score, available])
    agg = {}
    for j, k in enumerate(["optimized", "available"]):
        v = [a[j] for a in values]
        agg[k] = dict(
            observed=v[0],
            mean=float(np.mean(v[1:])),
            spread=[min(v[1:]), max(v[1:])],
            ties=v[1:].count(v[0]),
            p=sum(s >= v[0] for s in v) / len(v),
        )
    return agg, values


def allwords(d):
    return [d.word(p, i) for p, w in d.paragraphs.items() for i in range(len(w))]


def whole(D, label, k, q, group):
    chosen = min((a for a in group if a not in (k, q)), key=stable)
    left = allwords(D[k])
    right = allwords(D[q])
    other = allwords(D[chosen])
    assert min(len(left), len(right), len(other)) >= 4
    x = left[-4:] + right[:4]
    alt = other[-4:] + right[:4]
    shuffled = [x[i - 1] for i in (1, 6, 4, 8, 2, 7, 3, 5)]
    p = min(D[k].paragraphs, key=lambda p: (-len(D[k].paragraphs[p]), p))
    w = [v for v in left if v[1] == p]
    if len(w) < 8:
        w = left
    pos = len(w) // 2 - 4
    control = w[pos : pos + 8]
    assert len(control) == 8
    return [
        (label, r, seq)
        for r, seq in [
            ("ordered", x),
            ("other", alt),
            ("shuffled", shuffled),
            ("prose", control),
        ]
    ]


def choose(D, part, data, groups):
    bucket = defaultdict(list)
    for lab, item in data.items():
        for i, j, z, e in item["edges"]:
            if (i, j) in item["abjad"]["forced"]:
                k, q = groups[lab][i], groups[lab][j]
                bucket[z].append((stable(k + "/" + q), lab, k, q))
    chosen = []
    for z in sorted(bucket, reverse=True):
        todo = sorted(bucket[z])
        while todo:
            used = set()
            later = []
            for digest, lab, k, q in todo:
                if lab in used:
                    later.append((digest, lab, k, q))
                    continue
                chosen.append((lab, k, q, z))
                used.add(lab)
            todo = later
    packetrows = []
    for lab, k, q, z in chosen[:4]:
        packetrows.extend(
            whole(D, part + "/" + lab + "/" + k + "/" + q, k, q, groups[lab])
        )
    return chosen[:4], packetrows


def main(src, folder, work):
    D = documents(src, folder)
    res = dict(
        coordinates="All graph indices start at zero. Record fields are PIN, letters, first two names and last two names. Edge fields are from, to, number points and spelling points. Unlisted edges score zero. Witness orders illustrate the maximum only."
    )
    values = {}
    lookup = {}
    p = {}
    rows = []
    rng = Random(301916)
    for part, how in [
        ("explore", "completed"),
        ("reserve", "completed"),
        ("pmp", "completed"),
        ("all", "completed"),
        ("all", "exact"),
        ("all", "started"),
        ("explore", "started"),
        ("reserve", "started"),
    ]:
        label = part + "/" + how
        pool = selected(D, part)
        groups = grouped(pool, how)
        summary, data, weights = basic(pool, groups)
        lookup[label] = data
        res[label] = summary
        print(
            label,
            summary["groups"],
            summary["works"],
            summary["abjad"],
            summary["added"],
            flush=True,
        )
        if part in ("explore", "reserve") and how == "completed":
            summary["null"], values[part] = trials(weights, rng)
            assert summary["null"]["optimized"]["observed"] == summary["abjad"]["total"]
            assert (
                summary["null"]["available"]["observed"]
                == summary["abjad"]["available"]
            )
            p[part] = summary["null"]["optimized"]["p"]
            summary["cases"], items = choose(D, part, data, groups)
            rows.extend(items)
            print(part, summary["null"], flush=True)
    res["holm"] = holm(p)
    res["blind"] = packet(work, "joins", rows, 193662)
    save("prayers.json", res)
    save("prayers-graphs.json.gz", lookup)
    save("prayers-trials.json.gz", values)


if __name__ == "__main__":
    main(*sys.argv[1:])

"""Retrospective cross-line spelling predictions and a fixed search for citations."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import random
import sys

import between
from scope import MARK, operand
from switches import read, family
from stock_read import dump, holm

ROWS = list(between.FIG)
COLS = list(between.LINE)
EXCLUDED = {"BH00001", "BH00132"}
EXPOSED = {72, 108, 290, 160, 200, 180, 240, 300, 360, 420, 480}


def forecast(w, key):
    seen = {}
    classes = defaultdict(set)
    results = []
    for p in sorted(w):
        k = key[p]
        classes[k].add(w[p])
        if k in seen:
            x = seen[k]
            tag = (
                "exact"
                if w[p] == w[x]
                else "anagram"
                if sorted(w[p]) == sorted(w[x])
                else "other"
            )
            results.append([k, x, w[x], p, w[p], tag])
        else:
            seen[k] = p

    def summary(rows):
        counts = Counter(r[0] for r in rows)
        return dict(
            guesses=len(rows),
            result=dict(Counter(r[-1] for r in rows)),
            groups=len(counts),
            unbroken=sum(len(classes[k]) == 1 for k in counts),
        )

    return dict(
        all=summary(results),
        outside=summary([r for r in results if r[0] not in EXPOSED]),
        later=summary([r for r in results if r[1][0] <= 10 < r[3][0]]),
        predictions=results,
    )


def votes(w, m):
    outs = {}
    for c, start in [(5, 6), (7, 7)]:
        records = []
        for p in sorted(w):
            if p[1] != c:
                continue
            for other in sorted(w):
                if other[1] != c and w[p] == w[other]:
                    records.append([p, w[p], other, m[other] - m[p]])
        outs[c] = dict(
            records=records,
            after=dict(Counter(t[-1] for t in records if t[0][0] >= start)),
        )
    return outs


def spelling(w, n, v, m, p, q):
    offset = {
        k: u + (20 if k[1] == 7 and k[0] >= 7 else -4 if k[1] == 5 and k[0] >= 6 else 0)
        for k, u in m.items()
    }
    return dict(
        transcribed=forecast(w, n),
        literal=forecast(w, v),
        products=forecast(w, m),
        shifted=forecast(w, offset),
        pi=forecast(p, q),
        votes=votes(w, m),
        pi_votes=votes(p, m),
    )


def templates(table, rows, cols):
    for axis, outer, inner in [("figure", rows, cols), ("line", cols, rows)]:
        for i in outer:
            for d in [1, -1]:
                pts = [(i, j) if axis == "figure" else (j, i) for j in inner[::d]]
                for a in range(len(pts) - 2):
                    yield axis, i, d, pts[a:], tuple(table[t] for t in pts[a : a + 3])


def targets(table, words, kind):
    for i, t in enumerate(words):
        if kind == "names":
            forms = [t]
            if t.startswith("ال") and len(t) > 2:
                forms.append(t[2:])
            for form in forms:
                if form in table:
                    yield i, i, form
        elif MARK.fullmatch(t):
            a = operand(words, i)
            if a and a["modes"]["scope"] in table:
                yield i, a["end"] - 1, a["modes"]["scope"]


def triples(seq):
    for a, b, c in combinations(seq, 3):
        if b[0] > a[1] and c[0] > b[1] and c[1] - a[0] < 120:
            yield (a[2], b[2], c[2]), (a, b, c)


def extend(table, path, seq, trio):
    entries = list(trio)
    # Each consecutive starting point is tested, so forward extension is sufficient.
    for p in path[3:]:
        match = next(
            (
                e
                for e in seq
                if e[0] > entries[-1][1]
                and e[1] - entries[0][0] < 120
                and e[2] == table[p]
            ),
            None,
        )
        if not match:
            break
        entries.append(match)
    return entries


def viable(table):
    # Every possible triple under any permutation still belongs to one axis.
    axes = defaultdict(set)
    for (r, c), v in table.items():
        axes[v].update([("r", r), ("c", c)])
    return axes


def probe(cache, table, kind):
    axes = viable(table)
    actual = defaultdict(list)
    for axis, i, d, path, seq in templates(table, ROWS, COLS):
        actual[seq].append((axis, i, d, path))
    hits = []
    index = defaultdict(set)
    eligible = set()
    studies = set()
    longest = 0
    for k, n, s in read(cache):
        if k[:2] != "BH" or k != family(k):
            continue
        if k not in EXCLUDED:
            studies.add(k)
        if kind == "numbers" and "عدد" not in s:
            continue
        w = s.split()
        seq = list(targets(axes, w, kind))
        longest = max(longest, len(seq))
        if len(seq) < 3:
            continue
        for key, trio in triples(seq):
            if k not in EXCLUDED:
                eligible.add(k)
            if not (axes[key[0]] & axes[key[1]] & axes[key[2]]):
                continue
            if k not in EXCLUDED:
                index[key].add(k)
            for axis, i, d, path in actual.get(key, []):
                full = extend(table, path, seq, trio)
                hits.append(
                    dict(
                        book=k,
                        paragraph=n,
                        control=k in EXCLUDED,
                        axis=axis,
                        number=i,
                        direction=d,
                        positions=path[: len(full)],
                        matches=[
                            [a + 1, b + 1, v, " ".join(w[a : b + 1])]
                            for a, b, v in full
                        ],
                    )
                )

    def tally(rows, cols):
        found = set()
        for _, _, _, _, key in templates(table, rows, cols):
            if key in index:
                found.update(index[key])
        return len(found)

    observed = tally(ROWS, COLS)
    assert observed == len({r["book"] for r in hits if not r["control"]})
    rng = random.Random(191105)
    trials = [
        tally(rng.sample(ROWS, len(ROWS)), rng.sample(COLS, len(COLS)))
        for _ in range(999)
    ]
    return dict(
        hits=hits,
        works=len(studies),
        three_markers=len(eligible),
        most_in_paragraph=longest,
        observed=observed,
        trials=trials,
        p=(1 + sum(t >= observed for t in trials)) / 1000,
    )


def main(html, cache, out):
    from hashlib import sha256
    from switches import HASHES

    assert sha256(cache.read_bytes()).hexdigest() == HASHES[0]
    digest, w, n, v, m, p, q = between.sources(html)
    d = spelling(w, n, v, m, p, q)
    dump(out / "stock-grid.json", dict(digest=digest, **d))
    for key, val in d.items():
        print(key, {k: x for k, x in val.items() if k != "predictions"}, flush=True)
    tests = {k: probe(cache, table, k) for k, table in [("names", w), ("numbers", n)]}
    for k, v in tests.items():
        print(
            k,
            v["observed"],
            v["three_markers"],
            len(v["hits"]),
            v["p"],
            Counter(t["book"] for t in v["hits"] if t["control"]),
        )
    dump(
        out / "stock-references.json",
        dict(tests=tests, holm=holm({k: t["p"] for k, t in tests.items()})),
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))

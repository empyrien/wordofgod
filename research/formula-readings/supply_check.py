"""Evaluate the frozen alternative frame and the actual extent of the matching quotation.
python3 -B supply_check.py RAW OUT PRIVATE
"""

import csv
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from supply_name import AUTHORS, FAST, alphabet, isname, majority, records, tag, write


def score(available, truth):
    counts = Counter(r[4] for r in available)
    mode = majority(counts)
    high = 0
    pool = Counter()
    for *_, u, t in available:
        m = 0
        for a, b in zip(t, truth):
            if a != b:
                break
            m += 1
        if m > high:
            pool = Counter()
            high = m
        if m == high:
            pool[u] += 1
    return (
        mode,
        majority(pool),
        high,
        len(pool),
        int(sum(q == max(pool.values()) for q in pool.values()) >= 2),
    )


def tally(out, items):
    stats = []
    for (author, method, mode), rows in sorted(items.items()):
        for unit in ("record", "family", "language", "joint"):
            keep = {}
            for r in sorted(rows):
                p, f, n, i, name, t, b, d, j, l, k = r
                key = (
                    (p, i)
                    if unit == "record"
                    else f
                    if unit == "family"
                    else t
                    if unit == "language"
                    else (f, t)
                )
                keep.setdefault(key, r)
            vals = list(keep.values())
            x = Counter((b == name, d == name) for p, f, n, i, name, t, b, d, j, l, k in vals)
            stats.append(
                [
                    author,
                    method,
                    mode,
                    unit,
                    len(vals),
                    sum(b == name for p, f, n, i, name, t, b, d, j, l, k in vals),
                    sum(d == name for p, f, n, i, name, t, b, d, j, l, k in vals),
                    x[False, True],
                    x[True, False],
                    sum(k for *_, k in vals),
                ]
            )
    write(
        out,
        "supply-tallies",
        "author template training unit total baseline context gain loss unresolved",
        stats,
    )


def main(raw, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    _, tok = alphabet(raw)
    pairs = list(csv.DictReader((out / "supply-pairs.csv").open()))
    saved = {}
    ctx = defaultdict(list)
    items = defaultdict(list)
    info = []
    keys = {r[h] for r in pairs for h in ("bare", "named")}
    for p, f, l, b, x in records(raw, AUTHORS):
        w = [tok[y] for y in x]
        if p in keys:
            saved[p] = w
        for i, y in enumerate(w[:-3]):
            if not isname(y) or w[i + 2] != "الذي":
                continue
            with_b = w[i + 3] == "به"
            begin = i + 3 + int(with_b)
            words = tuple(w[begin : begin + 6])
            if len(words) != 6:
                continue
            ctx["with" if with_b else "without"].append(
                (p, f, bisect_right(b, i) + 1, i + 1, w[i + 1], words)
            )
    for template, c in ctx.items():
        for p, f, n, i, a, t in c:
            if p == FAST and template == "with":
                continue
            eligible = [q for q in c if q[1] != f]
            for mode, m in [
                ("normal", eligible),
                ("same_author", [q for q in eligible if q[0][:2] == p[:2]]),
                ("no4", [q for q in eligible if q[-1][:4] != t[:4]]),
            ]:
                b, v, j, l, k = score(m, t)
                items[p[:2], template, mode].append((p, f, n, i, a, t, b, v, j, l, k))
                info.append(
                    [
                        p,
                        f,
                        n,
                        i,
                        template,
                        mode,
                        tag(" ".join(t)),
                        a,
                        b,
                        v,
                        j,
                        l,
                        k,
                        int(b == a),
                        int(v == a),
                    ]
                )
    write(
        out,
        "supply-check",
        "work family paragraph at template training digest truth baseline guess depth alternatives tied prior_ok context_ok",
        sorted(info),
    )
    tally(out, items)
    hits = []
    examples = []
    for r in pairs:
        p, q = r["bare"], r["named"]
        w, v = saved[p], saved[q]
        i, j = int(r["at"]) - 1, int(r["slot"]) - 1
        m = n = 0
        while min(i, j) >= m and w[i - m] == v[j - m]:
            m += 1
        x, y = i + 3, j + 4
        assert w[x : x + 6] == v[y : y + 6]
        while x + n < len(w) and y + n < len(v) and w[x + n] == v[y + n]:
            n += 1
        marks = "".join(str(int(a == b)) for a, b in zip(w[x + 6 : x + 10], v[y + 6 : y + 10]))
        hits.append([p, q, i + 1, j + 1, m, n, marks, int(marks == "1111")])
        examples.append(
            [p, q, " ".join(w[max(0, i - 4) : x + 18]), " ".join(v[max(0, j - 4) : y + 18])]
        )
    write(out, "supply-next", "bare named first other before onset next_four complete", hits)
    write(priv, "supply-matching", "bare named words1 words2", examples)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

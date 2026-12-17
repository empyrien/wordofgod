"""Post-hoc check for a numerical instruction landing on itself in parallel wording."""

from pathlib import Path
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import groupby
import sys
import numpy as np
from traverse import records, catalogue, load, follow, write, HERE, val
from refrain import read

FIRST, SECOND = "BH00130", "BH00125"
TOKEN = "كلشيء"
PHRASE = tuple("عنده علم كلشيء في".split())


def span(a, i, b, j):
    if a[i] != b[j]:
        return 0, 0
    left = right = 0
    while left < min(i, j) and a[i - left - 1] == b[j - left - 1]:
        left += 1
    while (
        i + right + 1 < len(a)
        and j + right + 1 < len(b)
        and a[i + right + 1] == b[j + right + 1]
    ):
        right += 1
    return left + right + 1, left


def tally(t, runs, paths):
    totals = Counter()
    hits = []
    specifics = []
    works = set()
    sources = set()
    for h, g, steps in paths:
        k, _, j = runs[h]
        m, _, y = runs[g]
        a, b = t[k], t[m]
        totals["paths"] += 1
        totals["steps"] += len(steps)
        works.add(m)
        sources.add(h)
        if steps:
            totals["nonempty"] += 1
        for q, d in enumerate(steps):
            if j + q >= len(a):
                break
            totals["opportunities"] += 1
            w = a[j + q]
            p = y + d - 1
            size, left = span(a, j + q, b, p)
            record = [h, g, q + 1, k, j + q + 1, m, p + 1, w, size, left]
            if w == TOKEN:
                specifics.append(record)
                totals["specific"] += 1
                if w == b[p]:
                    totals["returns"] += 1
            if size:
                hits.append(record)
                totals["exact"] += 1
                if size >= 4:
                    totals["four"] += 1
    totals["sources"] = len(sources)
    totals["destinations"] = len(works)
    return dict(counts=totals, hits=hits, specific=specifics)


def comparison(t, runs, rows):
    shifts = defaultdict(set)
    rng = np.random.default_rng(172361)
    success = np.zeros(9999, dtype=bool)
    sizes = Counter()

    @lru_cache(None)
    def possible(k, u, m, start, end):
        # For a given instruction, enumerate potential target offsets with
        # at least one shared four-gram around the landing, before permutation.
        a, b = t[k], t[m]
        return [
            p + 1 - start
            for p in range(start, end)
            if a[u] == b[p] and span(a, u, b, p)[0] >= 4
        ]

    for h in sorted({r["h"] for rr in rows.values() for r in rr}):
        priority = rng.random((9999, 16))
        for rule, rr in rows.items():
            for r in rr:
                if r["h"] != h:
                    continue
                k, _, j = runs[h]
                m, _, y = runs[r["g"]]
                a, b = t[k], t[m]
                offsets = r["offsets"][: len(a) - j]
                if not offsets:
                    continue
                n = len(offsets)
                sizes["ordered"] += n
                options = {}
                for q, d in enumerate(offsets):
                    if y + d + 19 <= len(b):
                        sizes["shiftable"] += 1
                        for shift in range(20):
                            if span(a, j + q, b, y + d - 1 + shift)[0] >= 4:
                                shifts[m].add(shift)
                    options[q] = possible(k, j + q, m, y, y + offsets[-1])
                if not any(options.values()):
                    continue
                sizes["paths_with_possible_parallel"] += 1
                order = np.argsort(priority[:, :n], axis=1)
                delta = np.diff([0] + offsets)
                at = np.cumsum(delta[order], axis=1)
                assert (at[:, -1] == offsets[-1]).all()
                for q, off in options.items():
                    if off:
                        success |= np.isin(at[order == q], off)
    none = Fraction(1)
    for s in shifts.values():
        none *= Fraction(20 - len(s), 20)
    return dict(
        sizes=sizes,
        by_record={k: sorted(s) for k, s in shifts.items()},
        shift=str(1 - none),
        p_shift=float(1 - none),
        shuffles=int(success.sum()),
        p_shuffle=(int(success.sum()) + 1) / 10000,
    )


def variants(original, t):
    w = {
        k: tuple(" ".join(s for _, _, s in g).split())
        for k, g in groupby(read(original), lambda row: row[0])
        if k in (FIRST, SECOND)
    }
    result = {}
    for mode in ("baseline", "separate_waw", "separate_kull", "both"):

        def form(k):
            z = w[k] if mode in ("separate_waw", "both") else t[k]
            if mode in ("separate_kull", "both"):
                z = tuple(v for s in z for v in (("كل", "شيء") if s == TOKEN else (s,)))
            return z

        a, b = map(form, (FIRST, SECOND))

        def find(z, seq):
            loc = [i for i in range(len(z)) if z[i : i + len(seq)] == seq]
            assert len(loc) == 1, loc
            return loc[0]

        start = find(a, tuple("لا يعزب عن علمه شيء عنده علم".split()))
        dest = find(b, tuple("ان الذي فاز بغفرانه".split()))
        split = mode in ("separate_kull", "both")
        word = ("كل", "شيء") if split else (TOKEN,)
        site = (
            find(b, ("كذلك", "يخبرك", "من", "عنده", "علم") + word + ("في", "كتاب")) + 5
        )
        vals = [val(v) for v in a[start : start + 7 + len(word)]]
        loc = dest + sum(vals)
        result[mode] = dict(
            source=start + 1,
            zero=dest,
            values=vals,
            land=loc,
            near=b[loc - 2 : loc + 1],
            phrase=list(range(site + 1, site + 1 + len(word))),
            eighth=[dest + sum(vals[:8]), b[dest + sum(vals[:8]) - 1]],
        )
    return result


def main(original, out):
    t = records(original)
    runs, _ = catalogue(t)
    rr = load(out / "traverse-scored.json.gz")
    initial = {
        rule: tally(t, runs, [(r["h"], r["g"], r["offsets"]) for r in rows])
        for rule, rows in rr.items()
    }
    seen = {runs[r[side]][0] for r in rr["units"] for side in ["h", "g"]}
    transfer = []
    strict = []
    for h, a, n, s, top, _ in load(HERE / "bridge-ledger.json.gz")["links"]["0"]:
        if len(top) < 2:
            continue
        for g in top:
            k, i, j = runs[h]
            m, x, y = runs[g]
            if {k, m} & {FIRST, SECOND}:
                continue
            path, _ = follow(
                "unreduced", t[k][i + a], t[m][x + a], t[k][j : j + 16], len(t[m]) - y
            )
            entry = (h, g, path)
            transfer.append(entry)
            if not seen & {k, m}:
                strict.append(entry)
    phrase = [
        (k, i + 1)
        for k, w in t.items()
        for i, v in enumerate(w)
        if v == TOKEN and i >= 2 and w[i - 2 : i + 2] == PHRASE
    ]
    base = variants(original, t)
    assert base["baseline"]["eighth"] == [2727, TOKEN]
    controls = comparison(t, runs, rr)
    result = dict(
        initial=initial,
        transfer=tally(t, runs, transfer),
        strict=tally(t, runs, strict),
        phrase=phrase,
        forms=base,
        controls=controls,
    )
    write(result, out / "traverse-return.json")
    print({k: dict(v["counts"]) for k, v in initial.items()})
    print(controls, base, len(phrase), len({k for k, i in phrase}))
    for k in ["transfer", "strict"]:
        print(k, result[k]["counts"])
    for k, v in list(initial.items()) + [("transfer", result["transfer"])]:
        print(k, [row for row in v["hits"] if row[-2] >= 4][:6])


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))

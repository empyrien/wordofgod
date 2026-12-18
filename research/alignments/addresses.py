"""Transfer the older two-row test without moving the positions of the signs."""

from collections import Counter, defaultdict
from itertools import permutations
from math import prod, factorial
from pathlib import Path
import json
import sys

import numpy as np
from sentences import HERE, WEIGHTS, as_letters, save
from placements import rim
from rows import ROWS, letters, get_record, num
from caption import spans, verses
from circle_text import pools, printlist, cleanq
from spokes import A, B, address, score, orbit, stats, vector, nuniq, run, SEED, TRIALS


def duplicates(z):
    return [
        [x, [j for j, y in enumerate(z, 1) if y == x]]
        for x, n in Counter(z).items()
        if n > 1
    ]


def rigids(t, u, mod=0):
    if mod:
        t = [x % mod for x in t]
        u = [x % mod for x in u]
    assert len(t) == len(u) == 19
    hits = [[i for i, (x, y) in enumerate(zip(t, p), 1) if x == y] for p in orbit(u)]
    counts = list(map(len, hits))
    ways = (
        prod(factorial(n) for n in Counter(t).values())
        if Counter(t) == Counter(u)
        else 0
    )
    return dict(
        positions=hits[0],
        all=counts,
        as_many=sum(v >= counts[0] for v in counts),
        best=max(counts),
        permutations=ways,
    )


def assignments(t, u):
    return dict(exact=rigids(t, u), mod19=rigids(t, u, 19))


def alternatives(a, b):
    rng = np.random.default_rng(SEED)
    w = np.array(WEIGHTS)
    x, y = vector(a), vector(b)
    wr = rng.permuted(np.broadcast_to(w, (TRIALS, 28)), axis=1)
    yr = rng.permuted(np.broadcast_to(y, (TRIALS, 19)), axis=1)
    return dict(
        n=TRIALS,
        seed=SEED,
        weights=stats(zip(np.full(TRIALS, score(a, b)[0]), nuniq(wr[:, x] + wr[:, y]))),
        letters=stats(zip(nuniq(x * 28 + yr), nuniq(w[x] + w[yr]))),
    )


def apart(a, b):
    x, y = map(letters, (a, b))
    assert len(x) == len(y) == 19
    xy = [i + j for i, j in zip(x, y)]
    sums = address(x, y)
    u = ["".join(s) for s in permutations(a.split())]
    v = ["".join(t) for t in permutations(b.split())]
    return dict(
        observed=score(x, y),
        pairs=xy,
        sums=sums,
        repeated_pairs=duplicates(xy),
        repeated_sums=duplicates(sums),
        rotations=stats(score(x, t) for t in orbit(y)),
        permute_first=stats(score(s, y) for s in u),
        permute_last=stats(score(x, t) for t in v),
        permute_both=stats(score(s, t) for s in u for t in v),
        randomization=alternatives(x, y),
    )


def together(a, b, c):
    n = address(a, b)
    sums = [x + num(y) for x, y in zip(n, c)]
    return [len(set(zip(a, b, c))), len(set(sums))]


def code(t):
    return "".join(t[i] for i in [0, -1, 9])


def verdict(ts, goal):
    counts = Counter(code(t) for t in ts)
    return dict(
        distinct=len(ts),
        patterns=len(counts),
        unique=sum(k == 1 for k in counts.values()),
        target=code(goal),
        matches=counts[code(goal)],
        contains=goal in ts,
    )


def panel(rows, a, b, c):
    target = code(c)
    inds = [key for key, t in rows.items() if code(t) == target]
    sums = [key for key, t in rows.items() if num(t) == num(c)]
    return dict(
        **verdict(list(rows.values()), c),
        locations=inds,
        equal=sums,
        both=[k for k in sums if k in inds],
        with_last=stats(together(a, b, t) for t in rows.values()),
    )


def sourcepanels(path, a, b, c):
    first, second = pools(path)
    pi = printlist(path)
    assert len(pi) == 20
    return {
        "lengths": [len(letters(s)) for s in pi.values()],
        "primary": panel(first, a, b, c),
        "album": panel(second, a, b, c),
        "distinct_union": panel(
            {**first, **{k: s for k, s in second.items() if s not in first.values()}},
            a,
            b,
            c,
        ),
    }


def marked(path):
    found = defaultdict(list)
    for i, j, raw in verses(path):
        words = [
            as_letters(t.replace("ۥ", "").replace("ۦ", ""), "shadda")
            for t in raw.split()
            if cleanq(t)
        ]
        assert len(words) == len(cleanq(raw).split())
        offset = 4 if j == 1 and i not in (1, 9) else 0
        for u in range(offset, len(words)):
            n = 0
            for v in range(u, len(words)):
                n += len(words[v])
                if n == 19:
                    found[tuple(words[u : v + 1])].append(
                        (i, j, u + 1, v + 1, u == offset and v == len(words) - 1)
                    )
                if n >= 19:
                    break
    return found


def qpanels(qrys, a, b, c):
    out = {}
    for name, chosen in {
        "all": lambda s, loc: True,
        "whole": lambda s, loc: any(x[-1] for x in loc),
        "three": lambda s, loc: len(s) == 3,
    }.items():
        rows = {
            i: "".join(s) for i, (s, loc) in enumerate(qrys.items()) if chosen(s, loc)
        }
        q = panel(rows, a, b, c)
        for k in ("locations", "equal", "both"):
            lookup = list(qrys.values())
            q[k] = [lookup[i] for i in q[k]]
        out[name] = q
    return out


def main(path, q, out):
    rec = get_record(path)
    a, b, c = map(letters, ROWS)
    reference = json.loads((HERE.parent / "order-clues" / "spokes.json").read_bytes())
    assert json.loads(json.dumps(run(path))) == reference
    assert alternatives(A, B) == reference["randomization"]
    v = address(a, b)
    original = address(A, B)
    names = rec[6].split()[1::2]
    assert all(x.startswith("ال") for x in names)
    targets = dict(
        bare=[x[2:] for x in names],
        article=names,
        hu_bare=["هو" + x[2:] for x in names],
        hu_article=["هو" + x for x in names],
        rim=rim(rec),
    )
    answers = {
        "seven": original,
        "eight": v,
        **{k: list(map(num, t)) for k, t in targets.items()},
    }
    total = [x + num(y) for x, y in zip(v, c)]
    assert len(set(total)) == together(a, b, c)[1]
    verse = next(t for h, i, t in verses(q) if (h, i) == (1, 6))
    alt = [
        c,
        letters(printlist(path)[3]),
        c.replace("راط", "رط"),
        as_letters(verse, "shadda"),
    ]
    result = dict(
        verified=["spokes.json"],
        pairs={
            k: apart(ROWS[i], ROWS[j])
            for k, i, j in [("67", 0, 1), ("68", 0, 2), ("78", 1, 2)]
        },
        triple=dict(
            observed=together(a, b, c),
            sums=total,
            repeated_sums=duplicates(total),
            orientations=stats(together(a, s, t) for s in orbit(b) for t in orbit(c)),
        ),
        positions={
            k: {h: assignments(t, u) for h, u in answers.items()}
            for k, t in [("seven", original), ("eight", v)]
        },
        tracks=answers,
        three_spokes=sourcepanels(path, a, b, c),
        quran={
            k: qpanels(s, a, b, c)
            for k, s in [
                ("written", spans(q, False)),
                ("marked", marked(q)),
                ("with_preface", spans(q, True)),
            ]
        },
        variants=[[z, len(z), num(z), code(z) if len(z) == 19 else None] for z in alt],
    )
    save(Path(out) / "addresses.json", result)


if __name__ == "__main__":
    main(*sys.argv[1:])

"""Collect names and seal the following words until forecasts are recorded.
python3 -B invocations.py RAW OUT PRIVATE
"""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from two_lists import AUTHORS, alphabet, records, write

FAST = "BH00154"


def tag(s):
    return sha256(s.encode()).hexdigest()


def isname(s):
    return s in ("باسمك", "وباسمك")


def runs(idx):
    a = []
    for i in idx:
        if a and i - a[-1] > 30:
            yield a
            a = []
        a.append(i)
    if a:
        yield a


def main(raw, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    _, t = alphabet(raw)
    inc = []
    stones = []
    hits = []
    nextname = []
    first = {}
    track = defaultdict(Counter)
    for p, f, l, bb, x in records(raw, AUTHORS):
        w = [t[i] for i in x]
        loc = lambda j: bisect_right(bb, j) + 1
        sk = p[:2]
        s = track[sk]
        s["works"] += 1
        slots = [j for j, v in enumerate(w[:-1]) if isname(v)]
        first_b = next((j for j in slots if w[j + 1] == "الباقي"), None)
        if first_b is not None:
            outids = [i for i in slots if first_b < i <= first_b + 140][:2]
            triple = [first_b, *outids]
            s["starts"] += 1
            s["full"] += len(outids) == 2
            for r, i in enumerate(triple):
                a = w[i + 1]
                fixed = w[i + 2 : i + 4] == ["الذي", "به"]
                exact = a == ["الباقي", "الدائم", "القائم"][r]
                s["slot" + str(r)] += int(exact)
                nextname.append([p, f, loc(i), r + 1, i + 1, a, int(exact), int(fixed)])
            s["ordered"] += int([w[i + 1] for i in outids] == ["الدائم", "القائم"])
        for i, u in enumerate(w):
            if "جواهر" not in u:
                continue
            for j in range(max(0, i - 10), min(len(w), i + 11)):
                if "سواذج" not in w[j]:
                    continue
                exact = j == i + 3 and w[i + 2] == "و" and j + 1 < len(w)
                stones.append([p, f, loc(i), loc(j), i + 1, j + 1, j - i, int(exact)])
                s["rare"] += 1
                s["paired"] += int(exact)
        keys = [j for j in slots if w[j + 2 : j + 4] == ["الذي", "به"]]
        s["frames"] += len(keys)
        eligible = False
        for k, v in enumerate(runs(keys), 1):
            seq = len(v) >= 3
            if seq:
                eligible = True
                s["long"] += 1
                first[sk, f] = min(p, first.get((sk, f), p))
            for m, i in enumerate(v, 1):
                tok = w[i + 1]
                detail = w[i + 4 : i + 6] + ["", ""]
                inc.append([p, f, loc(i), k, m, len(v), i + 1, tok, tag(" ".join(w[i : i + 6]))])
                hits.append([p, k, m, i + 1, tok, *detail[:2]])
        s["eligible"] += int(eligible)
    mix = [r[-2] for r in inc]
    mix = sorted(set(mix), key=lambda v: tag("invocation27 " + v))
    lookup = {v: "N%03d" % k for k, v in enumerate(mix, 1)}
    index = [r + [lookup[r[-2]], int(first.get((r[0][:2], r[1])) == r[0])] for r in inc]
    write(
        out,
        "invocation-slots",
        "work family paragraph run rank length at name sha256 token selected_work",
        sorted(index),
    )
    write(out, "invocation-bank", "token name", [[lookup[k], k] for k in mix])
    write(
        out,
        "invocation-jewels",
        "work family paragraph other left right distance exact",
        sorted(stones),
    )
    write(out, "invocation-next", "work family paragraph slot at name exact link", sorted(nextname))
    fields = "works starts full slot1 slot2 ordered rare paired frames long eligible".split()
    write(
        out,
        "invocation-counts",
        "author " + " ".join(fields),
        [[k, *(track[k][s] for s in fields)] for k in AUTHORS],
    )
    write(priv, "invocation-covers", "work run rank at name verb next", sorted(hits))
    assert any(r[0] == FAST and r[5] == 9 for r in inc)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

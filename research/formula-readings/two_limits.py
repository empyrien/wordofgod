"""Consecutive word runs, letter ceilings and the following words.
python3 -B research/formula-readings/two_limits.py RAW QURAN_JSON SIMPLE_CLEAN OUT PRIVATE
Do not publish PRIVATE. It contains original-language samples for comparison.
"""

import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path

from highest import FOLD
from moon import value
from moon_limits import source
from numeral_advice import alphabet, records, write

LOW, TARGET, HIGH = 902, 1002, 1102
ILLEGAL = re.compile("[رشتثخذضظغ]")
UNIT = "قلهواللهاحداللهالصمدلميلدولميولدولميكنلهكفوااحد"
assert len(UNIT) == 47 and value(UNIT) == 1002
pieces = {UNIT[i : i + 10] for i in range(len(UNIT) - 9)}


def visual(w):
    return "".join(w).translate(FOLD)


def digest(w):
    return sha256(w.encode()).hexdigest()


def allspans(words, vals):
    # An invalid word is an impassable barrier.
    bad = [x < 0 or bool(ILLEGAL.search(t)) for t, x in zip(words, vals)]
    for i in range(len(words)):
        n = 0
        ok = True
        for j in range(i, len(words)):
            x = vals[j]
            if x < 0:
                break
            assert x > 0
            n += x
            if n > HIGH:
                break
            if bad[j]:
                ok = False
            if n >= LOW and (n == TARGET or ok):
                yield i, j + 1, n, ok


def target(w):
    # Only find a whole quotation at token boundaries. Independent of sum.
    pos = [0]
    for v in w:
        pos.append(pos[-1] + len(v))
    at = {x: i for i, x in enumerate(pos)}
    t = visual(w)
    assert len(t) == pos[-1]
    for m in re.finditer(UNIT, t):
        if m.start() in at and m.end() in at:
            yield at[m.start()], at[m.end()]


def sources(r, j, s):
    for edition, data in source(j, s).items():
        for k in range(1, 115):
            seq = [v for (ch, n), v in sorted(data.items()) if ch == k]
            w = [x for v in seq for x in v]
            if k == 112:
                assert visual(w) == UNIT
            yield (
                edition,
                "Q" + str(k),
                "Q" + str(k),
                "ar",
                list(accumulate(map(len, seq))),
                w,
                list(map(value, w)),
            )
    v, t = alphabet(r)
    for p, f, l, st, idx in records(r, ("BB", "BH")):
        yield p[:2], p, f, l, st, [t[h] for h in idx], [v[h] for h in idx]


def score(w, i, j):
    a = visual(w[i:j])
    nq, ns = a.count("ق"), a.count("ص")
    front = int(nq > 0 and ns > 0 and a.index("ق") < a.index("ص"))
    return a, nq, ns, front


def display(r, look):
    with (r / "forms.tsv").open() as f:
        for row in f:
            if row[:7] not in look:
                continue
            p, n, *w = row.rstrip("\n").split("\t")
            look[p].extend(w)


def run(r, j, s, o, private):
    o.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    bench = Counter()
    kinds = defaultdict(set)
    funnel = defaultdict(Counter)
    docs = defaultdict(set)
    coords = []
    quotes = []
    words = defaultdict(list)
    limits = []
    phrase = []
    expected = {}
    for panel, p, f, l, b, w, v in sources(r, j, s):
        assert len(w) == len(v)
        full = list(target(w))
        stream = []

        def mark(name):
            funnel[panel][name] += 1
            docs[panel, name].add(p)

        for i, k in full:
            mark("quoted")
            if sum(v[i:k]) == TARGET:
                mark("quoted_sum")
            quotes.append(
                [
                    panel,
                    p,
                    f,
                    i + 1,
                    k,
                    bisect_right(b, i) + 1,
                    k - i,
                    sum(v[i:k]),
                    int(i >= 4 and visual(w[i - 4 : i]) == "بسماللهالرحمنالرحيم"),
                ]
            )
        for i, k, total, ok in allspans(w, v):
            if total == TARGET:
                mark("sum")
                if ok:
                    mark("limit")
            if not ok:
                continue
            a, nq, ns, front = score(w, i, k)
            if total == TARGET and nq:
                mark("maximum")
            if total == TARGET and nq:
                coords.append(
                    [
                        panel,
                        p,
                        f,
                        l,
                        bisect_right(b, i) + 1,
                        i + 1,
                        k,
                        len(a),
                        k - i,
                        nq,
                        ns,
                        front,
                        int(a == UNIT),
                        int(any(z in a for z in pieces)),
                        digest(a),
                    ]
                )
            if not (nq and ns):
                continue
            bench[panel, total, "hits"] += 1
            kinds[panel, total, "all"].add(a)
            if len(a) >= 47:
                bench[panel, total, "long"] += 1
                kinds[panel, total, "long"].add(a)
            if total != TARGET:
                continue
            mark("double")
            if a == UNIT:
                mark("known")
                assert (i, k) in full
            if nq == ns == 1:
                mark("once")
                if front:
                    mark("once_order")
            if front:
                mark("first_q")
            if len(a) >= 47:
                mark("long")
            if k < len(w):
                mark("with_next")
                stream.append(k)
            if panel in ("BB", "BH"):
                words.setdefault(p, [])
                expected[p] = len(w)
                phrase.append((p, i, k))
        if stream:
            limits.append(
                [
                    panel,
                    p,
                    f,
                    len(stream),
                    len(set(stream)),
                    int(len(stream) >= 24),
                    " ".join(str(k + 1) for k in stream),
                ]
            )
    write(
        o,
        "limits-positions",
        "panel work family language paragraph start end letters words qaf sad qaf_first full_quote shares_ten_letters compact_sha256",
        coords,
    )
    write(o, "limits-quotes", "panel work family start end paragraph words total opening", quotes)
    write(o, "limits-streams", "panel work family n positions reaches_24 followers", limits)
    keys = "sum limit maximum double once first_q once_order long with_next quoted quoted_sum known".split()
    rows = []
    controls = []
    for panel, c in funnel.items():
        h = [z[3] for z in limits if z[0] == panel]
        print(panel, [c[k] for k in keys], "max", max(h, default=0))
        for k in keys:
            rows.append([panel, k, c[k], len(docs[panel, k])])
        dist = {
            x: (
                bench[panel, x, "hits"],
                len(kinds[panel, x, "all"]),
                bench[panel, x, "long"],
                len(kinds[panel, x, "long"]),
            )
            for x in range(LOW, HIGH + 1)
        }
        for x, batch in dist.items():
            ranks = [sum(y[j] >= y0 for y in dist.values()) for j, y0 in enumerate(batch)]
            controls.append([panel, x, *batch, *ranks])
            if x == TARGET:
                print("range", list(batch), ranks)
    write(
        o,
        "limits-comparison",
        "panel total hits distinct long long_distinct rank rank_distinct rank_long rank_long_distinct",
        controls,
    )
    write(o, "limits-counts", "panel condition n works", rows)
    display(r, words)
    assert {p: len(a) for p, a in words.items()} == expected
    write(
        private,
        "limits-hits",
        "work start end phrase next",
        (
            [p, i + 1, k, " ".join(words[p][i:k]), " ".join(words[p][k : k + 1])]
            for p, i, k in phrase
        ),
    )
    write(
        private,
        "limits-followers",
        "work n reading",
        (
            [p, num, " ".join(words[p][int(k) - 1] for k in ix.split())]
            for z, p, f, num, u, y, ix in limits
            if z in ("BB", "BH")
        ),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

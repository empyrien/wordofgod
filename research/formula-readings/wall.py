"""Follow up the proposed link of the two quotations. All positions are one based.
python3 -B research/formula-readings/wall.py RAW QURAN_JSON SIMPLE_CLEAN OUT
"""

import sys
from bisect import bisect_right
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random

from moon_limits import source
from numeral_advice import alphabet, records, write

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "partial-inventory"))
from inventory import normalize

B = tuple("له باب باطنه فيه الرحمة".split())
M = ("الكميل", "كشف سبحات الجلال", "نور اشرق من صبح الازل")
EXCLUDED = {"BB00289", "BB00247"}


def translated(verses):
    return {sr: tuple(normalize(" ".join(v)).split()) for sr, v in verses.items()}


def same(w, s):
    return [i for i, x in enumerate(w) if x == s[0] and w[i : i + len(s)] == s]


def distance(i, n, j, m):
    return max(0, i - j - m, j - i - n)


def check_margins(r, o, t):
    page = []
    slots = {}
    for p, f, l, b, w in records(r, ("BB",)):
        if p == "BB00247":
            slots[p] = f, b, tuple(t[i] for i in w)
    f, b, w = slots["BB00247"]
    a, c = b[27], b[30]
    assert w[c - 1] == "الهاء" and "الحقيقة" in w[a:c]

    def check(p, a, c, w):
        hits = 0
        for tag, lo, hi in [("after", c, min(c + 200, len(w))), ("before", max(0, a - 200), a)]:
            for marker in M:
                loc = same(w[lo:hi], tuple(marker.split()))
                page.append(
                    (
                        p,
                        a + 1,
                        c,
                        tag,
                        lo + 1,
                        hi,
                        marker,
                        len(loc),
                        " ".join(str(x + lo + 1) for x in loc),
                    )
                )
                hits += len(loc)
        return hits

    hits = check("BB00247", a, c, w)
    print("Kumayl", a + 1, c, hits)
    if hits:
        used = {f}
        for p, g, l, st, ids in sorted(records(r, ("BB",))):
            if g in used or p in EXCLUDED:
                continue
            w = tuple(t[i] for i in ids)
            for a, c in zip([0] + st, st[2:]):
                if a < 200 or c > len(w) - 200:
                    continue
                if "الحقيقة" in w[a:c] and "الهاء" in w[a:c]:
                    used.add(g)
                    if check(p, a, c, w):
                        return write(
                            o, "wall-margins", "pin start end side low high marker hits at", page
                        )
                    break
            if len(used) == 20:
                break
    write(o, "wall-margins", "pin start end side low high marker hits at", page)


def families(raw):
    groups = {}
    digests = {}

    def rep(f):
        while groups[f] != f:
            f = groups[f]
        return f

    for p, f, l, b, w in records(raw, ("BB", "BH")):
        groups.setdefault(f, f)
        if not w:
            continue
        h = sha256(" ".join(map(str, w)).encode("ascii")).digest()
        if h in digests:
            groups[rep(f)] = rep(digests[h])
        else:
            digests[h] = f
    return {f: rep(f) for f in groups}


def check(raw, j, tfile, o):
    o.mkdir(exist_ok=True, parents=True)
    v, t = alphabet(raw)
    check_margins(raw, o, t)
    editions = {key: translated(q) for key, q in source(j, tfile).items()}
    for key, d in editions.items():
        wall = [sn for sn, w in d.items() if "بسور" in w]
        print(key, "wall", wall, "chapter", [w for (s, n), w in d.items() if s == 112])
        assert same(d[57, 13], B)
    q = editions["json"]
    a = [w for (s, n), w in q.items() if s == 112 and len(w) >= 4]
    assert a == [w for (s, n), w in editions["simple"].items() if s == 112 and len(w) >= 4]
    group = families(raw)
    banned = {group[f] for p, f, l, b, ids in records(raw, ("BB", "BH")) if p in EXCLUDED}
    rng = Random(599)
    controls = {B: (57, 13, 0)}
    for (s, n), w in sorted(q.items()):
        if s in (57, 112) or len(w) < 5:
            continue
        k = rng.randrange(len(w) - 4)
        controls.setdefault(w[k : k + 5], (s, n, k + 1))
    byfirst = {w[0] for w in controls}
    positions = defaultdict(list)
    appears = defaultdict(set)
    paired = defaultdict(set)
    detail = []
    alt = []
    for p, f, l, b, ids in records(raw, ("BB", "BH")):
        g = group[f]
        w = tuple(t[u] for u in ids)
        primary = same(w, B)
        # Account for prefix/spacing conventions separately, never as strict hits.
        exact = {i for i in primary}
        for i, u in enumerate(w):
            if u not in ("له", "وله", "فله"):
                continue
            phrase = w[i : i + 5]
            s = "".join(phrase).removeprefix("و").removeprefix("ف")
            if s.replace("رحمه", "رحمة") == "".join(B):
                alt.append([p, f, i + 1, int(i in exact), int(g in banned)])
        if g in banned and not primary:
            continue
        if not any(x in byfirst for x in w):
            continue
        other = [(i, len(x)) for x in a for i in same(w, x)]
        title = sorted(
            [
                i
                for i in range(len(w) - 1)
                if w[i]
                in (
                    "سورة",
                    "سوره",
                    "وسورة",
                    "فسورة",
                    "بسورة",
                    "لسورة",
                    "وسوره",
                    "فسوره",
                    "بسوره",
                    "لسوره",
                )
                and w[i + 1] == "التوحيد"
            ]
        )
        for i, u in enumerate(w):
            if u not in byfirst:
                continue
            sub = w[i : i + 5]
            if sub not in controls:
                continue
            nearest = min((distance(i, 5, h, n), h) for h, n in other) if other else ("", "")
            typ = min((distance(i, 5, h, 2), h) for h in title) if title else ("", "")
            verse = nearest[0] != "" and nearest[0] <= 100
            if sub == B:
                detail.append(
                    (
                        p,
                        f,
                        g,
                        int(g in banned),
                        bisect_right(b, i) + 1,
                        i + 1,
                        nearest[0],
                        nearest[1] + 1 if other else "",
                        typ[0],
                        typ[1] + 1 if title else "",
                    )
                )
            if g in banned:
                continue
            positions[sub].append((p, i + 1, f, g, nearest[0], nearest[1] + 1 if other else ""))
            appears[sub].add((p[:2], g))
            if verse:
                paired[sub].add(g)
    write(
        o,
        "wall-hits",
        "work family merged excluded paragraph start verse_gap verse_at heading_gap heading_at",
        detail,
    )
    write(o, "wall-variants", "work family start exact excluded", alt)

    def fcount(x):
        return [sum(k == p for k, g in appears[x]) for p in ("BB", "BH")]

    def diff(x):
        return sum(abs(i - j) for i, j in zip(fcount(B), fcount(x)))

    n = len({g for p, g in appears[B]})
    print("families", n, "panel counts", fcount(B), "pairs", len(paired[B]))
    if n < 5:
        return
    order = sorted((x for x in controls if x != B), key=lambda x: (diff(x), controls[x]))
    k = 199
    tail = 1 + sum(len(paired[x]) >= len(paired[B]) for x in order[:k])
    print("primary rank", tail)
    if tail <= 2:
        k = 999
    rows = []
    examples = []
    for i, x in enumerate([B] + order[:k]):
        rows.append(
            (
                i,
                *controls[x],
                *fcount(x),
                diff(x),
                len(paired[x]),
                int(len(paired[x]) >= len(paired[B])),
            )
        )
        for record in positions[x]:
            if record[-2] != "" and record[-2] <= 100:
                examples.append((i, *record))
    write(o, "wall-controls", "id sura verse offset BB BH diff paired ties_or_beats", rows)
    write(o, "wall-pairs", "id work start family merged gap other", examples)


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))

"""Compare three readings with all value-14 alternatives. No inferred order.
python3 -B hand_four.py RAW COLLECTION OUT PRIVATE
"""

import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from numeral_advice import alphabet, records, write
from witness_cards import h, inv

PANELS = ("BB", "BH", "AB")
EXPOSED = {"BB00031", "BB00090", "BB00657"}
OLDER = ("وهاب", "وجه", "جواد", "يد")
TEST = "واجد"
WORDS = OLDER + (TEST, "واحد")
FOUR = re.compile(r"اربع[هة]?عشر[هة]?|چهارده")
CUE = re.compile(r"عدد|عدت|عد[هة]|حروف|احرف|حساب|استنطاق|هندس[هة]|ابجد|ارقام|شمار")


def identify(t):
    for stem in WORDS:
        for pref in ("", "و", "ف", "ب", "ك", "ل"):
            if t == pref + "ال" + stem or pref == "" and t == "لل" + stem:
                return stem, "article"
            if t == pref + stem:
                return stem, "bare"
    return ("", "")


def find14(x):
    return any(
        FOUR.search(x[i]) or i + 1 < len(x) and FOUR.search(x[i] + x[i + 1]) for i in range(len(x))
    )


def dates(col, keys):
    dig = {}
    stream = (
        (file.removesuffix(".txt"), raw)
        for name in inv.SNAPSHOT["sha256"]
        if name.startswith("original-")
        for file, raw in inv.contents(col, name)
    )
    for p, raw in stream:
        if p not in keys:
            continue
        d = defaultdict(list)
        xs = []
        for para in inv.paragraphs(raw):
            for s in re.split(r"(\d+)", para):
                if s.isdigit():
                    d[len(xs)].append(s)
                else:
                    xs.extend(inv.normalize(s).split())
        assert xs == keys[p]
        dig[p] = d
    assert set(dig) == set(keys), sorted(set(keys) - set(dig))[:4]
    return dig


def triples(occ):
    for i, j, k in combinations(occ, 3):
        if k[0] - i[0] >= 25:
            continue
        if len({i[1], j[1], k[1]}) != 3:
            continue
        yield i, j, k


def exact(occ, x):
    for a, b in zip(occ, occ[1:]):
        if {a[1], b[1]} != {TEST, "جواد"}:
            continue
        if x[a[0] + 1 : b[0]] in [[], ["و"], ["ف"]]:
            yield a, b


def run(r, col, o, d):
    assert identify("الواجد") == (TEST, "article") and identify("والوجه") == ("وجه", "article")
    assert identify("للجواد") == ("جواد", "article") and not identify("واجده")[0]
    assert find14("كل اربعة عشر حرفا".split()) and not find14("اربعة من الاولين".split())
    assert len(list(triples([(0, "x"), (10, "y"), (24, "z")]))) == 1
    assert not list(triples([(0, "x"), (10, "y"), (25, "z")]))
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    vals, v = alphabet(r)
    ty = [identify(t) for t in v]
    ix = {i for i, (w, k) in enumerate(ty) if w}
    candidates = {
        v[i]: ("article" if v[i].startswith("ال") and a == 45 else "whole")
        for i, a in enumerate(vals)
        if a == 14 or (a == 45 and v[i].startswith("ال"))
    }
    assert all(w in candidates and "ال" + w in candidates for w in WORDS[:5])
    freq = defaultdict(Counter)
    train = defaultdict(Counter)
    ids = defaultdict(set)
    trids = defaultdict(set)
    lookup = {i: v[i] for i in range(len(v)) if v[i] in candidates}
    co = defaultdict(Counter)
    pins, base = {}, {}
    anchor = []
    groups = []
    pairs = []
    positions = []
    for p, f, l, b, u in records(r, PANELS):
        panel = p[:2]
        hits = [(j, *ty[i]) for j, i in enumerate(u) if i in ix]
        simple = [(j, lookup[i]) for j, i in enumerate(u) if i in lookup]
        for j, w in simple:
            freq[panel][w] += 1
            ids[panel, w].add(p)
            if p in EXPOSED:
                continue
            train[panel][w] += 1
            trids[panel, w].add(p)
            for word in {
                a for k, a, t in hits if 0 < abs(j - k) < 25 and t == "article" and a in OLDER
            }:
                co[panel, w][word] += 1
        if not hits:
            continue
        x = [v[t] for t in u]
        for j, a, k in hits:
            if a != "واحد":
                positions.append([p, f, int(p in EXPOSED), bisect_right(b, j) + 1, j + 1, a, k])
            if a != TEST:
                continue
            if p not in pins:
                pins[p] = x
                base[p] = (f, b)
            anchor.append((p, j, k))
        use = [z for z in hits if z[1] != "واحد"]
        for a, b1, c in triples(use):
            kinds = {k for j, w, k in (a, b1, c)}
            t = kinds.pop() if len(kinds) == 1 else "mixed"
            names = [z[1] for z in (a, b1, c)]
            groups.append(
                [
                    p,
                    f,
                    int(p in EXPOSED),
                    t,
                    int(TEST in names),
                    a[0] + 1,
                    b1[0] + 1,
                    c[0] + 1,
                    *names,
                ]
            )
        for a, b1 in exact(use, x):
            t = a[2] if a[2] == b1[2] else "mixed"
            pairs.append([p, f, int(p in EXPOSED), t, a[0] + 1, b1[0] + 1, a[1], b1[1]])
    dig = dates(col, pins)
    sites = []
    private = []
    for p, j, t in anchor:
        f, b = base[p]
        x = pins[p]
        start = max(j - 40, 0)
        end = min(j + 41, len(x))
        num = any(int(z) == 14 for k, seq in dig[p].items() for z in seq if start <= k < end)
        hasdig = any(start <= k < end for k in dig[p])
        spelled = find14(x[start:end])
        cue = any(CUE.search(s) for s in x[start:end])
        z = []
        for i in range(start, end):
            z.extend(dig[p].get(i, ()))
            z.append(("‹" + x[i] + "›") if i == j else x[i])
        s = " ".join(z)
        code = h(p + "-" + str(j + 1))[:12]
        sites.append(
            [
                code,
                p,
                f,
                bisect_right(b, j) + 1,
                j + 1,
                t,
                int(spelled),
                int(num),
                int(hasdig),
                int(cue),
                h(s),
            ]
        )
        private.append([code, p, bisect_right(b, j) + 1, t, s])
    choices = []
    for panel in PANELS:
        for w, k in sorted(candidates.items()):
            rn = 1 + sum(
                train[panel][u] > train[panel][w] for u in candidates if candidates[u] == k
            )
            tie = sum(train[panel][u] == train[panel][w] for u in candidates if candidates[u] == k)
            choices.append(
                [
                    panel,
                    w,
                    k,
                    freq[panel][w],
                    len(ids[panel, w]),
                    train[panel][w],
                    len(trids[panel, w]),
                    rn,
                    tie,
                    *[co[panel, w][z] for z in OLDER],
                ]
            )
    for filename, labels, output in [
        ("places", "pin family seen paragraph position stem kind", positions),
        ("threes", "pin family seen kind candidate first second third a b c", groups),
        ("pairs", "pin family seen kind first second a b", pairs),
        (
            "sites",
            "code pin family paragraph position kind spelled fourteen any_digit count_cue sha256",
            sites,
        ),
        (
            "vocabulary",
            "panel form kind count pins train train_pins rank ties bestower face generous hand",
            choices,
        ),
    ]:
        write(o, "hand-" + filename, labels, output)
    write(d, "hand-context", "code pin paragraph kind text", private)
    print("types", Counter(candidates.values()))
    print("three", Counter((z[0][:2], *z[2:5]) for z in groups))
    print("pairs", Counter((z[0][:2], z[3]) for z in pairs))
    print("tokens", Counter((z[1][:2], z[5]) for z in sites))
    print("context flags", Counter((z[1][:2], z[5], *z[6:10]) for z in sites))
    for z in choices:
        if z[0] == "BB" and z[1].removeprefix("ال") in WORDS:
            print(*z)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

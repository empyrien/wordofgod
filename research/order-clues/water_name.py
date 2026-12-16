"""Names and product ambiguities in BB00421. Arithmetic with the names is
hypothetical. The text gives positions, not this specific choice of inputs.
"""

import sys, re
from itertools import permutations, product
from collections import Counter, defaultdict
from kawthar import load
from end361 import panels, collected
from positions import val
from partners import alpha
from number_lookup import write
from paired_halves import h

FIRST, SECOND, FOURTH = "القابض الحي المميت".split()
V = "المحيي المحي الحق الحي".split()
S = set([FIRST, SECOND, FOURTH] + V)
NAMES = {
    p + q: s
    for s in sorted(S)
    for q in (s, s[2:])
    for p in ("", "و", "ف", "ب", "وب", "فب", "يا", "ويا")
}
ELEMENTS = {
    p + q
    for s in ("نار", "هواء", "ماء", "تراب", "ارض")
    for q in (s, "ال" + s)
    for p in ("", "و", "ب", "في")
}
PARTS = set(
    "يا ويا في و او من علي له هو من هو ياايها ان انه ثم الذي انت وانك انك واليه يا ذا به يوم ياايها ايها يا ال وهو وانه الله والله اسم واسم ياالله".split()
)
PAIRS = [(FIRST, SECOND)] + [(x, FOURTH) for x in V]
PAIRS += [(v, u) for u, v in PAIRS]
P0 = "BB00421"
MOD = [7, 28, 29]


def matrix(cases):
    out = {}
    for m in MOD:
        f = Counter((a % m, b % m) for a, b in cases)
        hist = Counter(f.values())
        out[str(m)] = dict(
            pairs=len(f),
            cells=m * m,
            unique_inputs=hist[1],
            max_inputs=max(f.values()),
            multiplicity={str(n): c for n, c in sorted(hist.items())},
            one_axis_zero=sum(n for (a, b), n in f.items() if not a or not b),
            both_zero=f[0, 0],
        )
    return out


def arith():
    variants = {}
    for t in V:
        for article in (True, False):
            z = [FIRST, SECOND, t, FOURTH]
            if not article:
                z = [s[2:] for s in z]
            u = list(map(val, z))
            a, b, c, d = u
            items = [(x * w, z * y) for x, y, z, w in permutations(u)]
            v = items[0]
            assert v == (a * d, b * c)
            variants[" ".join(z)] = dict(
                numbers=u,
                products=v,
                remainder={str(m): [p % m for p in v] for m in MOD},
                after_seven=[p - 7 for p in v],
                values=matrix(items),
                distinct_products=len(set(items)),
                order_collisions=[k for k, x in enumerate(items, 1) if x == v],
            )
    allgroups = [[val(c) for c in alpha] for _ in range(4)]
    bygroup = [v[i::4] for i, v in enumerate(allgroups)]
    scope = {}
    for k, groups in [("all_digits", allgroups), ("one_per_element", bygroup)]:
        pairs = [(a * d, c * b) for a, b, c, d in product(*groups)]
        scope[k] = dict(total=len(pairs), different=len(set(pairs)), mod=matrix(pairs))
    return dict(readings=variants, scope=scope)


def qt(q):
    for tag, w in q.items():
        k, p = tag.split(".")
        yield "Q." + k, int(p), w


def data():
    return dict(
        starts=Counter(),
        detail=defaultdict(Counter),
        types=defaultdict(set),
        works=defaultdict(set),
        titles=defaultdict(set),
        seldom=defaultdict(list),
        four=[],
        water=[],
        any4=Counter(),
    )


def scan(series):
    results = defaultdict(data)
    for k, w, bound, at in collected(series):
        g = "seed" if k == P0 else k[:2]
        d = results[g]
        z = [(i, NAMES[s]) for i, s in enumerate(w) if s in NAMES]
        for i, (a, x) in enumerate(z):
            d["starts"][x] += 1
            para, start = at(a)
            if x in V:
                adj = [
                    (b - a, w[b])
                    for b in range(max(a - 10, 0), min(a + 11, len(w)))
                    if w[b] in ELEMENTS and at(b)[0] == para
                ]
                if adj and (x != "الحق" or any(q.endswith("ماء") for j, q in adj)):
                    d["water"].append([k, para, start, x, adj])
            for b, y in z[i + 1 :]:
                if b - a > 60:
                    break
                if (x, y) not in PAIRS:
                    continue
                lab = x + " " + y
                t = d["detail"][lab]
                t["within60"] += 1
                if at(b)[0] != para:
                    continue
                t["paragraph60"] += 1
                if b - a > 4:
                    continue
                t["anygap3"] += 1
                if any(s not in PARTS for s in w[a + 1 : b]):
                    continue
                t["strict"] += 1
                t["adjacent"] += b == a + 1
                t["article_both"] += w[a].endswith(x) and w[b].endswith(y)
                t["bare_exact"] += w[a] == x and w[b] == y
                t["exact_with_waw"] += w[a] == x and w[b] == "و" + y and b == a + 1
                d["types"][lab].add(h(" ".join(w[max(0, a - 3) : b + 4])))
                d["works"][lab].add(k)
                if para == 1 and start <= 10:
                    d["titles"][lab].add(k)
                if len(d["seldom"][lab]) < 16:
                    d["seldom"][lab].append([k, para, start, b - a])
            if x == FIRST:
                sub = [(a2, x2) for a2, x2 in z[i + 1 :] if a2 < a + 60]
                for c in V:
                    for diam in (40, 60):
                        nexts = []
                        rest = [SECOND, c, FOURTH]
                        for pos, word in sub:
                            if pos >= a + diam:
                                break
                            if word == rest[0]:
                                rest.pop(0)
                                nexts.append(pos - a)
                                if not rest:
                                    break
                        if not rest:
                            d["four"].append(
                                [k, para, start, c, nexts, diam, at(a + nexts[-1])[0]]
                            )
            if i + 3 < len(z) and z[i + 3][0] - a < 40:
                f = " ".join(word for pos, word in z[i : i + 4])
                if FIRST in f and FOURTH in f:
                    d["any4"][f] += 1
    for row in results.values():
        for n in ("types", "works", "titles"):
            row[n] = {a: len(v) for a, v in row[n].items()}
    return results


def article():
    a = set()
    for c in V:
        for article in (True, False):
            v = [FIRST, SECOND, c, FOURTH]
            if not article:
                v = [s[2:] for s in v]
            a.add(" ".join(v))
    return sorted(a)


def order(paths):
    formulas = defaultdict(list)
    r = re.compile(
        "(?:(?:[تث]اسع[هة]?|تسع[هة]?|ثامن[هة]?|ثمان[يةه]+)و?(?:ال)?عشر[يو]ن|بيستو?(?:نه|هشت))"
    )
    byid = Counter()
    words = {
        "حروف",
        "الحروف",
        "الاحرف",
        "احرف",
        "حرف",
        "منازل",
        "المنازل",
        "النجوم",
        "منزل",
        "المنازل",
        "حروفات",
        "المنزل",
    }
    for k, p, w in panels(*paths):
        t = " ".join(w)
        if ("عشر" not in t and "بيست" not in t) or not (words & set(w)):
            continue
        for a in r.finditer(t.replace(" ", "")):
            key = k[:2]
            formulas[key].append([k, p, a[0], sorted(words & set(w))])
            byid[key] += 1
    return dict(counts=byid, locations=formulas)


def run(args):
    paths = args[3:]
    sources = scan(panels(*paths))
    q = {}
    for kind, src, mark in (("simple", args[0], args[2]), ("uthmani", args[1], args[1])):
        z, _ = load(src, mark, kind)
        q[kind] = scan(qt(z))
    return dict(
        note="Positions 1-based. Candidate names with and without article and listed prefixes, including homographs. Retaining a word as a candidate is not a divine-name classification. Strict uses at most three intervening words from the declared list in a paragraph. Titles are a positional proxy, first ten tokens of first paragraph. N-gram context type includes three words before and after if available. Longer range and four-word screens may cross paragraphs. Four is the earliest completion in 40 or 60 tokens. Negative near misses retained in order and wider counts. Groups with repeated names still have 24 indexed permutations. No inferred reduction or alphabet.",
        forms=article(),
        arithmetic=arith(),
        candidate=sources,
        quran=q,
        numbers=order(paths),
    )


if __name__ == "__main__":
    write(run(sys.argv[1:7]), sys.argv[7])

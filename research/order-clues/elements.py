"""Sequence checks based on two enumerations in BH00212. No modern scientific
or theological inference is intended. All Arabic and Persian matching mechanical.
"""

import itertools, sys, re
from collections import Counter, defaultdict
from end361 import panels, collected
from partners import alpha
from number_lookup import write
from paired_halves import ed1

ELEMENT = ["نار", "ماء", "ارض", "هواء"]
AR = dict(zip(ELEMENT, "FWEA"))
FA = dict(zip("اتش اب خاك باد".split(), "FWEA"))
ADJ = dict(zip("حرارة يبوسة برودة رطوبة".split(), "HDCM"))
PAIR = dict(zip("FWEA", ["HD", "CM", "CD", "HM"]))
GOAL = "HDCMCDHM"
O = ["FWEA", "FAEW"]
COLS = [alpha[i::4] for i in range(4)]
LET = [
    "الف",
    "باء",
    "جيم",
    "دال",
    "هاء",
    "واو",
    "زاء",
    "حاء",
    "طاء",
    "ياء",
    "كاف",
    "لام",
    "ميم",
    "نون",
    "سين",
    "عين",
    "فاء",
    "صاد",
    "قاف",
    "راء",
    "شين",
    "تاء",
    "ثاء",
    "خاء",
    "ذال",
    "ضاد",
    "ظاء",
    "غين",
]
assert len(LET) == len(alpha) == 28
PATT = re.compile("حرار|رطوب|برود|يبوس|هوائ|ترابي|ناري|مائي|عناصر|طيبع|طبايع|طبائع|طبيعة|طباع")


def dictionary(entries, mode):
    d = {}
    pre = [""] if mode == "plain" else ["", "و", "ال", "وال"]
    for x, y in entries.items():
        for s in pre:
            d[s + x] = y
            if mode == "wide":
                for v in [
                    x.replace("ة", "ه"),
                    x.replace("اء", "ا"),
                    x.replace("هواء", "هوي"),
                    x.replace("ماء", "ماي"),
                ]:
                    d[s + v] = y
    return d


def col_lookup():
    d = {}
    for a, t in zip(alpha, LET):
        for prefix in ("", "و", "ال", "وال"):
            for q in (a, t, t.removesuffix("ء")):
                d[prefix + q] = a
    return d


def f():
    return dict(
        cases=Counter(),
        perms=Counter(),
        firsttwo=defaultdict(Counter),
        use=Counter(),
        locations=[],
        pair_within=[],
        full=[],
        matches=[],
        triple=[],
        near=[],
    )


def by(k):
    return "seed" if k == "BH00212" else k[:2]


def stamp(at, seq):
    i = seq[0][0]
    j = seq[-1][0]
    return [*at(i), at(j)[0], j - i + 1]


def elem(z, k, w, at, seq, noun):
    if not seq:
        return
    for r in (0, 1):
        for s, t in zip(seq, seq[1:]):
            if s[1] + t[1] != O[r][:2]:
                continue
            if at(s[0])[0] != at(t[0])[0]:
                continue
            z["use"][O[r][:2]] += 1
    for j in range(len(seq) - 3):
        item = seq[j : j + 4]
        src = "".join(v for _, v in item)
        a, p, b, d = stamp(at, item)
        first = a == b
        perm = len(set(src)) == 4
        z["cases"]["all"] += 1
        if d <= 120:
            z["cases"]["under120"] += 1
        if first:
            z["cases"]["paragraph"] += 1
            if perm:
                z["perms"][src] += 1
            if src[:2] in ("FW", "FA"):
                q = z["firsttwo"][src[:2]]
                q["eligible"] += 1
                q["correct"] += src in O
                q["repeating_pair"] += src[:2] == src[2:]
                q["reversed_tail"] += src[:2] + src[2:][::-1] in O
        if perm and (first or d <= 120):
            z["locations"].append([k, a, p, b, d, src])
        if src in O:
            z["cases"]["any_" + src] += 1
            if first:
                z["cases"]["same_" + src] += 1
            if d <= 120:
                z["cases"]["short_" + src] += 1
            if d == 4 and first:
                z["cases"]["adjacent_" + src] += 1
            if first or d <= 120:
                z["full"].append([k, a, p, b, d, src, [w[i] for i, v in item]])
        if not noun or not perm or not (first or d <= 120):
            continue


def adjectives(z, k, at, seq):
    for i in range(len(seq) - 2):
        a = seq[i : i + 8]
        txt = "".join(v for _, v in a)
        info = stamp(at, a)
        n = sum(x == y for x, y in zip(txt, GOAL))
        pre = len(list(itertools.takewhile(lambda t: t[0] == t[1], zip(txt, GOAL))))
        if len(a) == 8 and info[0] == info[2]:
            z["cases"]["adj8"] += 1
            z["cases"]["equal_" + str(n)] += 1
        if len(a) == 8 and (info[-1] <= 120 or info[0] == info[2]):
            if txt == GOAL:
                z["matches"].append([k, *info])
            if n >= 5 or pre >= 3:
                z["near"].append([k, *info, txt, n, pre])
        elif pre >= 3:
            short = stamp(at, a[:pre])
            if short[0] == short[2] or short[-1] <= 120:
                z["near"].append([k, *short, txt[:pre], pre, pre])


def combos(z, k, at, terms):
    # Nearest two named qualities after an element, with no element between.
    # Require equality of paragraphs for primary count; keep other short cases.
    pairs = []
    for j, (i, x) in enumerate(terms):
        if x not in PAIR:
            continue
        given = terms[j : j + 3]
        if len(given) < 3 or any(a in PAIR for _, a in given[1:]):
            continue
        info = stamp(at, given)
        if info[-1] > 120 and info[0] != info[2]:
            continue
        pair = given[1][1] + given[2][1]
        pairno = [i, x, pair, given[-1][0]]
        z["pair_within"].append([k, *info, x, pair, pair == PAIR[x], pair == PAIR[x][::-1]])
        pairs.append(pairno)
    for j in range(len(pairs) - 2):
        a = pairs[j : j + 4]
        first = a[:3]
        start = first[0][0]
        if len({v[1] for v in first}) != 3 or len({v[2] for v in first}) != 3:
            continue
        if not all(v[2] in PAIR.values() for v in first):
            continue
        same = at(start)[0] == at(first[2][3])[0]
        if not same and first[2][3] - start >= 120:
            continue
        missing = next(x for x in PAIR if x not in {v[1] for v in first})
        pred = next(x for x in PAIR.values() if x not in {v[2] for v in first})
        nxt = (
            a[3][1:3]
            if len(a) == 4 and (at(a[3][3])[0] == at(start)[0] or a[3][3] - start < 120)
            else None
        )
        z["triple"].append([k, *at(start), same, [v[1:3] for v in first], missing, pred, nxt])


def column(z, k, w, at, d):
    joined = "".join(w)
    for i, col in enumerate(COLS):
        for q in (col, col[::-1]):
            if q in joined:
                z["compact"].append([k, i + 1, q, joined.count(q)])
    letters = [(i, d[s]) for i, s in enumerate(w) if s in d]
    for j in range(len(letters) - 6):
        a = letters[j : j + 7]
        t = "".join(c for _, c in a)
        if a[-1][0] - a[0][0] >= 120:
            continue
        for no, q in enumerate(COLS):
            if t == q or t == q[::-1] or ed1(t, q):
                z["passages"].append([k, *stamp(at, a), no + 1, t, t == q, t == q[::-1]])
    adj = {"ناري": "F", "هوائي": "A", "مائي": "W", "ترابي": "E"}
    cues = {
        s + t + u: c
        for s in ("", "و", "ال", "وال")
        for t, c in adj.items()
        for u in ("", "ه", "ة")
    }
    atoms = [(i, cues[t]) for i, t in enumerate(w) if t in cues]
    for j in range(len(atoms) - 3):
        a = atoms[j : j + 4]
        t = "".join(c for _, c in a)
        if len(set(t)) == 4 and a[-1][0] - a[0][0] < 120:
            z["adj"].append([k, *stamp(at, a), t])
    if len(atoms) >= 1:
        for i, c in atoms:
            s = " ".join(w[max(0, i - 60) : i + 61])
            if "حرف" in s or "حروف" in s or "ابجد" in s:
                z["letters"].append([k, *at(i), c])
    if "حروف" in joined or "ابجد" in joined:
        for i, s in enumerate(w):
            if s.endswith(("حروف", "ابجد")):
                t = " ".join(w[max(i - 60, 0) : i + 61])
                if PATT.search(t):
                    z["phrases"].append([k, *at(i)])


def run(paths):
    modes = ["plain", "norm", "wide"]
    d = {tag: [dictionary(AR, tag), dictionary(FA, tag), dictionary(ADJ, tag)] for tag in modes}
    fcol = col_lookup()
    out = defaultdict(lambda: defaultdict(f))
    other = defaultdict(lambda: defaultdict(list))
    for k, w, edges, at in collected(panels(*paths)):
        g = by(k)
        for tag, (ar, fa, adj) in d.items():
            q = out[g]
            t = [(i, ar[x]) for i, x in enumerate(w) if x in ar]
            u = [(i, fa[x]) for i, x in enumerate(w) if x in fa]
            a = [(i, adj[x]) for i, x in enumerate(w) if x in adj]
            elem(q[tag + "_ar"], k, w, at, t, True)
            elem(q[tag + "_fa"], k, w, at, u, False)
            adjectives(q[tag + "_ar"], k, at, a)
            if a and t:
                combos(q[tag + "_ar"], k, at, sorted(a + t))
        column(other[g], k, w, at, fcol)
    for d in other.values():
        d["orders"] = {
            "".join(c): sum(q[-1] == "".join(c) for q in d.get("adj", []))
            for c in itertools.permutations("FAWE")
        }
    return dict(
        note="1-based normalized paragraph positions in joined-waw text. F fire, A air, W water, E earth. H heat, C cold, D dryness, M moisture. plain bare, norm optionally strips article or waw or both, wide tests alternative heh and final hamza, producing many homographs. Cases allow all in-record spans of four named nouns in order and nested scopes. Locations omit long cross-paragraph instances. Quality triples require three canonical distinct pairs. Column screen reads compact literal substrings and sequences of seven recognized signs or letter names with optional conjunctions and articles within 120 words. Adjective orders and nearby letter words are diagnostic.",
        column=COLS,
        table=PAIR,
        arrays=out,
        signs=other,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])

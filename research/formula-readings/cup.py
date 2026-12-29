"""Check the lexical frame behind two readings in the Arabic Bayán.
python3 -B research/formula-readings/cup.py RAW OUT PRIVATE
"""

import sys
from collections import Counter, defaultdict
from pathlib import Path

from numeral_advice import alphabet, records, write

PANELS = ("BB", "BH")
REFS = {"BB00020", "BH00001"}
PAIRS = {"plain": ("ممتنع", "منيع"), "article": ("الممتنع", "المنيع")}
ALTS = ("عز", "غير")


def cue(w):
    tokens = set(w)
    return bool(
        tokens.intersection("باستوائه سرائركم يشرب تشربن".split())
        or any(t in {("ما", "نظهره"), ("عندكم", "اعظم")} for t in zip(w, w[1:]))
    )


def group(s, kind):
    if s in ALTS:
        return s
    if kind == "prefix" and s[:1] in set("وفبكل") and s[1:] in ALTS:
        return s[1:]
    return "other"


def run(r, o, d):
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    _, v = alphabet(r)
    anchors = {p: f for p, f, _, _, _ in records(r, PANELS) if p in REFS}
    assert set(anchors) == REFS
    positions = []
    audit = []
    targets = {v.index(pair[0]): (k, v.index(pair[1])) for k, pair in PAIRS.items()}
    for p, f, l, stops, h in records(r, PANELS):
        if all(x not in h for x in targets):
            continue
        a = 0
        for par, b in enumerate(stops, 1):
            for j in range(a, b - 1):
                if h[j] not in targets:
                    continue
                label, z = targets[h[j]]
                if h[j + 1] != z:
                    continue
                words = [v[i] for i in h[a:b]]
                prev = v[h[j - 1]] if j > a else "-"
                excluded = f in anchors.values()
                quote = cue(words)
                positions.append(
                    [
                        p,
                        f,
                        par,
                        j + 1 - a,
                        label,
                        prev,
                        int(excluded),
                        int(quote),
                        int(not (excluded or quote)),
                    ]
                )
                audit.append(
                    [
                        p,
                        par,
                        j + 1 - a,
                        label,
                        " ".join(v[x] for x in h[max(a, j - 16) : min(b, j + 18)]),
                    ]
                )
            a = b
    write(
        o,
        "cup-places",
        "work family paragraph position form before reference quote eligible",
        positions,
    )
    write(d, "cup-lines", "work paragraph position form window", audit)
    totals = []
    for f in PANELS:
        for l in PAIRS:
            for sample in ("all", "new"):
                for g in ("bare", "prefix"):
                    items = [
                        r
                        for r in positions
                        if r[0][:2] == f and r[4] == l and (sample == "all" or r[-1])
                    ]
                    words = Counter()
                    families = defaultdict(set)
                    for t in items:
                        k = group(t[5], g)
                        words[k] += 1
                        families[k].add(t[1])
                    totals.append(
                        [
                            f,
                            l,
                            sample,
                            g,
                            len(items),
                            len({t[1] for t in items}),
                            len({t[5] for t in items}),
                            *[j for a in (*ALTS, "other") for j in (words[a], len(families[a]))],
                        ]
                    )
    write(
        o,
        "cup-counts",
        "panel form scope rule uses families alternatives izz izz_families ghayr ghayr_families other other_families",
        totals,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

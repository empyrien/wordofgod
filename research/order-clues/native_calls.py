"""Freeze two calls at the edge of the earlier 16--22 search. Use other works only."""

import sys
from collections import defaultdict
from circle_text import conjunctions
from stage import read
from positions import val
from number_lookup import write

SPELLINGS = ["شيء", "شئ", "شي"]
FIRST = "المهيمن"
SECOND = "والمقتدر"
FILL = "الاشياء"


def vocabulary(cache):
    terms = defaultdict(set)
    names = defaultdict(set)
    for k, i, t in read(cache):
        if k in ("BH11071", "BB00005"):
            continue
        w = conjunctions(t).split()
        if k.startswith("BB"):
            for u in w:
                if len(u) == 6 and u.endswith("يه") and val(u) in (954, 530):
                    terms[u].add(k)
        elif k.startswith("BH"):
            for j in range(1, len(w) - 1):
                if w[j] == "علي" and w[j + 1] == "كل":
                    u = w[j - 1]
                    if u.startswith("وال"):
                        u = u[1:]
                    if u.startswith("ال") and len(u) > 2 and val(u) > 0:
                        names[u].add(k)
    return terms, names


def run(cache):
    terms, names = vocabulary(cache)
    v = sorted(names)
    by = defaultdict(list)
    for word in v:
        by[val(word)].append(word)
    calls = {}
    for s in SPELLINGS:
        delta = 2 * val("علي") + val(FILL) - val(s)
        other = []
        for w in v:
            for tag in [w, "و" + w]:
                goal = 3 * val(tag) + delta
                out = by.get(goal - val("و"), [])
                other.append([tag, goal, ["و" + b for b in out]])
        reverse = [w for w, n, r in other if SECOND in r]
        calls[s] = dict(
            delta=delta,
            forecasts=other,
            reverse=reverse,
            from_first=[r for w, n, r in other if w == FIRST],
            given_either=sum(bool(r) for _, n, r in other),
            combinations=sum(len(r) for _, n, r in other),
        )
    return dict(
        bb={
            str(n): [[w, sorted(terms[w])] for w in sorted(terms) if val(w) == n]
            for n in (954, 530)
        },
        bh_n=len(names),
        bh_notes="Surface forms of al- titles before علي كل. No grammatical filtering.",
        bb_terms=[val(w) for w in ["ملاكيه", "قرابيه"]],
        bh=calls,
    )


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])

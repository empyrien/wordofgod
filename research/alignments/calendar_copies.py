"""Title order under endpoint, direction and spelling choices. See calendar-copies-plan.md."""

from pathlib import Path
import sys
import json
from itertools import permutations
from cycle_four import parse
from month_stride import SIX
from gate_month import LONG, edges, mapping, winners
from month_stride import (
    VIA,
    KEEP,
    follows,
    selection,
)
from chart import FIRST, TARGET, WORD, BY_WORD
from materials import save, load, cache

SEVEN = tuple("ال" + WORD[i] for i in FIRST)
OUT = Path(__file__).parent / "results/calendar-copies.json.gz"
D = {**VIA, **{a + b: 11 for a in ["", "ب"] for b in ["مشية", "المشية", "مشيتك"]}}
D["منك"] = 20
REF = {j: "ال" + WORD[i] for j, i in KEEP.items()}


def copies(w):
    definite = []
    suffix = []
    for a, b in zip(w, w[1:]):
        i = D.get(a)
        if i not in REF:
            continue
        if b == REF[i]:
            definite.append(i)
        root = WORD[KEEP[i]]
        base = root.removesuffix("ي") + "ا" if root.endswith("ي") else root
        if b in (root + "ه", root + "ها", base + "ه", base + "ها"):
            suffix.append(i)
    return definite, suffix


def relate(t, answer):
    first = tuple(dict.fromkeys(i for i in t if i in answer))
    last = tuple(dict.fromkeys(i for i in t[::-1] if i in answer))[::-1]
    assert len(first) == len(answer)

    def end(pair):
        return tuple(i for i in first if i not in pair) + pair

    rel = {}
    for label, a in dict(first=first, last=last).items():
        rel[label] = dict(
            seq=a,
            rotations=[
                (j, b < 0)
                for b in (1, -1)
                for j in range(len(a))
                if (a[j:] + a[:j])[::b] == answer
            ],
        )
    rel["append"] = end((28, 6))
    rel["hit"] = rel["append"] == answer
    rel["alternatives"] = [
        ordering for ordering in permutations(first, 2) if end(ordering) == answer
    ]
    rel["move_prefix"] = [
        (j, k) for j in (1, 2) for k in (1, -1) if first[j:] + first[:j][::k] == answer
    ]
    return rel


def direction(ed, m):
    orders = [s for s in permutations(TARGET) if s[0] == 29 and s[-1] == 6]

    def check(e):
        score, best = winners(orders, e, "sum")
        return dict(score=score, n=len(best), hit=TARGET in best, examples=best[:3])

    tests = {}
    for axis in (1, -1):
        for arc in (1, -1):
            for wrap in (0, 1):
                e = dict(
                    month={p[::arc] for p in ed["month"] if wrap or m[p[0]] != 19},
                    column={p[::axis] for p in ed["column"]},
                )
                tests[f"gate{axis}_calendar{arc}_wrap{wrap}"] = check(e)
    reassign = []
    cells = sorted(set(TARGET) & set(m))
    for p in permutations(sorted(m[i] for i in cells)):
        labels = dict(zip(cells, p))
        e = dict(
            column=ed["column"],
            month={
                (a, b)
                for a in cells
                for b in cells
                if (labels[b] - labels[a]) % 19 == 1
            },
        )
        reassign.append([p, check(e)])
    return dict(directions=tests, cells=cells, permutations=reassign)


def panel(w):
    # Enumerate all addressed ya man huwa clauses, without demanding fawqa.
    items = [
        (j + 4, w[j + 3])
        for j in range(len(w) - 3)
        if w[j : j + 3] == ["يا", "من", "هو"]
    ]
    size = {}
    for n in [15, 19, 20]:
        size[n] = selection([e[1] for e in items[:n]])
    words = [z for i, z in items]
    pos = {t: [(j + 1, i) for j, (i, z) in enumerate(items) if z == t] for t in SEVEN}
    allslots = {t: [j + 1 for j, z in enumerate(w) if z == t] for t in SEVEN}
    by = [(BY_WORD[t] if t in BY_WORD else None) for t in words]
    return dict(
        clause_count=len(words),
        positions=pos,
        all_words=allslots,
        unique_chart=len(set(by) - {None}),
        all_titles=all(t in words for t in SEVEN),
        prefix=items[:20],
        tests=size,
        six=relate(by, TARGET),
        seven=relate(by, FIRST),
    )


def run(path):
    data = {}
    more = []
    paired = []
    six = []
    for k, n, t in cache(path):
        if k == "BB00016":
            data[n] = t
        w = [a or "و" for a, *_ in parse(n, t)]
        if k == "BB00071" and n == 13:
            zi = panel(w)
        if k == "BB00011" and n == 302:
            slots = [D.get(x) for x in w[10:120:6]]
        if set(SIX).issubset(w):
            six.append((k, n))
        f, g = copies(w)
        if f or g:
            paired.append([k, n, f, g])
        for z in follows(w, D):
            more.append((k, n, z))
    months, m, d, rows = mapping(data)
    co = direction(edges(m, d), m)
    skeleton = dict(six=relate(LONG, TARGET), seven=relate(LONG, FIRST))
    prior = load(OUT.with_name("month-stride.json.gz"))
    assert list(map(list, six)) == [s[:2] for s in prior["six"]]
    return dict(
        zi=zi,
        long=skeleton,
        scoring=co,
        paired=paired,
        calendar=more,
        slots=slots,
        six=six,
    )


if __name__ == "__main__":
    r = run(sys.argv[1])
    if "--save" in sys.argv:
        save(OUT, r)
    assert json.loads(json.dumps(r)) == load(OUT)
    print("Confirmed", OUT.name)

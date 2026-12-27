"""Recompute both orders, not just the order found in the Tablet.
python3 -B list_conventions.py RAW OUT PRIVATE
"""

import sys
from bisect import bisect_right
from collections import defaultdict
from itertools import product
from pathlib import Path

from two_lists import AUTHORS, P1, P2, T, alphabet, records, write

HEART = "جيدا حسنا منيرا".split()
PAIR = "باقيا دائما قائم".split()
ADJ = P2.split()
NOUN = [x.split() for x in P1.split("|")]
POSS = [x.split() for x in ["منبع ذاتك", "معدن امرك", "مكمن حكمك"]]
SETS = {
    "nouns": NOUN,
    "possessives": POSS,
    "counsel": [[x] for x in PAIR],
    "end": [[x] for x in ADJ],
}
FLEX = {
    art + y + s: k + 1
    for k, y in enumerate(("باقي", "دائم", "قائم"))
    for art, s in product(("", "ال"), ("", "ا", "ة"))
}
FLEX["باق"] = FLEX["الباق"] = 1
START = defaultdict(list)
for name, phrases in SETS.items():
    for k, ph in enumerate(phrases):
        START[ph[0]].append((name, k + 1, ph))
for y, k in FLEX.items():
    START[y].append(("base", k, [y]))
for k in (("اشارات", "غيبيه"), ("حروفات", "قدسيه"), ("اشارات", "غيبية"), ("حروفات", "قدسية")):
    START[k[0]].append(("passage", 1 if k[0] == "اشارات" else 2, list(k)))


def order(items):
    return "".join(str(k) for i, k in items)


def find(w):
    current = defaultdict(list)
    for i, y in enumerate(w):
        if y in HEART and sorted(w[i : i + 3]) == sorted(HEART):
            yield "heart", "".join(str(HEART.index(x) + 1) for x in w[i : i + 3]), [i, i + 1, i + 2]
        if (
            y in PAIR[:2]
            and w[i : i + 2] in [PAIR[:2], PAIR[1::-1]]
            and w[i + 2 : i + 4] in [["ابدا", "قديما"], ["ازلا", "قديما"]]
        ):
            yield (
                "kingdom-" + ("ever" if w[i + 2] == "ابدا" else "from"),
                "12" if y == PAIR[0] else "21",
                list(range(i, i + 4)),
            )
        for name, k, ph in START.get(y, ()):
            if w[i : i + len(ph)] == ph:
                current[name].append((i, k))
    for name, items in current.items():
        if name in ("counsel", "end", "passage"):
            ab = [r for r in items if r[1] != 3]
            for (i, x), (j, y) in zip(ab, ab[1:]):
                if x != y and j - i <= (55 if name == "passage" else 9):
                    yield name + "-pair", str(x) + str(y), [i, j]
        if name == "passage":
            continue
        for l in range(len(items) - 2):
            block = items[l : l + 3]
            if block[2][0] - block[0][0] > 20:
                continue
            o = order(block)
            yield name if len(set(o)) == 3 else name + "-repeat", o, [v for v, k in block]


def main(raw, out, priv):
    _, token = alphabet(raw)
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    cases = []
    look = []
    stats = defaultdict(list)
    for p, f, l, b, x in records(raw, AUTHORS):
        w = [token[i] for i in x]
        last = None
        for name, order, ix in find(w):
            j, k = ix[0], ix[-1]
            i = bisect_right(b, j) + 1
            prev = ""
            if name == "base":
                if last:
                    prev = last
                last = str(j + 1) + "-" + order
            cases.append(
                [p, f, i, name, order, j + 1, k + 1, " ".join(str(v + 1) for v in ix), prev]
            )
            look.append([p, i, name, order, j + 1, " ".join(w[max(j - 8, 0) : k + 9])])
            stats[p[:2], name, order].append((p, f, k - j == 1))
    write(
        out,
        "lists-phrases",
        "work family paragraph kind order first last positions previous",
        sorted(cases),
    )
    write(
        out,
        "lists-usage",
        "author kind order count works families adjacent_pairs",
        [
            [*k, len(v), len({r[0] for r in v}), len({r[1] for r in v}), sum(r[2] for r in v)]
            for k, v in sorted(stats.items())
        ],
    )
    write(priv, "lists-text", "work paragraph kind order first words", sorted(look))
    assert any(p == T and n == "base" and last for p, f, i, n, o, a, z, t, last in cases)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

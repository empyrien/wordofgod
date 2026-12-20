"""Exact local nulls on the rank runs, and the earlier 99-name enumerations."""

from collections import Counter, defaultdict
from functools import cache
import json
from pathlib import Path
from hashlib import sha256
from math import prod
import sys
from names import write, dump, HERE
from sources import inv, devotional
from pen_transfer import BASE, DICT, FULL, LEAD


def earlier(early, extra):
    root = HERE.parent / "points-and-direction"
    meta = json.loads((root / "earlier.json").read_bytes())["ET05"]
    raw = (Path(early) / meta["url"].rsplit("/", 1)[-1]).read_bytes()
    assert sha256(raw).hexdigest() == meta["sha256"]
    text = raw.decode()
    s = text.index("PageV04P186")
    t = inv.normalize(text[s - 2500 : s + 1700].replace("PageV04P186", " "))
    chain = "الجنة وهي الله الاله الواحد الاحد الصمد"
    etc = t.index(chain) + len("الجنة وهي ")
    et = t[etc:].split(" الخصال ")[0]
    it = next(t for k, p, t in devotional(Path(extra)) if k == "IT07" and p == 315).split(" الثانية ")[
        0
    ]

    def split(t):
        return (
            t.replace("قاضي الحاجات", "قاضي_الحاجات")
            .replace("كاشف الضر", "كاشف_الضر")
            .replace("خير الناصرين", "خير_الناصرين")
            .split()
        )

    return {"ET05v04": split(et), "IT07": split(it), "Pen": list(BASE)}


def compare(left, right):
    row = [0] * (len(right) + 1)
    for c in left:
        prev = row
        row = [0]
        for j, s in enumerate(right):
            row.append(prev[j] + 1 if c == s else max(row[-1], prev[j + 1]))
    only = [left.index(s) for s in right if s in left]
    longest = 0
    start = -1
    for u in range(len(left)):
        for v in range(len(right)):
            t = 0
            while u + t < len(left) and v + t < len(right) and left[u + t] == right[v + t]:
                t += 1
            if t > longest:
                longest = t
                start = u
    return dict(
        common=len(set(left) & set(right)),
        same_position=sum(q == s for q, s in zip(left, right)),
        longest_subsequence=row[-1],
        longest_run=longest,
        where=start + 1,
        internal_forward=sum(y - x == 1 for x, y in zip(only, only[1:])),
        internal_reverse=sum(y - x == -1 for x, y in zip(only, only[1:])),
    )


def names_order(lists):
    metrics = {}
    tab = []
    for k, s in lists.items():
        tab.extend((k, i + 1, t, t[2] if t.startswith("ال") else t[0]) for i, t in enumerate(s))
        for h, r in lists.items():
            if k >= h:
                continue
            metrics[k + "/" + h] = dict(forward=compare(s, r), reverse=compare(s, r[::-1]))
    write("pen-catalogues.csv", "source position head initial", tab)
    return metrics


def rates(items, targets):
    """Finite multiset null. Count no-hit arrangements, with all slot coordinates fixed."""
    ids = [j for j, v in items]
    n = len(ids)
    valid = [False, False] + [
        max(ids[i] - ids[i - 1], ids[i - 1] - ids[i - 2]) <= 5 for i in range(2, n)
    ]
    if not any(valid):
        return 0.0, 0.0
    tally = Counter(v for j, v in items)
    options = {t for t in targets if set(t) <= tally.keys()}
    if not options:
        return 0.0, 0.0
    needed = set().union(*options)
    # Every triple uses three different names or three different initials.
    assert all(len(t) == len(set(t)) == 3 for t in options)
    labels = tuple(sorted(needed)) + ("_",)
    mult = tuple(tally[g] for g in labels[:-1])
    initial = mult + (n - sum(mult),)
    expected = sum(valid) * sum(prod(tally[t] for t in s) for s in options) / (n * (n - 1) * (n - 2))

    @cache
    def count(rem, x, y):
        left = sum(rem)
        if not left:
            return 1
        out = 0
        for j, num in enumerate(rem):
            if not num:
                continue
            z = labels[j]
            if valid[n - left] and (x, y, z) in options:
                continue
            out += num * count(rem[:j] + (num - 1,) + rem[j + 1 :], y, z)
        return out

    from math import factorial

    return expected, (factorial(n) - count(initial, "", "")) / factorial(n)


def slot_model(collection, lists):
    heads = {}
    for k, row in lists.items():
        chosen = {}
        for t in row:
            f = t[2] if t.startswith("ال") else t[0]
            chosen.setdefault(f, t)
        heads[k] = chosen
    targets = {
        k: {
            tuple(head[g] for g in s)
            for seq in FULL.values()
            for s in (seq, seq[::-1])
            if set(s) <= head.keys()
        }
        for k, head in heads.items()
    }
    targets["initials"] = {tuple(s) for seq in FULL.values() for s in (seq, seq[::-1])}
    tab = []
    frequencies = defaultdict(Counter)
    whole = defaultdict(Counter)
    for k, _, raw in inv.records(Path(collection)):
        a = k[:2]
        for p, s in enumerate(inv.paragraphs(raw), 1):
            names = [
                (i, DICT[t])
                for i, t in enumerate(inv.normalize(s).split())
                if t in DICT and DICT[t] in BASE
            ]
            if not names:
                continue
            if k != "BH00089":
                frequencies[a].update(t for _, t in names)
            if len(names) < 3:
                continue
            for label, words in targets.items():
                seq = names if label != "initials" else [(i, t[2]) for i, t in names]
                exp, hits = rates(seq, words)
                observed = sum(
                    tuple(v for j, v in seq[q : q + 3]) in words
                    and max(seq[q + 1][0] - seq[q][0], seq[q + 2][0] - seq[q + 1][0]) <= 5
                    for q in range(len(seq) - 2)
                )
                if exp:
                    tab.append((a, k, p, label, len(seq), round(exp, 10), round(hits, 10), observed))
                total = whole[a, label]
                total["rows_with_support"] += int(exp > 0)
                total["occurrences"] += observed
                total["expected"] += exp
                total["at_least_one"] = 1 - (1 - total["at_least_one"]) * (1 - hits)
    write("pen-shuffles.csv", "panel work paragraph model terms expected probability observed", tab)
    head = []
    weights = {}
    for a, f in frequencies.items():
        for t in BASE:
            g = t[2]
            summed = sum(f[v] for v in BASE if v[2] == g)
            head.append((a, g, t, f[t], summed, f[t] / summed if summed else 0, int(LEAD[g] == t)))
        weights[a] = {}
        for row in FULL.values():
            target = tuple(LEAD[g] for g in row)
            denominators = [sum(f[v] for v in BASE if v[2] == g) for g in row]
            weights[a][row] = dict(
                uniform=1 / prod(sum(v[2] == g for v in BASE) for g in row),
                frequency=prod(f[t] for t in target) / prod(denominators)
                if all(denominators)
                else None,
            )
    write("pen-frequency.csv", "panel initial form count subtotal share selected", head)
    return dict(
        previous_heads=heads,
        comparison={k + "_" + j: v for (k, j), v in whole.items()},
        weights=weights,
    )


def main(collection, extra, early):
    lex = earlier(early, extra)
    out = dict(counts={k: len(t) for k, t in lex.items()}, order=names_order(lex))
    out.update(slot_model(collection, lex))
    dump("pen-odds.json", out)


if __name__ == "__main__":
    main(*sys.argv[1:])

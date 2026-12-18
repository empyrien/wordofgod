"""The four observed common words are not counted as successful predictions."""

from collections import Counter
from itertools import groupby, combinations
from pathlib import Path
import sys
from sentences import tokens, save
from materials import family, cache
from pieces import streak

X = "BB00184"
Y = "BB00408"
ANCHORS = "السلطنة القوة الرحمة العظمة".split()
TAIL = "كلها في ملكوت السموات والارض وما بينهما".split()


def parse(rows):
    events = []
    w = []
    pos = []
    for _, n, t in rows:
        a = tokens(t)
        pos.extend((n, i + 1) for i in range(len(a)))
        w.extend(a)
    for j, u in enumerate(w[:-1]):
        if u != "ولله":
            continue
        following = w[j + 2 : j + 2 + len(TAIL)]
        score = next(
            (i for i, (a, b) in enumerate(zip(following, TAIL)) if a != b),
            len(following),
        )
        events.append(
            dict(
                pos=pos[j],
                second=w[j + 1],
                prefix=score,
                strict=score == len(TAIL),
                short=score > 0,
            )
        )
    return events


def names(data, k, rule):
    return [x["second"] for x in data[k] if x[rule]]


def compare(a, b):
    x, y = Counter(a), Counter(b)
    both = {w for w in x if x[w] == y[w] == 1}
    ia = {w: i for i, w in enumerate(a) if w in both}
    ib = {w: i for i, w in enumerate(b) if w in both}
    order = [ib[w] for w in ia]
    # Missing words in either original list break a contiguous run.
    transitions = {}
    longest = {}
    for label, step in (("forward", 1), ("reverse", -1)):
        p = [ia[w] for w in ia]
        u = best = int(bool(order))
        adj = []
        for j in range(1, len(order)):
            if p[j] == p[j - 1] + 1 and order[j] == order[j - 1] + step:
                u += 1
                adj.append([p[j - 1] + 1, order[j - 1] + 1])
            else:
                u = 1
            best = max(best, u)
        transitions[label] = adj
        longest[label] = best
    return dict(
        unique=len(order),
        pairs=[[ia[u] + 1, ib[u] + 1, u] for u in ia],
        inversions=sum(x > y for x, y in combinations(order, 2)),
        comparisons=len(order) * (len(order) - 1) // 2,
        longest_shared_order={
            label: streak([sorted(order).index(i) for i in order], step)[1]
            for label, step in (("forward", 1), ("reverse", -1))
        },
        consecutive=longest,
        joins=transitions,
        additional=[u for u in ia if u not in ANCHORS],
    )


def primary(data, rule):
    a, b = (names(data, k, rule) for k in (X, Y))
    if any(v.count(w) != 1 for v in (a, b) for w in ANCHORS):
        return dict(a=a, b=b, assessment="ambiguous or missing anchor")
    x = a[a.index(ANCHORS[0]) + 1 : a.index(ANCHORS[-1])]
    y = b[b.index(ANCHORS[-1]) + 1 : b.index(ANCHORS[0])]
    return dict(
        a=a,
        b=b,
        inside_a=x,
        inside_b=y,
        expected=x[::-1],
        unknown_a=[w for w in x[::-1] if w not in ANCHORS],
        unknown_b=[w for w in y if w not in ANCHORS],
        equal=x[::-1] == y,
        all=compare(a, b),
        inside=compare(x, y),
    )


def other(data, rule):
    lists = {k: names(data, k, rule) for k in data}
    eligible = sorted(k for k, v in lists.items() if len(set(v)) >= 4)
    edges = []
    n = Counter()
    for k, h in combinations(eligible, 2):
        if family(k) == family(h) or {k, h} == {X, Y}:
            continue
        n[k[:2] + "-" + h[:2]] += 1
        result = compare(lists[k], lists[h])
        if result["unique"] >= 4:
            edges.append(dict(left=k, right=h, **result))
    return dict(
        records=Counter(k[:2] for k, v in lists.items() if v),
        eligible=eligible,
        comparisons=n,
        edges=edges,
    )


def run(path):
    data = {}
    for k, g in groupby(cache(path), key=lambda r: r[0]):
        rows = list(g)
        if any("لله" in t for _, _, t in rows):
            v = parse(rows)
            if v:
                data[k] = v
    out = {}
    for rule in ("strict", "short"):
        out[rule] = dict(primary=primary(data, rule), other=other(data, rule))
    out["records"] = {
        k: v for k, v in data.items() if k in (X, Y) or any(x["short"] for x in v)
    }
    return out


if __name__ == "__main__":
    path, dest = map(Path, sys.argv[1:])
    save(dest / "reverse.json", run(path))

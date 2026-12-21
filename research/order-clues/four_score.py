"""Score fixed-distance calls first. Separately follow the next two forms, and check the paired terminology."""

from collections import defaultdict, Counter
from pathlib import Path
from hashlib import sha256
import json, sys
from four_calls import PAIRS, ORDERS, ROOTS, technical, category, remove
from verbs import rows
from number_lookup import write

LOCK = "fc4a5ab72421197fa58563c84ad4fd317e6fe2aa913edd8581443dcfe5fd0f3b"


def score(row, w, t):
    k, i, a, b, mode, pair, x, y, z, l, c, d, hints = row
    assert w[a - 1] == x and w[b - 1] == y and b - a == c - b == d - c

    def get(p):
        return w[p - 1] if p <= len(w) else None

    def same(s):
        return s if mode == "exact" else remove(s)

    roots = PAIRS[pair]
    forms = {same(y.replace(roots[1], r)) for r in roots}
    assert same(x) in forms
    # Next two recognized words in this frame. No skipping an intervening word of this template.
    p = b
    pos = []
    for _ in range(2):
        p = next(
            (j for j in range(p + 1, min(p + 20, len(w)) + 1) if same(get(j)) in forms), None
        )
        if p is None:
            break
        pos.append(p)
    lookup = get(c), get(d)
    normal = (z, l)
    flex = tuple(get(j) for j in pos)

    def check_terms(a, b):
        return [
            (j, u, q, v)
            for j, u in t
            if a - 13 <= j <= a - 1
            for q, v in t
            if b - 13 <= q <= b - 1 and j < q
        ]

    extended = False
    if hints:
        left, right, _, _, u, v = hints[0]
        extended = any((y1, y2) == (u, v) and j > right for j, y1, q, y2 in check_terms(c, d))
    state = dict(
        positions=d <= len(w),
        first=lookup[0] == z,
        second=lookup[1] == l,
        exact=lookup == normal,
        reverse=lookup == normal[::-1],
        repeat=lookup == (y, y),
        next_first=bool(flex and flex[0] == z),
        next_two=len(flex) == 2,
        order=flex == normal,
        order_reverse=flex == normal[::-1],
        order_repeat=flex == (y, y),
        term_start=bool(hints),
        term_success=extended,
        combined=extended and lookup == normal,
    )
    last = pos[-1] if pos else b
    return state, pos, w[a - 1 : min(d, len(w))], w[a - 1 : last]


def terms(t):
    for j in range(len(t) - 1):
        a, b = t[j : j + 2]
        p = next((z for z in ORDERS if z[:2] == (a[1], b[1]) and b[0] - a[0] <= 25), None)
        if p:
            got = []
            last = b[0]
            for q, r in t[j + 2 : j + 4]:
                if q - last > 25 or r in p[:2]:
                    break
                got.append(r)
                last = q
            yield a[0] + 1, p, got


def quartets(t):
    for j in range(len(t) - 3):
        f = t[j : j + 4]
        if len({y for x, y in f}) == 4 and all(f[q + 1][0] - f[q][0] <= 25 for q in range(3)):
            yield f[0][0] + 1, tuple(y for x, y in f)


def run(paths, calls, proof=None):
    data = Path(calls).read_bytes()
    assert sha256(data).hexdigest() == LOCK
    src = json.loads(data)
    by = defaultdict(list)
    for cls, group in src["sites"].items():
        for j, row in enumerate(group):
            by[tuple(row[:2])].append((j + 1, row))
    result = defaultdict(lambda: defaultdict(Counter))
    unique = defaultdict(lambda: defaultdict(lambda: defaultdict(set)))
    verdicts = defaultdict(list)
    related = []
    isolated = defaultdict(list)
    complete = defaultdict(list)
    for _, k, n, w in rows(*paths):
        c = category(k)
        t = technical(w)
        if t:
            for a, p, got in terms(t):
                isolated[c].append([k, n, a, p, got, tuple(got) == p[2:]])
            for a, p in quartets(t):
                complete[c].append([k, n, a, p])
        for rid, row in by.pop((k, n), []):
            state, pos, span, loose = score(row, w, t)
            tag = row[4] + "_" + row[5]
            res = result[c][tag]
            res["n"] += 1
            res.update({k1: int(v) for k1, v in state.items()})
            for key, ok in (
                ("n", True),
                ("exact", state["exact"]),
                ("order", state["order"]),
                ("reverse", state["reverse"]),
                ("order_reverse", state["order_reverse"]),
            ):
                if not ok:
                    continue
                s = unique[c][tag][key]
                s.add(("forms", *row[6:10]))
                s.add(("record", k))
                s.add(("span", loose if key.startswith("order") else span))
            if state["term_start"]:
                related.append([c, rid, state["term_success"], state["combined"]])
            if row[5] == "01" or any(
                state[x] for x in ("exact", "order", "reverse", "order_reverse")
            ):
                verdicts[c].append([rid, pos, [y for y, b in state.items() if b]])
                if proof and row[5] == "01":
                    print(
                        c,
                        rid,
                        k,
                        n,
                        row[2],
                        tag,
                        *(row[6:10]),
                        int(state["exact"]),
                        int(state["order"]),
                        pos,
                        w[row[10] - 1 : row[10]],
                        w[row[11] - 1 : row[11]],
                        file=proof,
                    )
    assert not by
    diversity = {
        c: {
            tag: {key: Counter(t[0] for t in s) for key, s in cell.items()}
            for tag, cell in b.items()
        }
        for c, b in unique.items()
    }
    return dict(
        locked=LOCK,
        scores=result,
        distinct=diversity,
        outcomes=verdicts,
        with_terms=related,
        isolated=isolated,
        all_permutations=complete,
        reference=ROOTS,
    )


if __name__ == "__main__":
    f = open(sys.argv[6], "w", encoding="utf8") if len(sys.argv) > 6 else None
    write(run(sys.argv[1:4], sys.argv[4], f), sys.argv[5])
    if f:
        f.close()

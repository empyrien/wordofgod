"""Compare original and crossed relationships in repeated rows.
Continuous scores see all forms as written. No language-specific stemming.
"""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations
from math import sqrt, comb, fsum
import sys
from margin_read import candidates, historical, SKIP
from read_streams import family
from circle_text import conjunctions
from stage import read
from intact_spans import save
from number_lookup import write

METRICS = ("sequence", "first", "last", "letters", "adjacent")
CHANNELS = ((1, 2), (0, 3), (0, 2), (1, 3))
P = list(permutations(range(4)))
EPS = 1e-10


def portion(row):
    _, k, n, pos, h, left, d, w = row
    return [tuple(w[left + i * h : left + (i + 1) * h]) for i in range(4)]


def twelve(rows):
    w = sum(rows, ())
    return {w[i : i + 12] for i in range(len(w) - 11)}


def adjacent(cache, items):
    banned = {family(x[1]) for x in items} | SKIP
    needed = set()
    blocks = set()
    for x in items:
        a = portion(x)
        blocks.add(tuple(sum(a, ())))
        for i in range(2, x[4] - 1):
            needed.update((u[i], v[i + 1]) for u in a for v in a)
    present = {}
    for k, n, t in read(cache):
        if family(k) in banned:
            continue
        w = tuple(conjunctions(t).split())
        if w in blocks:
            continue
        for pos, b in enumerate(zip(w, w[1:]), 1):
            if b in needed and b not in present:
                present[b] = [k, n, pos]
    return present


@lru_cache(None)
def seq_len(a, b):
    z = [0] * (len(b) + 1)
    for u in a:
        r = [0]
        for j, v in enumerate(b, 1):
            r.append(z[j - 1] + 1 if u == v else max(z[j], r[-1]))
        z = r
    return z[-1]


@lru_cache(None)
def overlap(a, b):
    return sum((Counter(a) & Counter(b)).values())


def seq(a, b):
    return seq_len(a, b) / sqrt(len(a) * len(b)) if a and b else 0.0


def compute(a, b, near, known):
    return (
        seq(a, b),
        int(a[0] == b[0]),
        int(a[-1] == b[-1]),
        overlap(a, b) / sqrt(len(a) * len(b)),
        int(near and (a, b) in known),
    )


def suspicion(rows, start=2):
    # Missing cells in a manuscript alignment are excluded, never scored as zero similarity.
    trials = []
    for i, j in combinations(range(start, len(rows[0])), 2):
        if any(not r[i] or not r[j] for r in rows):
            continue
        if rows[0][i] == rows[-1][i] or rows[0][j] == rows[-1][j]:
            continue
        q = [seq(w[i], w[j]) for w in rows]
        if min(q[0], q[2]) + EPS < 0.6:
            continue
        diff = (q[0] + q[2]) / 2 - q[1]
        trials.append(dict(columns=(i + 1, j + 1), scores=q, diff=diff))
    top = max((x["diff"] for x in trials), default=0.0)
    return dict(
        count=len(trials),
        deficit=top,
        alert=top + EPS >= 0.4,
        top=[t for t in trials if abs(t["diff"] - top) < EPS],
    )


def compare(x, known):
    _, k, n, pos, h, pre, d, w = x
    a = portion(x)
    split = d[0]
    assert all(len(r) == h for r in a)
    choices = [i for i in range(2, h) if len({r[i] for r in a}) > 1]
    matrices = []
    for i, j in combinations(choices, 2):
        weights = [[compute(r[i], s[j], j == i + 1, known) for s in a] for r in a]
        results = []
        for p in P:
            v = [fsum(weights[t][q][m] for t, q in enumerate(p)) for m in range(len(METRICS))]
            results.append(v)
        matrices.append(dict(columns=(i + 1, j + 1), permutations=results))
    cross = [
        entry["permutations"]
        for entry in matrices
        if entry["columns"][0] <= split < entry["columns"][1]
    ]
    by = {}
    for r, s in CHANNELS:
        swap = list(range(4))
        swap[r], swap[s] = s, r
        h2 = P.index(tuple(swap))
        delta = [fsum(z[0][m] - z[h2][m] for z in cross) for m in range(len(METRICS))]
        by[str(r + 1) + str(s + 1)] = delta
    changed = a[1][:split] + a[2][split:]
    assert changed not in a[1:3]
    result = {key: suspicion([a[0], q, a[3]]) for key, q in zip("BCD", (a[1], a[2], changed))}
    return dict(
        pin=k,
        family=family(k),
        paragraph=n,
        start=pos,
        width=h,
        split=split,
        columns=matrices,
        contrasts=by,
        tests=result,
    )


def chance(n, k):
    return sum(comb(n, j) for j in range(k, n + 1)) / (2**n)


def group(rows):
    contrasts = {}
    for tag in ("23", "14", "13", "24"):
        items = {}
        for m, k in enumerate(METRICS):
            d = [z["contrasts"][tag][m] for z in rows]
            p = sum(v > EPS for v in d)
            q = sum(v < -EPS for v in d)
            item = dict(
                positive=p,
                negative=q,
                tie=len(d) - p - q,
                half=(p + 0.5 * (len(d) - p - q)) / len(d) if d else None,
            )
            if tag == "23" and k == "sequence":
                tail = chance(p + q, p)
                item.update(tail=tail, bonferroni_two=min(1, 2 * tail))
            items[k] = item
        contrasts[tag] = items
    counts = {k: Counter() for k in "BCD"}
    for z in rows:
        top = max(v["deficit"] for v in z["tests"].values())
        leaders = [key for key, v in z["tests"].items() if abs(v["deficit"] - top) < EPS]
        for k, v in z["tests"].items():
            counts[k].update(
                eligible=int(v["count"] > 0),
                flag=int(v["alert"]),
                best=int(k in leaders),
                unique=int([k] == leaders),
                credit=1 / len(leaders) if k in leaders else 0,
            )
    return dict(n=len(rows), contrasts=contrasts, suspect=counts)


def documentary(cache):
    out = {}
    for p, n, title, variants in historical(cache):
        examples = {}
        for k, (w, g) in zip("ABCD", variants):
            if title == "first":
                x = w[:]
                if k == "B":
                    assert x[32:34] == ["مقصود", "كل"]
                    x.insert(33, None)
                assert len(x) % 15 == 0
                rows = [x[i : i + 15] for i in range(0, len(x), 15)]
            elif title == "fourth":
                x = w[4:]
                assert len(x) % 6 == 3
                rows = [x[i : i + 5] for i in range(0, len(x), 6)]
                rows[-1] = rows[-1] + [None, None]
            elif title == "point":
                assert w[14] == "واستظهرت"
                x = w[14 : w.index("هل")]
                assert len(x) % 3 == 0
                rows = [x[i : i + 3] for i in range(0, len(x), 3)]
            else:
                # Irregular complements. Use the first title and first following word only.
                v = [
                    i
                    for i, t in enumerate(w)
                    if t in ("معروفا", "معبودا", "موصوفا", "محبوبا", "مقصودا")
                ]
                rows = [w[i : i + 2] for i in v]
            examples[k] = dict(
                units=len(rows),
                tests=[suspicion(rows[j : j + 3], 0) for j in range(len(rows) - 2)],
            )
        out[title] = examples
    return out


def checks():
    assert seq_len("aabba", "bbaba") == 3
    for a, b in (("حبب", "المحبوب"), ("حمد", "محمود"), ("الله", "الاله"), ("ab", "ba")):
        assert seq_len(a, b) == seq_len(b, a) and seq(a, b) <= 1
    assert chance(3, 3) == 0.125 and chance(0, 0) == 1
    assert suspicion([["x", "y", "aa", "aab"], ["x", "y", "cz", "bb"], ["x", "y", "zz", "zzc"]])[
        "alert"
    ]


def run(cache, ledger):
    checks()
    first, counts, others = candidates(cache, True)
    assert len(first) == 24 and len(others) == 191
    assert len({family(r[1]) for r in first + others}) == 215
    existing = set().union(*(twelve(portion(r)) for r in first))
    known = adjacent(cache, first + others)
    data = []
    for i, x in enumerate(first + others):
        t = compare(x, known)
        t.update(
            panel="seen" if i < len(first) else "test",
            shared12=bool(existing & twelve(portion(x))),
        )
        data.append(t)
    output = dict(screen=counts, table={})
    for label in ("seen", "test", "test_without_overlap"):
        v = [
            r
            for r in data
            if (
                r["panel"] == label
                or label == "test_without_overlap"
                and r["panel"] == "test"
                and not r["shared12"]
            )
        ]
        output["table"][label] = {
            side or "all": group([r for r in v if r["pin"].startswith(side)])
            for side in ("BB", "BH", "")
        }
    output["documents"] = documentary(cache)
    save(
        dict(
            fields=METRICS,
            orders=P,
            index=[(list(x), v) for x, v in sorted(known.items())],
            cases=data,
        ),
        ledger,
    )
    return output


if __name__ == "__main__":
    write(run(sys.argv[1], sys.argv[2]), sys.argv[3])

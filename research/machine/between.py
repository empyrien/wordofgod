"""Audit the nineteen-name readings. See between-plan.md and between-repeat-plan.md."""

from collections import Counter
from hashlib import sha256
from itertools import groupby, product, combinations
from pathlib import Path
import json
import re
import sys

from scope import HERE, numbers, val
from switches import read, family, HASHES

FIG = range(1, 20)
LINE = range(1, 12)
GRID = list(product(FIG, LINE))
ENVELOPE = set(range(160, 540, 20))
TARGET = ("علم", "مقت")
NUM = (140, 540)
OL = HERE.parent / "abjad-weights"


def sources(html):
    # Prefer the table parser's own controls.py to the order-clues module.
    sys.path.insert(0, str(OL))
    try:
        from name_check import read_entries

        table = json.loads((OL / "table.json").read_text())
        a = read_entries(html, table)
    finally:
        sys.path.pop(0)
    raw = json.loads((HERE / "fifth.json").read_text())
    assert len(a) == len(raw["pi"]) == 19 and all(len(r) == 11 for r in a)
    W = {(r, c): a[r - 1][c - 1][0] for r, c in GRID}
    N = {(r, c): int(a[r - 1][c - 1][1]) for r, c in GRID}
    V = {p: val(w) for p, w in W.items()}
    assert min(V.values()) > 0
    B = numbers()["base"]
    assert raw["base"] == B
    M = {(r, c): r * B[c - 1] for r, c in GRID}

    def partial(field):
        return {
            (p["figure"], c): v for p in raw["pi"] for c, v in enumerate(p[field], 1)
        }

    P = partial("names")
    Q = partial("figures")
    assert [Q[12, c] for c in range(1, 6)] == [336, 696, 384, 480, 428]
    assert (Q[15, 1], Q[15, 5]) == (720, 540)
    assert len(Q) == len(P) == 203
    return table["source_sha256"], W, N, V, M, P, Q


def walks():
    for across, outer, inner, turn in product([True, False], repeat=4):
        rows, cols = (FIG, LINE) if across else (LINE, FIG)
        path = []
        for j, r in enumerate(list(rows)[:: (-1 if outer else 1)]):
            rev = inner ^ (turn and j % 2 == 1)
            path.extend(
                (r, c) if across else (c, r) for c in list(cols)[:: (-1 if rev else 1)]
            )
        assert sorted(path) == GRID
        yield path


def boundary(d, ends):
    a, b = ([p for p in d if d[p] == w] for w in ends)
    pairs = list(product(a, b))
    spans = sorted(
        {
            path.index(y) - path.index(x) - 1
            for path in walks()
            for x, y in pairs
            if path.index(x) < path.index(y)
        }
    )
    return dict(
        left=a,
        right=b,
        interior=spans,
        different_figures=any(x[0] != y[0] for x, y in pairs),
        same_line=any(x[1] == y[1] for x, y in pairs),
    )


def numerical(d):
    between = [p for p, v in d.items() if 140 < v < 540]
    return dict(
        count=len(between),
        distinct=len({d[p] for p in between}),
        empty_figures=sorted(set(FIG) - {r for r, c in between}),
        missing_steps=sorted(ENVELOPE - set(d.values())),
    )


def lookup(d, keys):
    return [p for p in GRID if p in d and d[p] in keys]


def keys_at(d, r=5):
    return {d[r, c] for c in range(2, 11)}


def repetitions(W, N, V, M, P, Q):
    T = keys_at(N)
    assert T == keys_at(M) == keys_at(Q) and len(T) == 9
    hit = lookup(N, T)
    ideal = lookup(M, T)
    offsets = dict(M)
    for p in offsets:
        r, c = p
        if c == 7 and r >= 7:
            offsets[p] += 20
        if c == 5 and r >= 6:
            offsets[p] -= 4

    def count(d, r):
        if not all((r, c) in d for c in LINE):
            return None
        return len(lookup(d, keys_at(d, r)))

    def control(r):
        counts = Counter()
        for a, b in combinations(LINE, 2):
            keys = {N[r, c] for c in LINE if c not in (a, b)}
            counts[len(lookup(N, keys))] += 1
        return counts

    controls = [control(r) for r in FIG]
    return dict(
        keys=[N[5, c] for c in range(2, 11)],
        hits=[[r, c, W[r, c], N[r, c], V[r, c]] for r, c in hit],
        distinct=len({W[p] for p in hit}),
        figures=sorted({p[0] for p in hit}),
        spelling=lookup(W, keys_at(W)),
        literal_fixed=lookup(V, T),
        literal_self=lookup(V, keys_at(V)),
        confirmed=[p for p in hit if N[p] == V[p]],
        pi=lookup(Q, T),
        pi_spelling=lookup(P, keys_at(P)),
        ideal=ideal,
        removed=[[r, c, M[r, c], N[r, c]] for r, c in ideal if (r, c) not in hit],
        added=sorted(set(hit) - set(ideal)),
        offsets_only=lookup(offsets, T),
        same_rule={
            k: [count(d, r) for r in FIG]
            for k, d in [
                ("numerals", N),
                ("products", M),
                ("abjad", V),
                ("labels", W),
                ("pi", Q),
            ]
        },
        pairs_per_figure=[q[19] for q in controls],
        pair_distribution=dict(sum(controls, Counter())),
    )


def voc(w):
    for i, t in enumerate(w):
        if t in ("يا", "ويا") and i + 1 < len(w):
            yield i + 1, w[i + 1]
        elif t.startswith("ويا") and len(t) > 3:
            yield i, t[3:]
        elif t.startswith("يا") and len(t) > 2:
            yield i, t[2:]


def gap(seq):
    for a, (x, t) in enumerate(seq):
        if t in ("علم", "العلم"):
            for step in (18, 20):
                if a + step < len(seq):
                    y, u = seq[a + step]
                    if u in ("مقت", "المقت"):
                        yield x, y, step - 1


def screen(cache):
    assert sha256(cache.read_bytes()).hexdigest() == HASHES[0]
    counts = Counter()
    hits = []
    refs = []
    for k, block in groupby(read(cache), lambda e: e[0]):
        if k != family(k):
            continue
        counts[k[:2]] += 1
        words = []
        position = []
        for _, n, t in block:
            if k.startswith("BB") and re.search(
                r"(?:تسعه? عشر[هة]? (?:من ال)?اسما|نوزده اسم|واحدا? من الاسماء)", t
            ):
                refs.append([k, n])
            w = t.split()
            words.extend(w)
            position.append((len(words), n))
        if not any(w.endswith("مقت") for w in words):
            continue

        def loc(i):
            start = 0
            for end, n in position:
                if i < end:
                    return [n, i - start + 1]
                start = end
            raise ValueError(i)

        for typ, s in [("words", list(enumerate(words))), ("ya", list(voc(words)))]:
            for a, b, n in gap(s):
                hits.append([k, typ, loc(a), loc(b), n])
    assert list(gap(list(voc(("يا علم " + "يا ه " * 19 + "يامقت").split())))) == [
        (1, 40, 19)
    ]
    assert list(gap(list(enumerate(("العلم " + "ه " * 17 + "المقت").split())))) == [
        (0, 18, 17)
    ]
    return dict(works=dict(counts), hits=hits, references=refs)


def audit(html, cache):
    digest, W, N, V, M, P, Q = sources(html)
    assert (val("جامع"), val("لله"), val("للله")) == (6 * 19, 65, 5 * 19)
    columns = []
    for c in LINE:
        L = [(r, c) for r in FIG]
        columns.append(
            dict(
                line=c,
                words=[W[p] for p in L],
                distinct=len({W[p] for p in L}),
                sums=[V[p] for p in L],
                matches_numeral=sum(V[p] == N[p] for p in L),
                matches_product=sum(V[p] == M[p] for p in L),
                numerals_match_product=sum(N[p] == M[p] for p in L),
            )
        )
    b = {
        k: boundary(d, ends)
        for k, d, ends in [
            ("names", W, TARGET),
            ("numerals", N, NUM),
            ("abjad", V, NUM),
            ("products", M, NUM),
            ("pi_names", P, TARGET),
            ("pi_numerals", Q, NUM),
        ]
    }
    assert all(
        not {17, 19}.intersection(x["interior"])
        for x in b.values()
        if x["left"] == [(5, 1)] and x["right"] == [(5, 11)]
    )
    return dict(
        digest=digest,
        lines=columns,
        boundaries=b,
        pi_missing=sorted(set(W) - set(P)),
        pi_words=[[r, c, W[r, c], w] for (r, c), w in P.items() if W[r, c] != w],
        pi_numerals=[[r, c, N[r, c], v] for (r, c), v in Q.items() if N[r, c] != v],
        numeric={
            k: numerical(d)
            for k, d in [("numerals", N), ("abjad", V), ("products", M), ("pi", Q)]
        },
        repeats=repetitions(W, N, V, M, P, Q),
        corpus=screen(cache),
    )


if __name__ == "__main__":
    data = audit(Path(sys.argv[1]), Path(sys.argv[2]))
    s = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(s)
    else:
        assert (HERE / "between.json").read_text() == s
        print(
            "Verified nineteen figures, all 209 positions, alternatives and corpus screens."
        )

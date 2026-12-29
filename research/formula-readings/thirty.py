"""Exact roots, translated epithets and matched nulls for the Tenth Prayer.
python3 -B thirty.py RAW OLDER QURAN SIMPLE OUT PRIVATE
"""

import re
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random

from four_given import books, write
from invocations import FAST
from moon_limits import source
from score_litany import rows

KEY = "BB00011"
ROOTS = ["رحم", "قدر", "علم", "غلب", "حيط", "حاط", "حط"]
WORDS = ["الرحيم", "القادر", "العليم"]
ENDS = ["استرحمت", "استقدرت", "استعلمت"]
AUTHORS = ["BH", "BB", "AB", "SA", "SK", "QU"]
BAG = Path(__file__).parent / "data"
TRIALS = 9999


def canon(y):
    return re.sub("[\u064b-\u065f\u0670]", "", y.translate(str.maketrans("أإآٱىیک", "ااااييك")))


def plain(y):
    return y[1:] if y.startswith("وال") else y


def corp(raw, older, quran, simple):
    yield from books(raw, older)
    v = source(quran, simple)["simple"]
    for s in range(1, 115):
        entries = [(i, canon(t)) for i in sorted(j for u, j in v if u == s) for t in v[s, i]]
        key = f"QU{s:03d}"
        yield key, key, "ar", [t for i, t in entries], lambda j: entries[j][0]


def cat(w):
    for k, a in enumerate(ROOTS, 1):
        if a in w:
            return min(k, 5)
    return 0


def roots(w, p, f, ref, record, detail):
    near = [(j, v) for j, u in enumerate(w) if (v := cat(u))]
    for method in ("stems", "article", "names", "verbs"):
        if method == "stems":
            xs = [t for t in near if t[1] <= 3]
        elif method == "article":
            xs = [(j, v) for j, v in near if v <= 3 and plain(w[j]).startswith("ال")]
        elif method == "names":
            xs = [(j, WORDS.index(plain(y)) + 1) for j, y in enumerate(w) if plain(y) in WORDS]
        else:
            xs = [(j, ENDS.index(y) + 1) for j, y in enumerate(w) if y in ENDS]
        for i in range(len(xs) - 2):
            seg = xs[i : i + 3]
            if {k for j, k in seg} != {1, 2, 3}:
                continue
            a, b, c = (j for j, k in seg)
            if c - a > 20:
                continue
            order = "".join(str(k) for j, k in seg)
            j, k = next(((u, n) for u, n in near if c < u <= c + 10), (-1, 0))
            record.append(
                [
                    p,
                    f,
                    ref(a),
                    method,
                    a + 1,
                    b + 1,
                    c + 1,
                    order,
                    j + 1,
                    k,
                    " ".join(w[z] for z in (a, b, c)),
                ]
            )
            detail.append([p, ref(a), method, order, a + 1, " ".join(w[max(a - 4, 0) : c + 11])])


def lexicons():
    forms = {}
    for r in rows(BAG, "thirty-epithets"):
        a, b = (canon(r[x]) for x in ("reader1", "reader2"))
        forms[r["verb"]] = (a if a == b else "?", a, b)
    return forms


def indexes(target, w, p, f, ref, vocab, seen, pairs):
    hits = [(i, u) for i, y in enumerate(w) if (u := plain(y)) in vocab]
    # Construct every reachable three-term opening, including any tied paths.
    for h, (i, u) in enumerate(hits):
        for m in range(h + 1, len(hits)):
            j, v = hits[m]
            if j - i > 10:
                break
            pairs[u, v].append((p, f, i + 1, j + 1))
            for n in range(m + 1, len(hits)):
                k, x = hits[n]
                if k - j > 10:
                    break
                target[u, v, x].append((p, f, (i, j, k)))
                if p not in seen:
                    seen[p] = (w, {l: ref(l) for l, z in hits})


def follow(w, tail, k):
    yield ()
    if not tail or tail[0] == "?":
        return
    for j in range(k + 1, min(len(w), k + 11)):
        if plain(w[j]) == tail[0]:
            for path in follow(w, tail[1:], j):
                yield (j, *path)


def evaluated(g, seq, tab, seen, report=None, details=None):
    # Each donor start counted once for the panel it can reach, ignoring its own family.
    panel = defaultdict(Counter)
    p, f, group = g
    for j in range(len(seq) - 2):
        word = seq[j : j + 3]
        cells = tab.get(word)
        if not cells:
            continue
        best = Counter()
        for t, h, start in cells:
            if f == h:
                continue
            w, ref = seen[t]
            insert = seq[j + 3 :]
            continued = list(follow(w, insert, start[-1]))
            n = max(map(len, continued)) + 3
            best[t[:2]] = max(n, best[t[:2]])
            best["all"] = max(n, best["all"])
            if report is not None:
                for tail in continued:
                    path = start + tail
                    if len(path) < n:
                        continue
                    report.append(
                        [
                            p,
                            group,
                            j + 1,
                            len(seq) - j,
                            t,
                            h,
                            ref[start[0]],
                            start[0] + 1,
                            " ".join(str(b + 1) for b in path),
                            n,
                            int(len(insert) > 0),
                            int(n >= 4),
                        ]
                    )
                    ctx = " ".join(w[max(0, start[0] - 4) : path[-1] + 5])
                    read = " ".join(w[a + 1] if a + 1 < len(w) else "∅" for a in path)
                    details.append([p, group, j + 1, t, start[0] + 1, ctx, read])
        for k, h in best.items():
            panel[k]["three"] += 1
            panel[k]["four"] += int(h >= 4)
            panel[k]["max"] = max(panel[k]["max"], h)
    return panel


def trial(bases, names, tab, seen, typ, pop):
    rng = Random(int.from_bytes(sha256(("thirty27" + typ + pop).encode()).digest()[:10], "big"))
    totals = Counter()
    before = Counter()
    higher = Counter()
    records = []
    details = []
    seqs = []
    panels = AUTHORS + ["all"]
    measures = ["three", "four", "max"]
    for g, verbs in bases:
        p, f, k = g
        seq = tuple(names[v] for v in verbs)
        seqs.append((g, seq))
    for it in range(TRIALS + 1):
        current = Counter()
        for g, seq in seqs:
            if it:
                copy = list(seq)
                rng.shuffle(copy)
                item = tuple(copy)
            else:
                item = seq
            vals = evaluated(g, item, tab, seen, records if not it else None, details)
            for a, counts in vals.items():
                current[a, "three"] += counts["three"]
                current[a, "four"] += counts["four"]
                current[a, "max"] = max(current[a, "max"], counts["max"])
        if it == 0:
            before = current.copy()
        for a in panels:
            for m in measures:
                higher[a, m] += int(current[a, m] >= before[a, m])
                totals[a, m] += current[a, m]
    return (
        [
            [typ, pop, a, m, before[a, m], totals[a, m] - before[a, m], higher[a, m], TRIALS + 1]
            for a in panels
            for m in measures
        ],
        [[typ, pop, *r] for r in records],
        [[typ, pop, *r] for r in details],
    )


def main(raw, older, quran, simple, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    forms = lexicons()
    vocab = {k for r in forms.values() for k in r if k != "?"}
    cs = []
    detail = []
    tab, pairs = defaultdict(list), defaultdict(list)
    seen = {}
    sizes = Counter()
    for p, f, l, w, ref in corp(raw, older, quran, simple):
        roots(w, p, f, ref, cs, detail)
        if p not in (KEY, FAST):
            indexes(tab, w, p, f, ref, vocab, seen, pairs)
            sizes[p[:2]] += 1
    cols = "work family paragraph method start middle end order next_at next_class forms"
    assert any(r[0] == FAST and r[3] == "names" and r[7] == "123" for r in cs)
    assert any(r[0] == KEY and r[3] == "verbs" and r[7] == "123" for r in cs)
    write(out, "thirty-roots", cols, sorted(cs))
    write(priv, "thirty-root-contexts", "work paragraph method order start context", detail)
    c = defaultdict(list)
    for r in cs:
        p = r[0]
        group = p if p in (KEY, FAST) else p[:2]
        c[group, r[3], r[7]].append(r)
    write(
        out,
        "thirty-usage",
        "group method order count works families ghalaba ihata_proxy",
        [
            [
                *k,
                len(v),
                len({r[0] for r in v}),
                len({r[1] for r in v}),
                sum(r[9] == 4 for r in v),
                sum(r[9] == 5 for r in v),
            ]
            for k, v in sorted(c.items())
        ],
    )
    fc = {(a["work"], a["at"]): a["family"] for a in rows(out, "invocation-clusters")}
    sets = defaultdict(list)
    for a in rows(priv, "cluster-words"):
        p = a["work"]
        f = fc[p, a["at"]]
        if p[:2] == "BB":
            sets[p, f, int(a["group"])].append(a["verb"])
    assert {t for s in sets.values() for t in s} == set(forms)
    q = []
    r = []
    got = []
    long = []
    doubles = []
    for k, typ in enumerate(("shared", "first", "second")):
        lex = {v: a[k] for v, a in forms.items()}
        for pop in ("prayer", "others"):
            batch = [
                (g, s)
                for g, s in sorted(sets.items())
                if (g[0] == KEY and g[-1] == 25) == (pop == "prayer")
            ]
            assert len(batch) == (1 if pop == "prayer" else 51)
            for (p, f, key), s in batch:
                for j, u in enumerate(s, 1):
                    long.append([typ, p, key, j, len(s), lex[u]])
            if pop == "prayer":
                # Descriptive fallback specified in thirty-plan. Count all 24 starts,
                # including barriers. Overlapping target pairs are not new donor starts.
                (pr, fam, _), verbs = batch[0]
                assert len(verbs) == 25 and pr == KEY
                for rank, (u, v) in enumerate(zip(verbs, verbs[1:]), 1):
                    key = lex[u], lex[v]
                    eligible = "?" not in key
                    cells = [t for t in pairs.get(key, []) if t[1] != fam]
                    for panel in AUTHORS + ["all"]:
                        front = [r for r in cells if panel == "all" or r[0][:2] == panel]
                        doubles.append(
                            [
                                typ,
                                rank,
                                *key,
                                int(eligible),
                                panel,
                                len(front),
                                len({e[0] for e in front}),
                                len({e[1] for e in front}),
                            ]
                        )
            a, b, d = trial(batch, lex, tab, seen, typ, pop)
            q.extend(a)
            r.extend(b)
            got.extend(d)
    write(
        out,
        "thirty-doubles",
        "lexicon rank first second eligible panel pairs works families",
        doubles,
    )
    write(out, "thirty-names", "lexicon work group rank total name", long)
    write(
        out, "thirty-search", "lexicon origin panel measure actual null_sum at_least denominator", q
    )
    write(
        out,
        "thirty-matches",
        "lexicon origin donor group rank available target family paragraph start indices length can_continue fourth",
        r,
    )
    write(
        priv,
        "thirty-strings",
        "lexicon origin donor group rank target start context successors",
        got,
    )
    write(out, "thirty-panels", "author records", sorted(sizes.items()))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

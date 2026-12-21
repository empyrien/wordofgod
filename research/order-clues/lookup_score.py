"""Verify the frozen forecasts and estimate ambiguity under explicitly supplied side information."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys, statistics, json
from number_lookup import (
    val,
    joined,
    quran,
    table,
    decimal,
    windows,
    dictionary,
    concat,
    small,
    calls,
    write,
)
from circle_text import printlist, ALT, PLATES, conjunctions
from stage import normalize

LOCK = "40b3ac908298745407d3460de279e008cfc4a760ef5487036eacc71001d29939"
ANIMAL = "42218e3d0be9e651686bde2c31e569bcf5e84c8264b138f7882077a0b249eb32"


def unrelated(path, q):
    s = Path(path).read_bytes()
    assert sha256(s).hexdigest() == ANIMAL
    words = iter(normalize(s.decode("utf8").split("#META#Header#End#", 1)[1]).split())
    return {ref: [next(words) for _ in a] for ref, a in q.items()}


def tips(s):
    return s[0] + s[-1]


def edge_index(q):
    by = defaultdict(set)
    for _, s, _ in windows(q):
        if len(joined(s)) == 19:
            by[tips(s)].add(s)
    return by


def question(d, t, letters=None):
    forms = (
        list(d) if letters is None else [s for s in d if tips(s)[:letters] == tips(t)[:letters]]
    )
    return [len(forms), t in forms]


def score_one(db, edges, x, t):
    d = db.get(x, {})
    a = small(d, 19)
    b = small(d, len(joined(t)))
    return {
        "abjad": question(d, t),
        "a19": question(a, t),
        "a19_first": question(a, t, 1),
        "a19_ends": question(a, t, 2),
        "aLength": question(b, t),
        "aLength_first": question(b, t, 1),
        "aLength_ends": question(b, t, 2),
        "ends19": question(edges[tips(t)], t),
        "joined": question(concat(d), joined(t)),
        "joined19": question(concat(a), joined(t)),
    }


def report(results):
    return {
        k: dict(
            n=len(out),
            unique=sum(v == 1 for v, ok in out),
            right=out.count([1, True]),
            contains=sum(ok for _, ok in out),
            empty=sum(v == 0 for v, _ in out),
            median=statistics.median(v for v, ok in out),
        )
        for k in results[0]
        for out in [[s[k] for s in results]]
    }


def lookup(cache, simple, external, source, forecasts, other, proof):
    q = quran(simple, "simple")
    assert sha256(Path(forecasts).read_bytes()).hexdigest() == LOCK
    frozen = json.loads(Path(forecasts).read_bytes())
    nums = decimal(source)
    assert json.loads(json.dumps(calls(q, nums))) == frozen
    rows = list(table(external))
    assert [(i, x) for i, x, _ in rows] == nums
    targets = [(i, x, conjunctions(normalize(t))) for i, x, t in rows]
    base = printlist(cache)
    known = {joined(t).removeprefix("و") for ls in [base, ALT, PLATES] for t in ls.values()}
    expose = {row["row"] for row in frozen if row["exposed"]}
    duplicates = {i for i, _, t in targets if joined(t).removeprefix("و") in known}
    clean = [i for i, x, t in targets if i not in expose | duplicates]
    book = {
        k: [(i, val(joined(t)), t) for i, t in ls.items()]
        for k, ls in [("PI", base), ("alternative_readings", {**base, **ALT})]
    }
    keys = {n for row in [targets, *book.values()] for i, n, t in row}
    keys |= {n + 1 for i, n in nums}
    d = dictionary(q, keys)
    bank = unrelated(other, q)
    alt = dictionary(bank, keys)
    qend = edge_index(q)
    aend = edge_index(bank)
    results = {}
    for label, corpus, dk, end, off in [
        ("all", targets, d, qend, 0),
        ("subset", [t for t in targets if t[0] in clean], d, qend, 0),
        ("next_number", targets, d, qend, 1),
        ("other_book", targets, alt, aend, 0),
        *[(s, ts, d, qend, 0) for s, ts in book.items()],
    ]:
        assert len(corpus) > 0
        r = [score_one(dk, end, x + off, t) for i, x, t in corpus]
        results[label] = dict(
            summary=report(r),
            records=[
                dict(row=i, number=x + off, length=len(joined(t)), value=val(joined(t)), tests=c)
                for (i, x, t), c in zip(corpus, r)
            ],
        )
        if proof:
            for (i, x, t), c in zip(corpus, r):
                z = small(dk[x + off], 19)
                if label in ("all", "PI", "alternative_readings"):
                    print(
                        label,
                        i,
                        x,
                        val(joined(t)),
                        len(joined(t)),
                        t,
                        "|",
                        c["a19"],
                        c["a19_first"],
                        c["a19_ends"],
                        list(z) if len(z) == 1 else "",
                        [w for w in z if tips(w) == tips(t)][:3],
                        file=proof,
                    )
    return dict(
        locked=LOCK,
        other=ANIMAL,
        nwords=sum(map(len, q.values())),
        n19=sum(map(len, qend.values())),
        other19=sum(map(len, aend.values())),
        known=sorted(duplicates),
        excluded=sorted(expose),
        subset=clean,
        results=results,
    )


if __name__ == "__main__":
    proof = open(sys.argv[8], "w", encoding="utf8") if len(sys.argv) > 8 else None
    write(lookup(*sys.argv[1:7], proof), sys.argv[7])
    if proof:
        proof.close()

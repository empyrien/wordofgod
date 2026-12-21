"""Predict short original-language continuations before looking at their ends."""

from collections import Counter, defaultdict
from math import comb
import sys

from sources import save, table
from voice import all_works

KNOWN = set(
    "BH00011 BH00019 BH00031 BH00051 BH00074 BH00631 BH01287 BH01319 BH02974 BH06623 BH06624".split()
)
SUFFIXES = ("", "ه", "ها", "هم", "هن", "هما", "ك", "كم", "كما", "كن", "نا", "ني")
NOMINAL = ("", "ه", "ها", "هم", "هن", "هما", "ك", "كم", "كما", "كن", "نا", "ي")


# No context-dependent relabeling of ambiguous verb or noun forms.
# kind/label/suffix is a lexical parse, not a grammatical assertion.
def classes():
    for kind, stems, suf in (
        ("perfect", ("خلق", "رزق", "امات", "احيا"), SUFFIXES),
        ("imperfect", ("يخلق", "يرزق", "يميت", "يحيي"), SUFFIXES),
        ("noun", ("خالق", "رازق", "مميت", "محيي"), NOMINAL),
        ("noun_al", ("الخالق", "الرازق", "المميت", "المحيي"), ("",)),
        ("imperfect_short", ("يخلق", "يرزق", "يميت", "يحي"), SUFFIXES),
        ("noun_short", ("خالق", "رازق", "مميت", "محي"), NOMINAL),
        ("noun_al_short", ("الخالق", "الرازق", "المميت", "المحي"), ("",)),
    ):
        for s in suf:
            yield kind, s, tuple(t + s for t in stems)


def vocabulary():
    d = defaultdict(list)
    for kind, s, terms in classes():
        for code, t in zip("1234", terms):
            for join in ("", "و", "ف"):
                d[join + t].append((kind, s, terms, code))
    return dict(d)


VOCAB = vocabulary()
SEP = ("و", "ف", "ثم")


def advance(w, i):
    """Next token, with a joined or detached conjunction, or none."""
    j = i + 1
    if j == len(w):
        return None
    if w[j] in SEP:
        return (j + 1, w[j], w[j + 1]) if j + 1 < len(w) else None
    if w[j].startswith(("و", "ف")) and len(w[j]) > 1:
        return j, w[j][0], w[j][1:]
    return j, "-", w[j]


def matches(w):
    for i, t in enumerate(w):
        if t not in VOCAB:
            continue
        nxt = advance(w, i)
        if nxt is None:
            continue
        j, join, b = nxt
        for kind, s, terms, c in VOCAB[t]:
            if b not in terms:
                continue
            d = str(terms.index(b) + 1)
            pair = c + d
            if pair not in ("12", "34", "43"):
                continue
            yield kind, s, terms, i, j, join, pair


def continuations(w, terms, j):
    nexts = []
    for _ in range(2):
        n = advance(w, j)
        if not n:
            break
        j, join, b = n
        nexts.append((j, join, b, str(terms.index(b) + 1) if b in terms else "X"))
    return nexts


def tail(a, b, c, d):
    # Pr(>=a successes in the first group | fixed row and column margins).
    return sum(
        comb(a + c, x) * comb(b + d, a + b - x) for x in range(a, min(a + b, a + c) + 1)
    ) / comb(a + b + c + d, a + b)


def score(rows):
    # 34 means death then life. Vote at most once per work and class.
    # Work with both orders counts once as mixed and is disclosed separately.
    eligible = [
        r for r in rows if r[0].startswith("BH") and r[0] not in KNOWN and not r[1].endswith("short")
    ]
    by = defaultdict(set)
    for r in eligible:
        k, kind, s, p, join, order, surface, _ = r
        by[kind.removesuffix("_al"), k].add(order)
    bins = defaultdict(Counter)
    for (kind, k), labels in by.items():
        bins[kind][",".join(sorted(labels))] += 1
    m = [bins["perfect"]["34"], bins["perfect"]["43"], bins["noun"]["34"], bins["noun"]["43"]]
    return dict(
        work_votes=bins,
        distinct_expressions=len({r[6] for r in eligible}),
        table=m,
        reference_tail=tail(*m) if min(sum(m[:2]), sum(m[2:])) else None,
    )


def main(collection, extra, simple, early):
    prefix, pairs, full = [], [], []
    for x in all_works(collection, extra, simple, early):
        w = x.w
        for kind, s, terms, i, j, join, order in matches(w):
            if order != "12":
                pairs.append(
                    (
                        x.key,
                        kind,
                        s,
                        x.refs((i, j)),
                        join,
                        order,
                        " ".join([terms[int(order[0]) - 1], join, terms[int(order[1]) - 1]]),
                        int(x.key in KNOWN),
                    )
                )
                continue
            nexts = continuations(w, terms, j)
            expected = "43" if kind.startswith("noun") else "34"
            actual = "".join(r[-1] for r in nexts)
            exact = int(actual == expected)
            rival = int(actual == expected[::-1])
            heads = " ".join(terms[:2])
            cont = " ".join(terms[int(n) - 1] for n in expected)
            js = " ".join([join] + [r[1] for r in nexts])
            prefix.append(
                (
                    x.key,
                    kind,
                    s,
                    x.refs((i, j)),
                    heads,
                    cont,
                    actual,
                    js,
                    exact,
                    rival,
                    int(x.key in KNOWN),
                )
            )
        # Full lexical grids, including different first two and final
        # inflections, recorded separately from predictions at exact prefixes.
        from acts import FORM, VERB
        from directions import frames

        if x.author == "ET":
            for label, vocab in (("names", FORM), ("verbs", VERB)):
                seq = [(i, vocab[t]) for i, t in enumerate(w) if t in vocab]
                for order, ps in frames(seq, 4, 80):
                    if len(set(order)) == 4:
                        full.append((x.key, label, order, x.refs(ps), " ".join(w[i] for i in ps)))
    table("syntax.csv", "id class suffix positions connector order expression exposed", pairs)
    table(
        "beginnings.csv",
        "id class suffix positions opening predicted actual connectors exact reverse exposed",
        prefix,
    )
    table("historical-actions.csv", "id type order positions words", full)
    save(
        "syntax.json",
        dict(
            all=score(pairs),
            connected=score([r for r in pairs if r[4] != "-"]),
            by_connector={k: score([r for r in pairs if r[4] == k]) for k in (*SEP, "-")},
        ),
    )
    print(len(prefix), len(pairs), len(full))


if __name__ == "__main__":
    main(*sys.argv[1:])

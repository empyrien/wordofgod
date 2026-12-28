"""All 1-5 instruction prefixes for the separate five-span selections.

Count windows in the same paragraph only. Read all survey material from saved
indices, never from a reader's explanation. A rearrangement is a different
FULL order. Distinct full orders can have the same short prefix.
"""

import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from edits import orbit, pairs
from patterns import codes, paragraphs, words
from sample_texts import table, write


def search(stream, wanted):
    totals = Counter()
    counts = {k: Counter() for k in range(1, 6)}
    sites = []
    for pin, fam, j, offset, seq, a in stream:
        buf = bytes(a)
        assert len(buf) == len(seq)
        for k, tab in counts.items():
            n = max(0, len(buf) - k + 1)
            totals[k] += n
            for i in range(n):
                part = buf[i : i + k]
                if 0 in part:
                    continue
                tab[part] += 1
                if k == 5 and part in wanted:
                    sites.append((wanted[part], pin, fam, j, i + 1, offset + i + 1))
    return totals, counts, sites


def summarize(spec, compare, hist):
    other = [bytes(codes(x)) for x in orbit(spec) if x != spec]
    a = bytes(codes(spec))
    alt = bytes(codes(compare))
    assert (not other and not compare) or alt in other
    for k, counts in hist.items():
        match = counts[a[:k]]
        sample = counts[alt[:k]] if alt else ""
        n = len(other)
        # Preserve the multiplicity of full orders for the predeclared mean.
        covered = sum(v[:k] in counts for v in other)
        distinct = {v[:k] for v in other}
        yield [k, match, sample, n, covered, len(distinct), sum(x in counts for x in distinct)]


def run(raw, out):
    choices = table(out, "five-choices")
    wants = {
        bytes(codes(pairs(r[field]))): r[field]
        for r in choices
        for field in ("edit", "comparison")
        if r[field]
    }
    totals, hist, sites = search(paragraphs(raw, words(raw)), wants)
    write(out, "five-sources", "pattern pin family paragraph in_paragraph first", sorted(sites))
    detail = []
    group = defaultdict(list)
    for r in choices:
        for item in summarize(pairs(r["edit"]), pairs(r["comparison"]), hist):
            detail.append([r["target"], r["item"], *item])
            group[item[0]].append(item)
    write(
        out,
        "five-prefixes",
        "target item k edit_hits other_hits alternatives covered different_prefixes different_covered",
        detail,
    )
    scope = []
    for k, counts in hist.items():
        comparisons = group[k]
        a = sum(row[1] > 0 for row in comparisons)
        b = sum(row[2] > 0 for row in comparisons if row[3])
        other = [Fraction(row[4], row[3]) for row in comparisons if row[3]]
        mean = float(sum(other) / len(other)) if other else ""
        scope.append(
            [
                k,
                totals[k],
                sum(counts.values()),
                len(counts),
                54**k,
                len(comparisons),
                a,
                len(other),
                b,
                mean,
                sum(row[3] for row in comparisons),
                sum(row[4] for row in comparisons),
            ]
        )
        print(k, len(counts), "/", 54**k, "distinct", a, "vs", b, "mean", mean)
    write(
        out,
        "five-census",
        "k windows usable distinct possible edits hits compared other_hits mean_other orders orders_hit",
        scope,
    )
    assert len(sites) == sum(hist[5][x] for x in wants)
    assert totals[3] == sum(int(r["windows"]) for r in table(out, "source-census"))
    for r in table(out, "measures"):
        assert hist[3][bytes(codes(pairs(r["pattern"])))] == int(r["hits"])


def choose(out):
    from blind import results
    from extend import select

    counts = {r["item"]: r["edit_hits"] for r in table(out, "five-prefixes") if r["k"] == "5"}
    choices = table(out, "five-choices")
    for r in choices:
        r["hits"] = counts[r["item"]]
    select(
        out,
        results(out, "five"),
        table(out, "five-targets"),
        table(out, "five-sources"),
        choices,
        "five-",
    )


def extend(raw, out, private):
    from extend import follow

    follow(raw, out, private, words(raw), table(out, "five-targets"), "five-", "deep")


if __name__ == "__main__":
    if sys.argv[1] == "select":
        choose(Path(sys.argv[2]))
    elif sys.argv[1] == "extend":
        extend(*map(Path, sys.argv[2:5]))
    else:
        run(*map(Path, sys.argv[1:3]))

"""Can the next block of nineteen still be read? Keep the common factor exploratory."""

from collections import Counter
from math import gcd
from pathlib import Path
import sys
from blind import pack, nums, shuffled, string
from residue import cuts
from sample_texts import table, write, source_map, vocab


def eligible(amounts, divisor):
    assert divisor % 19 == 0
    return [(a, b, v) for a, b, v in cuts(amounts) if v % divisor == 0]


def decisions(values, divisor):
    rows = []
    for i in range(0, len(values) - 18, 19):
        block = values[i : i + 19]
        if min(block) <= 0:
            return rows, "unknown", []
        options = eligible(block, 19 if i < 38 else divisor)
        if len(options) != 1:
            return rows, ("multiple" if options else "none"), options
        rows.append(options[0])
    return rows, "end", []


def represent(rows):
    return string(x for a, b, v in rows for x in (a + 1, b, v))


def run(raw, out, private):
    _, amounts = vocab(raw)
    sites = table(out, "residue-groups")
    src = source_map(raw, {r["pin"] for r in sites})
    targets = {(r["pin"], r["first"]): r["item"] for r in table(out, "residue-sample")}
    record = []
    more = []
    demo = []
    for r in sites:
        p = r["pin"]
        stop = int(r["paragraph"])
        item = targets.get((p, r["first"]), "")
        a = int(r["first"]) - 1
        ends, stream, _ = src[p]
        v = [amounts[i] for i in stream[a : ends[stop - 1]]]
        initial = nums(r["cuts"])
        g = gcd(initial[2], initial[5])
        assert g >= 19 and g % 19 == 0
        for name, d in (("fixed", 19), ("factor", g)):
            seq, reason, options = decisions(v, d)
            if name == "fixed":
                assert represent(seq[:3]) == r["cuts"]
            old = int(len(seq) >= 3)
            new = int(len(seq) >= 4)
            record.append(
                [
                    p,
                    stop,
                    a + 1,
                    item,
                    name,
                    g,
                    d,
                    len(v) // 19,
                    old,
                    new,
                    len(seq),
                    represent(seq),
                    reason,
                    represent(options),
                ]
            )
            if item != "ar1":
                continue
            for j in (3, 4):
                if len(v) < 19 * j:
                    continue
                block = v[19 * (j - 1) : 19 * j]
                if min(block) > 0:
                    candidate = eligible(block, d)
                    demo.append([name, d, j, len(candidate), represent(candidate)])
            if not new:
                continue
            for arm, shift in (("main", 0), ("minus", -1), ("plus", 1)):
                selected = []
                for pos, (left, right, _) in enumerate(seq):
                    selected.extend(
                        a + 19 * pos + i + 1
                        for i in range(19)
                        if not left + shift <= i < right + shift
                    )
                more.append((p, name, arm, p, tuple(selected)))
                if arm == "main":
                    base = len(selected) - sum(19 + y - z for y, z, _ in seq[3:])
                    assert base == 49
                    altered = tuple(selected[:base]) + shuffled(selected[base:], name)
                    more.extend(
                        [
                            (p, name, "random", p, altered),
                            (p, name, "prose", p, tuple(range(a + 1, a + 1 + len(selected)))),
                        ]
                    )
    write(
        out,
        "birdsong-sites",
        "pin paragraph first item rule gcd divisor available third fourth length decisions stop alternatives",
        record,
    )
    write(out, "birdsong-next", "rule divisor block count possibilities", demo)
    for row in demo:
        print(row)
    survey = []
    for name in ("fixed", "factor"):
        for group in ("all", "higher", "exact209"):
            pool = [
                r
                for r in record
                if r[4] == name
                and (
                    group == "all"
                    or (group == "higher" and r[5] > 19)
                    or (group == "exact209" and r[5] == 209)
                )
            ]
            ready = [r for r in pool if r[7] >= 4]
            four = [r for r in ready if r[9]]
            survey.append(
                [
                    name,
                    group,
                    len(pool),
                    sum(r[8] for r in pool),
                    len(ready),
                    sum(r[8] for r in ready),
                    len(four),
                    len({tuple(r[:2]) for r in four}),
                    sum(r[10] >= 5 for r in four),
                    max((r[10] for r in pool), default=0),
                ]
            )
    write(
        out,
        "birdsong-counts",
        "rule subset n third space4 third_space4 fourth paragraphs fifth longest",
        survey,
    )
    print(survey, Counter(r[12] for r in record))
    if more:
        pack(raw, out, private, "beyond", more, 5, src)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))

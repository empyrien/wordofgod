"""Distinguish the printed extension from the fixed paragraph experiment."""

import sys
from collections import Counter
from math import gcd
from pathlib import Path

from audit_positions import ALPHABET
from blind import pack, shuffled, string
from birdsong import eligible, represent
from residue import cuts
from sample_texts import source_map, table, tag, vocab, write

PINIT = 1690
BRL = "28460be24d18421770ab01697d490c2cdda213f15de70f38e5b0e4bed3ff25bf"
OOL = "bcf6805c4e68b57fd898489d9806f8f10579b5c31b51fdab516269957590dcca"


def ocean(text):
    words = list(text)
    assert words[20] == "لتجتذب"
    words[20] = "لتنجذب"
    words.insert(73, "انت")
    for i in [68, 61, 55, 49, 47, 31, 6]:
        assert words[i - 1] == "و"
        words[i - 1 : i + 1] = ["و" + words[i]]
    return words


def forms(out, t):
    report = []
    alt = ocean(t)
    for name, words, alphabet, h in [
        ("library", t, ALPHABET, BRL),
        ("ocean", alt, ALPHABET, OOL),
        ("seat", t, {**ALPHABET, "ئ": 1}, BRL),
    ]:
        assert tag(" ".join(words[:95])) == h
        vals = [sum(alphabet[c] for c in w) for w in words[:95]]
        for j in range(5):
            for d in [19, 209]:
                options = eligible(vals[j * 19 : (j + 1) * 19], d)
                report.append([name, h, j + 1, d, len(options), represent(options)])
    write(out, "fourth-pages", "name digest block divisor options cuts", report)


def census(out, src, abjad):
    detail = []
    scope = Counter()
    for r in table(out, "residue-groups"):
        p = r["pin"]
        i = int(r["first"]) - 1
        ends, seq, _ = src[p]
        levels = ["discovery" if p == "BH00084" and i == PINIT else "elsewhere"]
        if p != "BH00084":
            levels.append("other_work")
        for method, stop in [("paragraph", ends[int(r["paragraph"]) - 1]), ("record", len(seq))]:
            if stop < i + 76:
                continue
            values = [abjad[x] for x in seq[i : i + 76]]
            if min(values) < 1:
                continue
            blocks = [cuts(values[b : b + 19]) for b in range(0, 76, 19)]
            assert all(len(b) == 1 for b in blocks[:3])
            a, b, c = (q[0][2] for q in blocks[:3])
            unit = gcd(a, b)
            one = len(blocks[3]) == 1
            d = blocks[3][0][2] if one else 0
            flags = [
                one,
                one and d % unit == 0,
                one and c % unit == d % unit == 0,
                one and unit > 19 and c % unit == d % unit == 0,
                one and all(v % 209 == 0 for v in [a, b, c, d]),
                one and a + b + c == 19 * unit and d % unit == 0,
                one and a + b + c == 19 * unit and d % unit == 0 and unit > 19,
                one and (a, b, c, d) == tuple(k * unit for k in (7, 4, 8, 9)),
            ]
            row = [
                method,
                p,
                r["paragraph"],
                i + 1,
                unit,
                a,
                b,
                c,
                len(blocks[3]),
                represent(blocks[3]),
            ]
            ratio = string(n // unit for n in (a, b, c, d)) if flags[2] else ""
            detail.append(row + [ratio, *map(int, flags)])
            for level in levels:
                scope[method, level, 0] += 1
                for idx, value in enumerate(flags, 1):
                    scope[method, level, idx] += int(value)
    fields = "unique fourth_divisible last_two higher multiples209 nineteen higher19 exact_ratio"
    write(
        out,
        "fourth-sites",
        "scope pin paragraph first unit a b c choices fourth ratios " + fields,
        detail,
    )
    totals = [
        [mode, key, *[scope[mode, key, i] for i in range(9)]]
        for mode in ("paragraph", "record")
        for key in ("discovery", "elsewhere", "other_work")
    ]
    write(out, "fourth-counts", "scope set eligible " + fields, totals)
    for r in totals:
        print(r)


def retained(active, earlier=0, last=0):
    intervals = [(6, 7), (26, 26), (45, 49), (64, 66)]
    skipped = {
        k + (last if i == 3 else earlier)
        for i, (a, b) in enumerate(intervals)
        if i in active
        for k in range(a, b + 1)
    }
    return tuple(i for i in range(1, 77) if i not in skipped)


def run(raw, out, private):
    src = source_map(raw, {r["pin"] for r in table(out, "residue-groups")})
    terms, v = vocab(raw)
    forms(out, [terms[w] for w in src["BH00084"][1][PINIT : PINIT + 110]])
    census(out, src, v)
    seq = retained(range(4))
    assert len(seq) == 65
    rows = []
    lost = []
    for r in table(out, "residue-sample"):
        item = r["item"]
        if item[0] != "a":
            continue
        p = r["pin"]
        off = int(r["first"]) - 1
        if off + 76 > len(src[p][1]):
            lost.append([item, p, len(src[p][1]) - off])
            continue
        arms = {
            "main": seq,
            "first3": retained(range(3)),
            "last": retained([3]),
            "full": tuple(range(1, 77)),
            "random": shuffled(seq, item + "/four"),
            "prose": tuple(range(1, 66)),
        }
        for d, x in [(-1, "minus"), (1, "plus")]:
            arms[x] = retained(range(4), d, d)
            arms[x + "end"] = retained(range(4), 0, d)
        for name, pos in arms.items():
            rows.append((item, item, name, p, tuple(off + i for i in pos)))
    write(out, "fourth-shortfalls", "item pin available", lost)
    pack(raw, out, private, "fourth", rows, 6, src)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))

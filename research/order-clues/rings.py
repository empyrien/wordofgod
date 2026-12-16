"""Distinguish the printed name line, printed digits, and reconstructed decimal ranks."""

from collections import Counter
from itertools import combinations, product, chain
from pathlib import Path
import json, re, sys
from stage import normalize, paragraphs, records
from positions import val
from partners import alpha


def digits(n):
    return sum(map(int, str(n)))


def block(a):
    return dict(
        cells=len(a),
        total=sum(a),
        digits=digits(sum(a)),
        by_cell=sum(map(digits, a)),
        carry_loss=(sum(map(digits, a)) - digits(sum(a))) // 9,
        zeroes=sum(str(v).count("0") for v in a),
    )


def parts(a):
    return sorted(sum(sub) for i in range(1, len(a) + 1) for sub in combinations(a, i))


def table():
    big = parts([1, 10, 100, 1000])[1:]
    small = parts([1, 10, 100])[1:]
    return [[val(c) for c in alpha], big] + [[d * x for x in small] for d in range(2, 10)]


def slices(a):
    fit = {"size": [], "target28": [], "both": [], "all_prefixes": []}
    for i, j in combinations(range(len(a) + 1), 2):
        t = block(a[i:j])
        item = [i + 1, j, t["total"], t["digits"], t["by_cell"]]
        n = t["digits"]
        if n == j - i:
            fit["size"].append(item)
        if n == 28:
            fit["target28"].append(item)
        if n == j - i == 28:
            fit["both"].append(item)
        if not i:
            fit["all_prefixes"].append(item)
    return fit


def align(names, nums, ideal):
    # normalized unvocalized words. Characters are not supplied for missing cells.
    v = [val(w) for w in names]
    assert len(names) == len(nums) == len(ideal) and min(v) > 0
    return dict(
        terms=names,
        values=v,
        written=nums,
        constructed=ideal,
        value_matches_written=[i for i, (a, b) in enumerate(zip(v, nums), 1) if a == b],
        value_matches_ideal=[i for i, (a, b) in enumerate(zip(v, ideal), 1) if a == b],
        written_matches_ideal=[i for i, (a, b) in enumerate(zip(nums, ideal), 1) if a == b],
        name_sum=block(v),
        written_sum=block(nums),
    )


def read_lines(f, t):
    raw = next(raw for k, _, raw in records(f, "BB") if k == "BB00047")
    row = paragraphs(raw)[22]
    a = normalize(row).split()
    one = a[a.index("هاد") : a.index("ظاهر") + 1]
    two = a[a.index("ودود") : a.index("كبير") + 1]
    z = [int(n) for n in re.findall(r"\d+", row)]
    assert len(z) == 22 and z[0] == 9
    # the isolated . before 1 is punctuation, the separate opening figures
    # have no secure alignment with the first 28 places
    return [align(one, z[2:16], t[1]), align(two, z[16:], t[2])]


def edit_test(all_cells, goal):
    diff = sum(all_cells) - goal
    c = Counter(all_cells)

    def pairs(seq):
        return sorted([u, v, c[u] * (c[v] - int(u == v))] for u, v in seq)

    # Replace one cell by another. Also count the more permissive case of
    # omitting and copying one cell at any other address (the same totals).
    de = [i for i, k in enumerate(all_cells, 1) if k == diff]
    duplicate = pairs((x, x - diff) for x in c if x - diff in c)
    # A single mistaken decimal digit, a digit missing/added, a digit moved
    # anywhere in the number, shifting a whole value by a power of 10.
    edits = Counter()
    hits = []
    for x in sorted(c):
        s = str(x)
        variants = {
            "change": {
                int(s[:i] + d + s[i + 1 :])
                for i in range(len(s))
                for d in "0123456789"
                if d != s[i]
            },
            "delete": {int(s[:i] + s[i + 1 :] or "0") for i in range(len(s))},
            "insert": {int(s[:i] + d + s[i:]) for i in range(len(s) + 1) for d in "0123456789"},
            "move": set(),
            "shift": {x * 10**n for n in range(1, 5)}
            | {x // 10**n for n in range(1, 5) if x % 10**n == 0},
            "place": set(),
        }
        for i, d in enumerate(s):
            shorter = s[:i] + s[i + 1 :]
            variants["move"].update(int(shorter[:j] + d + shorter[j:]) for j in range(len(s)))
            old = int(d) * 10 ** (len(s) - 1 - i)
            variants["place"].update(x - old + int(d) * 10**n for n in range(5))
        for typ, a in variants.items():
            edits[typ] += len(a - {x}) * c[x]
            if x - diff in a:
                hits.append([x, x - diff, typ, c[x]])
    # If a cell is absent, then another error duplicates a cell. For sums
    # this produces *exactly* the same differences as replacement above.
    context = [val(w) for w in "هو علي علي هو".split()]
    products = sorted(
        [i + 1, j + 1, context[i] * context[j]] for i, j in combinations(range(len(context)), 2)
    )
    return dict(
        difference=diff,
        deletion_positions=de,
        copy_instead=duplicate,
        copy_instead_ordered_count=len(all_cells) * (len(all_cells) - 1),
        omission_and_duplication=duplicate,
        edit_counts=edits,
        digit_hits=hits,
        word_pair_products=products,
        product_fits=[a for a in products if a[-1] == diff],
    )


def partition():
    p = [1, 10, 100, 1000]
    splits = []
    for i in range(1, 4):
        for a in combinations(p, i):
            b = [u for u in p if u not in a]
            if 1 not in a:
                continue
            splits.append(
                dict(blocks=[a, b], values=sorted([sum(a), sum(b)]), sizes=sorted([i, 4 - i]))
            )
    assert len(splits) == 7

    def score(phrase):
        w = [val(k) for k in phrase.split()]
        cuts = [sorted([sum(w[:i]), sum(w[i:])]) for i in range(1, len(w))]
        return dict(
            phrase=phrase,
            values=w,
            total=sum(w),
            cuts=cuts,
            fit=[s["values"] for s in splits if s["values"] in cuts],
        )

    return dict(
        unordered=splits,
        readings=list(map(score, ["هو علي", "علي هو", "باب ظاهر هو علي", "علي ظاهر هو باب"])),
        comparisons=list(map(score, ["علي رضا", "هو ظر", "باب ظاهر", "الف"])),
    )


def study(folder):
    t = table()
    cells = list(chain.from_iterable(t))
    assert len(cells) == 90 and len(t) == 10
    annotated = read_lines(folder, t)
    # As a sensitivity check, change the second and third rings separately
    # and together using each of the two literal readings.
    perturbed = []
    for l, r in product(["constructed", "values", "written"], repeat=2):
        a = t[0] + annotated[0][l] + annotated[1][r] + list(chain.from_iterable(t[3:]))
        perturbed.append(dict(second=l, third=r, summary=block(a)))
    # Compare all prefixes among the cells as well as the first ring.
    return dict(
        letters=alpha,
        rows=[dict(values=a, **block(a)) for a in t],
        totals=block(cells),
        unique=block(sorted(set(cells))),
        repeat=sorted(k for k, v in Counter(cells).items() if v > 1),
        sums_as_units=block([sum(a) for a in t]),
        slices=slices(t[0]),
        boundaries=[
            [i, sum(cells[:i]), digits(sum(cells[:i]))]
            for i in range(1, 91)
            if i in (27, 28, 89, 90) or sum(cells[:i]) in (33164, 30164)
        ],
        names=annotated,
        sensitivity=perturbed,
        targets={v: dict(digits=digits(v), **edit_test(cells, v)) for v in (33164, 30164)},
        words={
            s: dict(n=val(s), **block(list(map(val, s))))
            for s in "نقطة نقطه نقطت بهي قدوس مستغفر ف ظهور باب ظاهر علي هو ظر".split()
        },
        partition=partition(),
    )


if __name__ == "__main__":
    result = study(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf8"
    )

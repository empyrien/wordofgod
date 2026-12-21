"""Read the initial letters and measure the competing next-verse readings."""

from collections import Counter
from functools import lru_cache
from itertools import pairwise
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE.parent / d)
    for d in ("the-four-birds", "quotation-windows", "friday-counts")
]
from ends import c  # noqa: E402
from windows import quran  # noqa: E402
from counts import VAL  # noqa: E402

CHS = (
    2,
    3,
    7,
    10,
    11,
    12,
    13,
    14,
    15,
    19,
    20,
    26,
    27,
    28,
    29,
    30,
    31,
    32,
    36,
    38,
    40,
    41,
    42,
    43,
    44,
    45,
    46,
    50,
    68,
)
LETTERS = dict(VAL, پ=2, چ=3, ژ=7, گ=20)
TARGET = {"كهيعص": "حمعسق", "حمعسق": "كهيعص"}
SUFFIX = ("كه", "هك", "حم", "مح")


def save(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf8",
    )


@lru_cache(maxsize=180000)
def value(w):
    try:
        return sum(LETTERS[x] for x in w)
    except KeyError:
        return None


def total(a, b):
    if min(len(a), len(b)) < 2:
        return None
    x, y = value(a[:-1]), value(b[:-1])
    return x + y if x is not None and y is not None else None


def check(a, b):
    if len(a) < 2 or len(b) < 2:
        return None
    return a[-1] + b[-1], total(a, b)


def chapters(q):
    forms = {n: q[n, 1][0] for n in CHS}
    assert q[42, 1] == ["حم"] and q[42, 2] == ["عسق"]
    forms[42] += q[42, 2][0]
    assert len(forms) == 29 and len(set(forms.values())) == 14
    return forms


def after(q, n):
    first = 1 if len(q[n, 1]) > 1 else (3 if n == 42 else 2)
    v = q[n, first][int(first == 1) :]
    reach = [(first, i, w) for i, w in enumerate(v, int(first == 1) + 1)]
    k = first
    while len(reach) < 19 and (n, k + 1) in q:
        k += 1
        reach.extend((k, i, w) for i, w in enumerate(q[n, k], 1))
    return first, v, reach


def variants(forms):
    lookup = {}
    for s in sorted(set(forms.values())):
        if len(s) > 1:
            for mode in ("length", "any"):
                choices = sorted(
                    {
                        t
                        for t in forms.values()
                        if t != s and (mode == "any" or len(s) == len(t))
                    }
                )
                lookup[s, mode] = choices
    return lookup


def screen(q):
    forms = chapters(q)
    target = variants(forms)
    sites = []
    tests = []
    for n, start in forms.items():
        ref, words, reach = after(q, n)
        others = target.get((start, "length"), [])
        sites.append(
            dict(
                chapter=n,
                opening=start,
                number=value(start),
                verse=ref,
                ordinary=" ".join(words),
                endings=start[:2] if len(start) >= 2 else "",
                choices=" ".join(others),
                totals=" ".join(str(value(t)) for t in others),
            )
        )
        if len(start) == 1:
            continue
        for j, ((r, i, a), (u, k, b)) in enumerate(pairwise(reach), 1):
            if r != u or min(len(a), len(b)) < 2 or (r != ref and j + 1 > 19):
                continue
            ends, v = check(a, b)
            assert v is not None
            choices = target[start, "any"]
            different = [w for w in choices if value(w) == v]
            expected = [w for w in others if w in different]
            tests.append(
                dict(
                    chapter=n,
                    opening=start,
                    verse=r,
                    word=i,
                    position=j,
                    first=int(r == ref),
                    within19=int(j + 1 <= 19),
                    pair=a + " " + b,
                    ends=ends,
                    suffix=int(ends == start[:2]),
                    number=v,
                    same_length=" ".join(expected),
                    any_length=" ".join(different),
                    hit=int(ends == start[:2] and bool(expected)),
                    relaxed=int(ends == start[:2] and bool(different)),
                )
            )
    return sites, tests


def controls(q):
    rows = []
    kinds = Counter()
    distinct = Counter()
    for (n, u), words in q.items():
        for i, (a, b) in enumerate(pairwise(words), 1):
            result = check(a, b)
            if result is None:
                continue
            ends, v = result
            assert v is not None
            kinds["pairs"] += 1
            distinct[a, b] += 1
            if ends in SUFFIX or v in (278, 195):
                rows.append(
                    dict(
                        chapter=n,
                        verse=u,
                        word=i,
                        pair=a + " " + b,
                        ends=ends,
                        number=v,
                    )
                )

    def tally(counter):
        stats = Counter()
        for (a, b), freq in counter.items():
            ends, v = check(a, b)
            stats["eligible"] += freq
            if v in (278, 195):
                stats[str(v)] += freq
            for s in SUFFIX:
                if s == ends:
                    stats[s] += freq
                    if v in (278, 195):
                        stats[s + "_" + str(v)] += freq
        return stats

    all_counts = tally(distinct)
    assert all_counts["eligible"] == kinds["pairs"]
    distinct_counts = tally({key: 1 for key in distinct})
    return rows, dict(occurrences=all_counts, distinct=distinct_counts)


def movable(q):
    counts = []
    # Move each complete signature to every chapter's first ordinary verse.
    for start, other in TARGET.items():
        ends = start[:2]
        for n in range(1, 115):
            if n in CHS:
                verse, words, _ = after(q, n)
            else:
                verse, words = 1, q[n, 1]
            eligible = [(x, y) for x, y in pairwise(words) if min(len(x), len(y)) >= 2]
            hits = [
                x + " " + y for x, y in eligible if check(x, y) == (ends, value(other))
            ]
            counts.append(
                dict(
                    start=start,
                    target=other,
                    chapter=n,
                    verse=verse,
                    eligible=len(eligible),
                    suffix=sum(x[-1] + y[-1] == ends for x, y in eligible),
                    number=sum(total(x, y) == value(other) for x, y in eligible),
                    both=len(hits),
                    pair=" | ".join(hits),
                )
            )
    return counts


def main(path, out):
    q = quran(path)
    sites, tests = screen(q)
    pairs, summary = controls(q)
    margin = movable(q)
    overview = []
    for part in ("first", "within19"):
        for selection, chosen in (
            ("all", CHS),
            ("other", [n for n in CHS if n not in (19, 42)]),
        ):
            s = [r for r in tests if r[part] and r["chapter"] in chosen]
            overview.append(
                dict(
                    window=part,
                    group=selection,
                    sources=sum(
                        r["chapter"] in chosen and r["choices"] != "" for r in sites
                    ),
                    with_pairs=len({r["chapter"] for r in s}),
                    eligible=len(s),
                    suffix=sum(r["suffix"] for r in s),
                    same_total=sum(bool(r["same_length"]) for r in s),
                    any_total=sum(bool(r["any_length"]) for r in s),
                    both=sum(r["hit"] for r in s),
                    relaxed=sum(r["relaxed"] for r in s),
                )
            )
    out.mkdir(exist_ok=True, parents=True)
    for filename, d in (
        ("openings", sites),
        ("tests", tests),
        ("verse-control", pairs),
        ("first-verses", margin),
        ("counts", overview),
    ):
        c.write(out / (filename + ".csv"), d)
    save(out / "verse-counts.json", summary)
    print(*overview, sep="\n")
    print(summary)
    return sites, tests, pairs, margin


if __name__ == "__main__":
    main(Path(sys.argv[1]), HERE)

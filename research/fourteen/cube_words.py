"""Look up all four-word state sequences without crossing paragraphs. See cube-plan.md."""

from collections import defaultdict, Counter
import csv
from itertools import permutations
import json
from pathlib import Path
import sys
from counts import abjad, normalize, paragraphs, records, SNAPSHOT, VALUES
from cube import CAP, HEADS, predicted

OMIT = "BB00005 BB00016 BB00047 BB00067 BB00011 BH00020".split()
PERMS = list(permutations(HEADS))


def rows(axes):
    for d in range(1, 10):
        terms = [
            sum(x for i, x in enumerate(axes) if (v >> i) & 1) * d for v in range(1, 16)
        ]
        yield tuple(n for n in terms if n <= CAP)


def index():
    index = defaultdict(list)
    states = set()
    for p, axes in enumerate(PERMS):
        values = set()
        for d, row in enumerate(rows(axes), 1):
            if p == 0:
                assert list(row) == predicted(d)
            values.update(row)
            for i in range(len(row) - 1):
                index[row[i], row[i + 1]].append((p, d, i, row[i:]))
        assert len(values) == 75
        if p == 0:
            states = values
        else:
            assert states == values
    return states, index


def starts(nums, idx):
    for pos, pair in enumerate(zip(nums, nums[1:])):
        for p, d, i, tail in idx.get(pair, ()):
            width = 2
            while (
                width < len(tail)
                and pos + width < len(nums)
                and nums[pos + width] == tail[width]
            ):
                width += 1
            yield p, d, i, pos, width


def synthetic(idx):
    # Construct each label from actual valued characters, independently.
    for p, axes in enumerate(PERMS):
        for d, row in enumerate(rows(axes), 1):

            def spell(n):
                s = ""
                for ch, value in reversed(list(VALUES.items())):
                    s += ch * (n // value)
                    n %= value
                return s

            sample = [abjad(spell(v)) for v in row]
            assert sample == list(row)
            twice = sample + [None] + sample
            hits = [
                (q, j, i, loc, w)
                for q, j, i, loc, w in starts(twice, idx)
                if q == p and w >= 4
            ]
            assert hits == [
                (p, d, i, i + base, len(row) - i)
                for base in (0, len(row) + 1)
                for i in range(len(row) - 3)
            ]


def scan(folder):
    states, idx = index()
    synthetic(idx)
    with (
        Path(__file__).resolve().parent.parent / "text-families" / "components.csv"
    ).open(encoding="utf8") as f:
        names = {r["pin"]: r["main"] for r in csv.DictReader(f)}

    def family(pin):
        return names.get(pin, pin)

    leave = set(map(family, OMIT))
    out = {}
    for auth in ["BB", "BH"]:
        units = set()
        used = []
        excluded = []
        counts = Counter()
        results = [
            dict(axes=list(axes), two=0, three=0, four=0, longest=0, locations=[])
            for axes in PERMS
        ]
        for k, _, raw in records(folder, auth):
            f = family(k)
            if f in leave:
                excluded.append(k)
                continue
            any_words = False
            for n, para in enumerate(paragraphs(raw), 1):
                words = normalize(para).split()
                if not words:
                    continue
                any_words = True
                counts["paragraphs"] += 1
                counts["words"] += len(words)
                counts["windows"] += max(0, len(words) - 3)
                nums = list(map(abjad, words))
                counts["unvalued"] += nums.count(None)
                counts["in_table"] += sum(z in states for z in nums)
                for p, d, i, pos, width in starts(nums, idx):
                    r = results[p]
                    r["two"] += 1
                    r["longest"] = max(r["longest"], width)
                    if width >= 3:
                        r["three"] += 1
                    if width >= 4:
                        r["four"] += 1
                        r["locations"].append([k, n, pos + 1, d, i + 1, width])
            if any_words:
                units.add(f)
                used.append(k)
        for r in results:
            r["families"] = sorted({family(z[0]) for z in r["locations"]})
            if counts["in_table"]:
                r["longest"] = max(1, r["longest"])
        out[auth] = dict(
            records=len(used),
            families=len(units),
            excluded=sorted(excluded),
            counts=counts,
            orders=results,
            at_least=sum(
                len(z["families"]) >= len(results[0]["families"]) for z in results
            ),
        )
    return dict(commit=SNAPSHOT["commit"], authors=out)


if __name__ == "__main__":
    print(json.dumps(scan(Path(sys.argv[1])), indent=2, ensure_ascii=False))

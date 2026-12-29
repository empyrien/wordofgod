"""Two physical questions. How much fits the references? Which exact names occur?
python3 -B name_indices.py RAW OLDER OUT PRIVATE
"""

import csv
import re
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

from four_given import books
from numeral_advice import write
from precedence import tag


def ranges(raw, o):
    pattern = r"CMB_F20\.(\d{3})([rv])(\d+)-(\d{3})([rv])(\d+)"

    def line(leaf, side, n):
        return (2 * int(leaf) - 2 + (side == "v")) * 19 + int(n)

    ix = []
    for r in csv.reader((raw / "catalog.csv").open()):
        if not r or not r[0].startswith("BB"):
            continue
        for m in re.finditer(pattern, r[6]):
            a = m.groups()
            s = line(*a[:3])
            e = line(*a[3:])
            ix.append((s, e, m[0], r[0], r[2], e - s + 1))
    ix.sort()
    sizes = Counter()
    for r in csv.reader((raw / "forms.tsv").open(), delimiter="\t"):
        if not r or not r[0].startswith("BB"):
            continue
        sizes[r[0]] += len(r) - 2
        if r[0] == "BB00183":
            sizes["first" if int(r[1]) < 8 else "next"] += len(r) - 2
    rows = []
    last = None
    for s, e, locator, p, est, n in ix:
        rows.append(
            [
                p,
                locator,
                est,
                sizes[p],
                s,
                e,
                n,
                "" if not last else s - last - 1,
                f"{sizes[p] / n:.2f}",
                sizes["first"] if p == "BB00183" else "",
                sizes["next"] if p == "BB00183" else "",
            ]
        )
        last = e
    assert len(rows) == 40
    write(
        o,
        "before-f20",
        "id reference estimate words start end lines gap words_per_line first_part second_part",
        rows,
    )


A = {"علي", "عليا", "عليي", "عليان", "علياً"}
M = {"محمد", "محمدا", "محمدي"}
N = {"نبيل", "نبيلا", "نبيلي"}


def person(x):
    for t, key in [(A, "A"), (M, "M"), (N, "N")]:
        if x in t or (x[:1] in {"و", "ف", "ب", "ل"} and x[1:] in t):
            return key
    return ""


def run(raw, older, o, d):
    for folder in o, d:
        folder.mkdir(exist_ok=True, parents=True)
    ranges(raw, o)
    data = []
    private = []
    counts = Counter()
    for p, f, l, w, ref in books(raw, older):
        if p[:2] not in ["BH", "BB", "AB"]:
            continue
        positions = {r: [i for i, x in enumerate(w) if r in tag(x)] for r in ("P", "H")}
        both = int(all(positions.values()))
        for i, x in enumerate(w[:-1]):
            if x not in {"قبل", "بعد"} or i == 0:
                continue
            a = person(w[i - 1])
            b = person(w[i + 1])
            if a + b not in ("AM", "MA", "AN", "NA", "MN", "NM"):
                continue
            # Keep apparent علي (also the Arabic preposition) and reverse readings alike.
            direction = a + b if x == "قبل" else b + a
            dist = [min([abs(j - i) for j in positions[q]], default=0) for q in ("P", "H")]
            close = int(both and max(dist) <= 120)
            t = " ".join(w[max(0, i - 15) : i + 16])
            data.append(
                [
                    p,
                    f,
                    l,
                    ref(i),
                    i + 1,
                    a + x + b,
                    direction,
                    both,
                    *dist,
                    close,
                    sha256(t.encode()).hexdigest(),
                ]
            )
            if both:
                private.append([p, ref(i), i + 1, direction, close, t])
            counts[p[:2], direction, 0] += 1
            counts[p[:2], direction, 1] += both
            counts[p[:2], direction, 2] += close
    write(
        o,
        "before-names",
        "work family lang para marker_at surface order both nearest_P nearest_H near sha256",
        data,
    )
    write(
        o,
        "before-name-counts",
        "panel order all both near",
        [
            [g, z, *[counts[g, z, j] for j in range(3)]]
            for g in ["BH", "BB", "AB"]
            for z in ["AM", "AN", "MA", "NA", "MN", "NM"]
        ],
    )
    write(d, "before-names-context", "work para marker_at order near words", private)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

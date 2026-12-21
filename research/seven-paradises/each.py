"""What is distributed over the eight? Keep the two word lists separate."""

from collections import Counter
from pathlib import Path
import sys
import csv
from writing import HERE, classify, forms, loc, save, corpus

NAMES = [
    ("احدية", "احديه"),
    ("توحيد",),
    ("معاني", "معني"),
    ("ابواب", "باب", "بابين", "بابان"),
    ("امام", "ائمة", "ائمه"),
    ("اركان", "ركن"),
    ("نقباء", "نقبا", "نقيب"),
    ("نجباء", "نجيب"),
]
NAMED = {w: i for i, terms in enumerate(NAMES) for w in forms(*terms)}
TERMS = tuple(map(str, range(1, 8)))


def distributives(w, g):
    for i, j in g["chain"]:
        if (i and w[i - 1] in ("لكل", "ولكل", "فلكل")) or (
            i >= 2 and w[i - 1] == "كل" and w[i - 2] in ("في", "وفي", "ففي")
        ):
            yield i


def ordered(stages):
    n = 1
    for _, t in stages:
        if t == str(n):
            n += 1
    return n == 8


def near(w, at, g):
    for i in distributives(w, g):
        p = at[i][0]
        neighbors = sorted({at[j][0] for j, _ in g["eight"] if abs(at[j][0] - p) <= 1})
        if not neighbors:
            continue
        ranks = sorted((j, t) for t in TERMS for j, _ in g[t] if abs(at[j][0] - p) <= 1)
        single = any(
            ordered([r for r in ranks if at[r[0]][0] == pn]) for pn in (p - 1, p, p + 1)
        )
        pair = any(
            ordered([r for r in ranks if start <= at[r[0]][0] <= start + 1])
            and any(start <= q <= start + 1 for q in neighbors)
            for start in (p - 1, p)
        )
        yield dict(
            location=loc(at, i),
            phrase=" ".join(w[max(0, i - 2) : i + 5]),
            eight_paragraphs=" ".join(map(str, neighbors)),
            stages=" ".join(t for j, t in ranks),
            forms=" | ".join(f"{loc(at, j)}={w[j]}" for j, _ in ranks),
            in_one_paragraph=int(single),
            in_pair_with_eight=int(pair),
            in_widest_window=int(ordered(ranks)),
        )


def compute(base, school, out):
    anchors = []
    names = []
    raw = Counter()
    counts = Counter()
    for k, w, at in corpus(base, school):
        g = classify(w)
        # Extend the stage dictionary to قضا, as written at BB00021 ¶73.
        alt = forms("قضا")
        g["4"] = sorted(g["4"] + [(j, j) for j, v in enumerate(w) if v in alt])
        raw[k[:2]] += sum(1 for _ in distributives(w, g))
        counts[k[:2]] += len(g["eight_chain"])
        for r in near(w, at, g):
            anchors.append(dict(pin=k, **r))
        if k == "BB00318":
            for i, (p, t) in enumerate(at):
                if 8 <= p <= 17 and w[i] in NAMED:
                    names.append(
                        dict(
                            pin=k,
                            location=loc(at, i),
                            word=w[i],
                            order=NAMED[w[i]],
                            form=NAMES[NAMED[w[i]]][0],
                            context=" ".join(w[i - 4 : i + 5]),
                        )
                    )
    for name, rows in (("each", anchors), ("recognition", names)):
        with (out / (name + ".csv")).open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(
                sorted(
                    rows,
                    key=lambda r: (r["pin"], tuple(map(int, r["location"].split(".")))),
                )
            )
    data = dict(
        near=len(anchors),
        one=sum(r["in_one_paragraph"] for r in anchors),
        pair=sum(r["in_pair_with_eight"] for r in anchors),
        widest=sum(r["in_widest_window"] for r in anchors),
        distributive=raw,
        chains=counts,
        recognition=[r["order"] for r in names],
    )
    save(out / "each.json", data)
    return data


if __name__ == "__main__":
    print(compute(*(Path(a) for a in sys.argv[1:]), HERE))

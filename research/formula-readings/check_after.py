"""Additional independent calculation for after_unity.py from the vocabulary and raw index.
python3 -B research/formula-readings/check_after.py RAW
Use ABC for petition, profession and trust, matching SHT in the primary study.
"""

import collections
import csv
import itertools
import re
import sys
from pathlib import Path

src = Path(sys.argv[1])
idx = {int(r[0]): r[2] for r in csv.reader(open(src / "forms-index.tsv"), delimiter="\t")}
meta = {r["pin"]: r for r in csv.DictReader(open(src / "records.csv"))}
titles = {r["PIN"]: r["Title"] for r in csv.DictReader(open(src / "catalog.csv"))}
anchors = ["حسبياللهوكفي", "سمعاللهلمندعا", "وراءاللهمنتهي", "وانهبريممنتبرا"]
trans = str.maketrans(
    {
        "ة": "ه",
        "ى": "ي",
        "ك": "ك",
        "ک": "ك",
        "ی": "ي",
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ؤ": "و",
        "ئ": "ي",
        "ء": "",
    }
)


def norm(s):
    return re.sub(r"[\u064b-\u065f\u0670\u0640]", "", s).translate(trans)


idx = {k: norm(t) for k, t in idx.items()}
A = {"اصنع", "واصنع", "فاصنع"}
C = {"توكلت", "وتوكلت", "فتوكلت", "متوكلا", "ومتوكلا", "فمتوكلا"}
Aplus = A | {
    "واصنعوا",
    "اصنعوا",
    "فاصنعوا",
    "اصنعي",
    "واصنعي",
    "فاصنعي",
    "اصنعه",
    "فاصنعه",
    "واصنعه",
}
Bcompact = ["لاحولولاقوهالا" + tail for tail in ("بك", "بالله")]


# Match the space-free reference only when it begins and ends at whole token boundaries.
def compact_hits(words, targets):
    s = "".join(words)
    starts = {}
    ends = {}
    pos = 0
    for j, w in enumerate(words, 1):
        starts[pos] = j
        pos += len(w)
        ends[pos] = j
    hits = []
    for t in targets:
        for m in re.finditer(re.escape(t), s):
            if m.start() in starts and m.end() in ends:
                hits.append((starts[m.start()], ends[m.end()]))
    return sorted(set(hits))


counts = collections.defaultdict(collections.Counter)
candidates = []
anchors_out = []
expanded = []
control = []
for line in open(src / "records.tsv"):
    row = line.split()
    pin = row[0]
    n = int(meta[pin]["words"])
    if not n:
        continue
    w = [idx[int(x)] for x in row[-n:]]
    panel = pin[:2]
    B = compact_hits(w, [pre + t for pre in ("", "و", "ف") for t in Bcompact])
    a = [(j, j) for j, t in enumerate(w, 1) if t in A]
    c = [(j, j) for j, t in enumerate(w, 1) if t in C]
    bundles = {"A": a, "B": B, "C": c}
    for label, x in bundles.items():
        if x:
            counts[panel][label] += 1
    for labels in itertools.permutations("ABC", 2):
        hits = [(x, y) for x in bundles[labels[0]] for y in bundles[labels[1]] if x[1] < y[0]]
        if hits:
            counts[panel]["".join(labels)] += 1
    for labels in itertools.permutations("ABC"):
        hits = [
            (x, y, z)
            for x in bundles[labels[0]]
            for y in bundles[labels[1]]
            for z in bundles[labels[2]]
            if x[1] < y[0] and y[1] < z[0]
        ]
        if hits:
            order = "".join(labels)
            counts[panel][order] += 1
            for x, y, z in hits:
                candidates.append(
                    (order, pin, x, y, z, z[0] - x[0] + 1, z[1] - x[0] + 1, titles.get(pin, ""))
                )
    if B:
        aa = compact_hits(w, sorted(Aplus))
        cc = compact_hits(
            w,
            sorted(
                C
                | {
                    v + y
                    for v in (
                        "توكلت",
                        "متوكلا",
                        "متوكل",
                        "توكلنا",
                        "فتوكلنا",
                        "وتوكلنا",
                        "فتوكلت",
                        "وتوكلت",
                    )
                    for y in ("عليك", "عليالله", "بالله", "به")
                }
                | {"متوكل", "ومتوكل", "فمتوكل", "توكلنا", "وتوكلنا", "فتوكلنا"}
            ),
        )
        for x, y, z in itertools.product(aa, B, cc):
            if x[1] < y[0] and y[1] < z[0] and z[1] - x[0] + 1 <= 300:
                expanded.append((pin, x, y, z, z[1] - x[0] + 1))
        if "prayer" in titles.get(pin, "").lower() or "du'a" in titles.get(pin, "").lower():
            for y, z in itertools.product(B, c):
                if y[1] < z[0] and z[1] - y[0] + 1 <= 150:
                    control.append((pin, y, z, z[1] - y[0] + 1))

    if pin.startswith(("BB", "BH")):
        h = [
            compact_hits(
                w,
                [
                    prefix + norm(v)
                    for prefix in ("", "و", "ف")
                    for v in ([t, t.replace("دعا", "دعي")] if "دعا" in t else [t])
                ],
            )
            for t in anchors
        ]
        if any(h):
            anchors_out.append((pin, h))


def shortest(order=None, other=True):
    return min(
        (q[6], q[1])
        for q in candidates
        if (not other or q[1] != "BB00041") and (order is None or q[0] == order)
    )


assert shortest(other=False) == (104, "BB00041")
assert shortest() == (351, "BB00046")
assert shortest("ABC") == (556, "BB00011")
assert {a[0] for a in expanded} == {"BB00041"}
assert {a[0] for a in anchors_out} == {"BB00041"}
assert not any(sum(map(bool, x[1])) > 1 for x in anchors_out)
print("Works with each element or combination", dict(counts))
print("Three shortest distinct spans", sorted(set((a[6], a[1], a[0]) for a in candidates))[:3])
print("Other narrow changes in the 300-word window", expanded)
print("BC within 150 in titles containing prayer or du'a", control)
print("Fifth invocation places", anchors_out)

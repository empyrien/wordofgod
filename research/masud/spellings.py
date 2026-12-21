"""Independent reading of individual glyphs. No project text or number tables."""

from collections import Counter
import csv
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
import sys
from unicodedata import normalize, category

DIGITS = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
TABLE = dict(zip(DIGITS, [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
TABLE.update({"ٱ": 1, "أ": 1, "إ": 1, "آ": 1, "ؤ": 6, "ئ": 10, "ء": 1, "ى": 10, "ة": 5})
SCHEMES = (
    "base",
    "fold",
    "seats_one",
    "omit_hamza",
    "ta_400",
    "ta_as_ha",
    "miniature",
    "dagger",
    "double",
)


def word(raw, mode):
    kept = []
    for x in normalize("NFC", raw):
        if mode == "double" and x == "ّ" and kept:
            kept.append(kept[-1])
        elif mode == "miniature" and x in "ۥۦ":
            kept.append({"ۥ": "و", "ۦ": "ي"}[x])
        elif mode == "dagger" and x == "ٰ":
            kept.append("ا")
        elif x not in "ـۥۦ" and category(x).startswith("L"):
            kept.append(x)
    w = "".join(kept)
    if mode == "ta_as_ha":
        return w.replace("ة", "ه")
    if mode == "fold":
        return w.translate(str.maketrans("أإآٱى", "ااااي"))
    return w


def counts(verses, mode):
    values = TABLE.copy()
    if mode == "seats_one":
        values.update(ئ=1, ؤ=1)
    if mode == "omit_hamza":
        values.update(ئ=0, ؤ=0, ء=0)
    if mode == "ta_400":
        values.update(ة=400)

    def score(t):
        return sum(values[ch] for ch in t)

    count = Counter()
    loc = []
    vs = {}
    for ref, raw in verses.items():
        v = [s for x in raw.split() if (s := word(x, mode))]
        vs[ref] = v
        for i, (a, b) in enumerate(pairwise(v), 1):
            if min(len(a), len(b)) < 2:
                continue
            count["pairs"] += 1
            e = a[-1] + b[-1] == "كه"
            n = score(a[:-1] + b[:-1]) == 278
            count["ends"] += e
            count["number"] += n
            if e and n:
                loc.append(f"{ref[0]}:{ref[1]}.{i}")
    mar = "".join(vs[19, 1] + vs[19, 2])
    q2 = vs[19, 2]
    return dict(
        mode=mode,
        pairs=count["pairs"],
        ends=count["ends"],
        number=count["number"],
        both=len(loc),
        where=" ".join(loc),
        length=len(mar),
        maryam=score(mar),
        root=score("".join(vs[42, 1])),
        stripped=score(q2[2][:-1] + q2[3][:-1]),
        last=score(q2[-1]),
    )


def main(qfile, out):
    raw = qfile.read_bytes()
    assert (
        sha256(raw).hexdigest()
        == "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
    )
    verses = {
        (s["id"], v["id"]): v["text"] for s in json.loads(raw) for v in s["verses"]
    }
    rows = [counts(verses, m) for m in SCHEMES]
    with (out / "spellings.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    assert rows[0]["where"] == "19:2.3"
    assert rows[0]["maryam"] == rows[0]["root"] ** 2
    assert rows[0]["ends"] == 93 and rows[0]["number"] == 55
    assert rows[0]["pairs"] == 71190
    assert rows[-1]["both"] == rows[-3]["both"] == 0
    return rows


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(__file__).resolve().parent)

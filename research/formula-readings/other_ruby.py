"""Check occurrence of the two ruby phrases and shorter forms.
python3 -B other_ruby.py RAW OLDER OUT PRIVATE
"""

import re
import sys
from functools import cache
from hashlib import sha256
from pathlib import Path

from four_given import PANELS, books
from numeral_advice import write
from qa.qapairs import key

NAMES = [
    "ruby",
    "ruby-red",
    "ruby-moving",
    "ruby-wet-red",
    "ruby-wet-moving",
    "wet-red",
    "wet-moving",
]


@cache
def ruby(x):
    y = key(x).translate(str.maketrans("ؤئ", "وي"))
    for k, r in [
        ("ruby", "ياقوت[هتي]?"),
        ("wet", "رطب[هت]?"),
        ("red", "حمرا[ءي]?"),
        ("moving", "متحرك[هت]?"),
        ("piece", "قطع[هت]?"),
    ]:
        if re.fullmatch(r"(?:[وف]?[بكل]?(?:ال|ل)?)" + r, y):
            return k
    return ""


def run(raw, older, o, d):
    for path in o, d:
        path.mkdir(parents=True, exist_ok=True)
    cases = []
    review = []
    for p, f, l, w, ref in books(raw, older):
        signals = [ruby(x) for x in w]
        for i, t in enumerate(signals):
            if t not in {"ruby", "wet"}:
                continue
            for step in range(3):
                j = i + step
                if j >= len(w) or ref(i) != ref(j):
                    continue
                lab = "-".join(signals[i : j + 1])
                if lab not in NAMES:
                    continue
                with_piece = int(i > 0 and ref(i - 1) == ref(i) and signals[i - 1] == "piece")
                bare = key(w[i])
                article = int("الياقوت" in bare) if t == "ruby" else int("الرطب" in bare)
                full = " ".join(w[max(0, i - 14) : j + 15])
                cases.append(
                    [
                        p,
                        f,
                        l,
                        ref(i),
                        i + 1,
                        lab,
                        with_piece,
                        article,
                        sha256(full.encode()).hexdigest(),
                    ]
                )
                review.append([p, ref(i), i + 1, lab, " ".join(w[i : j + 1]), full])
    counts = []
    for g in PANELS:
        for name in NAMES:
            hits = [r for r in cases if r[0][:2] == g and r[5] == name]
            counts.append(
                [
                    g,
                    name,
                    len(hits),
                    len(set(r[0] for r in hits)),
                    len(set(r[1] for r in hits)),
                    len(set((r[0], r[3]) for r in hits)),
                    sum(r[6] for r in hits),
                    sum(r[7] for r in hits),
                ]
            )
    write(o, "ruby-cases", "work family lang paragraph at group piece article sha256", cases)
    write(o, "ruby-counts", "panel group hits works families paragraphs piece article", counts)
    write(d, "ruby-context", "work paragraph at group phrase words", review)
    for p, num, tag in [
        ("BB00002", 648, "ruby-wet-moving"),
        ("BH00367", 16, "ruby-wet-red"),
        ("BB00002", 1284, "ruby-wet-red"),
        ("BH00006", 234, "ruby-wet-red"),
        ("BH00004", 438, "ruby-wet-red"),
    ]:
        assert any(r[0] == p and r[3] == num and r[5] == tag for r in cases), (p, num, tag)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

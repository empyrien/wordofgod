"""Locate the same graphemes in the prepared originals and comparison texts.
python3 -B same_form.py RAW OLDER OUT PRIVATE
"""

import re
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

from four_given import books, write


def run(r, older, o, d):
    o.mkdir(parents=True, exist_ok=True)
    d.mkdir(parents=True, exist_ok=True)
    allwords = Counter()
    items = []
    seen = []
    for p, f, l, w, at in books(r, older):
        for j, t in enumerate(w):
            if t == "دوم":
                allwords[p[:2], "bare"] += 1
            if t == "الثاني":
                allwords[p[:2], "other"] += 1
            if "الدوم" in t or t in ["للدوم", "فللدوم", "وللدوم"]:
                form = (
                    "definite"
                    if t == "الدوم"
                    else "affixed"
                    if re.fullmatch(r"[وف]?(?:[بك]?ال|لل)دوم", t)
                    else "part"
                )
                allwords[p[:2], form] += 1
                excerpt = " ".join(w[max(0, j - 12) : j + 13])
                items.append([p, f, l, at(j), j + 1, form, t, sha256(excerpt.encode()).hexdigest()])
                seen.append((p, at(j), form, excerpt))
    write(o, "given-dwm", "work family language paragraph position kind form excerpt_sha256", items)
    write(d, "dwm", "work paragraph kind context", seen)
    write(
        o,
        "given-dwm-counts",
        "group definite affixed part bare other",
        [
            [a] + [allwords[a, k] for k in "definite affixed part bare other".split()]
            for a in ("BB", "BH", "AB", "SA", "SK")
        ],
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

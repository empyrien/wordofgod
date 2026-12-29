"""Inventory of two cues before the counsel, including every false positive.
python3 -B prelude.py RAW OUT PRIVATE
"""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from two_lists import AUTHORS, alphabet, records, write


def main(raw, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    _, tok = alphabet(raw)
    hits = []
    examples = []
    stats = defaultdict(Counter)
    for p, f, l, b, x in records(raw, AUTHORS):

        def para(i):
            return bisect_right(b, i) + 1

        s = stats[p[:2]]
        s["works"] += 1
        w = [tok[y] for y in x]
        items = []
        hearts = [
            i for i, y in enumerate(w) if y == "جيدا" and w[i + 1 : i + 3] == ["حسنا", "منيرا"]
        ]
        for i, y in enumerate(w):
            if "جواهر" in y:
                s["jewels"] += 1
                for j in range(max(0, i - 10), min(len(w), i + 11)):
                    if "اخذ" in w[j] or "أخذ" in w[j] or "تأخذ" in w[j]:
                        items.append(("take", i, j))
            if "يكحرف" in y or "حرفا" in y or y == "حرف" and i and w[i - 1] == "يك":
                for j in range(max(0, i - 8), min(i + 9, len(w))):
                    if "القا" in w[j] or "القي" in w[j]:
                        items.append(("letter", i, j))
        for kind, i, j in items:
            a, z = sorted((i, j))
            h = next((k for k in hearts if z < k <= z + 65), None)
            hits.append(
                [
                    p,
                    f,
                    para(i),
                    para(j),
                    kind,
                    i + 1,
                    j + 1,
                    j - i,
                    h + 1 if h is not None else "",
                    h - z if h is not None else "",
                ]
            )
            examples.append([p, para(i), kind, i + 1, j + 1, " ".join(w[max(0, a - 12) : z + 13])])
            s[kind] += 1
            s[kind + "_next"] += h is not None
        s["hearts"] += len(hearts)
    fields = "works jewels hearts take take_next letter letter_next".split()
    write(
        out,
        "lists-prelude",
        "work family noun_para verb_para kind noun verb distance heart from_last",
        sorted(hits),
    )
    write(
        out,
        "lists-prelude-counts",
        "author " + " ".join(fields),
        [[p, *(stats[p][k] for k in fields)] for p in AUTHORS],
    )
    write(priv, "lists-prelude-text", "work para kind noun verb text", sorted(examples))
    assert {a[0] for a in hits if a[4] == "take" and a[-1]} == {"BH00386", "BH00394"}


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

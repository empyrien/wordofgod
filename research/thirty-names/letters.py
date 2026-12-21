"""Find passage-level discussion of alphabet size, lam-alif and hamza."""

from pathlib import Path
import sys
import re
from collections import Counter
from initials import HERE, c
from roster import corpus
from openings import save

COUNT = re.compile(
    r"(?:[وفكب]?)(?:ال)?(?:3[0]|ثلا?ث[يو]ن|سي|2[89]|(?:ثمان[يي]?[هةي]?|تسع[هة]?)(?:ة)? *(?:و *(?:ال)?عشر[يو]ن)|بيست *و *(?:هشت|نه))"
)
LETTER = re.compile(
    r"(?:[فوبلك]{0,2})(?:ال)?(?:حروف|احرف|حرف|الفبا|هجاء|هجا|معجم|ابجد|هجاي)[ايهت]*"
)
H = re.compile(r"(?:و|ف|ب|ل|وال|لل|بال|ال)?همز[هاةتي]*")
L = re.compile(r"(?:و|ف|ب|ل|وال|لل|بال|ال)?لام(?:ال)?(?:الف|[اي]ة)?")
A = re.compile(r"(?:و|ف|ب|ل|وال|لل|بال|ال)?الف[هاتيك]*")


def ranges(w):
    for i, t in enumerate(w):
        if COUNT.fullmatch(t):
            yield i, i, "count"
        elif t.startswith(
            ("ثما", "تسع", "بيست", "وثما", "وتسع", "وبيست", "الثما", "التسع")
        ):
            for h in range(i + 1, min(i + 5, len(w))):
                if COUNT.fullmatch(" ".join(w[i : h + 1])):
                    yield i, h, "count"
                    break
        if L.fullmatch(t):
            if t.endswith("الف"):
                yield i, i, "la"
            elif i + 1 < len(w) and A.fullmatch(w[i + 1]):
                yield i, i + 1, "la"
        if H.fullmatch(t):
            yield i, i, "hamza"


def mentions(base, school, out):
    rows = []
    for k, w, at in corpus(base, school):
        if k[:2] not in ("BB", "BH"):
            continue
        for a, b, term in ranges(w):
            x = max(0, a - 15)
            y = b + 16
            where = [i for i in range(x, min(y, len(w))) if LETTER.fullmatch(w[i])]
            if term == "count" and not where:
                continue
            if (
                term == "hamza"
                and not where
                and not any(L.fullmatch(t) for t in w[x:y])
            ):
                continue
            where.sort(key=lambda i: (abs(i - a), i))
            word = " ".join(w[a : b + 1])
            rows.append(
                dict(
                    pin=k,
                    p=at[a][0],
                    n=at[a][1],
                    cue=term,
                    text=word,
                    near=w[where[0]] if where else "",
                    distance=where[0] - a if where else "",
                )
            )
    rows.sort(key=lambda x: (x["pin"], x["p"], x["n"]))
    c.write(out / "letters.csv", rows)
    counts = Counter((r["pin"][:2], r["cue"]) for r in rows)
    save(out / "letters.json", {a + "-" + b: n for (a, b), n in counts.items()})
    return rows


if __name__ == "__main__":
    print(len(mentions(*map(Path, sys.argv[1:]), HERE)))

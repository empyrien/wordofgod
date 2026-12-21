"""Inventory noun-like neighbors of a pronominal expression in the Báb, before comparison."""

from collections import Counter
from pathlib import Path
from functools import lru_cache
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "when-four-hundred"))
import corpus as c  # noqa: E402

ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
STEM = re.compile("[" + ABC + "ءة]{3,10}")
FAMILY = {
    r["pin"]: r["main"] for r in c.read(HERE.parent / "text-families/components.csv")
}
SKIP = set("الذي التي الذين اللواتي اللاتي اللائي اللذان اللذين اللتان اللتين".split())
PREFIXES = tuple(p + s for p in ("", "و", "ف") for s in ("ال", "بال", "كال", "لل"))


@lru_cache(maxsize=160000)
def definite(w):
    for prefix in PREFIXES:
        if not w.startswith(prefix):
            continue
        a = w[len(prefix) :]
        if STEM.fullmatch(a) and "ال" + a not in SKIP:
            return a
    return ""


def marks(w):
    for i, x in enumerate(w[:-2]):
        if w[i + 1] in ("وهو", "وهي"):
            j = i + 2
        elif i + 3 < len(w) and w[i + 1] == "و" and w[i + 2] in ("هو", "هي"):
            j = i + 3
        else:
            continue
        a = definite(x)
        b = definite(w[j])
        if not a or not b or a == b or w[j] != "ال" + b:
            continue
        yield i, j, a, b


def inventory(base, auth="BB"):
    for pin, _, raw in c.inv.records(base, auth):
        if pin != FAMILY[pin]:
            continue
        for p, para in enumerate(c.inv.paragraphs(raw), 1):
            w = c.inv.normalize(para).split()
            if w:
                yield pin, p, w


def collect(base):
    roots = Counter()
    events = []
    for k, p, w in inventory(base):
        for item in w:
            if a := definite(item):
                roots[a] += 1
        for i, j, a, b in marks(w):
            events.append(
                dict(
                    pin=k,
                    p=p,
                    first=i + 1,
                    second=j + 1,
                    left=a,
                    right=b,
                    spelling=w[i],
                    pronoun=" ".join(w[i + 1 : j]),
                )
            )
    return sorted(events, key=lambda r: (r["pin"], r["p"], r["first"])), roots


def main(base, out):
    out.mkdir(exist_ok=True, parents=True)
    occurrences, roots = collect(base)
    c.write(out / "markers.csv", occurrences)
    print(
        len(occurrences),
        len({r["pin"] for r in occurrences}),
        len({(r["left"], r["right"]) for r in occurrences}),
        len(roots),
    )
    print(Counter(r["pin"] for r in occurrences).most_common(8))
    for k in ["left", "right"]:
        print(Counter(r[k] for r in occurrences).most_common(15))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

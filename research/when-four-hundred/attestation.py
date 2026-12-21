"""Search a continuous spelling as well as normalized tokens. Print no extended texts."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
import re
import sys

from corpus import (
    HERE,
    SEA,
    position,
    save,
    write,
    manifest,
    NEW,
    OLD,
    catalogue,
    inventory,
)

sys.path.insert(0, str(SEA))
from references import texts  # noqa: E402

EXPRESSIONS = {
    "people": "اهلالتبيان",
    "people_bare": "اهلتبيان",
    "world": "عالمالبيان",
    "kingdom": "ملكوتالبيان",
    "reverse_world": "عالمالتبيان",
    "reverse_kingdom": "ملكوتالتبيان",
    "invocation": "يااهلالتبيان",
    "invocation_elided": "ياهلالتبيان",
    "tibyan": "التبيان",
    "bay_invocation": "يااهلالبيان",
    "world_example": "قدتحركملكوتالبيان",
    "hearing": "سمعالمظلومندائك",
    "stanza": "انظروايااهلالتبيان",
}
FOUR = re.compile(r"(اربع[هة]?(?:ما[يءئ]?[هة]|م[يئ][هة]|م[ايئ]ات)|(?:چهار|چار)صد)")
MARK = re.compile(
    r"زياد|زائد|زايد|اضاف|يز[دي]|[تا]زد|نقص|اطرح|طرح|حذف|احذف|اضف|بيفزا|افز[او]|كمكن|كاست|ميفزاي|بردار|اسقاط|اسقط|تنقيص|انق[صض]|استثن"
)
TA = re.compile(r"التاء|حرفتا|تاءال|تاءخطاب|تاءبيان|تاءشمس")
WORDS = re.compile(r"عدد|اربعم|چ?هارصد|بالحساب|بحساب|ابجد|حرف|نقط|تاء|تبيان")
TERMS = [
    "اهلالتبيان",
    "اهلتبيان",
    "يااهلالبيان",
    "ياهلالبيان",
    "يااهلالتبيان",
    "ياهلالتبيان",
    "سمعالمظلومندائك",
    "اسمعنداءالمظلوم",
]


def with_extra(a):
    yield from texts(a.volumes, a.base, a.school, a.history)
    _, _, new, exclude = manifest()
    old, b = catalogue(a.base, OLD)
    later, c = catalogue(a.update, NEW)
    for k, ps in inventory(a.update, NEW, later, b | c, "BH", new):
        for n, w in ps.items():
            if (k, n) not in exclude:
                yield "added", k, n, w


def sample(stream):
    populations = defaultdict(Counter)
    matches = []
    for (label, k), batch in groupby(stream, key=lambda r: r[:2]):
        ps = [(n, w) for _, _, n, w in batch]
        words = [t for n, w in ps for t in w]
        s = "".join(words)
        pop = populations[label]
        pop["tokens"] += len(words)
        pop["works"] += 1
        pop["sections"] += len(ps)
        loc = []

        def note(code, i, j):
            if not loc:
                active = 0
                for n, w in ps:
                    for m, t in enumerate(w):
                        loc.append((active, n, m))
                        active += len(t)
            left = bisect_right(loc, i, key=lambda z: z[0]) - 1
            right = bisect_right(loc, j - 1, key=lambda z: z[0]) - 1
            a, n, u = loc[left]
            b, final, v = loc[right]
            matches.append(
                dict(
                    panel=label,
                    id=k,
                    kind=code,
                    first=position(n, u),
                    last=position(final, v),
                    aligned=int(a == i and b + len(words[right]) == j),
                    position=i + 1,
                    wording=" ".join(words[left : right + 1]),
                    vicinity=" ".join(words[max(0, left - 4) : right + 5])
                    if label in ("BB", "BH", "added")
                    else "",
                )
            )

        for code, expr in EXPRESSIONS.items():
            n = s.count(expr)
            pop[code] += n
            if n and (
                expr in TERMS
                or code
                in ("world_example", "stanza", "reverse_world", "reverse_kingdom")
            ):
                for m in re.finditer(expr, s):
                    note(code, *m.span())
        if label not in ("BB", "BH", "added", "BRL"):
            continue
        for name, pat in [("400", FOUR), ("ta", TA), ("tib", re.compile("تبيان"))]:
            for m in pat.finditer(s):
                p, q = m.span()
                pop["mentions." + name] += 1
                window = s[max(0, p - 128) : q + 128]
                found = MARK.search(window) is not None
                clue = WORDS.search(window) is not None
                if found:
                    pop["proximity." + name] += 1
                if label == "BB" or (name != "tib" and (found or name == "400")):
                    note(
                        name
                        + (".operation" if found else "")
                        + (".marker" if clue else ""),
                        p,
                        q,
                    )
    return sorted(
        matches, key=lambda row: (row["panel"], row["id"], row["position"], row["kind"])
    ), dict(populations)


def main():
    parser = argparse.ArgumentParser()
    for k in ("base", "update", "volumes", "school", "history"):
        parser.add_argument(k, type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    a = parser.parse_args()
    rows, scope = sample(with_extra(a))
    write(a.out / "attestations.csv", rows)
    save(a.out / "attestations.json", scope)
    for p, x in scope.items():
        print(p, x["tokens"], x["people"], x["people_bare"], x.get("mentions.400", 0))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions")
    main()

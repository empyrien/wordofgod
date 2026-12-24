"""Check, apart from scan.c, that the stretches in an output file stand at the places their rules select.

python3 -B check.py WORKDIR FILE

FILE must be in the real order (dev.tsv, real.tsv or control.tsv). The steps between places are compared with
the rule's own steps, computed here in Python. For paragraphs the place in the paragraph is compared.
"""

from collections import Counter
from bisect import bisect_right
from pathlib import Path
import sys

from analyse import rows
from texts import ABJAD, Texts

VALUE = dict(zip(ABJAD, [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
KEYS = {"bab": (2, 1, 2), "baha": (2, 5, 1, 1), "ali": (70, 30, 10), "muhammad": (40, 8, 40, 4), "vahid": (6, 1, 8, 4),
        "hayy": (8, 10), "qayyum": (100, 10, 6, 40), "allah": (1, 30, 30, 5), "huva": (5, 6), "husayn": (8, 60, 10, 50)}
WORDS = {"bab": "باب", "ali": "علي", "muhammad": "محمد", "vahid": "واحد", "hayy": "حي", "qayyum": "قيوم",
         "allah": "الله", "huva": "هو", "husayn": "حسين"}
CYCLES = {"steps 1 to 19 and again": tuple(range(1, 20)), "abjad values in order": tuple(VALUE.values())}
LAWS = {"steps 1,2,3": lambda i: i, "steps 1,3,5": lambda i: 2 * i - 1, "steps 1,4,9": lambda i: i * i,
        "steps 19,38,57": lambda i: 19 * i, "steps 9,18,27": lambda i: 9 * i}


def follows(rule, steps):
    if rule.startswith("every "):
        return all(s == int(rule.split()[-1]) for s in steps)
    cycle = KEYS.get(rule[4:]) if rule.startswith("key ") else CYCLES.get(rule)
    if cycle:
        n = len(cycle)
        return any(all(s == cycle[(p + i) % n] for i, s in enumerate(steps)) for p in range(n))
    law = LAWS.get(rule)
    return any(all(s == law(a + i) for i, s in enumerate(steps)) for a in range(1, 121)) if law else None


def main():
    assert all(KEYS[k] == tuple(VALUE[c] for c in w) for k, w in WORDS.items())
    work, texts = Path(sys.argv[1]), None
    texts, tally = Texts(work), Counter()
    for r in rows(work / sys.argv[2]):
        way = 1 if r["direction"] == "forward" else -1
        inside = texts.text_start[r["text"]] <= (r["places"][0] if r["group"] in ("W", "Pw", "Kw", "Gw")
                                                else bisect_right(texts.letter_start, r["places"][0]) - 1) < texts.text_start[r["text"] + 1]
        if r["group"][0] == "P":
            good = None
            if r["rule"].startswith("paragraph") and "diagonal" not in r["rule"]:
                n, end, good = int(r["rule"].split()[1]), "from the end" in r["rule"], True
                for p in r["places"]:
                    w = p if r["group"] == "Pw" else bisect_right(texts.letter_start, p) - 1
                    q = bisect_right(texts.para_start, w) - 1
                    a, b = texts.para_start[q], texts.para_start[q + 1]
                    if r["group"] == "Pl":
                        a, b = texts.letter_start[a], texts.letter_start[b]
                    good &= (b - p if end else p - a + 1) == n
        else:
            good = follows(r["rule"], [(b - a) * way for a, b in zip(r["places"], r["places"][1:])])
        tally[r["group"], "not checked" if good is None else "right" if good and inside else "WRONG"] += 1
    for k, v in sorted(tally.items()):
        print(*k, v)


if __name__ == "__main__":
    main()

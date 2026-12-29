"""Alternatives to one title, given a progressively longer prompt.
python3 -B research/formula-readings/kingdom_names.py RAW OUTPUT
"""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from kingdom import END, START
from numeral_advice import alphabet, records, write


def run(r, o):
    o.mkdir(exist_ok=True, parents=True)
    v, t = alphabet(r)
    sequence = []
    counts = defaultdict(list)
    for p, f, l, b, h in records(r, ("BB", "BH")):
        w = [t[i] for i in h]
        for j, x in enumerate(w[:-1]):
            if x != END[1]:
                continue
            i = j + 1
            y = w[i]
            six = len(y) == 6
            head = y.startswith("ال")
            last = y.endswith("ر")
            rhyme = y.endswith("ير")
            low = v[h[i]] > 0 and not any(c in y for c in "شتثخذضظغ")
            cases = [
                True,
                six,
                six and head,
                six and head and last,
                six and head and rhyme,
                six and head and low,
                six and head and last and low,
                six and head and rhyme and low,
            ]
            conditions = {
                "one": True,
                "to_one": j >= 1 and w[j - 1 : j + 1] == END[:2],
                "question": j >= 4 and w[j - 4 : j + 1] == START + END[:2],
            }
            for name, allow in conditions.items():
                if not allow:
                    continue
                for k, cond in enumerate(cases):
                    if cond:
                        for label in ["all"] + (
                            ["other"] if p not in ("BH01506", "BB00312") else []
                        ):
                            counts[p[:2], name, label, k].append((p, f, y))
            if conditions["to_one"]:
                sequence.append(
                    [
                        p,
                        f,
                        bisect_right(b, i) + 1,
                        i + 1,
                        y,
                        len(y),
                        int(conditions["question"]),
                        v[h[i]],
                        int(low),
                        int(last),
                        int(rhyme),
                    ]
                )
    summary = []
    kinds = []
    tests = "any six article ending_ra ending_yr at_most_ra ra_and_cap yr_and_cap".split()
    for panel in ("BB", "BH"):
        for name in ("one", "to_one", "question"):
            for label in ("all", "other"):
                for k, test in enumerate(tests):
                    s = counts[panel, name, label, k]
                    c = Counter(y for p, f, y in s)
                    summary.append(
                        [
                            panel,
                            name,
                            label,
                            test,
                            len(s),
                            len(set(f for p, f, y in s)),
                            len(c),
                            c["القدير"],
                            c["القهار"],
                        ]
                    )
                    if label == "all" and name == "to_one" and k == 0:
                        kinds.extend([panel, y, len(y), n] for y, n in sorted(c.items()))
    write(
        o,
        "kingdom-alternatives",
        "panel prompt sample restriction events families forms qadir qahhar",
        summary,
    )
    write(
        o,
        "kingdom-next",
        "work family paragraph word term letters after_question value no_higher_ra ends_ra ends_yr",
        sequence,
    )
    write(o, "kingdom-types", "panel term letters occurrences", kinds)
    for r in summary:
        if r[1] == "to_one" and r[2] == "all":
            print(*r)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

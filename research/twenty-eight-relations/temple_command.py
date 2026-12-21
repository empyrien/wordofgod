"""Does the close command pair occur inside a letter address? No bridges across the main pair."""

import csv
import gzip
from collections import Counter
from names import HERE, write, dump
from sources import inv
from itertools import chain
from pathlib import Path
import sys


def main(path):
    matches = []
    with gzip.open(HERE / "command-direct.csv.gz", "rt") as handle:
        for r in csv.DictReader(handle):
            if (
                r["panel"] not in {"BB", "BH", "Q"}
                or r["kind"] != "word"
                or r["same_p"] != "1"
                or abs(int(r["delta"])) > 40
            ):
                continue
            names = "".join(i for i in r["letters40"] if i in "كلمن")
            matches.append(
                tuple(
                    r[u]
                    for u in (
                        "panel",
                        "work",
                        "start",
                        "end",
                        "token",
                        "word",
                        "target",
                        "delta",
                        "following",
                    )
                )
                + (names, r["cues40"], r["nums40"])
            )
    write(
        "command-local.csv",
        "panel work start end command form output gap formula letters markers amounts",
        matches,
    )
    v = {}
    for key, _, raw in inv.records(Path(path)):
        if key != "BH00007":
            continue
        ps = [inv.normalize(p).split() for p in inv.paragraphs(raw)]
        groups = {
            s: ([i + 1 for i, p in enumerate(ps) if p[:3] == ["ان", "يا", s]])
            for s in ("هاء", "ياء", "كاف", "لام")
        }
        assert groups == {"هاء": [39], "ياء": [40], "كاف": [41], "لام": [48]}
        opts = {
            p + t
            for t in ("كن", "ملك", "فيكون", "نون", "ميم")
            for p in ("", "و", "ف", "ال", "وال", "فال")
        }

        def subset(a, b):
            w = list(chain.from_iterable(ps[a - 1 : b]))
            return dict(first=a, last=b, tokens=len(w), terms=Counter(t for t in w if t in opts))

        v = {
            "addresses": groups,
            "kaf": subset(41, 47),
            "lam": subset(48, 48),
            "after": subset(49, 49),
        }
    v["names"] = Counter(r[0] + " " + r[6] + " " + r[9] for r in matches if r[9])
    dump("command-temple.json", v)


if __name__ == "__main__":
    main(sys.argv[1])

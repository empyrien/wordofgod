"""Make the matched continuous-prose follow-up to the six-clause reading."""

import sys
from collections import Counter
from pathlib import Path

from audit import read
from strips import panels, source_map, tag


def main(raw, data, private):
    private.mkdir(exist_ok=True, parents=True)
    work = {r["work"]: r for r in read(data, "extra-key") if r["kind"] == "forward"}
    assert len(work) == 12
    src = source_map(raw, set(work))
    cards = []
    for p, r in work.items():
        x = [int(i) - 1 for i in r["positions"].split()]
        y = list(range(x[0], x[0] + len(x)))
        display = src[p][2]
        assert tag(" ".join(display[i] for i in x)) == r["sha256"]
        assert x != y
        for name, idx in [("forward", x), ("prose", y)]:
            cards.append((p, name, p, idx, [display[j] for j in idx]))
    panels(cards, "continuity", 6, private, data, rotate=True)
    checks = Counter(r["packet"] for r in read(data, "continuity-key"))
    assert sorted(checks.values()) == [4] * 6


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

"""Evaluate distinct, nominated four-block closures without choosing wording."""

import sys
from collections import defaultdict
from pathlib import Path

from blind import pack, nums, shuffled
from sample_texts import table
from residue import positions


def run(raw, out, private):
    stages = defaultdict(list)
    for row in table(out, "phase-chosen"):
        item = row["item"]
        p = row["pin"]
        i = int(row["first"]) - 1
        sizes = nums(row["cuts"])
        blocks = [(x - 1, y, s) for x, y, s in zip(sizes[::3], sizes[1::3], sizes[2::3])]
        assert len(blocks) == 4
        head = positions(blocks[:3], 0)
        keep = positions(blocks, 0)
        scram = shuffled(head, item) + shuffled(keep[len(head) :], item + "more")
        parts = {
            "main": keep,
            "random": scram,
            "prose": tuple(range(1, len(keep) + 1)),
            "minus": positions(blocks, -1),
            "plus": positions(blocks, 1),
        }
        for label, n in [("phaseshort", len(head)), ("phaselong", len(keep))]:
            for arm, values in parts.items():
                stages[label].append((p, item, arm, p, tuple(k + i for k in values[:n])))
    for label, rows in sorted(stages.items()):
        pack(raw, out, private, label, rows, 6)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))

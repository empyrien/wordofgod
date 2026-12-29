"""Read the paired and unpaired cases selected by nineteen.py, including the complementary text."""

from collections import defaultdict
from pathlib import Path
import sys

from blind import pack, shuffled
from choices import removal
from omissions import options
from residue import positions
from sample_texts import table, write, source_map


def run(raw, out, private):
    new = table(out, "nineteen-chosen")
    src = source_map(raw, {r["pin"] for r in new})
    trials = defaultdict(list)
    checks = []
    for r in new:
        item = r["item"]
        p = r["pin"]
        i = int(r["first"]) - 1
        segs = removal(r)
        cuts = [(a - 19 * j - 1, b - 19 * j, n) for j, (a, b, n) in enumerate(segs)]
        first = positions(cuts[:2], 0)
        full = positions(cuts, 0)
        alter = shuffled(first, item) + shuffled(full[len(first) :], item + "end")
        retain = {
            "main": full,
            "minus": positions(cuts, -1),
            "plus": positions(cuts, 1),
            "random": alter,
            "prose": tuple(range(1, len(full) + 1)),
        }
        for stage, n in [("unitshort", len(first)), ("unitlong", len(full))]:
            for arm, pos in retain.items():
                trials[stage].append((p, item, arm, p, tuple(k + i for k in pos[:n])))
        otherwise = options(r, item)
        for arm in ("main", "minus", "plus"):
            assert sorted(otherwise[arm] + tuple(k + i for k in retain[arm])) == list(
                range(i + 1, i + 58)
            )
        s = otherwise["main"][0]
        otherwise["prose"] = tuple(range(s, s + len(otherwise["main"])))
        for arm, pos in otherwise.items():
            trials["removed"].append((p, item, arm, p, pos))
        checks.append([item, p, len(first), len(full), len(otherwise["main"])])
    write(out, "unit-check", "item pin short long excised", checks)
    for stage, rows in sorted(trials.items()):
        pack(raw, out, private, stage, rows, 7, src)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))

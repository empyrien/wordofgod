"""Read 16-word judgments, keeping abbreviated cases separate."""

from collections import Counter, defaultdict
from pathlib import Path
import sys
import json
from traverse import digest, write
from crossing_grade import overlap


def main(out, raw=None):
    packet = json.loads((out / "traverse-extension.json").read_text())
    labels = packet["labels"]
    if raw:
        votes = defaultdict(dict)
        for i, target in enumerate(packet["hashes"]):
            assert digest((raw / f"held{i}.tsv").read_text()) == target
            for reader in ("flint", "birch"):
                for line in (raw / f"{reader}{i}.tsv").read_text().splitlines():
                    uid, kind, x, y, gloss = line.split("\t", 4)
                    assert labels[uid]["sheet"] == i and reader not in votes[uid]
                    votes[uid][reader] = [kind, int(x), int(y), gloss]
        write(votes, out / "traverse-extension-votes.json")
    votes = json.loads((out / "traverse-extension-votes.json").read_text())
    assert set(labels) == set(votes)
    counts = defaultdict(Counter)
    spans = {}
    for uid, c in labels.items():
        v = votes[uid]
        assert set(v) == {"flint", "birch"}
        width = len(c["loc"][1])
        for kind, x, y, gloss in v.values():
            assert (kind in ["P", "F"] and 1 <= x <= 8 < y <= width) or (
                kind in ["N", "L"] and x == y == 0
            ), (uid, kind, x, y, width)
        a, b = overlap(v)
        passed = 1 <= a <= 5 and b >= min(width, 12)
        group = "full" if width == 16 else "short"
        counts[group][c["role"]] += int(passed)
        spans[uid] = dict(
            n=c["n"], role=c["role"], length=width, bounds=[a, b], span=passed
        )
        if c["role"] == "linked" or (passed and c["role"] == "order"):
            print(
                c["n"],
                c["role"],
                uid,
                a,
                b,
                passed,
                v if passed or c["n"] in [5, 8, 9, 10] else "",
            )
    print(counts)
    write(dict(counts=counts, items=spans), out / "traverse-extension-grade.json")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)

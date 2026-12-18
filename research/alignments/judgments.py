"""Reconstruct the masked input to each reader and score their fixed word boundaries."""

from collections import defaultdict, Counter
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
import sys
from sentences import HERE, save
from materials import load


def spans(widths):
    assert all(type(x) is int and x >= 1 for x in widths) and sum(widths) == 30
    return set(pairwise(accumulate(widths, initial=0)))


def bridge(a, b):
    same = sorted(spans(a) & spans(b))
    runs = []
    for x, y in same:
        if runs and runs[-1][1] == x:
            runs[-1][1] = y
            runs[-1][2] += 1
        else:
            runs.append([x, y, 1])
    return next((run for run in runs if run[0] < 15 < run[1]), None)


def run(out):
    assert bridge([3] * 10, [3] * 10) == [0, 30, 10]
    assert bridge([3] * 10, [1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3]) == [3, 30, 9]
    assert not bridge([3] * 10, [3, 3, 3, 3, 6, 3, 3, 3, 3])
    packet = load(out / "unseen.json.gz")["packet"]
    raw = dict(
        line.split("\t")
        for line in (out / "blind-letters.tsv").read_text().splitlines()
    )
    assert raw.keys() == packet.keys()
    obs = load(HERE / "letter-divisions.json")
    readers = []
    for reader in obs.values():
        calls = reader["items"]
        assert set(calls) == set(raw)
        text = "".join(q + "\t" + raw[q] + "\n" for q in calls)
        assert sha256(text.encode()).hexdigest() == reader["sha256"]
        readers.append(calls)
    a, b = readers
    result = {}
    summary = defaultdict(Counter)
    for q, info in packet.items():
        assert (
            len(raw[q]) == 30 and sha256(raw[q].encode()).hexdigest() == info["sha256"]
        )
        assert a[q][0] in (0, 1) and b[q][0] in (0, 1)
        block = bridge(a[q][1], b[q][1])
        passed = bool(a[q][0] and b[q][0] and block and block[2] >= 4)
        lab = {row[2] for row in info["from"]}
        # A control can be chosen twice. Count the letters only once.
        if len(lab) > 1:
            assert lab == {"alternative", "same_letters"}
        tag = "alternative" if "alternative" in lab else next(iter(lab))
        which = {row[3] for row in info["from"]}
        assert len(which) == 1
        part = next(iter(which))
        result[q] = dict(group=tag, part=part, midpoint=block, accepted=passed)
        counts = summary[tag]
        counts["total"] += 1
        counts[part] += 1
        counts["first"] += a[q][0]
        counts["second"] += b[q][0]
        counts["both"] += int(passed)
    return dict(results=result, counts=summary)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    save(out / "divisions.json", run(out))

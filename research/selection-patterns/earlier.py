"""Apply the unchanged numerical convention to older, independently selected edits."""

import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

from blind import nums, string
from edits import expand, key
from patterns import words
from sample_texts import firsts, paras, records, table, write

ORIGINAL = Path(__file__).resolve().parent.parent / "number-readings" / "aqdas-review"


def segments(pos):
    assert pos and sorted(set(pos)) == list(pos)
    end = 0
    pairs = []
    for _, part in groupby(enumerate(pos), key=lambda pair: pair[1] - pair[0]):
        unit = [v for i, v in part]
        pairs.append((unit[0] - end - 1, len(unit)))
        end = unit[-1]
    assert expand(pairs) == pos
    return tuple(pairs)


def run(raw, out):
    trials = []
    requests = defaultdict(set)
    for r in table(ORIGINAL, "fifty-pairs"):
        pos = nums(r["positions"])
        steps = segments(pos)
        first = int(steps[0][0] == 0)
        large = int(any(x > 9 for x, _ in steps))
        trials.append((r["id"], r["arm"], steps, first, large))
        if not first and not large:
            requests[len(steps)].add(steps)
    assert len(trials) == 100
    measured = words(raw)
    first = firsts(raw, "BB")
    hits = defaultdict(list)
    for p, f, _, ends, w in records(raw, ("BB",)):
        if p not in first:
            continue
        for j, start, par in paras(ends, w):
            seq = tuple(measured[t] for t in par)
            for size, opts in requests.items():
                for k in range(len(seq) - size + 1):
                    unit = seq[k : k + size]
                    if unit in opts:
                        hits[unit].append((p, j, k + 1, seq[k + size : k + size + 6]))
    sizes = next(z for p, _, _, z, _ in records(raw, ("BH",)) if p == "BH00001")
    limit = sizes[3] - sizes[2]
    assert limit == 52
    summary = []
    further = []
    cases = Counter()
    for edit, arm, steps, zero, large in trials:
        summary.append(
            [edit, arm, key(steps), zero, large, int(not zero and not large), len(hits[steps])]
        )
        cases[arm, zero, large] += 1
        for p, j, k, more in hits[steps]:
            pos = []
            for i in range(len(more)):
                if min(more[i]) < 1:
                    break
                allpos = expand(steps + more[: i + 1])
                if allpos[-1] > limit:
                    break
                pos = allpos[len(expand(steps)) :]
            further.append([edit, arm, p, j, k, key(more), string(pos)])
    write(out, "earlier", "item arm pattern starts_at_one long_gap feasible hits", summary)
    write(out, "earlier-places", "item arm pin paragraph first extra kept", further)
    print(cases, len(further), "matches")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))

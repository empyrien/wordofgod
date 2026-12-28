"""Try the literal next three blocks on all eleven complementary readings."""

from pathlib import Path
from math import gcd
import sys

from blind import nums, results
from birdsong import eligible, represent
from nineteen import closure
from sample_texts import table, source_map, vocab, write


def next_group(values, u):
    selected = []
    prior = ""
    goal = ""
    for i in range(3):
        block = values[i * 19 : (i + 1) * 19]
        if len(block) < 19:
            return prior, selected, goal, "end", []
        if min(block) < 1:
            return prior, selected, goal, "unmeasured", []
        if i == 0:
            prior = represent(eligible(block, u)) or "-"
        choices = eligible(block, 19)
        if i == 2:
            goal = closure(selected[0][2], selected[1][2])
            if goal <= 0:
                return prior, selected, goal, "nonpositive", []
            choices = [row for row in choices if row[2] == goal]
        if len(choices) != 1:
            return prior, selected, goal, "ambiguous" if choices else "absent", choices
        selected += choices
    return prior, selected, goal, "complete", []


def run(raw, out):
    sites = table(out, "nineteen-chosen")
    read = results(out, "removed")
    _, v = vocab(raw)
    sources = source_map(raw, {r["pin"] for r in sites})
    records = []
    for r in sites:
        p, item = r["pin"], r["item"]
        stop, stream, _ = sources[p]
        reading = read[item, "main"]
        pos = nums(reading["positions"])
        n = sum(b != a + 1 for a, b in zip(pos, pos[1:]))
        assert n == 2
        u = int(r["unit"])
        x, y, z = nums(r["cuts"])[2::3]
        assert gcd(x, y) == u and x + y + z == 19 * u
        start = int(r["first"]) - 1 + 57
        for label, end in [("paragraph", stop[int(r["paragraph"]) - 1]), ("record", len(stream))]:
            available = [v[j] for j in stream[start : min(start + 57, end)]]
            prior, chosen, goal, reason, alts = next_group(available, u)
            records.append(
                [
                    item,
                    p,
                    reading["pass"],
                    len(pos),
                    n,
                    len(pos) - 1 - n,
                    label,
                    end - start,
                    u,
                    prior,
                    len(chosen),
                    represent(chosen),
                    goal,
                    reason,
                    represent(alts),
                ]
            )
    write(
        out,
        "fragments",
        "item pin approved words jumps adjacent boundary available unit fourth_prior_unit blocks cuts need stop alternatives",
        records,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))

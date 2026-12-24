"""Exact pruning for the two best readings of a fixed interval.

If two better prefixes already meet the distinct-twins requirement, every
later prefix in this same state can be dropped. Any suffix it can follow is
also available to those two prefixes at the same additional score and change
count. The prefixes have equal length, so the order of ties is preserved too.
This affects only the ambiguity check, never search, scores or selection.
"""
import argparse
from collections import Counter
from pathlib import Path
import sys

from rule import ALL, NEED, advance, as_run, ranked


def two(choices, score, names, need=NEED, keep=2):
    def reduce(entries):
        if len(entries) <= keep:
            return entries
        full = 0
        seen = Counter()
        out = []
        for e in ranked(entries, names):
            if e[3] is ALL:
                out.append(e)
                full += 1
                if full >= keep:
                    break
            elif full + seen[e[3]] < keep:
                out.append(e)
                seen[e[3]] += 1
        return out

    replaced, kept, before = {}, ([], [], []), None
    for i, option in enumerate(choices):
        replaced, kept = advance(replaced, kept, before, option, score, need, reduce, None if i else 0)
        before = option[0]
    complete = [e for v in choices[-1][3] for e in replaced.get(v, ()) if e[3] is ALL]
    return [as_run(len(choices) - 1, e) for e in ranked(complete, names)[:keep]]


def compare():
    import random
    from check import puzzle
    from rule import spans

    count = 0
    r = random.Random(20261223)
    for length in (4, 5, 6, 8, 10, 13, 16, 20, 24, 30):
        for _ in range(150):
            names, score, choices = puzzle(r, length, words=10)
            for need in [2, 4]:
                expected = spans(choices, score, names, need)
                actual = two(choices, score, names, need)
                if actual != expected:
                    raise AssertionError((count, expected, actual))
                count += 1
    print("identical ordered results in", count, "artificial examples")


def main():
    import packet
    import study
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not args.out:
        compare()
        return
    if not (args.out / "tests.json").exists():
        sys.exit("Run the original numerical stages first.")
    packet.spans = two
    study.main(["packet", "--out", str(args.out)])


if __name__ == "__main__":
    main()

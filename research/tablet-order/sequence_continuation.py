"""Stress test the terminal clause at both boundaries, with no extra words of our choice."""

from itertools import groupby, permutations
from random import Random
from pathlib import Path
import sys
from sequence_endings import texts, leaves, targets, words
from language import packet
from materials import save


def main(src, brl, scratch):
    gen = texts(src, brl)
    _, short, _ = next(gen)
    _, longer, _ = next(gen)
    paradise = leaves(brl)
    rng = Random(440611)
    examples = []
    for side, body in [("short", short), ("long", longer)]:
        core = [z[-1] for z in body[15:]]
        assert len(set(words(core))) == 4
        for indices in permutations(range(4)):
            examples.append(
                (
                    side + "-" + "".join(str(i + 1) for i in indices),
                    "four",
                    [core[i] for i in indices],
                )
            )
        extended = [z[-1] for z in body[13:] + paradise[:2]]
        for start in range(3):
            case = side + "-" + ["before", "both", "after"][start]
            actual = extended[start : start + 6]
            other = rng.sample(actual, 6)
            while words(other) == words(actual):
                other = rng.sample(actual, 6)
            examples.extend([(case, "six", actual), (case, "mixed", other)])
    for b, unit in zip(
        "BTJKI",
        [targets(src, brl, False)[0], short[9], short[15], paradise[0], short[0]],
    ):
        paras = [list(g) for _, g in groupby(unit, key=lambda t: t[1])]
        for start, n in [(30, 4), (40, 6)]:
            p = next((g for g in paras if len(g) >= start + n), None)
            if p is None:
                assert b == "B" and n == 6 and len(paras) == 1 and len(paras[0]) == 34
                p = paras[0]
                start = len(p) - n
            examples.append((b + str(n), "intact", p[start : start + n]))
    assert len(set(words(x[-1]) for x in examples)) == len(examples)
    save(
        "sequence-continuation.json",
        packet(Path(scratch), "continuation", examples, 440616),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])

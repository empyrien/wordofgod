"""Keep the original 57-word window. Change only which of the three omissions apply."""

from itertools import product
from pathlib import Path
import sys

from blind import pack, nums
from sample_texts import table, write


def removal(group):
    s = nums(group["cuts"])
    return [
        (a + 19 * j, b + 19 * j, v) for j, (a, b, v) in enumerate(zip(s[::3], s[1::3], s[2::3]))
    ]


def kept(group, which, delta):
    p = int(group["first"]) - 1
    drop = {
        n + delta for on, (a, b, v) in zip(which, removal(group)) if on for n in range(a, b + 1)
    }
    return tuple(p + i for i in range(1, 58) if i not in drop)


def run(raw, out, private):
    examples = {
        (r["pin"], r["first"]): r["item"]
        for r in table(out, "residue-sample")
        if r["item"].startswith("ar")
    }
    prior = {(r["item"], r["arm"]): nums(r["positions"]) for r in table(out, "cutlong-key")}
    packets = []
    repeated = []
    for row in table(out, "residue-groups"):
        s = examples.get((row["pin"], row["first"]))
        if not s:
            continue
        for m in product((0, 1), repeat=3):
            arm = "".join(map(str, m))
            for d, label in ((0, arm), (-1, "minus"), (1, "plus")):
                if d and not all(m):
                    continue
                positions = kept(row, m, d)
                if all(m):
                    match = label if d else "main"
                    assert positions == prior[s, match]
                    repeated.append((s, label, match))
                packets.append((s, s, label, row["pin"], positions))
    assert len(packets) == 60
    write(out, "choices-again", "item arm other", repeated)
    pack(raw, out, private, "choices", packets, 6)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))

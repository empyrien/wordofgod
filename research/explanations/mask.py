"""Give the complete set to two separate groups of six readers."""

from random import Random
from collections import defaultdict
import sys
from collect import HERE, c, inventory, Path


def contexts(base, marks):
    wanted = defaultdict(list)
    for m, r in enumerate(marks, 1):
        wanted[r["pin"], int(r["p"])].append(
            (m, int(r["first"]) - 1, int(r["second"]) - 1)
        )
    result = {}
    for k, p, w in inventory(base):
        for m, i, j in wanted.get((k, p), ()):
            out = w[:]
            out[i] = f"[{w[i]}]"
            out[j] = f"[{w[j]}]"
            result[m] = " ".join(out[max(i - 18, 0) : j + 19])
    assert len(result) == len(marks)
    return result


def build(base, out):
    out.mkdir(exist_ok=True, parents=True)
    table = contexts(base, c.read(HERE / "markers.csv"))
    rng = Random(2255197)
    positions = []
    for v in range(2):
        keys = sorted(table)
        rng.shuffle(keys)
        for j in range(6):
            n = 6 * v + j + 1
            group = keys[j::6]
            labels = [f"Q{n:02d}-{a:02d}" for a in range(1, len(group) + 1)]
            lines = []
            for label, m in zip(labels, group, strict=True):
                positions.append(dict(label=label, row=m))
                lines.append(f"{label}  " + table[m])
            (out / f"Q{n:02d}.txt").write_text(
                "\n".join(lines) + "\n", encoding="utf-8"
            )
    (out / "instructions.md").write_bytes((HERE / "instructions.md").read_bytes())
    c.write(out / "key.csv", positions)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))

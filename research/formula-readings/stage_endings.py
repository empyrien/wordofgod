"""Make the continuation packets using only the nine ordinary positives and two checks.
python3 -B stage_endings.py STAGE_PRIVATE OUT PRIVATE
"""

import csv
import sys
from pathlib import Path

from stage_pairs import dig, rng, write


def main(stage, out, priv):
    priv.mkdir(exist_ok=True, parents=True)
    out.mkdir(exist_ok=True, parents=True)
    path = Path(__file__).parent / "data"
    normal = [
        r["packet"]
        for r in csv.DictReader((path / "stage-outcomes.csv").open())
        if int(r["hits"]) == 2 and int(r["shared"])
    ]
    info = {r["packet"]: r for r in csv.DictReader((path / "stage-blind.csv").open())}
    assert len(normal) == 9
    runs = {}
    for r in csv.DictReader((stage / "stage-private.csv").open()):
        key = r["packet"]
        if key not in normal + ["S12", "S24"]:
            continue
        u = r["opening"]
        if key == "S12":
            u = (stage / "S12.txt").read_text().splitlines()[19].split(" ", 1)[1]
        else:
            assert dig(u) == info[key]["opening_sha256"]
        assert dig(r["rest"]) == info[key]["rest_sha256"]
        runs[key] = u, r["rest"].split()
    mapped = []
    for arm in ("words", "structure"):
        stream = rng("continuations " + arm)
        order = {}
        for k in sorted(runs):
            order[k] = ["1234", "2134", "3412", "4321"]
            stream.shuffle(order[k])
        for j in range(4):
            keys = sorted(runs)
            stream.shuffle(keys)
            for half, part in enumerate([keys[:6], keys[6:]]):
                unit = arm[0].upper() + str(1 + 2 * j + half)
                lines = []
                for line, k in enumerate(part, 1):
                    u, w = runs[k]
                    perm = order[k][j]
                    body = u + " " + " ".join(w[int(p) - 1] for p in perm)
                    assert len(body.split()) == 14
                    lines.append(f"{line:02} {body}")
                    mapped.append(
                        [
                            unit,
                            line,
                            k,
                            20 if k == "S12" else info[k]["key"],
                            perm,
                            len(set(w)),
                            dig(body),
                        ]
                    )
                (priv / (unit + ".txt")).write_text("\n".join(lines) + "\n")
    assert len(mapped) == 88
    write(out, "stage-endings", "unit line packet option order distinct sha256", mapped)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

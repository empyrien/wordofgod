"""Repack the frozen ten-word judgments, never showing a second alternative.
python3 -B apart.py STAGE_PRIVATE OUT PRIVATE
"""

import csv
import sys
from collections import Counter
from pathlib import Path

from numeral_advice import write
from stage_pairs import dig, rng


def run(stage, out, priv):
    for x in (out, priv):
        x.mkdir(parents=True, exist_ok=True)
    ix = list(csv.DictReader((Path(__file__).resolve().parent / "data/stage-blind.csv").open()))
    decks = {}
    for r in ix:
        code = r["packet"]
        s = (stage / (code + ".txt")).read_text().rstrip("\n")
        assert dig(s) == r["packet_sha256"]
        lines = [x.split(" ", 1)[1] for x in s.splitlines()]
        assert len(set(lines)) == int(r["lines"]) == len(lines) == 20
        assert all(len(x.split()) == 10 for x in lines)
        decks[code] = lines
    rows = []
    for arm in ["sense", "grammar"]:
        rand = rng("isolate stage " + arm)
        order = {}
        seen = Counter()
        for code in sorted(decks):
            order[code] = list(range(20))
            rand.shuffle(order[code])
        for j in range(20):
            idx = sorted(decks)
            rand.shuffle(idx)
            for b, keys in enumerate([idx[:13], idx[13:]]):
                packet = arm[0].upper() + f"{2 * j + b + 1:02}"
                entries = []
                for i, code in enumerate(keys, 1):
                    n = order[code][j]
                    text = decks[code][n]
                    seen[code, n] += 1
                    entries.append(f"{i:02} {text}")
                    rows.append([packet, i, code, n + 1, dig(text)])
                (priv / (packet + ".txt")).write_text("\n".join(entries) + "\n")
        assert len(seen) == 540 and set(seen.values()) == {1}
    write(out, "apart-map", "unit line packet option sha256", rows)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

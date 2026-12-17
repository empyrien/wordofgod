"""Rebuild all four reports and cross-check the word screen by direct tuple lookup."""

from itertools import product
from pathlib import Path
import json
import sys

import cube
import cube_words
import cube_echo
import cube_face
from counts import abjad, records, paragraphs, normalize

HERE = Path(__file__).resolve().parent


def check(name, actual):
    assert (HERE / name).read_text(encoding="utf8") == json.dumps(
        actual, indent=2, ensure_ascii=False
    ) + "\n", name
    print(name, "identical", flush=True)


def independent(folder, table, word_report):
    # Enumerate finite tuples of length 3 or 4 instead of extending a pair.
    corners = {
        sum(a * b for a, b in zip(p, cube.HEADS)) for p in product((0, 1), repeat=4)
    }
    assert len(corners) == 16
    numeric = [r["terms"] for r in table["versions"]["ocean"]["rows"]]
    assert sorted(corners - {0}) == numeric[0]
    triple, quad = [
        {tuple(r[i : i + n]) for r in numeric for i in range(len(r) - n + 1)}
        for n in [3, 4]
    ]
    for auth, prev in word_report["authors"].items():
        c3 = c4 = 0
        for k, meta, raw in records(folder, auth):
            if k in prev["excluded"]:
                continue
            for para in paragraphs(raw):
                w = tuple(map(abjad, normalize(para).split()))
                c3 += sum(t in triple for t in zip(w, w[1:], w[2:]))
                c4 += sum(t in quad for t in zip(w, w[1:], w[2:], w[3:]))
                if k == "BH02691" and w[4:7] == (1000, 1001, 1010):
                    assert w[7] == 6 and w[13] == 1010 and w[18] == 1011
        assert (c3, c4) == (prev["orders"][0]["three"], prev["orders"][0]["four"])
        print(auth, c3, c4, flush=True)


if __name__ == "__main__":
    folder, source = map(Path, sys.argv[1:])
    table = cube.build(folder, source)
    check("cube.json", table)
    wr = cube_words.scan(folder)
    check("cube-words.json", wr)
    check("cube-echo.json", cube_echo.sample(folder))
    check("cube-face.json", cube_face.main(folder))
    independent(folder, table, wr)

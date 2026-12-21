"""Rebuild the three tests. Source scans and human/AI readings remain manual inputs."""

import sys
import subprocess
import tempfile
import json
import random
from pathlib import Path
from itertools import combinations, product
from stock_links import fit, mask, winners, expand, pop
from stock_read import HERE


def check_fit():
    # Independent exhaustive check on small graphs. Required offsets can be
    # differences of two gaps, each at most two in magnitude here.
    rng = random.Random(5019)
    for trial in range(16):
        pairs = []
        for i in range(8):
            a, b = rng.sample([1, 2, 3], 2)
            pairs.append(
                (
                    str(i),
                    (rng.randint(1, 4), a),
                    (rng.randint(1, 4), b),
                    rng.randint(-2, 2),
                )
            )
        single = [
            (i, s, v)
            for i, s, v in product(range(1, 4), range(2, 5), range(-4, 5))
            if v
        ]
        options = (
            [()]
            + [(x,) for x in single]
            + [(x, y) for x, y in combinations(single, 2) if x[0] != y[0]]
        )

        def score(t):
            return pop(mask(pairs, t)), -len(t)

        goal = max(map(score, options))
        expected = {t for t in options if score(t) == goal}
        n, c, w = winners(fit(pairs))
        assert (n, -c) == goal
        assert {t for h, t in expand(w)} == expected


def main(html, cache):
    check_fit()
    with tempfile.TemporaryDirectory() as name:
        tmp = Path(name)
        for script, args in [
            ("read", [cache]),
            ("grid", [html, cache]),
            ("links", [html]),
            ("recheck", [html, cache]),
            ("hold", [html]),
        ]:
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(HERE / ("stock_" + script + ".py")),
                    *args,
                    tmp,
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
        files = sorted(tmp.glob("stock-*.json"))
        assert len(files) == 8
        for p in files:
            assert json.loads(p.read_text()) == json.loads(
                (HERE / p.name).read_text()
            ), p.name
    print(
        "Verified 16 small exhaustive fits and 8 output files, including the masked packet keys."
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))

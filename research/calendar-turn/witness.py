"""Audit manuscript coordinates, competing readings, boundaries and controls."""

from itertools import product
from collections import Counter
from slots import paths
from forecast import HERE, WORD, BY_WORD, UNIQUE, store, TURN
import sys
from pathlib import Path
from screen import sha

# Transcription decisions, not automatic recognition. Zero omits a doubtful hit.
NLAI = [
    ("213.3", [10]),
    ("213.12a", [28]),
    ("213.12b", [6]),
    ("215.3", [0, 28]),
    ("215.8", [28, 0]),
    ("215.10a", [28]),
    ("215.10b", [186]),
    ("216.1", [0, 28]),
    ("217.1", [28]),
    ("217.4", [28]),
    ("217.7", [10, 0]),
    ("217.8", [28]),
    ("217.12", [0, 186]),
    ("218.12", [10]),
    ("219.4a", [28]),
    ("219.4b", [6, 186, 0]),
]
OUT = HERE / "witness.json.gz"


def compare(seq):
    records = []
    c = Counter(seq)
    for j, (a, b) in enumerate(zip(seq, seq[1:]), 1):
        choices = paths(a, j)
        records.append(
            [
                j,
                a,
                b,
                choices,
                {name: c[p] - (p == a) if p else None for name, p in choices.items()},
                len(seq) - 1,
            ]
        )
    return records


def check():
    a = [v[0] for _, v in NLAI if v[0]]
    counts = Counter()
    pairs = {i: set() for i in TURN}
    variants = []
    for v in product(*(row for k, row in NLAI)):
        seq = [p for p in v if p]
        indices = [k for (k, _), p in zip(NLAI, v) if p]
        checks = []
        for j in TURN:
            if len(seq) > j:
                p, q = seq[j - 1 : j + 1]
                pred = paths(p, j)["position"]
                counts[j] += 1
                pairs[j].add((p, q, pred))
                checks.append([j, *indices[j - 1 : j + 1], p, q, pred])
                assert pred in UNIQUE and pred not in seq and pred != q
        variants.append([v, checks])
    assert paths(28, 2)["month"] == 6 and paths(28, 2)["down"] == 47
    assert paths(6, 3)["position"] == 25 and a[3] == 28
    assert BY_WORD["الاقوم"] == 5 and "الاتم" not in BY_WORD
    assert all(WORD[i] == w for i, w in [(1, "اله"), (36, "اظهر"), (10, "اعظم")])
    return dict(
        nlai=NLAI,
        primary=compare(a),
        counts=counts,
        pairs={i: sorted(s) for i, s in pairs.items()},
        variants=variants,
        print66=compare([10, 5]),
        inba51=compare([28, 28]),
        bare_prefix=[compare([1, 36, 10, 28]), compare([1, 10, 28, 6])],
    )


if __name__ == "__main__":
    a = check()
    store(OUT, a, "--save" in sys.argv)
    print("Possible transcriptions", len(a["variants"]), a["counts"], a["pairs"])
    if "--images" in sys.argv:
        folder = Path(sys.argv[1])
        for line in (HERE / "images.tsv").read_text().splitlines():
            fn, checksum, url = line.split("\t")
            assert sha((folder / fn).read_bytes()) == checksum, fn

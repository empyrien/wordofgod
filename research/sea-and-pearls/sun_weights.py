"""How often would this spelling equality survive changes of weights?"""

import argparse
import csv
from itertools import permutations, product
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ALPHABET = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
RANKS = [1, 10, 100]
N = 99999
SEED = 909401


def exact():
    ordered = list(permutations(range(1, 10), 2))
    arrangements = list(product(ordered, repeat=2))
    hits = sum(
        100 * sh + 10 * m + 10 * s == 100 * ta for (sh, ta), (m, s) in arrangements
    )
    assert hits == 64 and len(arrangements) == 5184
    return dict(hits=hits, trials=len(arrangements), fraction=hits / len(arrangements))


def select():
    with (HERE / "sun-types.csv").open(encoding="utf8") as f:
        return [
            r
            for r in csv.DictReader(f)
            if r["panel"] == "BH"
            and r["spacing"] == "separate"
            and r["length"] == "5"
            and r["agrees"] != ""
        ]


def coeff(data, sign):
    return np.array(
        [
            [
                r["a"].count(c) - r["b"].count(c) + sign * r["m"].count(c)
                for c in ALPHABET
            ]
            for r in data
        ],
        dtype=np.int32,
    ).T.copy()


def run(dest):
    data = select()
    positive, negative = coeff(data, 1), coeff(data, -1)
    front = np.array([bool(r["extra"]) for r in data])
    mirror = np.array([int(r["mirror"]) for r in data], dtype=bool)
    seven = set()
    with (HERE / "sun-types.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if (
                r["panel"] == "BH"
                and r["spacing"] == "separate"
                and r["length"] == "7"
                and r["mirror"] == "1"
            ):
                seven.add(tuple(r[k] for k in ("a", "m", "x", "b")))
    masks = dict(
        all=np.ones(len(data), dtype=bool),
        front=front,
        mirror=mirror,
        mirror_front=mirror & front,
        also_seven=np.array(
            [tuple(r[k] for k in ("a", "m", "x", "b")) in seven for r in data]
        ),
    )
    initial = np.array(
        [i * rank for rank in RANKS for i in range(1, 10)] + [1000], dtype=np.int32
    )
    actual = ((initial @ positive) == 0) | ((initial @ negative) == 0)
    assert actual.tolist() == [bool(int(r["agrees"])) for r in data]
    rng = np.random.default_rng(SEED)
    outcomes = {m: [] for m in masks}
    for j in range(0, N, 1024):
        block = np.tile(initial, (min(N - j, 1024), 1))
        for start in (0, 9, 18):
            part = block[:, start : start + 9]
            part[:] = rng.permuted(part, axis=1)
        hit = ((block @ positive) == 0) | ((block @ negative) == 0)
        for k, mask in masks.items():
            outcomes[k].extend(hit[:, mask].sum(axis=1).tolist())
    result = dict(exact=exact(), seed=SEED, draws=N)
    for k, mask in masks.items():
        values = outcomes[k]
        observed = int(actual[mask].sum())
        ge = sum(n >= observed for n in values)
        result[k] = dict(
            types=int(mask.sum()),
            observed=observed,
            average=sum(values) / N,
            any=sum(n > 0 for n in values),
            at_least_observed=ge,
            plus_one=(ge + 1) / (N + 1),
        )
    dest.mkdir(exist_ok=True, parents=True)
    (dest / "sun-weights.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf8"
    )
    print(result)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    run(parser.parse_args().out)

"""Conditional search of all conventional 4 by 4 squares with 600 at top left."""

from collections import Counter
from itertools import permutations
from pathlib import Path
from sys import argv
import numpy as np

from sentences import HERE, save
from materials import holm, load
from tiles import order, READERS

SEED = 2370585
DRAWS = 49999
NAMES = ("entries", "suffix", "digits")
LINES = (
    tuple(tuple(range(i, i + 4)) for i in range(0, 16, 4))
    + tuple(tuple(range(i, 16, 4)) for i in range(4))
    + ((0, 5, 10, 15), (3, 6, 9, 12))
)


def lines(t):
    return [
        sum(t[i] for i in lin) if all(t[i] is not None for i in lin) else None
        for lin in LINES
    ]


def possible():
    digits = set(range(1, 17))
    rows = [r for r in permutations(range(1, 16), 4) if sum(r) == 34]
    for b, c, d in permutations(range(1, 16), 3):
        a = 16
        if b + c + d != 18:
            continue
        for e, f, g, h in rows:
            used = {a, b, c, d, e, f, g, h}
            if len(used) != 8:
                continue
            # Deduce the other three entries of row three from the two diagonals,
            # the first and fourth columns and the row sum.
            u, v = d + h - a - f, a + e - d - g
            if (34 - u - v) % 2:
                continue
            for i in sorted(digits - used):
                j = i + v
                last = (34 - u - v) // 2 - i
                k = last + u
                if len(used | {i, j, k, last}) != 12 or not {i, j, k, last} <= digits:
                    continue
                t = (
                    a,
                    b,
                    c,
                    d,
                    e,
                    f,
                    g,
                    h,
                    i,
                    j,
                    k,
                    last,
                    34 - a - e - i,
                    34 - b - f - j,
                    34 - c - g - k,
                    34 - d - h - last,
                )
                if set(t) == digits:
                    assert lines(t) == [34] * 10
                    yield tuple(x + 584 for x in t)


def read():
    raw = load(HERE / "ankara-digits.json")
    assert tuple(raw) == READERS
    sheets = {}
    for key, s in raw.items():
        ind = order(key)
        t = [s["primary"][ind.index(i)] for i in range(16)]
        assert len(t) == len(s["primary"]) == 16 and t[0] == "600"
        ll = lines([int(q) if q.isdecimal() else None for q in t])
        sheets[key] = dict(
            shuffled=ind,
            primary=t,
            lines=ll,
            exact=ll.count(2370),
            in_range=sum(q.isdecimal() and 585 <= int(q) <= 600 for q in t),
        )
    return sheets


def features(sheets, bank):
    # score[rule, square, actual cell, donor cell], all positions after the 600
    score = np.zeros((3, len(bank), 15, 15), dtype=np.int8)
    for data in sheets.values():
        s = np.array([list(u) for u in data["primary"][1:]])
        match = bank[:, :, None, :] == s[None, None, :, :]
        score[0] += match.all(axis=-1)
        score[1] += match[..., 1:].all(axis=-1)
        score[2] += match[..., 1:].sum(axis=-1).astype(np.int8)
    return score


def details(bank, score):
    cols = np.arange(15)
    actual = score[:, cols, cols].astype(int)
    s = actual.sum(1)
    best = int(s.max())
    ids = np.where(s == best)[0]
    winners = [dict(square=bank[j], matches=actual[j].tolist()) for j in ids]
    held = []
    for i in cols:
        reduced = s - actual[:, i]
        options = sorted(
            {bank[j][i + 1] for j in np.where(reduced == reduced.max())[0]}
        )
        held.append(dict(cell=int(i + 2), choices=options))
    return dict(best=best, winners=winners, withheld=held)


def test(sheets, b=DRAWS):
    bank = sorted(possible())
    assert len(bank) == len(set(bank)) and all(lines(t) == [2370] * 10 for t in bank)
    chars = np.array([[list(str(i)) for i in u[1:]] for u in bank])
    m = features(sheets, chars)
    result = {key: details(bank, z) for key, z in zip(NAMES, m)}
    hist = {k: Counter() for k in NAMES}
    rng = np.random.default_rng(SEED)
    for start in range(0, b, 640):
        n = min(b - start, 640)
        perms = rng.permuted(np.broadcast_to(np.arange(15), (n, 15)), axis=1)
        tally = np.zeros((3, len(bank), n), dtype=np.int8)
        # at most 90 points
        for i in range(15):
            tally += m[:, :, i, :][:, :, perms[:, i]]
        for key, vals in zip(NAMES, tally.max(axis=1)):
            hist[key].update(vals.tolist())
    for key, data in result.items():
        h = hist[key]
        hits = sum(v for i, v in h.items() if i >= data["best"])
        data.update(hits=hits, p=(1 + hits) / (1 + b), distribution=sorted(h.items()))
    adjusted = holm({k: v["p"] for k, v in result.items()})
    for k, v in result.items():
        v["holm"] = adjusted[k]
    return dict(
        fixed_corner=600,
        bank=len(bank),
        seed=SEED,
        draws=b,
        reader_count=len(sheets),
        scores=result,
    )


def main(out):
    r = read()
    save(out / "square.json", dict(readers=r, fit=test(r)))


if __name__ == "__main__":
    main(Path(argv[1]))

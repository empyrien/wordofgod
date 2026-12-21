"""Check doubling in matching three- and five-token frames outside BH00154."""

import sys
from pathlib import Path
from collections import defaultdict
from itertools import groupby
import numpy as np
from refrain import works, val, write, save, family, ab, alpha
from refrain_exact import vector

PAIR = tuple(sorted(("الموهبة", "المصيبة")))


def collect(w, size):
    prior = defaultdict(dict)
    found = {}
    for i in range(len(w) - size + 1):
        x = w[i + 1]
        if not (x.startswith("ال") and len(x) >= 4):
            continue
        y = w[i + 3] if size == 5 else ""
        if size == 5 and not (y.startswith("وال") and len(y) >= 5):
            continue
        f = w[i : i + size]
        if any(val(word) < 0 for word in f):
            continue
        earlier = prior[f[::2]]
        for (a, b), j in earlier.items():
            if i - j < size or x == a or (size == 5 and y == b):
                continue
            key = tuple(sorted((x, a)))
            found.setdefault(key, (a, x, j + 2, i + 2))
        earlier.setdefault((x, y), i)
    return found


def evaluate(rows):
    key = np.array([ab[x] for x in alpha], dtype=np.int32)
    rng = np.random.default_rng(191217)
    keys = np.stack([key] + [rng.permutation(key) for _ in range(999)])
    trial = np.zeros(1000, dtype=np.int32)
    hits = []
    work_count = 0
    for k, group in groupby(rows, key=lambda r: r[0]):
        work_count += 1
        m = list(group)
        ok = np.zeros(1000, dtype=bool)
        for i in range(0, len(m), 512):
            batch = m[i : i + 512]
            table = np.stack([vector(y) - 2 * vector(x) for _, x, y, _, _ in batch])
            bits = (table @ keys.T) == 0
            ok |= bits.any(axis=0)
            hits.extend([list(batch[q]) for q in np.flatnonzero(bits[:, 0])])
        trial += ok
    assert {tuple(r) for r in hits} == {
        tuple(r) for r in rows if val(r[2]) == 2 * val(r[1])
    }
    over = int((trial[1:] >= trial[0]).sum())
    return dict(
        pairs=len(rows),
        works=work_count,
        positive=int(trial[0]),
        p=(over + 1) / 1000,
        over=over,
        mean=float(trial[1:].mean()),
        exact=hits,
        shuffles=trial[1:].tolist(),
    )


def run(paths, out):
    results = {}
    ledger = {}
    for lab in ("BH", "BB", "AB"):
        pool = {3: [], 5: []}
        both = []
        motivating = []
        for k, w in works(paths[int(lab == "AB")], lab if lab == "AB" else None):
            if not k.startswith(lab) or k == family("BH00154"):
                continue
            if all(x in w for x in PAIR):
                both.append(k)
            for size in pool:
                for key, (a, x, lo, hi) in collect(w, size).items():
                    if key == PAIR:
                        motivating.append([size, k, lo, hi])
                        continue
                    pool[size].append((k, a, x, lo, hi))
        results[lab] = dict(both=both, matched=motivating)
        for size, rows in pool.items():
            z = evaluate(rows)
            ledger[lab + str(size)] = [(k, i, j) for k, a, b, i, j in rows]
            results[lab][str(size)] = z
            print(
                lab,
                size,
                len(both),
                len(motivating),
                z["pairs"],
                z["works"],
                z["positive"],
                z["p"],
                z["mean"],
                len(z["exact"]),
                flush=True,
            )
    write(results, out / "refrain-double.json")
    save(ledger, out / "refrain-double-ledger.json.gz")


if __name__ == "__main__":
    assert collect(
        tuple("يا الملك للحق والروح والا ثم يا الحي للحق والجود والا".split()), 5
    )
    run(sys.argv[1:3], Path(sys.argv[3]))

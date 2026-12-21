"""Diagnostic for exact coincidences in the complete structural search."""

from collections import Counter
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np
from refrain import SETS, ab, alpha, idx, works, load, val, write


@lru_cache(None)
def vector(word):
    count = np.zeros(28, dtype=np.int32)
    for c in word:
        count[idx[c]] += 1
    return count


def study(original, commentary, folder):
    table = {r["pin"]: (lab, r) for lab in SETS for r in load(folder, lab)}
    exact = []
    matrices = []
    different_lengths = []
    families = []
    parallels = []
    for path, label in [(original, None), (commentary, "AB")]:
        for k, w in works(path, label):
            if k.startswith("BH"):
                for j in range(1, len(w) - 1):
                    if w[j - 1] == "الكبري" and w[j + 1] == "العظمي":
                        parallels.append([k, j + 1, w[j]])
            if k not in table:
                continue
            lab, item = table[k]
            for a, b, slots, marks, e in item["bodies"]:
                if not slots:
                    continue
                if lab in SETS[:2]:
                    sums = np.zeros((b - a + 2, 28), dtype=np.int32)
                    for i, word in enumerate(w[a - 1 : b], 1):
                        sums[i] = sums[i - 1] + vector(word)
                    for j in slots:
                        matrices.append(sums[j - a] + sums[j - a + 1] - sums[-1])
                        different_lengths.append(j - a != b - j)
                        families.append(k)
                if e:
                    for j in sorted(set(marks) & set(slots)):
                        total = sum(map(val, w[a - 1 : j - 1]))
                        if total == sum(map(val, w[j:b])):
                            exact.append(
                                dict(
                                    pin=k,
                                    group=lab,
                                    body=[a, b],
                                    position=j,
                                    equal=total,
                                )
                            )
    mat = np.asarray(matrices, dtype=np.int32)
    unequal = np.any(mat != 0, axis=1)
    length = np.asarray(different_lengths)
    families = np.array(families)
    key = np.array([ab[c] for c in alpha], dtype=np.int32)

    def count(key):
        ok = (mat @ key) == 0
        return [
            int(ok.sum()),
            int(np.unique(families[ok]).size),
            int((ok & unequal).sum()),
            int((ok & length).sum()),
            int((ok & unequal & length).sum()),
        ]

    observed = count(key)
    assert observed[0] == sum(x["group"] in SETS[:2] for x in exact)
    rng = np.random.default_rng(191217)
    sims = [count(rng.permutation(key)) for _ in range(999)]
    over = (np.asarray(sims) >= observed).sum(axis=0)
    return dict(
        total=len(mat),
        different_vectors=int(unequal.sum()),
        different_lengths=int(length.sum()),
        both=int((unequal & length).sum()),
        labels=["positions", "families", "different_counts", "unequal_sides", "both"],
        observed=observed,
        at_least=over.tolist(),
        p=((over + 1) / 1000).tolist(),
        frequency=Counter(row[0] for row in sims),
        exact=exact,
        parallels=parallels,
        trials=sims,
    )


if __name__ == "__main__":
    folder = Path(sys.argv[3])
    z = study(sys.argv[1], sys.argv[2], folder)
    write(z, folder / "refrain-exact.json")
    print(
        {k: v for k, v in z.items() if k not in ["parallels", "trials"]},
        len(z["parallels"]),
    )

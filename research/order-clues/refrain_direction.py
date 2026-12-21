"""Secondary diagnostics on the already recorded broad-frame matches."""

from pathlib import Path
from collections import Counter
from math import comb
import sys
import json
import gzip
import numpy as np
from refrain import works, write, ab, alpha
from refrain_exact import vector


def key_table(restrict):
    standard = np.array([ab[c] for c in alpha], dtype=np.int32)
    if restrict:
        rng = np.random.default_rng(172919)
        keys = np.tile(standard, (10000, 1))
        for g in (0, 9, 18):
            index = [j for j in range(g, g + 9) if alpha[j] not in "ال"]
            for row in keys[1:]:
                row[index] = rng.permutation(row[index])
        return keys
    rng = np.random.default_rng(191217)
    return np.stack([standard] + [rng.permutation(standard) for _ in range(999)])


def score(rows, keys):
    vocab = {}
    for k, x, y in rows:
        vocab.setdefault(x, len(vocab))
        vocab.setdefault(y, len(vocab))
    alphabet = np.stack([vector(w) for w in vocab])
    u = np.array([vocab[x] for k, x, y in rows])
    v = np.array([vocab[y] for k, x, y in rows])
    places = np.array([k for k, x, y in rows])
    first = np.r_[0, np.flatnonzero(places[1:] != places[:-1]) + 1]
    pair = [tuple(sorted((x, y))) for k, x, y in rows]
    count = Counter(pair)
    unique = np.array(list({p: i for i, p in enumerate(pair)}.values()))
    restricted = np.array([count[p] == 1 for p in pair])
    forced = np.all(2 * alphabet[u] == alphabet[v], axis=1) | np.all(
        alphabet[u] == 2 * alphabet[v], axis=1
    )
    restricted &= ~forced
    all_trials = []
    for i in range(0, len(keys), 48):
        weights = alphabet @ keys[i : i + 48].T
        a, b = weights[u], weights[v]
        f, r = (2 * a == b), (a == 2 * b)
        pos = np.logical_or.reduceat(f, first, axis=0)
        neg = np.logical_or.reduceat(r, first, axis=0)
        if i == 0:
            n = int((pos[:, 0] & ~neg[:, 0]).sum())
            m = int((neg[:, 0] & ~pos[:, 0]).sum())
            probability = sum(comb(n + m, j) for j in range(n, n + m + 1)) / 2 ** (
                n + m
            )
            reverse_ids = np.flatnonzero(r[:, 0]).tolist()
            summary = dict(
                only_forward=n,
                only_reverse=m,
                both=int((neg[:, 0] & pos[:, 0]).sum()),
                coin_p=probability,
                reverse_row_indices=reverse_ids,
                distinct=len(count),
                forced=int(forced.sum()),
                restricted_pairs=int(restricted.sum()),
            )
        scores = np.stack(
            [
                pos.sum(axis=0),
                neg.sum(axis=0),
                pos.sum(axis=0) - neg.sum(axis=0),
                (f[unique] | r[unique]).sum(axis=0),
                np.logical_or.reduceat(f & restricted[:, None], first, axis=0).sum(
                    axis=0
                ),
            ],
            axis=1,
        )
        all_trials.append(scores)
    score = np.vstack(all_trials)
    summary.update(
        observed=score[0].tolist(),
        mean=score[1:].mean(axis=0).tolist(),
        p=(np.sum(score >= score[0], axis=0) / len(keys)).tolist(),
        trials=score[1:].tolist(),
    )
    return summary


def run(original, extra, out):
    ledger = json.loads(
        gzip.decompress((out / "refrain-double-ledger.json.gz").read_bytes())
    )
    observed = json.loads((out / "refrain-double.json").read_text())
    standard = key_table(False)
    restricted = key_table(True)
    result = dict(
        columns=[
            "forward works",
            "reverse works",
            "difference",
            "distinct unordered pairs",
            "single-work nonforced forward works",
        ]
    )
    trials = {}
    for lab in ("BB", "BH", "AB"):
        w = {
            k: words
            for k, words in works(
                extra if lab == "AB" else original, lab if lab == "AB" else None
            )
            if k.startswith(lab)
        }
        rows = [(k, w[k][i - 1], w[k][j - 1]) for k, i, j in ledger[lab + "3"]]
        result[lab] = {}
        for name, keys in [("free", standard), ("restricted", restricted)]:
            z = score(rows, keys)
            runs = z.pop("trials")
            if name == "free":
                assert [t[0] for t in runs] == observed[lab]["3"]["shuffles"]
            result[lab][name] = z
            trials[lab + "-" + name] = runs
            print(
                lab,
                name,
                z["observed"],
                z["p"],
                z["coin_p"],
                z["only_forward"],
                z["only_reverse"],
                flush=True,
            )
    from intact_spans import save

    save(trials, out / "refrain-direction-trials.json.gz")
    write(result, out / "refrain-direction.json")


if __name__ == "__main__":
    run(*sys.argv[1:3], Path(sys.argv[3]))

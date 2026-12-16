"""The independent marker test. See crossing-plan.md. Source indices start at one."""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

from stage import read
from circle_text import conjunctions
from positions import val
from partners import ab, alpha, idx
from read_streams import family, lang, Pairs
from number_lookup import write
from intact_spans import save

HASHES = (
    "a5a8c78698d513b0c87e9c62cb5a4c7f9c98c7e74b22174a22c8d02812fb60e8",
    "1083622ee6e6818d3e84f7c383eeb854a47daeda39b7502a33271e075e4cb479",
)


def tokens(t):
    return tuple(conjunctions(t).split())


def structure(w, width=1):
    """Needs only token equality. Each occurrence of a branching prefix votes."""
    follows = defaultdict(set)
    for j in range(width, len(w)):
        follows[w[j - width : j]].add(w[j])
    return [j + 1 for j in range(width, len(w)) if len(follows[w[j - width : j]]) > 1]


def remainders(values):
    total = 0
    for x in values:
        assert (
            x >= 0
        )  # The coverage sensitivity allows a lone high hamza to count zero.
        total = (total + x) % 19
        yield total


def build(path):
    corpus, skip = {}, Counter()
    for k, n, t in read(path):
        if not k.startswith("BH"):
            continue
        if k != family(k):
            skip["other_family_member"] += 1
            continue
        w = tokens(t)
        if any(val(x) <= 0 for x in w):
            skip["unvalued"] += 1
            continue
        corpus[k, n] = w
    return corpus, skip


def match(corpus, dest):
    counts = np.zeros((19, 5))
    ledger, candidates = [], defaultdict(list)
    prev = {}
    for (k, n), w in corpus.items():
        a, b = structure(w), structure(w, 2)
        m = list(remainders(map(val, w)))
        hist = np.bincount(m, minlength=19)
        joint = defaultdict(list)
        for i in a:
            joint[m[i - 1]].append(i)
        code = lang(w)
        ledger.append(
            (k, n, len(w), code, a, b, [i + 1 for i, x in enumerate(m) if x == 0])
        )
        counts[:, 0] += hist
        counts[:, 1] += np.bincount([m[i - 1] for i in a], minlength=19)
        counts[:, 2] += hist * len(a) / len(w)
        counts[:, 3] += np.bincount([m[i - 1] for i in b], minlength=19)
        counts[:, 4] += hist * len(b) / len(w)
        for key, positions in joint.items():
            if len(positions) < 4:
                continue
            left = prev.get((k, n - 1, key))
            if left:
                tag, opening = left
                candidates[key].append(
                    dict(
                        pin=k,
                        n=n - 1,
                        language=tag if tag == code else "-",
                        left=opening[-4:],
                        right=positions[:4],
                    )
                )
            prev[k, n, key] = (code, positions)
    save(ledger, dest / "crossing-marks.json.gz")
    stats = [
        dict(
            numeric=int(x),
            joint=int(y),
            expected=round(z, 6),
            excess=round(y - z, 6),
            strict=int(u),
            strict_expected=round(v, 6),
        )
        for x, y, z, u, v in counts
    ]
    info = dict(
        works=len(set(k for k, n in corpus)),
        paragraphs=len(corpus),
        tokens=sum(x[2] for x in ledger),
        branching=sum(len(x[4]) for x in ledger),
        strict_branching=sum(len(x[5]) for x in ledger),
    )
    assert sum(s["joint"] for s in stats) == info["branching"]
    return info, stats, candidates


def null(corpus, dest, observed):
    # Same text and boundaries, shuffled letter assignments throughout a trial.
    vocab = {}
    ids, mask, lengths, sizes = [], [], [], []
    for w in corpus.values():
        ids.extend(vocab.setdefault(x, len(vocab)) for x in w)
        a = structure(w)
        mask.extend([len(ids) - len(w) + j - 1 for j in a])
        lengths.append(len(w))
        sizes.append(len(a))
    ids = np.asarray(ids, dtype=np.int32)
    mask = np.asarray(mask, dtype=np.int32)
    mat = np.zeros((len(vocab), 28), dtype=np.int32)
    for x, i in vocab.items():
        for ch in x:
            mat[i, idx[ch]] += 1
    key = np.array([ab[ch] for ch in alpha], dtype=np.int32)
    assert np.array_equal(mat @ key, list(map(val, vocab)))
    starts = np.cumsum([0] + lengths[:-1], dtype=np.int32)
    ratio = np.array(sizes) / lengths

    def score(key):
        values = (mat @ key % 19)[ids]
        sums = np.cumsum(values, dtype=np.int32)
        offset = sums[starts] - values[starts]
        selected = (sums - np.repeat(offset, lengths)) % 19 == 0
        hits = int(selected[mask].sum())
        expect = (np.add.reduceat(selected, starts, dtype=np.int32) * ratio).sum()
        return hits, float(expect), hits - float(expect)

    hits, expected, base = score(key)
    assert hits == observed["joint"] and abs(expected - observed["expected"]) < 0.00001
    rng = np.random.default_rng(3611907)
    other = [score(rng.permutation(key)) for _ in range(999)]
    over = sum(t[2] >= base - 1e-9 for t in other)
    write(
        dict(
            observed=[hits, expected, base],
            at_least=over,
            p=(over + 1) / 1000,
            quantiles=np.quantile([t[2] for t in other], [0.025, 0.5, 0.975]).tolist(),
            trials=other,
        ),
        dest / "crossing-keys.json",
    )


def train(paths):
    data = {t: Pairs() for t in ("ar", "fa")}
    seen = set()
    for p in paths:
        for k, n, t in read(p):
            if k[:2] not in ("AB", "BB"):
                continue
            w = tokens(t)
            if len(w) < 12 or w in seen:
                continue
            code = lang(w)
            if code in data:
                data[code].add(w)
                seen.add(w)
    return data


def choose(corpus, candidates, models, stats, dest):
    # Never access a right-hand word during ranking.
    for r in range(19):
        cases = candidates[r]
        stats[r]["boundaries"] = dict(Counter(c["language"] for c in cases))
        seen = set()
        for code, cap in [("ar", 4), ("fa", 3)]:
            sub = [c for c in cases if c["language"] == code]
            for c in sub:
                w = corpus[c["pin"], c["n"]]
                left = [w[i - 1] for i in c["left"]]
                c["opening"] = sum(
                    models[code].weight(a, b) for a, b in zip(left, left[1:])
                )
            count = 0
            for c in sorted(sub, key=lambda c: (-c["opening"], c["pin"], c["n"])):
                if count < cap and c["pin"] not in seen:
                    c["rank"] = count + 1
                    seen.add(c["pin"])
                    count += 1
    write([candidates[i] for i in range(19)], dest / "crossing-selection.json")


if __name__ == "__main__":
    mode, original, other, out = sys.argv[1:]
    assert structure(tuple("ABAC")) == [2, 4]
    assert list(remainders([7, 12, 7, 4])) == [7, 0, 7, 11]
    assert (
        tuple(sha256(Path(p).read_bytes()).hexdigest() for p in (original, other))
        == HASHES
    )
    out = Path(out)
    out.mkdir(exist_ok=True)
    corpus, skipped = build(original)
    if mode == "select":
        info, stats, candidates = match(corpus, out)
        models = train((original, other))
        choose(corpus, candidates, models, stats, out)
        write(
            dict(
                input_sha256=HASHES,
                eligible=info,
                excluded=skipped,
                training_edges={k: v.total for k, v in models.items()},
                by_remainder=stats,
            ),
            out / "crossing-counts.json",
        )
    elif mode == "keys":
        import json

        actual = json.loads((out / "crossing-counts.json").read_text())["by_remainder"][
            0
        ]
        null(corpus, out, actual)
    else:
        raise ValueError(mode)

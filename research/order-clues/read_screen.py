"""Rank every eligible intact reading, avoiding answer-key selection.
The same operation is repeated in permuted and shifted controls.
"""

import sys, json
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations, islice
from pathlib import Path
import numpy as np
from read_streams import books, train, CODES, RULES, family, windows, write

TRIALS = 999
SEED = 6248191
SHIFTS = (1, -1, 2, -2, 3, -3, 4, -4, 5, -5)
MICRO = 1000000


@dataclass
class Case:
    pin: str
    group: str
    a: object
    words: tuple
    nxt: tuple
    other: tuple
    shifted: dict


def generate(paths, mode):
    cases = defaultdict(list)
    counts = defaultdict(Counter)
    digest = sha256()
    for b in books(paths, mode):
        for c, a in windows(b, counts):
            label = a.rule + "/" + c
            digest.update(
                (b.k + "\t" + label + "\t" + " ".join(str(i + 1) for i in a.idx) + "\n").encode()
            )
            if c in CODES:
                alt = {}
                for t in SHIFTS:
                    if min(a.idx) + t >= 0 and max(a.idx) + t < len(b.w):
                        alt[t] = b.take([i + t for i in a.idx])
                cases[label].append(
                    Case(b.k, family(b.k), a, b.take(a.idx), b.take(a.next), b.take(a.alt), alt)
                )
    for seq in cases.values():
        seq.sort(key=lambda item: (item.pin, item.a.idx))
    return dict(eligible=counts, positions_hash=digest.hexdigest()), cases


def score(model, w):
    return sum(model.weight(x, y) for x, y in zip(w, w[1:]))


def summarize(model, w):
    edges = list(zip(w, w[1:]))
    return dict(
        n=len(w),
        hash=seqhash(w),
        sum_micro=score(model, w),
        mean_bits=score(model, w) / len(edges) / MICRO,
        supported=sum(model.first[x] >= 5 and model.second[y] >= 5 for x, y in edges),
        seen_pairs=sum(model.pairs[x, y] > 0 for x, y in edges),
    )


def seqhash(w):
    return sha256(" ".join(w).encode()).hexdigest()


def summ(v):
    a = np.sort(np.asarray(v, dtype=np.float64))
    if not len(a):
        return None
    return dict(
        n=len(a),
        mean=float(a.mean()),
        p025=float(a[len(a) // 40]),
        median=float(np.median(a)),
        p975=float(a[min(len(a) - 1, len(a) * 39 // 40)]),
        max=float(a[-1]),
    )


def matrices(seq, model):
    return np.array(
        [[[model.weight(x, y) for y in r.words] for x in r.words] for r in seq], dtype=np.int32
    )


def direct(mat, p):
    return mat[:, p[:-1], p[1:]].sum(axis=1)


def perms(n):
    return np.random.default_rng(SEED + n).permuted(np.tile(np.arange(n), (TRIALS, 1)), axis=1)


def exact(mat, obs):
    """Enumerate every labelled order of a single short reading in batches."""
    n = len(mat)
    it = permutations(range(n))
    ties = ge = total = 0
    best = None
    while True:
        chunk = list(islice(it, 16384))
        if not chunk:
            break
        p = np.array(chunk, dtype=int)
        v = mat[p[:, :-1], p[:, 1:]].sum(axis=1)
        ties += int((v == obs).sum())
        ge += int((v >= obs).sum())
        total += len(v)
        peak = int(v.max())
        if best is None or peak > best:
            best = peak
    return dict(ge=ge, tied=ties, total=total, max_sum_micro=best)


def positions(idx):
    return [i + 1 for i in idx]


def shifted(seq, model, n):
    result = {}
    for s in SHIFTS:
        keep = [i for i, r in enumerate(seq) if s in r.shifted]
        if not keep:
            continue
        values = np.array([score(model, seq[i].shifted[s]) for i in keep])
        ind = int(values.argmax())
        i = keep[ind]
        rule = seq[i].a.rule
        is_fixed = (rule == "after" and s in {-1, -2}) or (rule == "between" and abs(s) == 1)
        result[str(s)] = dict(
            known_marker=is_fixed,
            n=len(keep),
            summary=summ(values / (n - 1) / MICRO),
            index=i,
            hash=seqhash(seq[i].shifted[s]),
            max_tied=int((values == values[ind]).sum()),
        )
    return result


def triples(mat, obs, index):
    out = {}
    for name in ("columns", "blocks"):
        v = []
        for t in permutations(range(3)):
            p = [
                a * 3 + b
                for a in (range(3) if name == "columns" else t)
                for b in (t if name == "columns" else range(3))
            ]
            scores = direct(mat, p)
            v.append(
                dict(
                    order=[i + 1 for i in t],
                    window=int(scores[index]),
                    highest=int(scores.max()),
                    ge=bool(scores[index] >= obs),
                    max_ge=bool(scores.max() >= obs),
                )
            )
        out[name] = v
    return out


def one(mat, seq, i, model, v):
    r = seq[i]
    n = len(r.words)
    out = dict(
        index=int(i),
        pin=r.pin,
        family=r.group,
        positions=positions(r.a.idx),
        marker_hash=seqhash(r.a.marker),
        **summarize(model, r.words),
    )
    assert out["sum_micro"] == int(v[i])
    out["all_orders"] = exact(mat[i], int(v[i]))
    if n == 9:
        out["fixed_orders"] = triples(mat, v[i], i)
    out["shifts"] = {str(s): summarize(model, w) for s, w in r.shifted.items()}
    for name, words, idx in (("next", r.nxt, r.a.next), ("comparison", r.other, r.a.alt)):
        if words:
            out[name] = dict(positions=positions(idx), **summarize(model, words))
    return out


def analyse(seq, model):
    if not seq:
        return {"cases": 0}
    n = len(seq[0].words)
    mat = matrices(seq, model)
    v = direct(mat, list(range(n)))
    winners = np.where(v == v.max())[0].tolist()
    i = winners[0]
    units = defaultdict(list)
    for q, x in zip(seq, v):
        units[q.group].append(int(x))
    denom = (n - 1) * MICRO
    redo = perms(n)
    maxima = []
    for j, p in enumerate(redo):
        new = direct(mat, p)
        if not j:
            example = int(new.argmax())
        maxima.append(int(new.max()))
    ge = sum(x >= int(v[i]) for x in maxima)
    alt = [(int(v[t]), score(model, r.other)) for t, r in enumerate(seq) if r.other]
    nxt = [t for t, r in enumerate(seq) if r.nxt]
    trans = [int(v[j]) for j in nxt]
    after = [score(model, seq[j].nxt) for j in nxt]
    main = one(mat, seq, i, model, v)
    tied = [dict(index=j, pin=seq[j].pin, positions=positions(seq[j].a.idx)) for j in winners]
    out = dict(
        cases=len(seq),
        works=len(set(r.pin for r in seq)),
        families=len(units),
        distinct=len(set(r.words for r in seq)),
        observed=summ(v / denom),
        by_family_max=summ([max(a) / denom for a in units.values()]),
        by_family_mean=summ([sum(a) / len(a) / denom for a in units.values()]),
        main=main,
        ties=tied,
        comparisons=dict(
            n=len(alt),
            wins=sum(a > b for a, b in alt),
            ties=sum(a == b for a, b in alt),
            mean_delta_bits=sum(a - b for a, b in alt) / len(alt) / denom if alt else None,
        ),
        shifted=shifted(seq, model, n),
        continuation=dict(
            n=len(nxt),
            observed=summ(np.asarray(trans) / denom),
            next=summ(np.asarray(after) / denom),
        ),
        permuted=dict(
            trials=len(maxima),
            max_ge=ge,
            tail_plus1=(ge + 1) / (1 + len(maxima)),
            maxima=summ(np.asarray(maxima) / denom),
            first=dict(index=example, order=positions(redo[0].tolist()), sum_micro=maxima[0]),
        ),
    )
    if nxt:
        best = nxt[trans.index(max(trans))]
        out["extendible"] = main if best == i else one(mat, seq, best, model, v)
        out["extendible_ties"] = [u for u in nxt if v[u] == v[best]]
    return out


def run(paths, mode):
    models, desc = train(paths)
    result = dict(
        seed=SEED,
        n_trials=TRIALS,
        note="The main score ranks outputs for blind review. Sums are log2 association in millionths, per pair means are in bits. The order test on a winner is selected. The common-permutation maximum comparison is descriptive. Word positions and slot orders are 1-based. Indices into sorted windows are 0-based. Full series and all ties are reproduced by read_streams.py and generate().",
        **desc,
    )
    for stage in ("explore", "related") if mode == "explore" else ("repeat",):
        info, allcases = generate(paths, stage)
        lab = {}
        for rule in RULES:
            for c in CODES:
                name = rule + "/" + c
                lab[name] = analyse(allcases[name], models[c])
                print(stage, name, lab[name]["cases"], len(lab[name].get("ties", [])), flush=True)
        result[stage] = dict(**info, screens=lab)
    return result


def load(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


if __name__ == "__main__":
    assert sys.argv[3] in ("explore", "repeat")
    write(run(sys.argv[1:3], sys.argv[3]), sys.argv[4])

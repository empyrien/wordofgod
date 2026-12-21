"""Test shared title positions and score the immediate successor separately."""

from collections import Counter, defaultdict
from itertools import combinations
from math import comb
import sys
from pathlib import Path
import numpy as np
from bridge import (
    records,
    catalogue,
    frame_index,
    load,
    KNOWN,
    digest,
    write,
    save,
    val,
)
from refrain import digest as sha
from refrain_factor import keys
from refrain_exact import vector


def groups(text, runs, frames):
    att = defaultdict(set)
    for k, i, j in runs:
        for w in text[k][i + 1 : j]:
            att[w].add(k)
    slots = defaultdict(set)
    halves = [set(), set()]
    term = set()
    halves_by_run = [int(sha("refrain-17/" + k), 16) % 2 for k, i, j in runs]
    for f, types in frames.items():
        for x, y in combinations(sorted(types), 2):
            aa = types[x]
            bb = types[y]
            if len({runs[u][0] for u in aa + bb}) < 2:
                continue
            pair = (x, y)
            slots[pair].add(f)
            if f[-1] == "_":
                term.add(pair)
            for r in (0, 1):
                sub = [
                    {runs[u][0] for u in ls if halves_by_run[u] == r} for ls in (aa, bb)
                ]
                if all(sub) and len(sub[0] | sub[1]) >= 2:
                    halves[r].add(pair)
    counts = {
        "all": set(slots),
        "new": set(slots) - {tuple(sorted(KNOWN))},
        "terminal": term,
        "first": halves[0],
        "reserve": halves[1],
        "both": halves[0] & halves[1],
    }
    eligible = [
        (x, y, val(x))
        for x, y in combinations(sorted(att), 2)
        if val(x) == val(y) and len(att[x] | att[y]) >= 2
    ]
    return counts, eligible, att, slots


def graph(text, runs, frames, out):
    sets, eligible, att, slots = groups(text, runs, frames)
    vocab = sorted(att)
    pos = {s: i for i, s in enumerate(vocab)}
    z = keys(9999, 172136, True) @ np.stack([vector(s) for s in vocab]).T
    assert list(z[0]) == list(map(val, vocab))
    bins = defaultdict(list)
    for i, x in enumerate(vocab):
        bins[len(x), len(att[x]).bit_length()].append(i)
    rng = np.random.default_rng(136172)
    perm = np.tile(z[0], (10000, 1))
    for pool in bins.values():
        if len(pool) > 1:
            perm[1:, pool] = rng.permuted(perm[1:, pool], axis=1)
    equal = []
    for a, b, v in eligible:
        f = sorted(slots.get((a, b), []))
        equal.append(
            dict(
                pair=[a, b],
                value=v,
                works=[len(att[a]), len(att[b])],
                frames=[" ".join(t) for t in f],
                both=(a, b) in sets["both"],
            )
        )
    result = dict(
        vocab=len(vocab),
        movable=sum(len(b) for b in bins.values() if len(b) > 1),
        pairs=equal,
        conditions={},
    )
    sims = {}
    for name, group in sets.items():
        arr = sorted(group)
        summary = {"edges": len(arr)}
        for scheme, values in [("key", z), ("titles", perm)]:
            freq = np.zeros(10000, dtype=np.int32)
            for j in range(0, len(arr), 160):
                sel = arr[j : j + 160]
                m = [pos[a] for a, b in sel]
                n = [pos[b] for a, b in sel]
                freq += (values[:, m] == values[:, n]).sum(axis=1).astype(np.int32)
            assert freq[0] == sum(val(a) == val(b) for a, b in arr)
            summary["hits"] = int(freq[0])
            summary[scheme] = dict(
                mean=float(freq[1:].mean()),
                p=float((freq >= freq[0]).mean()),
                middle=np.quantile(freq[1:], [0.025, 0.975]).tolist(),
            )
            sims[name + "-" + scheme] = freq[1:].tolist()
        result["conditions"][name] = summary
    save(sims, out / "bridge-trials.json.gz")
    return result


def majority(words):
    c = Counter(words)
    return min(c, key=lambda s: (-c[s], s))


def sign(a, b):
    n = a + b
    return sum(comb(n, i) for i in range(a, n + 1)) / 2**n


def score(t):
    # tuples of booleans for linked prediction, matched structural control and modal word
    ss = dict(n=len(t), hits=[sum(row[i] for row in t) for i in range(3)])
    for name, i in [("ranked", 1), ("modal", 2)]:
        win = sum(r[0] and not r[i] for r in t)
        loss = sum(not r[0] and r[i] for r in t)
        ss[name] = dict(win=win, loss=loss, p=sign(win, loss))
    return ss


def successors(text, runs, frames, ledger, out):
    def title(h, a):
        k, i, j = runs[h]
        return text[k][i + a]

    def nextword(h):
        k, i, j = runs[h]
        return text[k][j] if j < len(text[k]) else None

    def before(h):
        k, i, j = runs[h]
        start = i - 1
        if start >= 0 and text[k][start] in ("انك", "وانك", "انه", "وانه"):
            start -= 1
        return text[k][start][-2:] if start >= 0 else ""

    metrics = {}
    fields = []
    for n in [0, 1]:
        counts = Counter()
        pairs = Counter()
        for h, a, b, s, top, control in ledger["links"][str(n)]:
            k, i, j = runs[h]
            w = text[k]
            x = w[i + a]
            words = {nextword(g) for g in top}
            answer = nextword(h)
            counts["opportunities"] += 1
            counts["one_location"] += len(top) == 1
            counts["end_source"] += answer is None
            counts["only_end_target"] += words == {None}
            if len(words) != 1 or None in words:
                continue
            guess = next(iter(words))
            counts["one_word"] += 1
            counts["one_word_correct"] += answer == guess
            if len(top) != 1:
                continue
            counts["single_correct"] += answer == guess
            g = top[0]
            y = title(g, a)
            pair = tuple(sorted((x, y)))
            pairs[pair] += 1
            if n == 0:
                continue
            f = w[i : i + a] + ("_",) + w[i + a + 1 : j]
            others = [
                d
                for z, ls in frames[f].items()
                if z != x
                for d in ls
                if runs[d][0] != k and nextword(d) is not None
            ]
            assert g in others
            pred = majority(map(nextword, control)) if control else None
            mode = majority(map(nextword, others))
            cue = before(h)
            fields.append(
                dict(
                    h=h,
                    a=a,
                    g=g,
                    pair=pair,
                    source=k,
                    known=set(pair) == KNOWN,
                    terminal=i + a == j - 1,
                    shared=s,
                    alternates=b,
                    targets=len(control),
                    rhyme=[
                        x.endswith(cue) and bool(cue),
                        y.endswith(cue) and bool(cue),
                    ],
                    scores=[
                        answer == guess,
                        answer == pred if pred else None,
                        answer == mode,
                    ],
                    digests=[
                        digest(q) if q else None for q in (answer, guess, pred, mode)
                    ],
                )
            )
        metrics[str(n)] = dict(
            counts=counts, unique_by_pair=[[p, c] for p, c in sorted(pairs.items())]
        )
    scores = {}
    for label, choose in [
        ("all", lambda r: True),
        ("new", lambda r: not r["known"]),
        ("terminal", lambda r: r["terminal"]),
        ("disambiguated", lambda r: r["alternates"] > 1),
    ]:
        sub = [r for r in fields if choose(r) and r["targets"]]
        first = {}
        for r in sub:
            first.setdefault(r["source"], r)
        scores[label] = dict(
            all=score([r["scores"] for r in sub]),
            first=score([r["scores"] for r in first.values()]),
        )
    metrics["tests"] = scores
    metrics["rhyme"] = {
        label: dict(
            Counter(
                str(tuple(map(int, r["rhyme"])))
                for r in fields
                if r["terminal"] and r["known"] == known
            )
        )
        for label, known in [("known", True), ("other", False)]
    }
    save(fields, out / "bridge-forecasts.json.gz")
    return metrics


def main(path, out):
    text = records(path)
    runs, excluded = catalogue(text)
    frames = frame_index(text, runs)
    ledger = load(out / "bridge-ledger.json.gz")
    assert ledger["runs"] == [[k, i + 1, j] for k, i, j in runs]
    stat = graph(text, runs, frames, out)
    sc = successors(text, runs, frames, ledger, out)
    write(dict(graph=stat, prediction=sc), out / "bridge-scores.json")
    print(stat["vocab"], len(stat["pairs"]), stat["conditions"])
    print(
        [
            (p["pair"], p["value"], len(p["frames"]), p["both"])
            for p in stat["pairs"]
            if p["frames"]
        ]
    )
    print(sc["0"]["counts"], sc["1"]["counts"])
    print(sc["tests"]["all"], sc["tests"]["new"], sc["rhyme"])


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))

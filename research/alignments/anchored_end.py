"""Test possible placements of a repeated word in a series of titles."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

from greatest import seek, SIX, SEVEN
from repeat_titles import (
    REF,
    ANCHOR,
    ENDING,
    FIRST,
    TARGET,
    WANTED,
    eligible,
    sequences,
)
from title_order import IGNORE
from chart import BY_WORD, WORD, VALUE, components
from materials import family
from six_orders import sets
from sentences import save

REPLACE = str.maketrans("ھہےۃ", "ههية")
REFS = {"BB00011": 129, "BB00171": 12, "BH00033": 79}
RETAIN = tuple(x for x in TARGET if x != ANCHOR)
PAIRS = [(ANCHOR, ENDING), *combinations(RETAIN, 2)]


def summary(rows):
    endings = {k: v["n"] for k, v in seek(rows).items()}
    index = sequences(rows)
    fresh = {t: s for t, loc in index.items() if (s := eligible(t, loc))}
    return dict(
        endings=endings,
        series=len(index),
        sites=sum(map(len, index.values())),
        fresh=len(fresh),
        repeats=sum(len(t) != len(set(t)) for t in fresh),
    )


def near(seq, allow=False):
    pts = {p for pair in PAIRS for p in pair}
    hits = []
    for j, v in enumerate(seq):
        if allow:
            v = v.removeprefix("و")
        if BY_WORD.get(v) in pts:
            hits.append((j + 1, BY_WORD[v]))
    for (i, a), (j, b) in combinations(hits, 2):
        if j - i > 6:
            continue
        for n, pair in enumerate(PAIRS):
            if pair == (a, b):
                yield n, 1, i, j
            if pair == (b, a):
                yield n, -1, i, j


def pair_tests(rows, allow):
    tables = [[] for _ in PAIRS]
    for k, n, s in rows:
        if not any("ال" + WORD[j] in s for j in TARGET):
            continue
        for pos, sign, i, j in near(s.split(), allow):
            tables[pos].append((k, n, i, j, sign))
    out = []
    for pair, t in zip(PAIRS, tables):
        votes = Counter()
        for k, _, _, _, a in t:
            votes[family(k)] += a
        out.append(
            dict(
                pair=pair,
                hits=t,
                forward=sum(a == 1 for *_, a in t),
                reverse=sum(a == -1 for *_, a in t),
                votes=Counter((v > 0) - (v < 0) for v in votes.values()),
            )
        )
    return out


def flame(rows):
    cues = defaultdict(set)
    table = sequences(rows)
    for seq, sites in table.items():
        if WANTED <= set(seq):
            for k, n, _ in sites:
                cues[k].add(n)
    hits = []
    for k, n, t in rows:
        if "النار" not in t or "نورا" not in t:
            continue
        w = t.split()
        for i, s in enumerate(w):
            if s != "النار":
                continue
            for j in range(max(0, i - 5), min(len(w), i + 6)):
                if w[j] == "نورا":
                    hits.append(
                        (
                            k,
                            n,
                            i + 1,
                            j + 1,
                            min((abs(n - m) for m in cues[k]), default=None),
                        )
                    )
    return dict(
        loc=hits,
        forward=sum(i < j for _, _, i, j, _ in hits),
        back=sum(i > j for _, _, i, j, _ in hits),
        near=[v for v in hits if v[-1] is not None and v[-1] <= 3],
    )


def trial(t):
    assert t[0] == t[-1]
    r = t[0]
    group = next(s for s in components(t) if r in s)
    interior = tuple(v for v in t[1:-1] if v in group)
    positions = [interior[:i] + (r,) + interior[i:] for i in range(len(interior) + 1)]
    residual = sum(VALUE[v] for v in group) - len(group) * VALUE[r]
    return dict(component=group, residual=residual, candidates=positions)


def indexed(rows):
    vectors = []
    for k, n, s in rows:
        if "ال" not in s:
            continue
        pairs = [(j + 1, BY_WORD[w]) for j, w in enumerate(s.split()) if w in BY_WORD]
        if len(pairs) >= 3:
            vectors.append((k, n, pairs))
    return vectors


def intervals(data):
    trials = defaultdict(list)
    for k, n, p in data:
        prev = {}
        for j, (last, v) in enumerate(p):
            i = prev.get(v)
            prev[v] = j
            if i is None or j - i + 1 > 19:
                continue
            t = tuple(a for _, a in p[i : j + 1])
            trials[t].append((k, n, p[i][0], last))
    return trials


def filter_t(t, loc, tokens, expose):
    eligible = [e for e in loc if not tokens or e[-1] - e[-2] < 19]
    if expose:
        return eligible
    if frozenset(t) in (WANTED, frozenset(FIRST)):
        return []
    return [z for z in eligible if family(z[0]) not in IGNORE]


def totals(raw, tokens, expose=False):
    tally = Counter()
    calls = []
    for t, loc in raw.items():
        use = filter_t(t, loc, tokens, expose)
        if not use:
            continue
        tally["starts"] += 1
        tally["sites"] += len(use)
        if len(set(t)) < 3:
            continue
        tally["three"] += 1
        distinct = len(set(t)) == len(t) - 1
        tally["different"] += distinct
        v = trial(t)
        if len(v["component"]) < 3:
            continue
        tally["size"] += 1
        tally["clean"] += distinct
        tally["equal"] += v["residual"] == 0
        tally["prediction"] += distinct and v["residual"] == 0
        calls.append(dict(seq=t, distinct=distinct, sites=use, **v))
    return dict(counts=tally, calls=calls)


def find(pred, goals, exclude):
    index = []
    for target in pred["candidates"]:
        selections = []
        for key, n, p in goals:
            if exclude and family(key) in IGNORE:
                continue
            if not any(family(k) != family(key) for k, *_ in pred["sites"]):
                continue
            for h, (lo, j) in enumerate(p):
                if j != target[0]:
                    continue
                seek = 1
                for pos, v in p[h + 1 :]:
                    if pos - lo >= 19:
                        break
                    if v == target[seek]:
                        seek += 1
                        if seek == len(target):
                            continuous = pos - lo + 1 == len(target)
                            whole = continuous and not any(
                                ix in (lo - 1, pos + 1) for ix, _ in p
                            )
                            selections.append((key, n, lo, pos, continuous, whole))
                            break
        index.append(selections)
    return index


def transfers(data):
    out = {}
    goals = [item for records in data.values() for item in records]
    for k, raw in data.items():
        all_spans = intervals(raw)
        out[k] = {}
        for tokens in [True, False]:
            for exposure in [True, False]:
                table = totals(all_spans, tokens, exposure)
                for e in table["calls"]:
                    if e["distinct"] and not e["residual"]:
                        if not exposure and frozenset(e["component"]) in (
                            WANTED,
                            frozenset(FIRST),
                        ):
                            e["unseen_target"] = False
                            table["counts"]["prediction"] -= 1
                            continue
                        e["matches"] = find(e, goals, not exposure)
                out[k][
                    ("raw" if tokens else "chart") + ("-all" if exposure else "-test")
                ] = table
    return out


def conserve(data):
    # A complete chart run at least three words long can be compared with the
    # same connected set inside another longer run, keeping all other words.
    allruns = {}
    for k, seqs in data.items():
        for t, loc in seqs.items():
            if v := eligible(t, loc):
                allruns.setdefault(t, []).extend(v)
    results = []
    for t, loc in allruns.items():
        for group in components(t):
            if len(group) < 3:
                continue
            ordered = tuple(j for j in t if j in group)
            options = [
                (p, sites, p == ordered)
                for p, sites in allruns.items()
                if len(p) < len(t)
                and set(p) == set(group)
                and any(family(a[0]) != family(b[0]) for a in loc for b in sites)
            ]
            results.append(
                dict(group=group, order=ordered, seq=t, loc=loc, targets=options)
            )
    return results


def lead(rows):
    out = []
    for k, n, t in rows:
        if REFS.get(k) != n:
            continue
        w = t.split()
        start = w.index("اسمك")
        before = [(i + 1, BY_WORD[v]) for i, v in enumerate(w[:start]) if v in BY_WORD]
        out.append((k, n, start + 1, before))
    return out


def validate():
    r = tuple(BY_WORD[w] for w in REF)
    assert trial(r)["candidates"][-2] == TARGET
    assert list(near("فالاعلي والابهي".split(), True)) == []
    assert list(near("والاعلي ولفظ الابھي".translate(REPLACE).split(), True)) == [
        (0, 1, 1, 3)
    ]
    rows = [
        ("a", 1, " ".join(REF)),
        ("b", 2, " ".join(SIX)),
        ("a", 4, " ".join(SIX)),
        ("c", 5, " ".join(SEVEN)),
    ]
    y = transfers({"a": indexed(rows)})["a"]["raw-test"]
    assert y["counts"]["prediction"] == 0
    test = transfers({"a": indexed(rows)})["a"]["raw-all"]["calls"]
    p = next(u for u in test if u["seq"] == r)
    assert p["matches"][-2] == [
        ("b", 2, 1, 6, True, True),
        ("c", 5, 1, 7, False, False),
    ]
    assert sum(map(len, p["matches"])) == 2


def run(folder, original, related, q):
    validate()
    alt = {}
    positions = {}
    flames = {}
    streams = {}
    fixed = {}
    cues = []
    for k, rows in sets(folder, original, related, q):
        plain = list(rows)
        v = [(a, n, t.translate(REPLACE)) for a, n, t in plain]
        alt[k] = dict(raw=summary(plain), fold=summary(v))
        if k == "BRL":
            continue
        if k == "BB":
            for a in ("BB00016", "BB00003"):
                s = [r for r in v if r[0] == a]
                positions[a] = [pair_tests(s, mode) for mode in (False, True)]
        sampled = [r for r in v if family(r[0]) not in IGNORE | {family("BB00003")}]
        positions[k] = [pair_tests(sampled, mode) for mode in (False, True)]
        flames[k] = flame(v)
        streams[k] = indexed(v)
        fixed[k] = sequences(v)
        cues.extend(lead(v))
    return dict(
        sensitivity=alt,
        positions=positions,
        fire=flames,
        lead=cues,
        transfers=transfers(streams),
        conserve=conserve(fixed),
    )


if __name__ == "__main__":
    save(Path(sys.argv[5]) / "anchored-end.json.gz", run(*sys.argv[1:5]))

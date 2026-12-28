"""Prospective opening screen for disjoint three-word pieces. Ranks never see pieces 9–12."""

import sys
from collections import Counter, defaultdict
from itertools import pairwise, permutations
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))

from across import lang, paras, tag, vocab, write
from exchange import read
from marks import MODES, props, sites
from packets import prepare
from scales import SKIP, corpus
from strips import reference

NUMBERS = (5, 9, 19, 95, 361)
NAMES = (*MODES, *map(str, NUMBERS))
REPS = 999
ORDERS = list(permutations(range(8)))


def numeric(values):
    edge = {}
    for i in range(3, len(values) - 4):
        v = values[i]
        if v in NUMBERS and edge.get(v, 0) <= i - 3:
            yield str(v), i, i + 1
            edge[v] = i + 5


def mask(out):
    used = defaultdict(set)
    for p in set(SKIP) | {"BH00564"}:
        used[p].add("source")
    for f in ["placesStart-key", "marksStart-key"]:
        for row in read(out, f):
            used[row["work"]].add(f)
    for row in read(HERE.parent / "two-openings" / "data", "available"):
        used[row["work"]].add("available")
    write(
        out,
        "trail-excluded",
        "work reason",
        [[p, " ".join(sorted(u))] for p, u in sorted(used.items())],
    )
    return set(used)


def score(x, y, ref):
    pairs, triples = ref
    return (
        int((x[-1], y[0]) in pairs)
        + int((x[-2], x[-1], y[0]) in triples)
        + int((x[-1], y[0], y[1]) in triples)
    )


def flows(v, ref):
    assert len(v) == 8 and all(len(q) == 3 for q in v)
    return tuple(tuple(score(x, y, ref) for y in v) for x in v)


def grade(m, order=tuple(range(8))):
    return sum(m[i][j] for i, j in pairwise(order))


def ranks(trials, ref, out, reps=REPS):
    maximum = [[0, 0] for _ in range(reps)]
    summaries = []
    winners = {}
    for code, (p, m, lan, seq, ends) in sorted(trials.items()):
        assert len(ends) == 12
        # No ranking function is given any reserved piece.
        blocks = [flows([seq[e + h : e + h + 3] for e in ends[:8]], ref) for h in (0, 1)]
        sa, sb = map(grade, blocks)
        orig = seq[ends[0] : ends[0] + 24]
        assert len(orig) == 24
        prose = grade(flows([orig[i : i + 3] for i in range(0, 24, 3)], ref))
        rank = tag(code)
        for arm, q in enumerate((sa, sb)):
            key = (m, lan, arm)
            item = (-q, rank, code)
            if key not in winners or item < winners[key]:
                winners[key] = item
        summaries.append([code, p, m, lan, " ".join(map(str, ends)), sa, sb, prose])
        rng = Random(int(rank, 16))
        # The same permutation is used for a group's displaced and main arm.
        a, b = blocks
        for r in maximum:
            i, j, k, l, u, v, w, z = ORDERS[rng.randrange(len(ORDERS))]
            x = a[i][j] + a[j][k] + a[k][l] + a[l][u] + a[u][v] + a[v][w] + a[w][z]
            y = b[i][j] + b[j][k] + b[k][l] + b[l][u] + b[u][v] + b[v][w] + b[w][z]
            if x > r[0]:
                r[0] = x
            if y > r[1]:
                r[1] = y
    write(out, "trail-blocks", "id work mark language end_positions main late prose", summaries)
    write(
        out,
        "trail-hist",
        "main late frequency",
        [[*pair, k] for pair, k in sorted(Counter(map(tuple, maximum)).items())],
    )
    tests = []
    for h, title in enumerate(("main", "late", "both")):
        z = max(-v[0] for k, v in winners.items() if k[2] == h or h == 2)
        runs = [q[h] if h < 2 else max(q) for q in maximum]
        above = sum(x > z for x in runs)
        tied = runs.count(z)
        tests.append(
            [
                title,
                len(trials) * (1 if h < 2 else 2),
                z,
                above,
                tied,
                reps,
                (1 + above + tied) / (reps + 1),
            ]
        )
    write(out, "trail-maxima", "arm candidates score above equal draws plus_one", tests)
    print("Full search", tests, flush=True)
    return winners


def chosen(winners, trials, out):
    panel = {}
    report = []
    for (mark, lan, k), (q, rank, code) in sorted(winners.items()):
        name = f"{mark}-{lan}"
        p, _, _, seq, ends = trials[code]
        row = panel.setdefault(name, {})
        vals = [j for e in ends for j in range(e + 1 + k, e + 4 + k)]
        assert max(vals) <= len(seq)
        row["main" if k == 0 else "late"] = (p, vals, 24)
        if k == 0:
            order = sorted(range(12), key=lambda i: (i >= 8, tag(f"mix/{name}/{i}")))
            assert order[:8] != list(range(8)) and order[8:] != list(range(8, 12))
            row["random"] = (p, [j for i in order for j in vals[3 * i : 3 * i + 3]], 24)
        report.append([mark, lan, k, p, code, -q])
    write(out, "trail-winners", "mark language shift work id score", report)
    return panel


def census(raw, out):
    forms, values = vocab(raw)
    omit = mask(out)
    props_ = {i: props(t) for i, t in forms.items()}
    stats = Counter()
    trials = {}
    for p, b, w in corpus(raw):
        if p in omit:
            continue
        pos = defaultdict(list)
        for j, a, x in paras(b, w):
            if len(x) < 8:
                continue
            language = lang([forms[i] for i in x])
            if language not in ("ar", "fa"):
                continue
            for m, i, k in sites([props_[s] for s in x]):
                pos[m, language].append(a + k)
            for m, i, k in numeric([values[s] for s in x]):
                pos[m, language].append(a + k)
        for (m, language), v in sorted(pos.items()):
            key = (m, language, p[:2])
            stats[key, "marks"] += len(v)
            stats[key, "works"] += 1
            stats[key, "trials"] += len(v) // 12
            stats[key, "used"] += int(len(v) >= 12)
            stats[key, "rest"] += len(v) % 12
            for i in range(len(v) // 12):
                ends = tuple(v[12 * i : 12 * i + 12])
                code = f"{p}-{m}-{language}-{i + 1}"
                trials[code] = (p, m, language, w, ends)
    write(
        out,
        "trail-counts",
        "mark language author marks works used trials rest",
        [
            [m, l, a, *[stats[(m, l, a), k] for k in ("marks", "works", "used", "trials", "rest")]]
            for m in NAMES
            for l in ("ar", "fa")
            for a in ("BB", "BH")
        ],
    )
    print("Complete groups", len(trials), "excluded", len(omit), flush=True)
    return trials


def run(raw, out, private):
    trials = census(raw, out)
    winners = ranks(trials, reference(raw), out)
    panel = chosen(winners, trials, out)
    prepare(raw, panel, out, private, "trail", (len(panel) + 1) // 2)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

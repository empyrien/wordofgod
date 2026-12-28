"""Reread every full numerical block, including controls. See all-blocks-plan.md."""

import csv
import random
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

from across import paras, records, source_map, tag, write
from scales import multi


def score(seq, pairs):
    a = sum(t in pairs for t in pairwise(seq[:12]))
    b = sum(t in pairs for t in pairwise(seq[11:]))
    return min(12 * a, 11 * b), a + b


def four(x):
    return zip(x, x[1:], x[2:], x[3:])


def baseline(seq, sizes, allrefs):
    p, i = seq[0]
    if sizes[p] < 24:
        order = list(dict.fromkeys(q for q, k in allrefs))
        p = next(q for q in order[order.index(p) + 1 :] if sizes[q] >= 24)
        i = 1
    i = min(i, sizes[p] - 23)
    return [(p, a) for a in range(i, i + 24)]


def cases(out, raw):
    with (out / "scales-events.csv").open() as h:
        rows = list(csv.DictReader(h))
    ids = {r["work"] for r in rows} | {r["partner"] for r in rows if r["partner"]}
    src = source_map(raw, ids)
    keep = defaultdict(list)
    allrefs = defaultdict(list)
    reasons = defaultdict(Counter)
    for r in rows:
        key = r["stream"], int(r["delta"])
        p = r["work"]
        i, a, t = map(int, (r["pos"], r["start"], r["end"]))
        keep[key].append((p, i))
        allrefs[key[0]].append((p, i))
        w = src[p][1]
        c = reasons[key]
        c["events"] += 1
        if r["partner"]:
            q = r["partner"]
            j, k = int(r["at"]), int(r["par"])
            b = src[q][0][k - 2] if k >= 2 else 0
            c["same"] += int(w[a - 1 : i] == src[q][1][b:j])
            c["first"] += int(i == a and j == b + 1)
        else:
            x = w[a - 1 : i - 1]
            y = w[i:t]
            c["same"] += int(x == y or x == y[::-1])
            c["first"] += int(len(x) == len(y) == 1)
    write(
        out,
        "coincidence",
        "stream delta marks same_prefix_or_flanks first_words_or_short_flanks",
        [[*k, c["events"], c["same"], c["first"]] for k, c in sorted(reasons.items())],
    )
    return src, keep, allrefs


def run(raw, out, priv):
    src, keep, allrefs = cases(out, raw)
    sizes = {k: len(v[1]) for k, v in src.items()}

    def words(seq):
        return tuple(src[p][1][i - 1] for p, i in seq)

    def text(seq):
        return " ".join(src[p][2][i - 1] for p, i in seq)

    blocks = {key: [ls[j : j + 24] for j in range(0, len(ls) - 23, 24)] for key, ls in keep.items()}
    need = {q for v in blocks.values() for seq in v for q in four(words(seq))}
    pairs = set()
    seen = set()
    for p, f, l, b, w in records(raw):
        for _, a, v in paras(b, w):
            if p[:2] == "AB":
                pairs.update(pairwise(v))
            seen.update(q for q in four(v) if q in need)
    rng_total = 999
    globals_ = {0: [(-1, -1)] * 1000, 1: [(-1, -1)] * 1000}
    details = []
    tests = []
    histogram = []
    cards = {}

    def compare(key, scores):
        s = scores[0]
        assert len(scores) == rng_total + 1
        above = sum(z > s for z in scores[1:])
        ties = sum(z == s for z in scores[1:])
        tests.append(
            [*key, *s, above, ties, rng_total, round((above + ties + 1) / (rng_total + 1), 4)]
        )
        for z, n in sorted(Counter(scores[1:]).items()):
            histogram.append([*key, *z, n])

    for (key, d), v in sorted(blocks.items()):
        if not v:
            continue
        best = [(-1, -1)] * 1000
        group = f"{key}-{d}"
        win = None
        for n, seq in enumerate(v, 1):
            vals = words(seq)
            ref = baseline(seq, sizes, allrefs[key])
            s = score(vals, pairs)
            t = score(words(ref), pairs)
            nb = sum(a == b and i + 1 == j for ((a, i), (b, j)) in pairwise(seq))
            direct = [q in pairs for q in pairwise(vals)]
            details.append(
                [
                    key,
                    d,
                    n,
                    sum(direct[:11]),
                    sum(direct[11:]),
                    *s,
                    nb,
                    sum(k in seen for k in four(vals)),
                    *t,
                    tag(text(seq)),
                ]
            )
            if s > best[0]:
                win = n
            best[0] = max(best[0], s)
            rand = random.Random("blocks/" + group + "/" + str(n))
            for iteration in range(1, rng_total + 1):
                x = list(vals)
                rand.shuffle(x)
                best[iteration] = max(best[iteration], score(x, pairs))
        globals_[d] = [max(t, x) for t, x in zip(globals_[d], best)]
        compare((key, d, len(v), win), best)
        if len(v) > 1 and win != 1:
            selected = v[win - 1]
            perm = sorted(enumerate(selected), key=lambda i: tag(f"ordering/{group}/{i[0]}"))
            cards[group] = {
                "winner": selected,
                "random": [r for idx, r in perm],
                "prose": baseline(selected, sizes, allrefs[key]),
            }
    for d, z in globals_.items():
        compare(("all", d, sum(len(v) for (k, t), v in blocks.items() if t == d), ""), z)
    write(
        out,
        "blocks",
        "stream delta block first tail balance total neighbors quads prose_balance prose_total sha256",
        details,
    )
    write(
        out,
        "ranks",
        "stream delta blocks best balance total above tied draws tail_probability",
        tests,
    )
    write(out, "histogram", "stream delta blocks best balance total count", histogram)
    multi(cards, "winners", 3, priv, out, src)
    print(len(details), len(cards), tests[-2:])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

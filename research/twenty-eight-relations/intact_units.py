"""Retain real local letter order before doing each exact rearrangement."""

from collections import Counter, defaultdict
import sys
from random import Random
from statistics import median
from language import estimates, scores, trial, N, PAIR
from names import write, dump
from read import rows

SEED = 930517


def compare(items, pool, score, keep):
    maximum = [-float("inf")] * (N + 1)
    observations = []
    for key, r in items:
        s, mu, sd, z, p = trial(r, pool[key], score)
        observations.append([key, r["methods"], keep, s, round(mu, 6), round(sd, 6), z[0], p])
        maximum = list(map(max, maximum, z))
    return observations, maximum


def permutations(raw, w, rng):
    a = [raw[j : j + w] for j in range(0, len(raw), w)]
    z = [raw]
    for _ in range(N):
        rng.shuffle(a)
        z.append("".join(a))
    return z


def conservation(order):
    def count(k, d):
        return sum(
            all(order[j + h] - order[j] == d * h for h in range(1, k))
            for j in range(len(order) - k + 1)
        )

    return [count(k, d) for k in (2, 3, 4) for d in (1, -1)]


def controls(raw, reserve, rng):
    n = len(raw)
    eligible = [(k, p, s) for k, p, s in reserve if len(s) >= n]
    c = []
    while len(c) < 100:
        rng.shuffle(eligible)
        for key, para, s in eligible[: 100 - len(c)]:
            i = rng.randrange(len(s) - n + 1)
            c.append((key, para, i + 1, s[i : i + n]))
    return c


def main(folder):
    _, _, grams, ctx, reserve = estimates(folder)
    score = scores(grams, ctx)
    items = [
        (int(r["no"]), r)
        for r in rows("readings.csv")
        if int(r["n"]) >= 12 and "plain" not in r["methods"].split()
    ]
    src = {k: r["letters"] for k, r in items}
    lang = {(int(r["no"]), r["methods"]): r for r in rows("language.csv")}
    rng = Random(SEED)
    refs = {k: controls(s, reserve, rng) for k, s in sorted(src.items())}
    write(
        "intact-controls.csv",
        "no id paragraph letter count occurrences",
        [
            (k, *p, len(src[k]), v)
            for k in sorted(src)
            for p, v in Counter(t[:3] for t in refs[k]).items()
        ],
    )
    metrics = []
    for k, r in items:
        order = [int(a) - 1 for a in r["positions"].split(" / ")[0].split()]

        def loss(s):
            a = "".join(s[j] for j in order)
            if r["methods"].startswith("paired-"):
                a = a.translate(PAIR)
            return score(s) - score(a)

        d = loss(src[k])
        ref = [loss(s) for *_, s in refs[k]]
        matches = sum(t <= d for t in ref)
        metrics.append(
            (
                k,
                r["id"],
                r["where"],
                r["methods"],
                len(order),
                *conservation(order),
                round(d, 6),
                round(median(ref), 6),
                matches,
            )
        )
    write(
        "intact.csv",
        "no id paragraph methods n same2 reversed2 same3 reversed3 same4 reversed4 loss median_loss_reference controls_losing_as_little",
        metrics,
    )
    diags = defaultdict(dict)
    perm = []
    for w in (2, 4):
        pool = {k: permutations(s, w, rng) for k, s in sorted(src.items())}
        res, mx = compare(items, pool, score, w)
        diags[w] = {
            "global": sum(v >= mx[0] for v in mx) / len(mx),
            "maximum": round(mx[0], 6),
            "kept": [],
            "pass": [],
        }
        for row in res:
            k, m = row[:2]
            adj = sum(x >= row[6] for x in mx) / len(mx)
            row[6] = round(row[6], 6)
            row.append(adj)
            if adj <= 0.05:
                diags[w]["pass"].append((k, m))
            if float(lang[k, m]["max_p"]) <= 0.05:
                diags[w]["kept"].append((k, m, row[-2], adj))
            perm.append(row)
    write("intact-tests.csv", "no methods block score mean sd z raw_p max_p", perm)
    dump(
        "intact.json",
        dict(
            seed=SEED,
            sources=len(src),
            readings=len(items),
            original_shuffles=N,
            controls=100,
            tests=dict(diags),
        ),
    )


if __name__ == "__main__":
    main(sys.argv[1])

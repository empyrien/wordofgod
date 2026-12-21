"""Check unspaced language on fixed readings. The score detects familiarity, not interpretation."""

from collections import Counter, defaultdict
from math import log, ceil
from statistics import mean, pstdev, median
from pathlib import Path
from random import Random
import sys

from names import write, dump
from read import rows
from sources import inv, commentary
from rectangle import ABC
from tables import counterpart

N = 999
C = 100
SEED = 803351
PAIR = str.maketrans(counterpart(ABC))


def estimates(folder):
    folder = Path(folder)
    metadata = commentary.ab_catalog(folder)
    corpus = sorted(
        (file[:-4], raw)
        for archive in inv.SNAPSHOT["sha256"]
        if archive.startswith("original-")
        for file, raw in inv.contents(folder, archive)
        if file.endswith(".txt") and file[:-4] in metadata
    )
    assert len(corpus) == len({k for k, v in corpus}) > 100
    train = Counter()
    grams = [Counter() for _ in range(5)]
    ctx = [Counter() for _ in range(4)]
    reserve = []
    for i, (key, raw) in enumerate(corpus, 1):
        for n, para in enumerate(inv.paragraphs(raw), 1):
            words = inv.normalize(para).split()
            joined = "".join(words)
            if i % 10 == 0:
                if len(joined) >= 12:
                    reserve.append((key, n, joined))
                continue
            train.update(words)
            grams[1].update(joined)
            for k in (2, 3, 4):
                grams[k].update(joined[j : j + k] for j in range(len(joined) - k + 1))
    for k in (1, 2, 3):
        for group, v in grams[k + 1].items():
            ctx[k][group[:-1]] += v
    return len(corpus), train, grams, ctx, reserve


def scores(grams, ctx):
    den = sum(grams[1].values()) + len(grams[1]) + 1
    cache = {}

    def prob(s):
        if len(s) == 1:
            return (grams[1][s] + 1) / den
        return (grams[len(s)][s] + 5 * prob(s[1:])) / (ctx[len(s) - 1][s[:-1]] + 5)

    def score(s):
        total = 0.0
        for i in range(1, len(s) + 1):
            group = s[max(i - 4, 0) : i]
            if group not in cache:
                cache[group] = log(prob(group))
            total += cache[group]
        return round(total / len(s), 12)

    return score


def divide(train):
    total = sum(train.values())
    word = {t: log(float(cnt) / total) for t, cnt in train.items()}
    # A single letter with no lexical analysis incurs the cost of a singleton
    # plus a log(32) penalty rather than permitting silent omission.
    outside = -log(32 * total)
    limit = max(map(len, word))

    def segment(text):
        best = [(0.0, 0, [])] + [None] * len(text)
        for i in range(1, len(text) + 1):
            a, b, c = best[i - 1]
            ans = (a + outside, b + 1, c + ["[" + text[i - 1] + "]"])
            for j in range(max(0, i - limit), i):
                part = text[j:i]
                if part not in word:
                    continue
                a, b, c = best[j]
                if a + word[part] > ans[0]:
                    ans = (a + word[part], b, c + [part])
            best[i] = ans
        cost, brackets, tokens = best[-1]
        joined = "".join(tokens).replace("[", "").replace("]", "")
        assert joined == text
        return round(cost / len(text), 5), brackets, " ".join(tokens)

    return segment


def benchmarks(reserve, score, lengths):
    rng = Random(SEED + 1)
    rows = []
    status = {}
    for n in sorted(lengths):
        eligible = [r for r in reserve if len(r[2]) >= n]
        assert len(eligible) >= C
        blob = []
        for pin, para, s in rng.sample(eligible, C):
            i = rng.randrange(len(s) + 1 - n)
            text = s[i : i + n]
            t = list(text)
            rng.shuffle(t)
            good, bad = score(text), score("".join(t))
            rows.append((n, pin, para, i + 1, round(good, 6), round(bad, 6), int(good > bad)))
            blob.append((good, bad))
        lim = sorted(f for f, g in blob)[ceil(C / 10) - 1]
        status[n] = dict(
            threshold=lim,
            genuine_wins=sum(g > b for g, b in blob),
            eligible=len(eligible),
            genuine_median=round(median(g for g, b in blob), 5),
            mixed_median=round(median(b for g, b in blob), 5),
            mixed_pass=sum(b >= lim for g, b in blob),
        )
    write("validation.csv", "n id paragraph character score shuffled higher", rows)
    return status


def trial(r, base, score):
    order = [int(v) - 1 for v in r["positions"].split(" / ")[0].split()]
    paired = r["methods"].startswith("paired-")

    def apply(s):
        a = "".join(s[j] for j in order)
        return a.translate(PAIR) if paired else a

    assert apply(base[0]) == r["output"]
    scores = [score(apply(s)) for s in base]
    mu = mean(scores)
    sd = pstdev(scores)
    z = [(q - mu) / sd if sd else 0 for q in scores]
    return scores[0], mu, sd, z, sum(a >= scores[0] for a in scores) / (N + 1)


def main(collection):
    group = defaultdict(list)
    cases = rows("readings.csv")
    total, train, grams, ctx, reserve = estimates(collection)
    score = scores(grams, ctx)
    split = divide(train)
    for i, r in enumerate(cases):
        if int(r["n"]) >= 12:
            group[int(r["no"])].append((i, r))
    thresh = benchmarks(reserve, score, {int(v["n"]) for v in cases if int(v["n"]) >= 12})
    rng = Random(SEED)
    trials = {}
    allmax = [float("-inf")] * (N + 1)
    used = 0
    for key, items in sorted(group.items()):
        raw = items[0][1]["letters"]
        base = [raw]
        for _ in range(N):
            a = list(raw)
            rng.shuffle(a)
            base.append("".join(a))
        for i, r in items:
            assert r["letters"] == raw
            family = "plain" not in r["methods"].split()
            observed, mu, sd, z, p = trial(r, base, score)
            if family:
                used += 1
                allmax = [max(x, y) for x, y in zip(allmax, z)]
            trials[i] = (family, observed, mu, sd, z[0], p)
    result = []
    stats = defaultdict(Counter)
    transcript = [
        "no id at kind n methods text markov mean sd z raw_p max_p bonferroni above_bottom_tenth division_score unknown suggested_spaces"
    ]
    for i, r in enumerate(cases):
        nums = [""] * 8
        segment = split(r["output"])
        if i in trials:
            family, v, mu, sd, z, p = trials[i]
            adj = sum(x >= z for x in allmax) / (N + 1)
            limit = min(1, p * used)
            hit = v >= thresh[int(r["n"])]["threshold"]
            d = stats["recombined" if family else "original"]
            d["n"] += 1
            d["above"] += hit
            d["parseable"] += segment[1] == 0
            if family:
                d["max05"] += adj <= 0.05
                d["bonf05"] += limit <= 0.05
            nums = [round(u, 6) for u in (v, mu, sd, z)] + [
                p,
                adj if family else "",
                round(limit, 6) if family else "",
                int(hit),
            ]
        result.append(
            (
                int(r["no"]),
                r["id"],
                r["where"],
                r["kind"],
                r["n"],
                r["methods"],
                r["output"],
                *nums,
                *segment,
            )
        )
    write("language.csv", transcript[0], result)
    write(
        "maxima.csv", "shuffle maximum_standardized", [(k, round(v, 8)) for k, v in enumerate(allmax)]
    )
    dump(
        "language.json",
        dict(
            train_plus_reserve=total,
            reserved_paragraphs=len(reserve),
            training_words=sum(train.values()),
            vocabulary=len(train),
            lengths=thresh,
            shuffles=N,
            seed=SEED,
            counts=stats,
            comparisons=used,
            calibration_wins=sum(v["genuine_wins"] for v in thresh.values()),
            calibration_n=C * len(thresh),
            global_p=sum(v >= allmax[0] for v in allmax) / (N + 1),
        ),
    )


if __name__ == "__main__":
    main(sys.argv[1])

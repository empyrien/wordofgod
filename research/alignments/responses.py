"""Doubled and ordinary replies following an explicit question."""

from pathlib import Path
from collections import defaultdict, Counter
from itertools import groupby
import sys
import numpy as np
from refrains import POEM
from materials import family, cache, stable, save, holm
from structures import stats

WORDS = {"الست", "والست", "فالست"}
SPLIT = {"ا", "وا", "فا"}
WIDTH = (30, 12, 60)


def question(x):
    return any(
        w in WORDS or (w == "لست" and i and x[i - 1] in SPLIT) for i, w in enumerate(x)
    )


def replies(w):
    i = 0
    while i < len(w):
        if w[i] != "بلي":
            i += 1
            continue
        paired = w[i : i + 3] == ["بلي", "ثم", "بلي"]
        stop = i + 1 + 2 * paired
        yield i, stop, paired
        i = stop


def collect(path):
    rows = defaultdict(list)
    excluded = Counter()
    seen = set()
    for k, g in groupby(cache(path), lambda r: r[0]):
        pars = [(n, t) for _, n, t in g]
        if not k.startswith(("BB", "BH")) or not any("بلي" in s for _, s in pars):
            continue
        w = " ".join(t for _, t in pars).split()
        loc = None
        for i, end, d in replies(w):
            if family(k) == family(POEM):
                excluded["source"] += 1
                continue
            if k != family(k):
                excluded["related"] += 1
                continue
            # Exclude the response itself from identity. Use up to 30 words on both sides.
            context = stable(
                " ".join(w[max(0, i - 30) : i]) + " | " + " ".join(w[end : end + 30])
            )
            if (k[:2], context) in seen:
                excluded["overlap"] += 1
                continue
            seen.add((k[:2], context))
            if loc is None:
                loc = [(n, j + 1) for n, t in pars for j in range(len(t.split()))]
            rows[k].append(
                dict(
                    position=loc[i],
                    end=loc[end - 1],
                    double=d,
                    question={str(n): question(w[max(0, i - n) : i]) for n in WIDTH},
                    seen=min(60, i),
                    context=context,
                )
            )
    return rows, excluded


def compare(data, author, n, rng, draws=19999):
    total = Counter()
    informative = {}
    common = Counter()
    trials = np.zeros(draws + 1, dtype=int)
    for k, v in data.items():
        if not k.startswith(author):
            continue
        c = Counter(
            ("double" if x["double"] else "single")
            + ("_question" if x["question"][str(n)] else "_other")
            for x in v
        )
        total.update(c)
        a = c["double_question"] + c["double_other"]
        if 0 < a < len(v):
            common.update(c)
            q = c["double_question"] + c["single_question"]
            if 0 < q < len(v):
                informative[k] = c
                trials[0] += c["double_question"]
                # Exactly the law of the overlap under a uniform subset of a slots.
                trials[1:] += rng.hypergeometric(q, len(v) - q, a, size=draws)
    return dict(
        count=total,
        shared_works=common,
        informative=informative,
        overlap=stats(trials) if informative else None,
    )


def run(path):
    data, removed = collect(path)
    rng = np.random.default_rng(184708)
    tests = {a: {str(n): compare(data, a, n, rng) for n in WIDTH} for a in ["BB", "BH"]}
    p = {
        a + "." + n: v["overlap"]["p"]
        for a, t in tests.items()
        for n, v in t.items()
        if v["overlap"]
    }
    return dict(tests=tests, holm=holm(p), excluded=removed, events=data)


if __name__ == "__main__":
    path, folder = map(Path, sys.argv[1:])
    save(folder / "responses.json", run(path))

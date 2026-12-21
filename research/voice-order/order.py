"""Reconstruct a gate from four bags of endings. Run with a pinned PI collection."""
from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from itertools import permutations
from math import fsum, log, prod
from pathlib import Path
import csv
import json
import re
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
ALL = tuple(permutations(range(4)))
PAIR = ((0, 1, 2, 3), (0, 1, 3, 2))
EPS = 1e-10


def study(which):
    spec = spec_from_file_location(which, HERE.parent / (which + "-modes-rhyme") / "measure.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def features(module, section):
    paras = dict(section["paras"])
    return [(i, w[-1], w[-2:], module.fold(paras[i]).split()[-2][-1])
            for i, w in module.endings(section["paras"])]


def data(collection):
    five, names = study("five"), study("names")
    training = [
        [features(five, s) for s in day["sections"][:4]]
        for day in five.segment(five.load(collection))
    ]
    assert len(training) == 12 and min(len(s) for day in training for s in day) >= 3
    groups, exclusions = [], []
    for g in names.segment(names.load(collection)):
        if not g["eligible"]:
            exclusions.append([g["marker"], "incomplete or unordered section markers"])
            continue
        sections = [features(names, s) for s in g["sections"]]
        minimum = min(map(len, sections))
        if minimum == 0:
            exclusions.append([g["marker"], "empty section after paragraph screen"])
            continue
        m = re.search(r"واحد\s+(\d+)\s+باب\s+(\d+)", g["label"])
        groups.append(dict(marker=g["marker"], vahid=int(m[1]), gate=int(m[2]),
                           set="primary" if minimum >= 3 else "short",
                           implicit_first=g["implicit_first"], sections=sections))
    assert sum(g["set"] == "primary" for g in groups) == 56
    return training, groups, exclusions


def letters(section, mode):
    if mode == "three":
        section = section[:3]
    i = {"end": 1, "two": 2, "interior": 3, "three": 1}[mode]
    return [row[i] for row in section]


def train(training, mode):
    counts = [Counter(x for day in training for x in letters(day[j], mode)) for j in range(4)]
    support = set().union(*counts)
    logp = []
    for row in counts:
        denom = sum(row.values()) + len(support) + 1
        logp.append({x: log((row[x] + 1) / denom) for x in sorted(support) + [None]})
    return counts, logp


def matrix(sections, mode, logp):
    # Receives only four bags of features. Neither header nor original position is a predictor.
    bags = [letters(s, mode) for s in sections]
    return [[fsum(row.get(x, row[None]) for x in bag) / len(bag) for row in logp] for bag in bags]


def solve(scores, orders):
    # Order gives the indices of observed sections to place in slots 1..4.
    ranked = sorted(((fsum(scores[p[j]][j] for j in range(4)), p) for p in orders), reverse=True)
    winners = [p for score, p in ranked if ranked[0][0] - score <= EPS]
    return dict(best=[''.join(str(i + 1) for i in p) for p in winners],
                gap=round(ranked[0][0] - ranked[1][0], 12),
                order_scores={''.join(str(i+1) for i in p): round(score, 12) for score, p in ranked})


def exact(grouped, labels):
    # One common permuted assignment per váḥid. Zero successes for tied guesses.
    dist = Counter({0: 1})
    for vh in sorted(grouped):
        block = Counter(grouped[vh][key] for key in labels)
        new = Counter()
        for a, ca in dist.items():
            for b, cb in block.items():
                new[a+b] += ca*cb
        dist = new
    n = sum(dist.values())
    assert n == len(labels) ** len(grouped)
    observed = sum(group["1234"] for group in grouped.values())
    extreme = sum(times for hits, times in dist.items() if hits >= observed)
    return dict(hits=observed, null_mean=sum(k*v for k, v in dist.items()) / n,
                p=extreme/n, numerator=extreme, denominator=n, distribution=dict(sorted(dist.items())))


def summarize(rows, pair=False):
    labels = [''.join(str(i+1) for i in p) for p in (PAIR if pair else ALL)]
    grouped = defaultdict(Counter)
    for row in rows:
        guesses = row["last_pair" if pair else "full"]["best"]
        grouped[row["vahid"]][guesses[0] if len(guesses) == 1 else "tie"] += 1
    return {**exact(grouped, labels), "gates": len(rows),
            "tied": sum(v["tie"] for v in grouped.values()),
            "by_vahid": {k: {"hits": v["1234"], "n": sum(v.values()), "ties": v["tie"]}
                         for k,v in sorted(grouped.items())}}


def both(scores):
    full, last = solve(scores, ALL), solve(scores, PAIR)
    return dict(full=full, last_pair=last, log_means=[[round(v, 12) for v in row] for row in scores])


def run(training, groups):
    results, models = {}, {}
    for mode in ["end", "two", "interior", "three"]:
        counts, logp = train(training, mode)
        models[mode] = counts
        for sample in ["primary", "short"]:
            if mode == "three" and sample == "short":
                continue
            rows = []
            for g in groups:
                if g["set"] != sample:
                    continue
                scores = matrix(g["sections"], mode, logp)
                ans = both(scores)
                # Relabeling arbitrary input order must only relabel the winning set.
                order = (2, 0, 3, 1)
                other = solve([scores[i] for i in order], ALL)["best"]
                assert sorted(''.join(str(1+order[int(i)-1]) for i in p) for p in other) == sorted(ans["full"]["best"])
                g[mode] = ans
                rows.append(g | ans)
            if rows:
                results[mode + "_" + sample] = {"full": summarize(rows), "pair": summarize(rows, True)}
    ps = sorted(results["end_primary"].values(), key=lambda r: r["p"])
    ps[0]["holm"] = min(1, 2*ps[0]["p"])
    ps[1]["holm"] = max(ps[0]["holm"], ps[1]["p"])
    return dict(results=results, counts=models)


def main(collection):
    training, groups, exclusions = data(collection)
    out = run(training, groups)
    out["skipped"] = exclusions
    for mode, d in out["results"].items():
        print(mode, *(f'{k} {r["hits"]}/{r["gates"]}, {r["tied"]} ties, E={r["null_mean"]:.2f}, p={r["p"]:.6g}'
                      for k,r in d.items()))
    for name, content in [("results", out), ("orders", groups), ("training", training)]:
        (HERE / (name + ".json")).write_text(json.dumps(content, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

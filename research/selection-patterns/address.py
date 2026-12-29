"""Select the best next three steps across all admitted BB sites. Later words are not scored."""

import sys
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from random import Random

from blind import results
from edits import expand, key, pairs
from patterns import LABELS, words
from sample_texts import source_map, table, tag, write
from strips import reference

N = 9999
SEED = 142851
ORDERS = tuple(permutations(range(3)))


def edges(steps):
    return tuple(sum(n for g, n in steps[:k]) for k in range(3, len(steps)))


def score(text, cuts, ref):
    two, three = ref
    return sum(
        int(text[j - 1 : j + 1] in two)
        + int(text[j - 2 : j + 1] in three)
        + int(text[j - 1 : j + 2] in three)
        for j in cuts
    )


def grades(dest, original, following, ref):
    rows = []
    for order in ORDERS:
        steps = original + tuple(following[i] for i in order)
        pos = expand(steps)
        text = tuple(dest[i - 1] for i in pos)
        # The continuous excerpt begins at the same word with the same cut indices.
        uninterrupted = tuple(dest[pos[0] - 1 : pos[0] - 1 + len(pos)])
        assert len(text) == len(uninterrupted)
        rows.append((score(text, edges(steps), ref), score(uninterrupted, edges(steps), ref)))
    return tuple(zip(*rows))


def simulate(competitors, out, reps=N):
    rng = Random(SEED)
    sites = sorted({p for r in competitors.values() for p, v in r})

    def maxima(order):
        best = [max(v[order[p]] for p, v in rows) for rows in competitors.values()]
        return sum(best), max(best)

    natural = maxima(dict.fromkeys(sites, 0))
    hist = Counter(maxima({p: rng.randrange(6) for p in sites}) for _ in range(reps))
    write(
        out,
        "address-draws",
        "sum maximum frequency",
        [[*pair, n] for pair, n in sorted(hist.items())],
    )
    report = []
    for j, stat in enumerate(["mean", "maximum"]):
        den = len(competitors) if j == 0 else 1
        eq = sum(n for pair, n in hist.items() if pair[j] == natural[j])
        gt = sum(n for pair, n in hist.items() if pair[j] > natural[j])
        mean = sum(pair[j] * n for pair, n in hist.items()) / (reps * den)
        report.append(
            [
                stat,
                len(competitors),
                len(sites),
                natural[j] / den,
                mean,
                gt,
                eq,
                reps,
                (1 + gt + eq) / (1 + reps),
            ]
        )
    write(
        out,
        "address-test",
        "stat targets sites observed null_mean above ties reps plus_one",
        report,
    )
    return report


def choose(raw, out):
    admitted = {k for label in LABELS for k, v in results(out, label).items() if v["pass"]}
    targets = {r["id"]: r for r in table(out, "targets")}
    matches = defaultdict(list)
    for r in table(out, "sources"):
        matches[r["pattern"]].append(r)
    locations = [
        (r, site)
        for r in table(out, "matches")
        if (r["item"], "edit") in admitted
        for site in matches[r["edit"]]
    ]
    works = {r["pin"] for r in targets.values()} | {s["pin"] for r, s in locations}
    src = source_map(raw, works)
    ref = reference(raw)
    counts = words(raw)
    prior = {(d["item"], d["bb"], d["first"]) for d in table(out, "starts")}
    winners = {}
    archive = []
    by_target = defaultdict(list)
    for r, s in locations:
        item = r["item"]
        t = r["target"]
        d = targets[t]
        cell = d["set"] + d["lang"]
        p = d["pin"]
        bb = s["pin"]
        at = int(s["first"])
        pos = int(d["offset"])
        original = pairs(r["edit"])
        label = tag(f"compete/{item}/{bb}/{at}")
        end = src[bb][0][int(s["paragraph"]) - 1]
        segment = tuple(counts[x] for x in src[bb][1][at - 1 : min(end, at + 5)])
        assert segment[:3] == original
        extra = segment[3:]
        decision = "eligible"
        if s["family"] == d["family"]:
            decision = "shared"
        elif len(extra) != 3:
            decision = "short"
        elif any(min(x) < 1 for x in extra):
            decision = "unknown"
        elif expand(segment)[-1] > int(d["words"]):
            decision = "destination"
        values = [""] * 6
        prose = [""] * 6
        overlap = int((item, bb, str(at)) in prior)
        line = [cell, t, item, p, bb, s["paragraph"], at, r["edit"], key(extra), overlap, label]
        if decision == "eligible":
            dest = src[p][1][pos : pos + int(d["words"])]
            values, prose = grades(dest, original, extra, ref)
            by_target[t].append(((bb, at), values))
            for arm, k in (("main", 0), ("rival", 5)):
                rank = (-values[k], label)
                if (cell, arm) not in winners or rank < winners[cell, arm][0]:
                    winners[cell, arm] = (rank, line + [arm, values[k]])
        archive.append(line + [decision, *values, *prose])
    heads = "cell target item pin bb paragraph first pattern following overlap priority"
    write(
        out,
        "address-scan",
        heads
        + " status "
        + " ".join(x + "".join(str(i + 1) for i in v) for x in ("s", "p") for v in ORDERS),
        archive,
    )
    write(out, "address-best", heads + " arm score", [v[1] for k, v in sorted(winners.items())])
    print("Eligible", Counter(r[11] for r in archive), "finalists", len(winners))
    if by_target:
        print(simulate(by_target, out))


if __name__ == "__main__":
    choose(*map(Path, sys.argv[1:3]))

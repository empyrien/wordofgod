"""Apply the selected alignment to the other Tablet without seeing its second halves."""

import sys
from collections import defaultdict, Counter
from fractions import Fraction
from pathlib import Path
from random import Random

from blind import pack, shuffled, string
from fold_edit import codes, positions
from sample_texts import table, tag, write


def counterpart(left, h, order):
    assert order in ("mirror", "parallel")
    return left if order == "parallel" else tuple(h + 1 - x for x in left[::-1])


def validate(out):
    half = {r["item"]: int(r["half"]) for r in table(out, "fold-sites")}
    tasks = {r["name"]: r for r in table(out, "fold-tasks")}
    submissions = defaultdict(set)
    count = Counter()
    status = []
    for r in table(out, "fold-proposals"):
        pack_name = r["packet"]
        p = tasks[pack_name]
        item = r["item"]
        assert item in p["items"].split()
        h = half[item]
        n = 6 if item[0] == "H" else 3
        labels = codes(item, h * n // 3, p["panel"])
        pairs = {x: i for i, x in enumerate(labels, 1)}
        flat = tuple(pairs.get(k, 0) for k in r["codes"].split())
        left = flat[:3]
        right = tuple(z - h for z in flat[3:])
        reason = r["flag"]
        if reason == "labels":
            if len(flat) != n:
                reason = "size"
            elif not all(1 <= v <= h for v in left + right):
                reason = "wrong_half_or_unknown"
            elif any(sorted(set(part)) != list(part) for part in (left, right)):
                reason = "order"
            elif count[pack_name, item] >= 3:
                reason = "excess"
            elif (left, right) in submissions[item]:
                reason = "repeat"
            else:
                count[pack_name, item] += 1
                submissions[item].add((left, right))
                reason = "ok"
        status.append([pack_name, item, r["line"], string(left), string(right), reason])
    write(out, "fold-status", "packet item line left right reason", status)
    return half, {k: sorted(v) for k, v in submissions.items()}


def score(half, items, offset=0):
    parallel = mirror = 0
    for left, right in items:
        moved = tuple((k - 1 + offset) % half + 1 for k in right)
        parallel += sum(i == j for i, j in zip(left, moved))
        mirror += sum(i == j for i, j in zip(counterpart(left, half, "mirror"), moved))
    return parallel, mirror


def choose(out, half, proposals):
    usable = {k: v for k, v in sorted(proposals.items()) if k[0] == "H" and v}
    if not usable:
        return None
    cache = []
    counts = []
    for item, items in usable.items():
        h = half[item]
        by = []
        for shift in range(-10, 11):
            a, b = score(h, items, shift)
            by.append((Fraction(a, len(items)), Fraction(b, len(items))))
        cache.append(by)
        tot = score(h, items)
        triples = [
            sum(counterpart(a, h, method) == b for a, b in items)
            for method in ("parallel", "mirror")
        ]
        counts.append([item, h, len(items), *tot, *triples])
    write(out, "fold-counts", "item half edits parallel mirror parallel_full mirror_full", counts)
    fixed = [sum(r[10][j] for r in cache) / len(cache) for j in (0, 1)]
    winner = "parallel" if fixed[0] >= fixed[1] else "mirror"
    rng = Random(282121)
    hist = Counter()
    for _ in range(10000):
        vals = [rng.choice(r) for r in cache]
        best = max(sum(z) for z in zip(*vals)) / len(cache)
        hist[best] += 1
    write(out, "fold-shifts", "maximum frequency", sorted(hist.items()))
    above = sum(v for k, v in hist.items() if k > max(fixed))
    equal = hist[max(fixed)]
    write(
        out,
        "fold-selection",
        "paragraphs proposals parallel mirror rule above ties draws plus_one",
        [
            [
                len(cache),
                sum(r[2] for r in counts),
                *fixed,
                winner,
                above,
                equal,
                10000,
                (1 + above + equal) / 10001,
            ]
        ],
    )
    print("First work", len(cache), sum(r[2] for r in counts), fixed, winner, above, equal)
    return winner


def run(raw, out, private):
    half, options = validate(out)
    chosen = choose(out, half, options)
    if not chosen:
        print("Insufficient first work")
        return
    alt = "parallel" if chosen == "mirror" else "mirror"
    sample = []
    trials = []
    for row in table(out, "fold-sites"):
        item = row["item"]
        if item[0] != "B" or item not in options:
            continue
        pin = row["pin"]
        lo, b = positions(int(row["words"]))
        start = int(row["offset"])
        h = half[item]
        a, _ = min(options[item], key=lambda p: tag(f"carry/{item}/{string(p[0])}"))
        orig = counterpart(a, h, chosen)
        opposite = counterpart(a, h, alt)
        sequences = {}
        for label, nums_right in [
            ("main", orig),
            ("other", opposite),
            ("minus", tuple(sorted((x - 2) % h + 1 for x in orig))),
            ("plus", tuple(sorted(x % h + 1 for x in orig))),
        ]:
            sequences[label] = tuple(start + lo[x - 1] for x in a) + tuple(
                start + b[x - 1] for x in nums_right
            )
        sequences["random"] = shuffled(sequences["main"], item)
        sequences["prose"] = tuple(range(sequences["main"][0], sequences["main"][0] + 6))
        for arm, seq in sequences.items():
            trials.append((item, item, arm, pin, seq))
        sample.append((item, pin, sequences))
    if not trials:
        print("Insufficient second work")
        return
    pack(raw, out, private, "foldshort", trials, 9)
    extended = []
    for (item, p, first), (next_item, other, nxt) in zip(sample, sample[1:]):
        assert p == other
        for arm, seq in first.items():
            pos = seq + nxt[arm] if arm != "prose" else tuple(range(seq[0], seq[0] + 12))
            extended.append((item, item + "-" + next_item, arm, p, pos))
    if extended:
        pack(raw, out, private, "foldlong", extended, 9)
    print("Second work", len(sample), sum(len(r) for i, r in options.items() if i.startswith("B")))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))

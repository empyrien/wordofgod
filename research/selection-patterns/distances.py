"""Check the specificity of skip distances without altering the Báb's text.

The enumerated tuple gives the root needed to supply each gap 1,...,9.
Its inverse is the number of words skipped by each root. These run through
the same assignments once each, always using one mapping across the study.
"""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
from math import factorial
from operator import add, itemgetter
from pathlib import Path
import sys

from conditional import combination, hit_score
from edits import pairs
from patterns import batches, codes, paragraphs, words
from sample_texts import table, write


def scan(raw, data):
    counted = Counter()
    windows = 0
    for *_, seq in paragraphs(raw, words(raw)):
        windows += max(len(seq) - 2, 0)
        counted.update(t for t in zip(seq, seq[1:], seq[2:]) if 0 not in t)
    assert windows == 1555484
    assert len(counted) == 126277
    for row in table(data, "measures"):
        assert counted[codes(pairs(row["pattern"]))] == int(row["hits"])
    return set(counted)


def direct(seen, assignment):
    """Transform the original measurements once, instead of changing the queries."""
    to_gap = {root: gap for gap, root in enumerate(assignment, 1)}
    replace = {x: 10 * to_gap[x // 10] + x % 10 for t in seen for x in t}
    changed = {(replace[a], replace[b], replace[c]) for a, b, c in seen}
    assert len(changed) == len(seen)
    return changed


def every_score(seen, weights, labels, assignments):
    """Precompute contributions indexed by the distinct gaps in each triple.

    A triple needs up to three of the nine entries. Even three distinct gaps
    have only 504 possible assignments. Sum the associated integer weights
    before looking up those contributions in all 9! complete assignments.
    """
    groups = defaultdict(list)
    for spec, weight in weights.items():
        if weight:
            slots = tuple(sorted({x // 10 - 1 for x in spec}))
            groups[slots].append((spec, weight))
    total = [0] * len(assignments)
    for slots, terms in groups.items():
        lookup = {}
        for roots in permutations(labels, len(slots)):
            change = dict(zip(slots, roots))
            score = 0
            for triple, weight in terms:
                required = tuple(change[x // 10 - 1] * 10 + x % 10 for x in triple)
                if required in seen:
                    score += weight
            lookup[roots[0] if len(slots) == 1 else roots] = score
        local = map(lookup.__getitem__, map(itemgetter(*slots), assignments))
        total = list(map(add, total, local))
    return total


def signature(triple):
    """Two triples differ only in distance labels if these signatures agree."""
    labels = {}
    widths = []
    groups = []
    for x in triple:
        root, width = divmod(x, 10)
        widths.append(width)
        groups.append(labels.setdefault(root, len(labels)))
    return tuple(widths), tuple(groups)


def check_total(weights, counts):
    # For each query, every observed triple with those lengths and that
    # equality pattern contributes (9 - number of distinct gaps)! assignments.
    # Distinct observed triples for the same query use disjoint assignments.
    total = 0
    for triple, weight in weights.items():
        form = signature(triple)
        total += weight * counts[form] * factorial(9 - len(set(form[1])))
    return total


def comparisons(data):
    info = {r["item"]: r for r in table(data, "readability")}
    primary, approved, alternate, preferred, rejected = (
        [],
        Counter(),
        Counter(),
        Counter(),
        Counter(),
    )
    for target, item, edit, other, orders in batches(data)[0]:
        r = info[item]
        assert r["target"] == target and other in orders
        if int(r["good"]):
            primary.append((target, edit, orders))
            approved[edit] += 1
            alternate[other] += 1
        if r["good"] != r["other"]:
            a, b = (edit, other) if int(r["good"]) else (other, edit)
            preferred[a] += 1
            rejected[b] += 1
    assert len(primary) == approved.total() == alternate.total() == 88
    assert preferred.total() == rejected.total() == 87
    targets = {r["id"]: r for r in table(data, "targets")}
    for row in table(data, "order-test"):
        s = row["sample"]
        pool = [r for r in primary if s in ("joint", targets[r[0]]["set"], targets[r[0]]["lang"])]
        weights, d = combination(pool)
        assert len(pool) == int(row["approvals"]) and d == int(row["scale"])
        yield s, weights, d, int(row["statistic"])
    preferred.subtract(rejected)
    yield "approved", approved, 1, 63
    yield "alternate", alternate, 1, 60
    yield "preference", preferred, 1, 19 - 13


def run(raw, data, out):
    seen = scan(raw, data)
    labels = tuple(range(1, 10))
    orders = list(permutations(labels))
    assert len(orders) == 362880 and orders[0] == labels
    checks = {0: seen}
    for perm in (labels[::-1], labels[1:] + labels[:1], labels[4:] + labels[:4]):
        checks[orders.index(perm)] = direct(seen, perm)
    counts = Counter(map(signature, seen))
    rows = []
    for label, weights, scale, observed in comparisons(data):
        scores = every_score(seen, weights, labels, orders)
        assert scores[0] == observed
        assert sum(scores) == check_total(weights, counts)
        for index, changed in checks.items():
            assert hit_score(changed, weights) == scores[index]
        above = sum(n > observed for n in scores)
        ties = scores.count(observed)
        digest = sha256("".join(f"{n}\n" for n in scores).encode("ascii")).hexdigest()
        rows.append(
            [
                label,
                scale,
                observed,
                len(scores),
                above,
                ties,
                sum(scores),
                min(scores),
                max(scores),
                digest,
            ]
        )
        print(
            label,
            observed / scale,
            "mean",
            sum(scores) / len(scores) / scale,
            "at least",
            above + ties,
            "of",
            len(scores),
            flush=True,
        )
    write(
        out,
        "distances",
        "score scale observed assignments greater tied total smallest largest digest",
        rows,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))

"""Freeze matched and unsupported arrangements of each editor's own five pairs of sizes."""

from collections import defaultdict, Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys

from blind import pack, results, shuffled
from edits import expand, key, orbit, pairs
from extend import follow, select
from patterns import codes, paragraphs, words
from sample_texts import table, tag, write


def search(raw, specs):
    locations = defaultdict(list)
    tokens = {bytes(codes(x)): x for x in specs}
    for p, f, j, off, _, measure in paragraphs(raw, words(raw)):
        seq = bytes(measure)
        for k in range(len(seq) - 4):
            here = seq[k : k + 5]
            if here in tokens:
                locations[tokens[here]].append((p, f, j, k + 1, off + k + 1))
    return locations


def features(values):
    pos = expand(values)
    joins = {(a, b) for a, b in zip(pos, pos[1:]) if a + 1 < b}
    assert len(joins) == 4
    return set(pos), joins


def shared(order, ref):
    pos, joins = features(order)
    return len(ref[0] & pos), len(ref[1] & joins)


def comparison(options, item, ref, desired):
    def rank(v):
        a, b = shared(v, ref)
        return abs(desired[0] - a), abs(desired[1] - b), tag(f"counterpart/{item}/{key(v)}")

    return min(options, key=rank)


def setup(raw, out, private):
    docs = {r["id"]: r for r in table(out, "five-targets")}
    rows = table(out, "five-choices")
    old = defaultdict(set)
    parents = defaultdict(dict)
    for r in rows:
        t = r["target"]
        old[t].update(pairs(r[k]) for k in ("edit", "comparison"))
        parents[t][r["item"]] = pairs(r["edit"])
    trials = {r["item"]: orbit(pairs(r["edit"])) for r in rows}
    occurrences = search(raw, set().union(*trials.values()))
    write(
        out,
        "rearranged-sources",
        "pattern pin family paragraph in_paragraph first",
        sorted([key(order), *site] for order, sites in occurrences.items() for site in sites),
    )
    expected = {r["item"]: int(r["covered"]) for r in table(out, "five-prefixes") if r["k"] == "5"}
    controls = defaultdict(set)
    matched = []
    cards = []
    checked = []
    for t, seen in sorted(parents.items()):
        meta = docs[t]
        p = meta["pin"]
        off = int(meta["offset"])
        by = defaultdict(list)
        for name in sorted(seen):
            hits = [v for v in trials[name] if v in occurrences]
            assert len(hits) == expected[name] and old[t].isdisjoint(hits)
            for order in hits:
                by[order].append(name)
        subjects = []
        for j, (actual, edits) in enumerate(sorted(by.items()), 1):
            item = f"R{t[1:]}-{j:02}"
            edit = edits[0]
            parent = seen[edit]
            original = features(parent)
            common = shared(actual, original)
            options = [
                v
                for v in trials[edit]
                if v not in occurrences and v not in old[t] and v not in controls[t]
            ]
            alternative = comparison(options, item, original, common)
            controls[t].add(alternative)
            other = shared(alternative, original)
            assert len(expand(actual)) == len(expand(parent)) == len(expand(alternative))
            assert expand(actual)[-1] == expand(parent)[-1] == expand(alternative)[-1]
            matched.append(
                [
                    t,
                    item,
                    edit,
                    " ".join(edits),
                    key(actual),
                    len(occurrences[actual]),
                    key(alternative),
                    *common,
                    *other,
                    len(options),
                ]
            )
            for n in edits:
                checked.append([t, n, item])
            for arm, val in [("main", actual), ("comparison", alternative)]:
                pos = tuple(off + i for i in expand(val))
                cards.append((t, item, arm, p, pos))
                if arm == "main":
                    subjects.append((tag("check/" + item), item, pos))
        if subjects:
            _, item, pos = min(subjects)
            cards.extend(
                [
                    (t, item, "random", p, shuffled(pos, item)),
                    (t, item, "prose", p, tuple(range(pos[0], pos[0] + len(pos)))),
                ]
            )
    write(out, "rearranged-incidence", "target parent item", sorted(checked))
    write(
        out,
        "rearranged-matches",
        "target item parent parents edit hits comparison positions joins other_positions other_joins candidates",
        matched,
    )
    assert len(checked) == sum(expected.values())
    pack(raw, out, private, "rearranged", cards, 8)
    print(
        len(checked),
        "incidences",
        len(matched),
        "unique target orders",
        sum(map(len, occurrences.values())),
        "locations",
    )
    print(Counter((abs(x[7] - x[9]), abs(x[8] - x[10])) for x in matched))


def exchange(deltas):
    observed = sum(deltas, Fraction())
    distribution = Counter(
        sum((sign * d for sign, d in zip(bits, deltas)), Fraction())
        for bits in product((-1, 1), repeat=len(deltas))
    )
    above = sum(n for k, n in distribution.items() if k > observed)
    ties = distribution[observed]
    size = 2 ** len(deltas)
    return [str(observed / len(deltas)), above, ties, size, (above + ties) / size]


def choose(out):
    scores = results(out, "rearranged")
    matches = table(out, "rearranged-matches")
    summary = defaultdict(Counter)
    account = {}
    for r in matches:
        t, item = r["target"], r["item"]
        x = summary[t]
        x["total"] += 1
        for arm in ("main", "comparison"):
            row = scores[item, arm]
            x[arm] += row["pass"]
        account[item, "edit"] = scores[item, "main"]
    write(
        out,
        "rearranged-counts",
        "target cases matched other",
        [[t, v["total"], v["main"], v["comparison"]] for t, v in sorted(summary.items())],
    )
    diff = [Fraction(v["main"] - v["comparison"], v["total"]) for v in summary.values()]
    test = exchange(diff)
    write(
        out,
        "rearranged-test",
        "targets difference above ties assignments rate",
        [[len(diff), *test]],
    )
    print(test)
    select(
        out,
        account,
        table(out, "five-targets"),
        table(out, "rearranged-sources"),
        matches,
        "rearranged-",
        True,
    )


if __name__ == "__main__":
    if sys.argv[1] == "choose":
        choose(Path(sys.argv[2]))
    elif sys.argv[1] == "extend":
        raw, out, private = map(Path, sys.argv[2:5])
        follow(raw, out, private, words(raw), table(out, "five-targets"), "rearranged-", "carried")
    else:
        setup(*map(Path, sys.argv[1:4]))

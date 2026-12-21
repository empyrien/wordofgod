"""Count independent readings before adjudicating whether interpreters agreed."""

from collections import Counter, defaultdict
from scan import HERE, c


def totals():
    a = c.read(HERE / "first-readings.csv")
    b = c.read(HERE / "second-readings.csv")
    ratings = {
        1: {r["label"]: int(r["score"]) for r in a},
        2: {r["label"]: int(r["whole"]) for r in b},
    }
    assert len(a) == len(ratings[1]) == 96 and len(b) == len(ratings[2]) == 24
    assert set(ratings[2]) <= set(ratings[1])
    groups = defaultdict(list)
    blocks = Counter()
    for row in c.read(HERE / "reading-key.csv"):
        n = int(row["block"])
        label = row["label"]
        score = ratings[n][label]
        assert score in range(4)
        blocks[n, label] += 1
        groups[n, row["arm"], row["pin"]].append((label, score))
    assert len(blocks) == 120 and max(blocks.values()) == 1
    counts = Counter()
    for (block, arm, pin), pair in sorted(groups.items()):
        assert len(pair) == 2 and {int(v[0][1]) <= 4 for v in pair} == {True, False}
        both = sum(s >= 2 for _, s in pair)
        counts[block, arm, both] += 1
        if both == 2:
            print(block, arm, pin, *[a for a, _ in pair])
    for arm in ["Last", "Earlier", "Order", "Prose"]:
        print(arm, *[tuple(counts[n, arm, t] for t in range(3)) for n in [1, 2]])


if __name__ == "__main__":
    totals()

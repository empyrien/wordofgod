"""Retrospective counting. These conditional fractions are not calibrated p-values."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys
from sentences import save
from refrains import POEM, load_sources, split


def predict(n, p, first="A"):
    c = first
    for i in range(1, n + 1):
        if i > 1 and i not in p:
            c = "A" if c == "B" else "B"
        yield c


def exceptions(seq):
    return tuple(i + 1 for i in range(1, len(seq)) if seq[i] == seq[i - 1])


def conditions(pos, n):
    seq = "".join(predict(n, pos))
    return seq.count("A"), "".join(seq[i - 1] for i in pos)


def describe(pairs):
    seq = "".join(p[1] for p in pairs)
    n = len(seq)
    bodies = {i: k[0] for i, k in enumerate(pairs, 1)}
    exceptions0 = exceptions(seq)
    assert exceptions0 == (25, 27, 42)
    assert conditions(exceptions0, n) == (24, "BAA")
    assert "".join(predict(n, exceptions0)) == seq
    by_word = defaultdict(list)
    any_rep = {}
    spaced = {}
    for i, b in bodies.items():
        for word in sorted(set(b)):
            by_word[word].append(i)
        twice = {w: t for w, t in Counter(b).items() if t > 1}
        if twice:
            any_rep[i] = twice
        reps = [[j + 1, w, b[j + 1]] for j, w in enumerate(b[:-2]) if w == b[j + 2]]
        if reps:
            spaced[i] = reps
    rare = {w: idx for w, idx in by_word.items() if len(idx) == 2}
    edges = {tuple(idx) for idx in rare.values()}

    def check(pos):
        a, b, c = pos
        leftover = [
            i for i, x, y in [(a, b, c), (b, a, c), (c, a, b)] if (x, y) in edges
        ]
        return {
            "word": bool(leftover),
            "word_spaced": any(i in spaced for i in leftover),
            "word_any": any(i in any_rep for i in leftover),
        }

    def count(sets):
        stats = Counter()
        for pos in sets:
            stats["total"] += 1
            stats.update(check(pos))
        return stats

    all3 = list(combinations(range(2, n + 1), 3))
    passing = [(p, conditions(p, n)) for p in all3]

    def panels(pool):
        return {
            "all": count(p for p, t in pool),
            "counts": count(p for p, t in pool if t[0] == 24),
            "types_without_counts": count(p for p, t in pool if t[1] == "BAA"),
            "counts_then_types": count(p for p, t in pool if t == (24, "BAA")),
        }

    shifts = {
        tuple(sorted((i + delta - 2) % (n - 1) + 2 for i in exceptions0))
        for delta in range(n - 1)
    }
    out = {
        "bodies": n,
        "exceptions": exceptions0,
        "words_at_two": rare,
        "pairs": len(edges),
        "spaced": spaced,
        "any": any_rep,
        "observed": check(exceptions0),
        "global": panels(passing),
        "local": panels([(p, t) for p, t in passing if p[0] >= 21 and p[-1] <= 44]),
        "rotations": panels([(p, t) for p, t in passing if p in shifts]),
        "adjectives": {
            w: by_word[w] for w in ["السوداء", "الغراء", "الظلماء", "البيضاء"]
        },
    }
    lengths = {i: len(w) for i, w in bodies.items()}
    shared = {
        (i, j): sorted(set(bodies[i]) & set(bodies[j]))
        for i, j in combinations(bodies, 2)
    }
    goal = shared[25, 42]
    wanted = sorted([lengths[25], lengths[42]])

    def gap(i, j):
        return max(abs(u - v) for u, v in zip(sorted((lengths[i], lengths[j])), wanted))

    out["pair"] = {"words": goal, "lengths": wanted}
    for distance in (0, 1, 2, n):
        x = Counter(len(w) for (i, j), w in shared.items() if gap(i, j) <= distance)
        out["pair"][("all" if distance == n else f"within{distance}")] = dict(
            n=sum(x.values()),
            histogram=dict(sorted(x.items())),
            at_least=sum(t for v, t in x.items() if v >= len(goal)),
        )
    return out


def run(folder, path):
    data, _ = load_sources(folder, path)
    return {src: describe(split(block[POEM])) for src, block in data.items()}


if __name__ == "__main__":
    folder, path, dest = map(Path, sys.argv[1:])
    save(dest / "turns.json", run(folder, path))

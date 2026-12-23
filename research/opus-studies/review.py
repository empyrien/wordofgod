"""Independent paired-endpoint baseline check for the Arabic continuity study."""

from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
import json
from math import fsum, isclose, log
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "all-records"))
import inclusion  # noqa: E402
from predict import normalize  # noqa: E402


@lru_cache(maxsize=None)
def admissible(forbidden):
    """Count legal permutations and the number that use each edge."""
    size = len(forbidden)
    counts = [[0] * size for _ in range(size)]
    n = 0
    for order in permutations(range(size)):
        if any(forbidden[i][j] for i, j in enumerate(order)):
            continue
        n += 1
        for i, j in enumerate(order):
            counts[i][j] += 1
    assert n and all(sum(row) == n for row in counts)
    assert all(sum(col) == n for col in zip(*counts))
    return n, counts


def contrasts(left, right, scores):
    """Use source positions as identifiers. Return sums for join-weighted pooling."""
    size = len(left)
    assert 2 <= size <= 6 and len(right) == len(scores) == size
    assert all(len(row) == size for row in scores)
    assert all(a != b for a, b in zip(left, right))
    forbidden = tuple(tuple(a == b for b in right) for a in left)
    n, weights = admissible(forbidden)
    original = fsum(row[i] for i, row in enumerate(scores))
    all_orders = fsum(fsum(row) for row in scores) / size
    distinct = (
        fsum(
            value * times
            for row, counts in zip(scores, weights)
            for value, times in zip(row, counts)
        )
        / n
    )
    return n, original - all_orders, original - distinct


def check_examples():
    scores = [[1, -1], [-1, 1]]
    assert contrasts([0, 1], [1, 2], scores) == (1, 2, 0)
    assert contrasts([0, 2], [1, 3], scores) == (2, 2, 2)
    # A -> B -> C -> D. Two forbidden edges cannot be considered separately.
    # Exactly 6 - 2 - 2 + 1 assignments of the right ends are admissible.
    n, ordinary, adjusted = contrasts([0, 1, 2], [1, 2, 3], [[3.0] * 3] * 3)
    assert n == 3 and ordinary == adjusted == 0


def fold(family):
    return sha256(("opus-studies/" + family).encode()).digest()[-1] % 2


def word_form(word):
    if word == "و":
        return ""
    return word[1:] if word.startswith("و") and len(word) >= 4 else word


def review(collection):
    """Use the saved membership but independently recount the matrix entries."""
    groups = defaultdict(list)
    coords = defaultdict(dict)
    family = {k: row["main"] for k, row in inclusion.GROUPS.items()}
    excluded = {family[k] for k in ("BH00113", "BH00095", "BH00436")}
    labels = {
        row["pin"]: row["catalogue_language"]
        for row in inclusion.read(HERE.parent / "partial-inventory/coverage.csv")
    }
    for row in inclusion.read(HERE / "joins.csv"):
        if row["status"] == "tested":
            pin = row["record"]
            assert family[pin] not in excluded and labels[pin] in {"mixed", "Per"}
            groups[row["group"]].append(row)
            for side in ("last", "first"):
                pos = tuple(map(int, row[side + "_at"].split(".")))
                coords[pin][pos] = row[side]
    vocabulary = [set(), set()]
    unigrams = [Counter(), Counter()]
    bigrams = [Counter(), Counter()]
    for pin, fam, paragraphs in inclusion.readings(collection):
        language = labels[pin]
        use = fam not in excluded and language in {"Ara", "Per"}
        if pin not in coords and not use:
            continue
        h = fold(fam)
        for para, raw in paragraphs:
            words = [word_form(w) for w in normalize(raw).split()]
            if pin in coords:
                for index, word in enumerate(words, 1):
                    if (para, index) in coords[pin]:
                        assert word == coords[pin].pop((para, index))
            if use:
                kept = list(filter(None, words))
                vocabulary[h].update(kept)
                if language == "Ara":
                    unigrams[h].update(kept)
                    bigrams[h].update(zip(kept, kept[1:]))
    assert not any(coords.values())
    norms = [sum(u.values()) + len(v) / 2 for u, v in zip(unigrams, vocabulary)]

    def score(h, a, b):
        freq = (unigrams[h][b] + 0.5) / norms[h]
        count = bigrams[h][a, b]
        value = log((count / freq + 5) / (unigrams[h][a] + 5))
        return max(-3.0, min(3.0, value))

    ordinary, adjusted = [], []
    fixed = fixed_joins = total = changed = 0
    for rows in groups.values():
        pin = rows[0]["record"]
        assert all(r["record"] == pin for r in rows)
        h = 1 - fold(family[pin])
        scores = [[score(h, x["last"], y["first"]) for y in rows] for x in rows]
        for i, r in enumerate(rows):
            assert int(r["side_by_side"]) == bigrams[h][r["last"], r["first"]]
            assert abs(scores[i][i] - float(r["score"])) <= 0.00005001
            assert (
                abs(fsum(scores[i]) / len(rows) - float(r["mean_in_group"]))
                <= 0.00005001
            )
        left = [int(x["piece"]) for x in rows]
        right = [x + 1 for x in left]
        n, base, alt = contrasts(left, right, scores)
        ordinary.append(base)
        adjusted.append(alt)
        changed += bool(set(left) & set(right))
        total += len(rows)
        if n == 1:
            fixed += 1
            fixed_joins += len(rows)
    saved = json.loads((HERE / "result.json").read_text(encoding="utf-8"))
    assert total == saved["joins"]
    assert isclose(fsum(ordinary) / total, saved["D"], abs_tol=5.001e-7)
    return {
        "groups": len(groups),
        "joins": total,
        "groups_allowing_self_join": changed,
        "identity_only_groups_after_exclusion": fixed,
        "identity_only_joins": fixed_joins,
        "identity_only_fraction": round(fixed_joins / total, 6),
        "original_D": round(fsum(ordinary) / total, 6),
        "D_excluding_self_joins": round(fsum(adjusted) / total, 6),
    }


if __name__ == "__main__":
    check_examples()
    print(json.dumps(review(Path(sys.argv[1])), indent=2))

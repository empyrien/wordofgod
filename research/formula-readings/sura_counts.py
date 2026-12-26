# Claude Code contribution 99. See sura-plan.md for the fixed test.
"""Tablet i of a volume yields its word number KEY[i]. Call once per volume."""
import random
from collections import Counter
from itertools import pairwise, permutations

# Verses in suras 1-114, Kufan numbering.
KEY = [
    7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128,
    111, 110, 98, 135, 112, 78, 118, 64, 77, 227, 93, 88, 69, 60, 34, 30, 73,
    54, 45, 83, 182, 88, 75, 85, 54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60,
    49, 62, 55, 78, 96, 29, 22, 24, 13, 14, 11, 11, 18, 12, 12, 30, 52, 52,
    44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42, 29, 19, 36, 25, 22, 17, 19,
    26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11, 11, 8, 3, 9, 5, 4, 7, 3,
    6, 3, 5, 4, 5, 6,
]
# Registered WRONG key: basmala counted as a verse (suras 1 and 9 unchanged).
DECOY = [n + (sura not in (1, 9)) for sura, n in enumerate(KEY, 1)]


def select(tablets: list[list[str]], key=KEY, value=None) -> list[int | None]:
    """Return a 1-based position per Tablet, or None if the Tablet is too short.

    key holds integers (as registered), or words if value(word) -> int is given.
    """
    if any(isinstance(t, str) for t in tablets):
        raise TypeError("each Tablet must be a list of words, not a string")
    points = [value(k) if value else k for k in key]
    if any(not isinstance(p, int) or p < 1 for p in points):
        raise ValueError("pointers must be integers >= 1")
    return [p if p <= len(t) else None for t, p in zip(tablets, points)]


def read(tablets, picks):
    """Return the selected words in order, keeping None as a visible gap."""
    return [None if p is None else t[p - 1] for t, p in zip(tablets, picks)]


def control(tablets, picks, rng, block=8):
    """Draw uniformly from all in-range re-pairings of picks within each block.

    Blocks keep the key's drift from deep to shallow positions. Going from the
    shortest Tablet up makes the number of choices at each step fixed, so every
    legal re-pairing is equally likely.
    """
    out = list(picks)
    for start in range(0, len(picks), block):
        slots = [i for i in range(start, min(start + block, len(picks)))
                 if picks[i] is not None]
        pool = [picks[i] for i in slots]
        for i in sorted(slots, key=lambda s: len(tablets[s])):
            usable = [j for j, p in enumerate(pool) if p <= len(tablets[i])]
            out[i] = pool.pop(rng.choice(usable))
    return out


def plant(tablets, picks, passage):
    """Copy the Tablets, writing passage into the picked slots (None = skip)."""
    copy = [list(t) for t in tablets]
    slots = [i for i, p in enumerate(picks) if p is not None]
    if len(passage) < len(slots):
        raise ValueError("passage has fewer words than there are slots")
    for i, word in zip(slots, passage):
        if word is not None:
            copy[i][picks[i] - 1] = word
    return copy


def exact_p(real, controls):
    """Rank-based p-value for the real score among its control scores."""
    return (1 + sum(c >= real for c in controls)) / (1 + len(controls))


def self_test():
    assert len(KEY) == 114 and sum(KEY) == 6236 and sum(DECOY) == 6348
    assert sum(b - a == 1 for a, b in pairwise(KEY)) == 3

    toy = [["a", "b"], ["c"], [], ["d", "e", "f"]]
    picks = select(toy, [2, 1, 7, 3])
    assert picks == [2, 1, None, 3]
    assert read(toy, picks) == ["b", "c", None, "f"]
    assert select(toy, ["xx", "x", "xxxxxxx", "xxx"], value=len) == picks

    rng = random.Random(19)
    small = [["w"] * n for n in (2, 3, 3)]
    legal = {p for p in permutations((1, 2, 3)) if p[0] <= 2}
    seen = Counter(tuple(control(small, [1, 2, 3], rng)) for _ in range(4000))
    assert set(seen) == legal and all(800 < n < 1200 for n in seen.values())

    volume = [[f"t{i}w{j}" for j in range(rng.randint(0, 400))]
              for i in range(120)]
    picks = select(volume)
    passage = [f"p{k}" for k in range(114)]
    planted = plant(volume, picks, passage)
    found = [w for w in read(planted, picks) if w is not None]
    assert len(picks) == 114 and found and found == passage[:len(found)]
    assert not any(w and w[0] == "p" for w in read(volume, picks))
    wrong = read(planted, select(planted, DECOY))
    assert sum(w is not None and w[0] == "p" for w in wrong) <= 2

    draw = control(volume, picks, rng)
    assert [p is None for p in draw] == [p is None for p in picks]
    assert all(p is None or p <= len(t) for t, p in zip(volume, draw))
    assert all(Counter(draw[s:s + 8]) == Counter(picks[s:s + 8])
               for s in range(0, 114, 8))
    assert exact_p(5, [1, 2, 3]) == 0.25 and exact_p(2, [1, 2, 3]) == 0.75
    print("self-test passed")


if __name__ == "__main__":
    self_test()

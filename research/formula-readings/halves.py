from collections import Counter
from unicodedata import normalize

R, L = 0, 1
MIN_ROWS, SPAN, SAME_END, GATE = 5, 5, 0.9, 0.8
ALPHA = 0.01 / 9
FOLD = str.maketrans("\u064a\u0649\u0643\u0629", "\u06cc\u06cc\u06a9\u0647", "\u0640")


def last_letter(word):
    letters = normalize("NFD", word).translate(FOLD)
    return "".join(c for c in letters if c.isalpha())[-1:]


def refuse(poem):
    ends = [last_letter(left[-1]) for _, left in poem if left]
    if len(ends) < 2 * MIN_ROWS:
        return "too few lines"
    if Counter(ends).most_common(1)[0][1] < SAME_END * len(ends):
        return "line breaks unverified"
    return ""


def select(poem):
    """(line, half, word) for right half 2k, then left half 2k+1."""
    if refuse(poem):
        return []
    return [(i + h, h, w) for i in range(0, len(poem) - 1, 2)
            for h in (R, L) for w in range(len(poem[i + h][h]))]


def trial(poem, judge, start):
    """Does left half i+1 fit right half i better than nearby left halves do?"""
    rows = surface = hits = scrambled = 0
    dist = [1.0]  # chance distribution of hits, assuming independent rows
    for i in range(start, len(poem) - 1, 2):
        right = poem[i][R]
        near = range(max(0, i - SPAN), min(len(poem), i + SPAN + 1))
        marks = {j: m for j in near if right and poem[j][L]
                 and (m := judge(right, poem[j][L])) is not None}
        if not {i, i + 1} <= marks.keys():
            continue
        rows += 1
        surface += marks.pop(i)
        hits += marks[i + 1]
        scrambled += judge(right[::-1], poem[i + 1][L]) or 0
        q = sum(marks.values()) / len(marks)
        dist = [a * (1 - q) + b * q for a, b in zip(dist + [0], [0] + dist)]
    return rows, surface, hits, scrambled, sum(dist[hits:])


def verdict(poem, judge):
    if refuse(poem):
        return "ABSTAIN: " + refuse(poem)
    rows, surface, hits, scrambled, p = trial(poem, judge, 0)
    if rows < MIN_ROWS or surface < GATE * rows or scrambled > (1 - GATE) * rows:
        return "ABSTAIN: marks too few or unreliable"
    shifted = trial(poem, judge, 1)[-1]
    good = hits >= GATE * rows and p <= ALPHA and shifted > 0.05
    return "SUPPORTED" if good else "REJECTED"


def toy(classes):  # noun and verb must agree in class
    return [(["if", "n" + c, "adj"], ["obj", "v" + c, "ref"]) for c in classes]


def toy_judge(right, left):
    return int(right[0] == "if" and right[1][-1] == left[1][-1])


if __name__ == "__main__":
    planted = toy("aabbccddaabbcc")
    planted[5] = ([], [])  # lost line, place kept
    uniform = toy("a" * 14)  # every half fits every other
    words = [w for line in planted for half in line for w in half]
    reflow = [(words[i:i + 3], words[i + 3:i + 5]) for i in range(0, len(words) - 4, 5)]
    assert select(planted)[:4] == [(0, 0, 0), (0, 0, 1), (0, 0, 2), (1, 1, 0)]
    assert verdict(planted, toy_judge) == "SUPPORTED"
    assert verdict(uniform, toy_judge) == "REJECTED"
    assert verdict(reflow, toy_judge).startswith("ABSTAIN")

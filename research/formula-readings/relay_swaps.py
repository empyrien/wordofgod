# Conditional controls supplied by Claude Code. Replace step with the exact production rule before use.
"""Implant an 18-word chain by token swaps. doc: list of paragraphs (lists of words, waw attached)."""
import random
from collections import Counter

N, HEAD = 18, 10  # words 1-10 ranked, 11-18 judged; the start word is word 1

def step(doc, val, p, w):
    """STAND-IN: substitute your production rule. Returns the follower's position or None."""
    v, letters = val(w), sorted(w)
    for q in range(p + 1, len(doc)):
        for j, u in enumerate(doc[q][:-1]):  # u must have a follower
            if val(u) == v and sorted(u) != letters:
                return q, j + 1

def read(doc, path):
    return [doc[p][i] for p, i in path]

def walk(doc, val, start, n=N):
    path = [start]
    while len(path) < n and (hit := step(doc, val, path[-1][0], read(doc, path)[-1])):
        path.append(hit)
    return path

def swap(doc, a, b):
    (p, i), (q, j) = a, b
    doc[p][i], doc[q][j] = doc[q][j], doc[p][i]

def place(doc, val, path, target, rng):
    """Swap the next target word into path[-1]; undo if any earlier link moves."""
    want = target[:len(path)]
    if read(doc, path) == want:
        return True
    donors = [(p, i) for p, para in enumerate(doc) for i, w in enumerate(para)
              if w == want[-1] and (p, i) not in path]
    rng.shuffle(donors)
    for d in donors:
        swap(doc, path[-1], d)
        if walk(doc, val, path[0], len(path)) == path and read(doc, path) == want:
            return True
        swap(doc, path[-1], d)
    return False

def plant(doc, val, target, rng, tries=200):
    """Return (new_doc, path) or (None, reason). Only the host's own partners are used."""
    count = lambda d: Counter(w for para in d for w in para)
    if Counter(target) - count(doc):
        return None, "no_tokens"
    if any(step(doc, val, -1, w) is None for w in target[:-1]):
        return None, "no_partner"
    starts = [(p, i) for p in range(len(doc) - N + 1) for i in range(len(doc[p]))]
    for start in rng.sample(starts, min(tries, len(starts))):
        new, path = [list(para) for para in doc], [start]
        while place(new, val, path, target, rng):
            if len(path) == N:
                assert walk(new, val, start) == path and count(new) == count(doc)
                assert [len(x) for x in new] == [len(x) for x in doc]
                return new, path
            if not (hit := step(new, val, path[-1][0], target[len(path) - 1])):
                break
            path.append(hit)
    return None, "no_route"

def disorder(t, b):
    """Keep words 1-10; reverse the order of b-word blocks in 11-18 (b=8: intact)."""
    blocks = [t[i:i + b] for i in range(HEAD, N, b)]
    return t[:HEAD] + [w for x in reversed(blocks) for w in x]

def calibrate(works, val, detector, alpha=0.05, seed=1):
    """detector(doc) -> (18 winning positions, worst p over your nulls)."""
    rows = []
    for k, doc in enumerate(works):
        rng = random.Random(f"{seed}/{k}")
        runs = [x[i:i + N] for x in doc for i in range(len(x) - N + 1)]
        target = rng.choice(runs) if runs else None  # drawn once, never redrawn
        for b in (8, 4, 2, 1):
            new, out = plant(doc, val, disorder(target, b), rng) if runs else (None, "no_phrase")
            if new:
                win, p = detector(new)
                same = [tuple(x) for x in win or []][HEAD:] == out[HEAD:]
                out = "wrong_path" if not same else "hit" if p <= alpha else "not_significant"
            rows.append((k, b, out, target))
    return rows

if __name__ == "__main__":  # toy mechanics check with a stub detector; expect wrong_path
    r = random.Random(0)
    value = lambda w: sum(ord(c) - 96 for c in w)
    lex = [chr(96 + x) + chr(96 + v - x) for v in range(10, 28) for x in range(1, (v + 1) // 2)]
    host = [r.choices(lex, k=r.randint(5, 40)) for _ in range(300)]
    print([row[:3] for row in calibrate([host], value, lambda d: (walk(d, value, (0, 0)), 1.0))])

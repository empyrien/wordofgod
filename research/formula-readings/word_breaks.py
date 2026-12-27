"""Segment without seeing the proposed syntax. Claude Code, 27 December 2026.
Version as received. The caller supplies normalized text and short lengths.
"""
from collections import Counter, defaultdict
from itertools import accumulate, combinations
from math import log2, prod

# Unify alef/ya/kaf variants; drop tatweel
FOLD = str.maketrans("\u0622\u0623\u0625\u0671\u0649\u06cc\u06a9",
                     "\u0627\u0627\u0627\u0627\u064a\u064a\u0643", "\u0640")

def make_scorer(paragraphs, L=12):
    """Returns score(stream, lengths) -> (total bits, bits added per cut)."""
    clean = lambda t: "".join(filter(str.isalpha, t.translate(FOLD)))
    tokens = [w for p in paragraphs for t in p.split()
              if 0 < len(w := clean(t)) <= L]
    words, chars = Counter(tokens), Counter("".join(tokens))
    N, M = len(tokens), sum(chars.values())

    # Unseen words: penalty by length, spelling ignored
    once = [len(w) for w, c in words.items() if c == 1]
    rate = min(.5, (len(once)+1)/(N+2))
    new = [0]+[rate*(once.count(k)+1)/(len(once)+L) for k in range(1, L+1)]
    tail = [sum(new[k:]) for k in range(L+1)]
    within = [sum(tail[k:]) for k in range(L+1)]

    # Seen words and parts, relative to random letters
    whole, start, end, part = map(defaultdict, [float]*4)
    for w, c in words.items():
        for i, j in combinations(range(len(w)+1), 2):
            x = w[i:j]
            odds = (1-rate)*c/N*prod(M/chars[ch] for ch in x)
            part[x] += odds
            if i == 0: start[x] += odds
            if j == len(w): end[x] += odds
            if x == w: whole[x] += odds

    def weigh(s, i, A, first, f, later, g):  # all splits of s[:i]
        z = first.get(s[:i], 0)+f[i] if i <= L else 0
        return z + sum(A[j]*(later.get(s[j:i], 0)+g[i-j])
                       for j in range(max(1, i-L), i))

    def parse(s, ends):
        A = [0]  # A[i]: a word ends at i
        for i in range(1, len(s)):
            A.append(weigh(s, i, A, end, tail, whole, new))
        return [log2(weigh(s, e, A, part, within, start, tail)) for e in ends]

    def score(stream, lengths):
        assert sum(lengths) == len(stream)
        pieces = [p for n, e in zip(lengths, accumulate(lengths))
                  if (p := clean(stream[e-n:e]))]
        joint = parse("".join(pieces), accumulate(map(len, pieces)))
        alone = [parse(p, [len(p)])[0] for p in pieces]
        gain = [b-a-z for a, b, z in zip([0]+joint, joint, alone)]
        return sum(gain), gain[1:]
    return score

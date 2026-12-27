import random
from collections import Counter, defaultdict
from math import comb, log

S, E = "<s>", "</s>"                 # text start and end
LO, HI, K, EDGE = 4, 16, 2, log(20)  # frozen settings

def learn(train):
    follow, texts = defaultdict(Counter), Counter()
    for t in filter(None, train):
        x, grams = [S, S, *t, E], set()
        for k in range(2, len(x)):
            for n in range(3):
                follow[tuple(x[k-n:k])][x[k]] += 1
            grams |= {(x[k],), (x[k-1], x[k]), (x[k-2], x[k-1], x[k])}
        texts.update(grams)          # counts texts, not tokens
    size = {c: (sum(f.values()), len(f)) for c, f in follow.items()}
    vocab = len(follow[()]) + 1

    def p(w, c):                     # Witten-Bell smoothing, train only
        low = p(w, c[1:]) if c else 1 / vocab
        n, kinds = size.get(c, (0, 0))
        return (follow[c][w] + kinds * low) / (n + kinds) if n else low

    def lp(x):
        return sum(log(p(x[k], (x[k-2], x[k-1]))) for k in range(2, len(x)))
    return lp, texts

def readings(train, paragraph, model=None):
    lp, texts = model or learn(train)
    w = paragraph.split() if isinstance(paragraph, str) else list(paragraph)
    spans = [(i, j) for i in range(2, len(w))
             for j in range(i + LO, min(i + HI, len(w) - 2) + 1)]
    found = []
    for i, j in spans:
        a, b, seg, c, d = w[i-2], w[i-1], w[i:j], w[j], w[j+1]
        host = min(texts[a, b, c], texts[b, c, d]) >= K
        bond = 2 * texts[a, b, c] > texts[a, b] or 2 * texts[b, c, d] > texts[c, d]
        cut = not texts[b, seg[0]] and not texts[seg[-1], c]
        inner = sum(texts[g] > 0 for g in zip(seg, seg[1:]))
        alone = (texts[S, seg[0]] >= K and 2 * inner >= len(seg) - 1
                 and (texts[seg[-1], E] > 0 or texts[(seg[-1],)] < K))
        if host and bond and cut and alone:
            gain = lp([a, b, c, d]) + lp([S, S, *seg, E]) - lp([a, b, *seg, c, d])
            found.append((gain, i, j))
    found.sort(reverse=True)
    if found:
        gain, i, j = found[0]
        score = gain - log(len(spans))   # nats, net of search cost
        if score >= EDGE and (len(found) == 1 or gain - found[1][0] >= EDGE):
            yield i, j, score

def trial(train, cases, donors, seed=0):
    """cases: (words, i, j, kind), [i:j] a native span, or i == j for none.
    donors: complete unseen texts of 4-16 words."""
    model, rng, tally = learn(train), random.Random(seed), Counter()
    for text, i, j, kind in cases:
        fit = [d for d in donors if LO <= len(d) <= HI and len(d) == (j - i or len(d))]
        if not fit:
            continue
        d = rng.choice(fit)
        hit = [r[:2] for r in readings(train, [*text[:i], *d, *text[j:]], model)]
        tally[kind, "pairs"] += 1
        tally[kind, "exact"] += hit == [(i, i + len(d))]
        tally[kind, "wrong span"] += bool(hit) and hit != [(i, i + len(d))]
        tally[kind, "false alarm"] += len(list(readings(train, text, model)))
    total = lambda what: sum(v for key, v in tally.items() if key[1] == what)
    k = total("exact")
    n = k + total("wrong span") + total("false alarm")
    tail = lambda xs: sum(comb(n, x) * .95**x * .05**(n-x) for x in xs)
    verdict = ("supported" if tail(range(k, n + 1)) < .05 else
               "refuted" if tail(range(k + 1)) < .05 else "undecided")
    return verdict, dict(tally)

if __name__ == "__main__":           # invented tokens; by hand: (4, 8, ~9.25)
    host, seg = "p q a b c d r s".split(), "x y z u".split()
    print(list(readings([host] * 5 + [seg] * 5, "p q a b x y z u c d r s")))

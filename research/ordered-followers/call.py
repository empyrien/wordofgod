"""Claude Code's four-class reader on ordered Tablets. See call-plan.md.
Import through calibrate_call.py, which supplies the project's value table.
Use the statistics as scores. No theoretical odds of intent are implied.
"""
import numpy as np
from collections import Counter, defaultdict
from functools import cache, partial
from itertools import permutations
from math import log2
K, NEAR, BLOCK, TRIED = 4, 8, 6, {19, 90}      # value(word) -> int is yours and must be in scope
FOLD = {0x6A9: 0x643, 0x6CC: 0x64A, 0x649: 0x64A, 0x629: 0x647, 0x622: 0x627, 0x623: 0x627, 0x625: 0x627}
ARTICLE = tuple("ال وال فال بال كال لل ولل".split())
SUFFIX = tuple("ه ها هم كم نا ك ي".split())

@cache
def state(w):                                  # 0 short, 1 definite, 2 closed by a suffix, 3 bare
    w = w.translate(FOLD)
    return 0 if len(w) < 4 else 1 if w.startswith(ARTICLE) else 2 if w.endswith(SUFFIX) else 3

def levels(w): return enumerate((w, w if len(w) < 4 else w[:2] + "~" + w[-1]))  # word, then outline

def assoc(tabs, gap):                          # lift(a, b): b's odds `gap` words after a, versus anywhere
    spread = Counter(p for tab in tabs for p in set(zip(tab, tab[gap:])))       # Tablets per pair
    pairs = [p for tab in tabs for p in zip(tab, tab[gap:]) if spread[p] < max(3, len(tabs) // 50)]
    left, right = (Counter(x for p in pairs for x in levels(p[side])) for side in (0, 1))
    both = Counter((x, y) for a, b in pairs for x in levels(a) for y in levels(b))
    @cache
    def lift(a, b):
        cells = [(both[x, y], left[x] * right[y]) for x in levels(a) for y in levels(b)]
        return (1 + sum(n * len(pairs) / m if m else 1 for n, m in cells)) / 5
    return lift

def firsts(tab):                               # label -> first word right after a word of that value
    return {value(x): w for x, w in reversed(list(zip(tab, tab[1:])))}
def table(tabs, labels): return [{v: d[v] for v in labels if v in d} for d in map(firsts, tabs)]

def choose_labels(tabs):                       # widest reach, not counting each label's usual follower
    after = defaultdict(Counter)
    for v, w in (p for tab in tabs for p in firsts(tab).items()): after[v][w] += 1
    reach = {v: c.total() - max(c.values()) for v, c in after.items() if v not in TRIED}
    return sorted(reach, key=reach.get)[-K:]

def bits(F, t, l, fit, picked=lambda d: 1):    # fair bet: this word against same-label words nearby
    near = [row[l] for row in F[max(0, t - NEAR):t + NEAR + 1] if l in row]
    return log2(fit(F[t][l]) * sum(map(picked, near)) / sum(picked(d) * fit(d) for d in near))

def scan(F, pi, lift):                         # best run over all starts and stops
    best, succ, ahead, top = {}, {}, {}, (0.0, None)
    for t in reversed(range(len(F))):
        for l, w in F[t].items():
            go = ahead.get(pi[state(w)])       # forced: next Tablet holding the label this word calls
            echo = go and go[1] == value(w)    # would only re-read w's everyday neighbour, so earns 0
            g = (0.0 if echo else bits(F, *go, partial(lift, w))) + best[go] if go else 0.0
            best[t, l] = max(g, 0.0)
            if g > 0: succ[t, l] = go
            if g > top[0]: top = g, (t, l)
        ahead |= {l: (t, l) for l in F[t]}
    path = [top[1]] if top[1] else []
    while path and path[-1] in succ: path.append(succ[path[-1]])
    return top[0], path

def reorder(F, rng):                           # right words and labels, wrong order, same period and topic
    return [F[i] for i in np.lexsort((rng.random(len(F)), np.arange(len(F)) // BLOCK))]

def relabel(F, rng):                           # right words and order, arbitrary labels
    return [dict(zip(row, rng.permutation(list(row.values())).tolist())) for row in F]

def verdict(F, pi, lift, skip, B=999):
    rng, (s, path) = np.random.default_rng(0), scan(F, pi, lift)
    words, net = [F[t][l] for t, l in path], s - log2(max(1, sum(map(len, F))))  # pay for the start
    hits = [sum(scan(wrong(F, rng), pi, lift)[0] >= s for _ in range(B)) for wrong in (reorder, relabel)]
    rank = sum(scan(F, q, lift)[0] >= s for q in permutations(pi))
    blind = sum(bits(F, t, l, partial(skip, a), partial(lift, b))
                for (t, l), a, b in zip(path[2:], words, words[1:]))
    passed = [net >= 10 and not any(hits), rank == 1, blind >= 4.3]
    return dict(passed=passed, net=net, hits=hits, rank=rank, blind=blind, words=words)

def plant(tabs, msg, pi, t, miss, rng):        # write msg where the reader will look, one word per Tablet
    tabs, l = [list(tab) for tab in tabs], pi[0]
    for w in msg:
        while t < len(tabs) and l not in firsts(tabs[t]): t += 1
        if t == len(tabs): break
        if rng.random() >= miss: tabs[t][[value(x) for x in tabs[t]].index(l) + 1] = w
        l, t = pi[state(w)], t + 1
    return tabs

def calibrate(host, donor, labels, pi, lift, skip, length, miss=0.05, trials=20):
    text, rng, score = [w for tab in donor for w in tab[10:]], np.random.default_rng(1), np.zeros((3, 3))
    for _ in range(trials):
        i, t = rng.integers(len(text) - length), rng.integers(max(1, len(host) - 2 * length))
        F = table(plant(host, text[i:i + length], pi, t, miss, rng), labels)
        score += [verdict(G, pi, lift, skip, 199)["passed"] for G in (F, reorder(F, rng), relabel(F, rng))]
    return score / trials                      # rows: planted, misordered, mislabelled

def run(fit, host, donor, evaluation):
    lift, skip, labels = assoc(fit, 1), assoc(fit, 2), choose_labels(fit)
    F = table(fit + host, labels)
    pi = max(permutations(labels), key=lambda q: scan(F, q, lift)[0])            # frozen from here on
    power = {n: calibrate(host, donor, labels, pi, lift, skip, n) for n in (16, 32, 64)}
    floor = next((n for n, p in power.items() if p[0, 0] >= 0.8 and p[1:, 0].max() <= 0.05), None)
    result = verdict(table(evaluation, labels), pi, lift, skip) if floor else "evaluation stays closed"
    return dict(map=pi, power=power, floor=floor, result=result)

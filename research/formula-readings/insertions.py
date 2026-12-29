# Proposed by Claude Code for this project. See insertions-plan.md for sampling and calibration.
"""Insertion-chain test, standard library only. Tokens are normalised words; run each language separately."""
import math, random
from collections import Counter, defaultdict, namedtuple
from functools import lru_cache

Site = namedtuple("Site", "x d key")  # insertion, decoy (word tuples), (opening role, closing role, length bin)

def seams_of(hosts, volumes):
    """Successive sites in each fixed volume list; hosts[i] is the Tablet ID of site i."""
    chains = [sorted((i for i, h in enumerate(hosts) if h in v), key=lambda i: v.index(hosts[i])) for v in volumes]
    return [pair for c in chains for pair in zip(c, c[1:])]

def train(prose, reach=20, stop=100):
    """Association of words 2..reach apart in disjoint prose, ignoring the `stop` most common words."""
    one = Counter(w for t in prose for w in t)
    skip, rate = {w for w, _ in one.most_common(stop)}, (reach - 1) / one.total()
    two = Counter((u, v) for t in prose for i, u in enumerate(t) if u not in skip
                  for v in t[i + 2:i + reach + 1] if v not in skip)
    @lru_cache(None)
    def link(a, b):  # lag 1, the touching pair, is never scored
        cells = [(u, v) for i, u in enumerate(reversed(a)) for j, v in enumerate(b)
                 if 2 <= i + j + 1 <= reach and not skip & {u, v}]
        return sum(math.log((two[u, v] + 1) / (rate * one[u] * one[v] + 1)) for u, v in cells) / max(1, len(cells))
    return link

def score(parts, seams, link):
    return sum(link(parts[i], parts[j]) for i, j in seams)

def relock(sites, rng):
    """Order null: exchange whole insertions only between sites with the same key."""
    pools = defaultdict(list)
    for s in rng.sample(sites, len(sites)):
        pools[s.key].append(s.x)
    return [pools[s.key].pop() for s in sites]

def verdict(sites, seams, link, rng, draws=999):
    """Return (order p, swap p); claim continuity only if BOTH are at or below alpha."""
    def contrast(flips):
        a, b = zip(*((s.d, s.x) if f else (s.x, s.d) for s, f in zip(sites, flips)))
        return score(a, seams, link) - score(b, seams, link)
    real, diff = score([s.x for s in sites], seams, link), contrast([False] * len(sites))
    order = sum(score(relock(sites, rng), seams, link) >= real - 1e-9 for _ in range(draws))
    swap = sum(contrast([rng.random() < .5 for _ in sites]) >= diff - 1e-9 for _ in range(draws))
    return (order + 1) / (draws + 1), (swap + 1) / (draws + 1)

def cut(stream, shapes, role, rng, linked, gap):
    """Pieces with set edge roles and lengths: one passage read onward (gap words dropped), or each from anywhere."""
    out, p = [], rng.randrange(len(stream) // 2)
    for first, last, n in shapes:
        p = p if linked else rng.randrange(len(stream) // 2)
        p = next(q for q in range(p, len(stream) - n) if (role(stream, q), role(stream, q + n - 1)) == (first, last))
        out.append(tuple(stream[p:p + n]))
        p += n + gap
    return out

def control(kind, shapes, stream, role, rng, strays=0.0, gap=3):
    """plant: passage in order; scramble: its order destroyed; drift: decoys as continuous as insertions."""
    if kind == "drift":
        both = cut(stream, [s for s in shapes for _ in "xd"], role, rng, True, gap)
        pairs = [rng.sample(both[i:i + 2], 2) for i in range(0, len(both), 2)]
    else:
        real, other, host = (cut(stream, shapes, role, rng, linked, gap) for linked in (True, False, False))
        pairs = [(o if rng.random() < strays else r, h) for r, o, h in zip(real, other, host)]
    sites = [Site(x, d, (a, b, n.bit_length())) for (x, d), (a, b, n) in zip(pairs, shapes)]
    return [s._replace(x=x) for s, x in zip(sites, relock(sites, rng))] if kind == "scramble" else sites

def lineup(sites, rng, m=5):
    """Blind reader packet: m role-matched orders of the same insertions, plus the sealed index of the true one."""
    true = tuple(s.x for s in sites)
    foils = dict.fromkeys(tuple(relock(sites, rng)) for _ in range(500))
    options = [true] + [f for f in foils if f != true][:m - 1]
    assert len(options) == m, "too few role-matched orders in this run"
    rng.shuffle(options)
    return options, options.index(true)

def toy(rng, length, topic=0):
    """Synthetic prose with a drifting topic; first letter is the role, '*' marks function words."""
    out = []
    for _ in range(length):
        topic = (topic + (rng.random() < .03)) % 30
        word = f"{topic}.{rng.randrange(5)}" if rng.random() < .5 else f"*{rng.randrange(20)}"
        out.append(rng.choice("NV") + word)
    return out

if __name__ == "__main__":  # real run: observed shapes, held-out prose, Tablet IDs, volume lists, alpha .0125
    rng, role, runs = random.Random(107), (lambda text, i: text[i][0]), 40
    link, held = train([toy(rng, 60_000)], stop=40), toy(rng, 30_000)
    shapes = [(rng.choice("NV"), rng.choice("NV"), rng.randint(8, 15)) for _ in range(24)]
    seams = seams_of(range(24), [range(24)])
    arms = [("plant", 0, 3), ("plant", .25, 10), ("plant", .5, 30), ("scramble", 0, 3), ("drift", 0, 3)]
    for kind, strays, gap in arms:
        claims = hits = 0
        for _ in range(runs):
            sites = control(kind, shapes, held, role, rng, strays, gap)
            claims += max(verdict(sites, seams, link, rng, 199)) <= .05
            options, truth = lineup(sites, rng)  # on real texts a human picks; the stand-in below is for toy data
            hits += max(range(5), key=lambda i: score(options[i], seams, link)) == truth
        p = sum(math.comb(runs, h) * .2**h * .8**(runs - h) for h in range(hits, runs + 1))
        print(f"{kind:9}strays={strays:<5}dropped={gap:<3}claims={claims / runs:.2f} reader={hits / runs:.2f} p={p:.2g}")

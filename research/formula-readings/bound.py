"""Volume-departure test. Python 3.12 + numpy. Usage: run(records, manuscripts)"""
import math, random
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
import numpy as np

# Frozen before any score is seen
SEED, FRAMES, GAP, COPY = 81, ((2, 2), (2, 1)), 3, 5
W, BLOCK, CAP, MAXH = 20, 8, 400, 400  # window, shuffle block, slots per work, works
MU, CLIP, PERMS, ALPHA, K = 20, 3, 100_000, 0.01, 99
MINFAM, PLANTS, PLEN, NEED, LEAK = 40, 40, 30, 28, 1

def votes(fam):  # one vote per family per adjacent pair
    c = Counter()
    for a, b in {q for p in FAM[fam] for q in zip(p, p[1:])}:
        c.update(((a, b), (a, None), (None, b), (None, None)))
    return c

def load(records, manuscripts):
    global R, FAM, VOL, TOT
    R = {w: (f, l, [list(ws) for _, ws in ps]) for w, f, l, ps in records()}
    FAM, TOT = defaultdict(list), Counter()
    for f, _, ps in R.values(): FAM[f] += ps
    for f in FAM: TOT.update(votes(f))
    VOL = [[w for w in dict.fromkeys(v) if w in R] for v in manuscripts.values()]

def frames(paras, fr):
    a, b = fr
    for i, p in enumerate(paras):
        for j in range(a, len(p) - b):
            yield i, j, (*p[j-a:j], None, *p[j+1:j+1+b])

@lru_cache(1 << 20)
def near(a, b):  # same word or a spelling/suffix variant
    return SequenceMatcher(None, a, b, False).ratio() >= 0.6

def readout(host, key, fr):  # slots where host departs from its co-bound works
    alt, out = {f: set() for *_, f in frames(host, fr)}, []
    for w in key:
        for i, j, f in frames(R[w][2], fr):
            if f in alt: alt[f].add(R[w][2][i][j])
    for i, j, f in frames(host, fr):
        if out and out[-1][0] == i and j - out[-1][1] < GAP: continue
        if alt[f] and not any(near(host[i][j], x) for x in alt[f]): out.append((i, j))
    return out[:CAP]

def copied(streams):  # families holding COPY successive readout words verbatim
    want, hit = defaultdict(set), defaultdict(set)
    grams = lambda s: zip(*(s[i:] for i in range(COPY)))
    for k, s in enumerate(streams):
        for g in grams(s): want[g].add(k)
    for fam, ps in FAM.items():
        for p in ps:
            for g in grams(p):
                for k in want.get(g, ()):
                    for q in zip(g, g[1:]): hit[(k, *q)].add(fam)
    return hit

def lift(ws, ex, hit=None, k=0):  # log P(b|a)/P(b) without families ex or copied runs
    m, hit, n = Counter(), hit or {}, len(ws)
    for f in ex: m.update(votes(f))
    c = lambda a, b: TOT[a, b] - m[a, b]
    M = np.zeros((n, n))
    for i, a in enumerate(ws):
        for j in range(max(0, i - 2*BLOCK), min(n, i + 2*BLOCK)):
            b = ws[j]
            ab = c(a, b) - len(hit.get((k, a, b), set()) - ex)
            pb = (c(None, b) + 0.5) / c(None, None)
            M[i, j] = math.log((ab / pb + MU) / (c(a, None) + MU))
    return M.clip(-CLIP, CLIP)

def jumble(M, rng, perms):  # p and z against block-wise shuffles of the same words
    n, hits, t, z = len(M), 0, 0, None
    def top(o):  # best W-word window in each row
        c = np.pad(M[o[:, :-1], o[:, 1:]], ((0, 0), (1, 0))).cumsum(1)
        return (c[:, W-1:] - c[:, :1-W]).max(1)
    obs = top(np.arange(n)[None])[0]
    while t < perms and hits < 20:
        x = top(np.argsort(rng.random((2000, n)) + np.arange(n) // BLOCK, 1))
        if z is None: z = (obs - x.mean()) / (x.std() + 1e-9)
        hits += (x >= obs - 1e-9).sum(); t += 2000
    return (hits + 1) / (t + 1), z

def volume_ok(w, host, key, fr, ex, z, rng, py):  # beat K wrong volumes of equal size
    bound = {x for v in VOL if w in v for x in v}
    pool = [x for x in R if x[:2] == w[:2] and R[x][1] == R[w][1]
            and x not in bound and R[x][0] not in ex]
    size = lambda x: sum(map(len, R[x][2]))
    need, seen = sum(map(size, key)), set()
    for _ in range(5 * K):
        py.shuffle(pool)
        sub, n = [], 0
        for x in pool:
            if n >= need: break
            sub.append(x); n += size(x)
        s = tuple(host[i][j] for i, j in readout(host, sub, fr))
        if len(s) < W or s in seen: continue
        seen.add(s)
        if jumble(lift(s, ex), rng, 2000)[1] >= z: return False
        if len(seen) == K: return True
    return False

def score(cases, fr, cut, rng, py):
    S = [[h[i][j] for i, j in readout(h, key, fr)] for _, _, h, key, _ in cases]
    hit, out = copied(S), []
    for k, (tag, w, h, key, ex) in enumerate(cases):
        if len(S[k]) < W: continue
        p, z = jumble(lift(S[k], ex, hit, k), rng, PERMS)
        if p <= cut and volume_ok(w, h, key, fr, ex, z, rng, py):
            out.append((tag, w, p, z, " ".join(S[k])))
    return out

def run(records, manuscripts):
    load(records, manuscripts)
    rng, py = np.random.default_rng(SEED), random.Random(SEED)
    for fr in FRAMES:  # looser frame only if the tighter one lacks works
        best = {}
        for ids in VOL:
            for w in ids:
                f, l, h = R[w]
                key = [x for x in ids if R[x][1] == l and R[x][0] != f]
                n = len(readout(h, key, fr)) if key and l in ("ar", "fa") else 0
                if n >= W: best[f] = max(best.get(f, (0,)), (n, w, key))
        H = sorted(best.values(), reverse=True)[:MAXH]
        if len(H) >= MINFAM: break
    else:
        return "UNTESTABLE"
    cut, cases = ALPHA / len(H), []
    for n, w, key in py.sample(H, PLANTS):
        f, l, h = R[w]
        at, m = readout(h, key, fr), min(n, PLEN)
        d, p = py.choice([(R[x][0], p) for x in R for p in R[x][2] if len(p) >= m
                          and R[x][1] == l and R[x][0] != f and x not in key])
        i, j = py.randrange(len(p) - m + 1), py.randrange(n - m + 1)
        for tag, ws in ("prose", p[i:i+m]), ("jumble", py.sample(p[i:i+m], m)):
            g = [list(q) for q in h]
            for (a, b), x in zip(at[j:j+m], ws): g[a][b] = x
            cases.append((tag, w, g, key, {f, d}))
    got = Counter(r[0] for r in score(cases, fr, cut, rng, py))
    print(fr, "works", len(H), "prose", got["prose"], "jumbles", got["jumble"])
    if got["prose"] < NEED or got["jumble"] > LEAK: return "UNFIT"
    real = [("real", w, R[w][2], key, {R[w][0]}) for _, w, key in H]
    return score(real, fr, cut, rng, py) or "DROP"

def selftest():
    a, b = "o my lord grant light to all".split(), "o my lord grant mercy to all".split()
    toy = [(f"BH{i}", f"f{i}", "ar", [(1, t)]) for i, t in enumerate((a, b, a[::-1]), 1)]
    load(lambda: toy, {"v": ["BH1", None, "BH2"]})
    assert readout([a], ["BH2"], (2, 2)) == [(0, 4)]  # only the substituted word
    assert readout([a], ["BH1"], (2, 2)) == []  # shared wording is never read
    assert copied([a])[0, "my", "lord"] == {"f1"}
    x = lift(a, {"f3"})
    load(lambda: toy[:2], {})
    assert np.allclose(x, lift(a, set()))  # leave-out equals retraining
    rng = np.random.default_rng(1)
    assert jumble(np.zeros((40, 40)), rng, 2000)[0] == 1
    assert jumble(4 * np.eye(40, k=1) - 1, rng, PERMS)[0] < 1e-4

if __name__ == "__main__":
    selftest(); print("self-tests passed")

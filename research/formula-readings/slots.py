"""Slot threads: do the openings after one overused word, read in order,
walk forward through a passage that stands elsewhere as running text?"""
import math
import numpy as np

K = 7        # letters per slot anchor; word spacing is ignored
GAP = 120    # max letters between successive anchors in the base passage
DIL = 2      # host letters required per base letter at every step
MINL = 8     # min slots per frame, cluster and reading
SPAN = 100   # min letters of base passage covered
TOPF = 10    # openers tried per work
CAP = 60     # anchors found in more places than this are stock phrases
SHIFT = 30   # displaced-slot control, in words
ALPHA, MARGIN = 0.01, 3.0


def load(corpus):
    vocab, works, at = {}, [], 0
    for work, fam, _, paras in corpus:
        ws = [w for _, p in paras for w in p if w]
        if not ws:
            continue
        ids = np.array([vocab.setdefault(w, len(vocab)) for w in ws])
        size = np.array([len(w) for w in ws])
        # Arabic-block letters are distinguished by their low byte
        let = np.frombuffer("".join(ws).encode("utf-16-le"), np.uint8)[::2].copy()
        works.append((work, fam, ids, np.cumsum(size) - size, let, at))
        at += len(let) + GAP + 1
    return works, list(vocab)


def kmers(a):
    n = max(len(a) - K + 1, 0)
    x = np.zeros(n, np.int64)
    for j in range(K):
        x = (x << 8) | a[j:j + n]
    return x


def before(x, p):  # the three letters preceding each position
    return x[np.maximum(p - 3, 0)] >> 8 * (K - 3)


def find_slots(works):
    total = np.bincount(np.concatenate([w[2] for w in works]))
    T, frames, arms = total.sum(), [], {0: [], SHIFT: []}
    for wi, (_, _, ids, off, let, at) in enumerate(works):
        x = kmers(let)
        u, c = np.unique(ids, return_counts=True)
        key = c * np.log(c * T / (len(ids) * total[u]))
        ok = np.flatnonzero((c >= MINL) & (key > 0))
        kept = 0
        for q in ok[np.argsort(-key[ok], kind="stable")]:
            t = np.flatnonzero(ids == u[q]) + 1
            pos = {s: off[t[t + s < len(ids)] + s] for s in arms}
            pos = {s: p[p < len(x)] for s, p in pos.items()}
            n = len(pos[0])
            if n < MINL or 2 * len(np.unique(x[pos[0]])) < n:
                continue
            for s, p in pos.items():
                pre = np.full(len(p), -1) if s else before(x, p)
                arms[s].append(np.stack(
                    [np.full(len(p), len(frames)), at + p, x[p], pre]))
            frames.append((wi, int(u[q])))
            kept += 1
            if kept == TOPF:
                break
    return frames, {s: np.concatenate(v, axis=1) for s, v in arms.items()}


def find_hits(works, slots):
    F, H, C, B = slots
    U, ci = np.unique(C, return_inverse=True)
    who, where, pre = [], [], []
    for *_, let, at in works:
        x = kmers(let)
        i = np.minimum(np.searchsorted(U, x), len(U) - 1)
        m = np.flatnonzero(U[i] == x)
        who.append(i[m])
        where.append(at + m)
        pre.append(before(x, m))
    who, where, pre = map(np.concatenate, (who, where, pre))
    n = np.bincount(who, minlength=len(U))
    keep = np.flatnonzero(n[who] <= CAP)
    keep = keep[np.argsort(who[keep], kind="stable")]
    where, pre = where[keep], pre[keep]
    n[n > CAP] = 0
    first, k = np.cumsum(n) - n, n[ci]
    s = np.repeat(np.arange(len(ci)), k)
    e = np.repeat(first[ci] - np.cumsum(k) + k, k) + np.arange(k.sum())
    ok = (where[e] != H[s]) & (pre[e] != B[s])
    s, P = s[ok], where[e][ok]
    o = np.lexsort((P, F[s]))
    return F[s][o], P[o], H[s][o]


def walk(p, h):
    """Longest chain moving forward in both texts under GAP and DIL."""
    best, prev = [1] * len(p), [-1] * len(p)
    for j in range(len(p)):
        i = j - 1
        while i >= 0 and (d := p[j] - p[i]) <= GAP:
            if d and h[j] - h[i] >= DIL * d and best[i] >= best[j]:
                best[j], prev[j] = best[i] + 1, i
            i -= 1
    j, path = best.index(max(best)), []
    while j >= 0:
        path.append(p[j])
        j = prev[j]
    return path[::-1]


def scan(F, P, H):
    cut = np.flatnonzero((np.diff(F) != 0) | (np.diff(P) > GAP)) + 1
    lo, hi, out = np.r_[0, cut], np.r_[cut, len(F)], []
    big, g = hi - lo >= MINL, math.lgamma
    for a, b in zip(lo[big].tolist(), hi[big].tolist()):
        if len(np.unique(H[a:b])) >= MINL:
            path, m = walk(P[a:b].tolist(), H[a:b].tolist()), b - a
            L = len(path)  # S = -log10 of the bound C(m, L) / L!
            S = (2 * g(L + 1) + g(m - L + 1) - g(m + 1)) / math.log(10)
            out.append((S, int(F[a]), path))
    return out


def run(corpus, known=()):
    works, words = load(corpus)
    frames, arms = find_slots(works)
    F, P, H = find_hits(works, arms[0])
    ahead = scan(F, P, H)
    floor = max([0.0] + [c[0] for c in scan(F, P, -H)])  # reversed reading
    moved = {}                                           # displaced slots
    for S, f, _ in scan(*find_hits(works, arms[SHIFT])):
        moved[f] = max(S, moved.get(f, 0.0))
    starts, found = [w[5] for w in works], {}
    for S, f, path in sorted(ahead, reverse=True):
        (host, fam, *_), opener = works[frames[f][0]], words[frames[f][1]]
        p_adj = min(1.0, len(ahead) * 10 ** -max(S, 0.0))
        if (fam in found or len(path) < MINL or path[-1] - path[0] < SPAN
                or p_adj > ALPHA or S < MARGIN + max(floor, moved.get(f, 0.0))):
            continue
        w = np.searchsorted(starts, path[0], "right") - 1
        base, _, ids, off, _, at = works[w]
        a = np.searchsorted(off, path[0] - at, "right") - 1
        b = np.searchsorted(off, path[-1] + K - at)
        found[fam] = dict(host=host, opener=opener, base=base, slots=len(path),
                          p_adj=p_adj, reading=" ".join(words[i] for i in ids[a:b]))
    hit, known = set(found), set(known)
    verdict = ("INCONCLUSIVE: no named commentary recovered" if not hit & known
               else "CANDIDATES" if hit - known else "REJECTED at this sensitivity")
    return verdict, len(ahead), floor, list(found.values())


def synthetic(seed=1):
    rng = np.random.default_rng(seed)
    abc = list("ابتجحدرسعفقكلمنهوي")
    lex = np.array(["".join(rng.choice(abc, n)) for n in rng.integers(3, 7, 3000)])
    z = 1 / np.arange(5, 3005)
    z /= z.sum()

    def draw(n):
        return lex[rng.choice(3000, n, p=z)].tolist()

    stock, passage = [draw(6) for _ in range(40)], draw(66)

    def prose(n):
        out = []
        while len(out) < n:
            out += stock[rng.integers(40)] if rng.random() < 0.05 else draw(5)
        return out

    def host(order):
        out = prose(30)
        for i in order:
            out += ["قوله", *passage[3 * i:3 * i + 3], *prose(rng.integers(15, 31))]
        return out

    texts = [prose(400) for _ in range(300)]
    # the base copy has different word division
    texts[7][200:200] = ["".join(passage[i:i + 2]) for i in range(0, 66, 2)]
    texts += [host(range(22)), host(rng.permutation(22))]
    for i, ws in enumerate(texts):
        yield f"AB{i:05d}", f"F{i}", "ar", [(1, ws)]


if __name__ == "__main__":
    verdict, tests, floor, found = run(synthetic(), known={"F300"})
    print(verdict, f"clusters={tests}", f"reversed={floor:.1f}", *found, sep="\n")
    # REJECTED here means nothing passed except the planted thread
    assert verdict.startswith("REJECTED")
    assert found[0]["base"] == "AB00007" and found[0]["slots"] >= 12

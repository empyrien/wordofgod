"""refrain.py: lines read after one recurring marker in ONE manuscript.
Toy check: python3 refrain.py   Corpus: import refrain; refrain.main(docs, abjad)"""
from types import SimpleNamespace as NS
import numpy as np
import selector as s

N, HELD, GAP, BLOCK, DRAWS, PLANTS, CAP = 17, 8, 19, 6, 399, 100, 4
L = N + HELD

class Model:  # bigram evidence from families outside the tested fold
    def __init__(M, T, keep):
        p = np.flatnonzero(T.same & keep)
        a, b, M.v = T.tok[p].astype(np.int64), T.tok[p + 1], len(T.words)
        M.k, M.c = np.unique(a * M.v + b, return_counts=True)
        M.uses = np.bincount(a, minlength=M.v)
        M.kinds = np.bincount(M.k // M.v, minlength=M.v) + 1  # distinct followers
        M.pb = np.maximum(np.bincount(b, minlength=M.v), 1) / len(b)

    def ev(M, a, b):  # log P(b|a)/P(b), capped so no single phrase carries a line
        q = a.astype(np.int64) * M.v + b
        j = np.minimum(np.searchsorted(M.k, q), len(M.k) - 1)
        c = np.where(M.k[j] == q, M.c[j], 0)
        return np.minimum(np.log((c / M.pb[b] + M.kinds[a]) / (M.uses[a] + M.kinds[a])), CAP)

def label(T, mode, t):
    return t if mode == 'word' else T.abj[t]

def scan(T, M, mode, keep, draws=0, rng=None):
    i = np.flatnonzero(T.same & keep)  # possible markers, grouped by work and label
    g = np.unique((T.work[i].astype(np.int64) << 32) + label(T, mode, T.tok[i]),
                  return_inverse=True)[1]
    o = np.argsort(g, kind='stable')
    i, g, on, route = i[o], g[o], np.zeros(len(i), bool), -1
    for j, (p, q) in enumerate(zip(i.tolist(), g.tolist())):
        if q != route or p - last >= GAP:  # the next use at least GAP words on
            on[j], last, route = True, p, q
    i, g = i[on], g[on]
    m = np.bincount(g)[g] >= L
    i, g = i[m], g[m]
    n, r, x = len(i), np.arange(len(i)), T.tok[i + 1]  # x: the words read
    w = np.flatnonzero(g[:n - L + 1] == g[L - 1:])  # line starts leaving HELD words unread
    own = T.work[i[w]]
    h = np.flatnonzero(np.diff(own, prepend=-1))
    first = np.maximum.accumulate(np.where(np.diff(g, prepend=-1) != 0, r, 0))
    block = r - (r - first) % BLOCK

    def judge(y):  # places never move, only the words y do
        a, b = y[:-1], y[1:]
        k = (g[:-1] * M.v + a) * M.v + b
        o = np.argsort(k, kind='stable')
        again = np.zeros(n - 1, bool)  # same junction within N places: no more credit
        again[o[1:][(np.diff(k[o]) == 0) & (np.diff(o) < N)]] = True
        f, v = (np.append(0, np.cumsum(np.where(again, np.minimum(e, 0), e)))
                for e in (M.ev(a, b), M.ev(b, a)))
        f, v = f[w + N - 1] - f[w], v[w + N - 1] - v[w]
        return np.stack([f - np.maximum(v, 0), v - np.maximum(f, 0)], 1)  # forward, reversed
    S = judge(x)
    E = [np.maximum.reduceat(S if d < 0 else judge(x[np.argsort(block + rng.random(n))]), h)
         for d in range(-1, draws)]
    return NS(i=i, g=g, x=x, w=w, own=own, id=own[h], S=S[:, 0], E=np.array(E))

def lines(r, limit):  # first passing line on each route: what follows is still unread
    k = r.w[r.S > limit[r.own]]
    return k[np.unique(r.g[k], return_index=True)[1]]

def held(M, y, rng):  # last word of the line and HELD new ones, against other orders
    o = np.argsort(rng.random((2000, HELD)), 1) + 1
    o[0] = np.arange(HELD) + 1
    z = y[np.insert(o, 0, 0, 1)]
    v = M.ev(z[:, :-1].ravel(), z[:, 1:].ravel()).reshape(2000, HELD).sum(1)
    return (v >= v[0] - 1e-9).mean()

def trial(T, M, mode, r, src, auth, limit, rng):
    m = rng.choice(np.unique(r.own[T.auth[r.i[r.w]] == auth]))  # one manuscript,
    at = r.i[rng.choice(r.w[r.own == m]) + np.arange(L)]  # its own marker and start
    mark = label(T, mode, T.tok[at[0]])
    while True:  # L consecutive words: another family, unseen by M, marker absent
        q = rng.choice(src)
        z = T.tok[q:q + L].copy()
        if T.fam[q] != T.fam[at[0]] and mark not in label(T, mode, z):
            break
    old, out = T.tok[at + 1].copy(), []
    for y in (z, rng.permutation(z)):  # intact, then its scrambled twin
        T.tok[at + 1] = y
        t = scan(T, M, mode, T.work == m)  # routes rebuilt from the altered text
        hit = [a for a in lines(t, limit) if np.isin(t.i[a:a + N], at).sum() > N / 2]
        out += [bool(hit), bool(hit) and held(M, t.x[hit[0] + N - 1:hit[0] + L], rng) <= .05]
    T.tok[at + 1] = old
    return out

def main(docs, abjad, seed=17):
    rng, T = np.random.default_rng(seed), s.load(docs, abjad)
    M = [Model(T, T.fold != k) for k in range(3)]
    src = [np.flatnonzero((T.fold[L - 1:] == k) & (T.para[L - 1:] == T.para[:1 - L]))
           for k in range(3)]  # starts of L consecutive words
    gain = np.mean([m.ev(T.tok[q], T.tok[q + 1]).mean() for m, q in zip(M, src)])
    for mode in ('word', 'value'):
        R = [scan(T, M[k], mode, T.fold == k, DRAWS, rng) for k in range(3)]
        bar = np.zeros((len(T.names), 2))
        for r in R:
            bar[r.id] = np.quantile(r.E, .95, 0)  # a manuscript's own controls
        E = np.concatenate([r.E - bar[r.id] for r in R], 1)
        top = E[1:].max(1)  # best manuscript in each control
        limit = bar[:, 0] + np.sort(top[:, 0])[-int(.025 * (DRAWS + 1))]
        need = 1 + np.median(limit[np.concatenate([r.id for r in R])]) / gain
        print(f'\n{mode}: {E.shape[1]} manuscripts, {sum(len(r.w) for r in R)} lines per control, '
              f'{gain / np.log(2):.2f} bits per junction; average line passes from {need:.0f} words')
        for z, way in enumerate(('forward', 'reversed')):
            p = 2 * (1 + (top[:, z] >= E[0, :, z].max()).sum()) / (DRAWS + 1)
            own = (1 + (E[1:, :, z] >= E[0, :, z]).sum(0)) / (DRAWS + 1)
            print(f'  {way}: p={min(1, p):.4f}; own p<=.05 in {(own <= .05).mean():.3f} of manuscripts')
        for name, auth in (('BH', 0), ('BB', 1)):
            got = [trial(T, M[k], mode, R[k], src[k], auth, limit, rng)
                   for k in np.arange(PLANTS) % 3 if (T.auth[R[k].i] == auth).any()]
            print(f'  {name}, {len(got)} plants: intact found/confirmed, scrambled found/confirmed',
                  np.mean(got, 0).round(2) if got else 'no room')
        for k, r in enumerate(R):
            for a in lines(r, limit):
                p, y = r.i[a:a + L], r.x[a:a + L]
                new = (T.seen[s.key(T.fam[p[1:N]], y[:N - 1], y[1:N])] == 0).sum()
                t = [T.words[j] for j in y]
                print('  LINE', T.names[T.work[p[0]]], 'after', T.words[T.tok[p[0]]],
                      T.no[T.para[p]].tolist(), f'{new}/{N - 1} junctions new to this family,',
                      f'held p={held(M[k], y[N - 1:], rng):.4f}\n   ', *t[:N], '||', *t[N:])

if __name__ == '__main__':  # toy language with no hidden line
    g = np.random.default_rng(1)
    follow = g.integers(0, 2000, (2000, 5)).tolist()
    def text(w=0):
        for u, v, z in zip(g.random(400), g.integers(0, 5, 400), 2000 * g.random(400) ** 3):
            w = follow[w][v] if u < .6 else int(z)
            yield str(w)
    main([(a + str(j), a + str(j), '', [(p, list(text())) for p in range(15)])
          for a in s.AUTH for j in range(20)], lambda w: 1 + int(w) % 300)

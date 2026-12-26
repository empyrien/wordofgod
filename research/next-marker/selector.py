"""Syntax-steered abjad reader. Usage: main(docs, abjad)"""
import time
from types import SimpleNamespace as NS
from zlib import crc32
import numpy as np

V, RANK, K = 6000, 48, 16  # vocabulary, association rank, syntactic states
GAP, BLOCK, LINE, B = 19, 6, 8, 399  # source distance, control block, junctions/line, draws
MIN_CELL, MIN_LINKS, BITS = 100, 300, 27
GROUNDED, WIDE_N, WIDE_MAX = (5, 9, 19, 95, 361), 12, .02
AUTH, AL = {'BH': 0, 'BB': 1, 'AB': 2}, '\u0627\u0644'

def key(f, a, b):
    u = lambda x, m: x.astype(np.uint64) * np.uint64(m)
    h = (u(f, 0x9E3779B97F4A7C15) ^ u(a, 0xC2B2AE3D27D4EB4F)) + u(b, 1)
    return (u(h, 0x165667B19E3779F9) >> np.uint64(64 - BITS)).astype(int)

def load(docs, abjad):
    vid, fam, toks, rows, names = {}, {}, [], [], []
    for work, family, _, paras in docs:
        if work[:2] in AUTH:
            names.append(work)
            for no, ws in paras:
                if ws:
                    toks.append(np.array([vid.setdefault(w, len(vid)) for w in ws], np.int32))
                    rows.append((len(ws), len(names) - 1, fam.setdefault(family, len(fam)),
                                 AUTH[work[:2]], no))
    n, work, f, a, no = np.array(rows, np.int32).T
    para = np.repeat(np.arange(len(n)), n)
    T = NS(tok=np.concatenate(toks), para=para, no=no, names=names, words=list(vid),
           work=work[para], fam=f[para], auth=a[para],
           same=np.append(para[1:] == para[:-1], False))
    owner, fold = np.zeros(len(fam), int), np.zeros(len(fam), np.int8)
    owner[f] = a
    fold[np.lexsort((-np.bincount(T.fam), owner))] = np.arange(len(fam)) % 3
    T.fold = fold[T.fam]  # families are never split
    T.abj = np.array([abjad(w) for w in T.words])
    rank = np.empty(len(vid), int)
    rank[np.argsort(-np.bincount(T.tok), kind='stable')] = np.arange(len(vid))
    T.rid = np.array([r if r < V - 1000 else  # rare words pool by article + ending
                      V - 1000 + crc32(((w[:2] == AL) * AL + w[-2:]).encode()) % 1000
                      for r, w in zip(rank.tolist(), T.words)])
    p = np.flatnonzero(T.same)
    h = np.sort(key(T.fam[p], T.tok[p], T.tok[p + 1]))
    T.seen = np.zeros(1 << BITS, np.int8)  # times a pair is adjacent in a family: 0, 1, 2+
    T.seen[h] = 1
    T.seen[h[1:][h[1:] == h[:-1]]] = 2
    return T

def geometry(T, lm, rng):
    p = np.flatnonzero(T.same & (T.fold == lm))
    X = np.bincount(T.rid[T.tok[p]] * V + T.rid[T.tok[p + 1]], minlength=V * V)
    X = X.astype(np.float32).reshape(V, V)
    X = np.log1p(X) - np.log1p(np.outer(X.sum(1), X.sum(0) / X.sum()))
    Q = rng.standard_normal((V, RANK + 8), np.float32)
    for _ in range(4):
        Q = np.linalg.qr(X @ (X.T @ Q))[0]
    U, s, W = np.linalg.svd(Q.T @ X, full_matrices=False)
    s = np.sqrt(s[:RANK])
    R = Q @ U[:, :RANK] * s  # what each word expects next
    S = R @ (W[:RANK] * s[:, None])  # smoothed log association, w then x
    Z = R / (np.linalg.norm(R, axis=1, keepdims=True) + 1e-6)
    cen = Z[:K]
    for _ in range(25):
        cls = (Z @ cen.T).argmax(1)
        cen = np.stack([Z[cls == k].sum(0) if (cls == k).any() else cen[k] for k in range(K)])
        cen /= np.linalg.norm(cen, axis=1, keepdims=True) + 1e-6
    q = lambda M: np.rint(31 * np.clip(M, -4, 4)).astype(np.int8)
    return NS(cls=cls, S=q(S), D=q(S - S.T))  # D: shared topic cancels

def nodes(T, vals, keep, patch=None):
    tok = T.tok.copy()
    if patch:
        tok[patch[0]] = patch[1]
    lut = np.full(max(T.abj.max(), *vals) + 1, -1)
    lut[list(vals)] = np.arange(len(vals))
    vi = lut[T.abj][tok]
    # The word read is never itself a marker, so swapping such words cannot move a marker.
    p = np.flatnonzero(keep & T.same & (vi >= 0) & (np.append(vi[1:], 0) < 0))
    n, wk, mark, r = len(p), T.work[p], tok[p], np.arange(len(p))
    succ = np.full((n, len(vals)), -1)
    for v in range(len(vals)):
        ix = np.append(np.flatnonzero(vi[p] == v), n)
        j = ix[np.searchsorted(ix, r, 'right')]
        succ[:, v] = np.where(np.append(wk, -1)[j] == wk, j, -1)
    g = np.lexsort((p, mark, wk))  # control strata: same work, same marker word...
    new = np.append(True, (np.diff(wk[g]) != 0) | (np.diff(mark[g]) != 0))[:n]
    for _ in range(2):  # ...cut into runs of BLOCK consecutive uses
        st = np.maximum.accumulate(np.where(new, r, 0))
        new = new | ((r - st) % BLOCK == 0)
    sid = np.cumsum(new) - 1
    size = np.bincount(sid)[sid]

    def swap(k):
        o = np.empty(n, int)
        o[g] = g[st + (r - st + k) % size]
        return o
    return NS(n=n, p=p, wk=wk, f=T.fam[p], y=tok[p + 1], succ=succ, swap=swap,
              draw=lambda rng: swap(rng.integers(0, 1 << 30, n)[sid]),
              first=np.flatnonzero(np.append(True, np.diff(wk) != 0)[:n]).tolist())

def read(T, G, N, y, policy):
    nxt = N.succ[np.arange(N.n), policy[G.cls[T.rid[y]]]].tolist()
    path = []
    for n in N.first:  # one reader per work
        while n >= 0:
            path.append(n)
            n = nxt[n]
    path = np.array(path)
    a, b = path[:-1], path[1:]
    k = N.wk[a] == N.wk[b]
    return path, a[k], b[k]

def credit(T, M, a, b, f, gap, lim=0):  # nothing if the pair ever stood together in the family
    ok = (gap >= GAP) & (T.seen[key(f, a, b)] <= lim)
    return M[T.rid[a], T.rid[b]].astype(int) * ok, ok

def learn(T, G, N):
    y, c, src, policy = N.y, G.cls[T.rid[N.y]], np.arange(N.n), None
    mate = y[N.swap(1)]  # word after a neighbouring use of the same marker
    best = lambda S, Q, M: np.where(M < MIN_CELL, -np.inf, S / np.sqrt(Q + 1)).argmax(-1)
    for _ in range(3):  # all markers first, then only those the reader visits
        S, Q, M = np.zeros((3, K, N.succ.shape[1]))
        for v in range(S.shape[1]):
            i = src[N.succ[src, v] >= 0]
            j = N.succ[i, v]
            arg = N.f[i], N.p[j] - N.p[i]
            d = credit(T, G.D, y[i], y[j], *arg)[0] - credit(T, G.D, y[i], mate[j], *arg)[0]
            for A, w in (S, d), (Q, d * d), (M, y[j] != mate[j]):
                A[:, v] = np.bincount(c[i], w, K)
        if policy is None:
            policy = const = np.full(K, best(S.sum(0), Q.sum(0), M.sum(0)))
        policy = np.where(M.max(1) < MIN_CELL, policy, best(S, Q, M))
        src = np.unique(read(T, G, N, y, policy)[0])
    return const, policy

def score(T, G, N, y, policies, tau):
    mean = []
    for q in policies:
        _, a, b = read(T, G, N, y, q)
        arg = y[a], y[b], N.f[a], N.p[b] - N.p[a]
        z, ok = credit(T, G.D, *arg)
        mean.append(z.sum() / max(ok.sum(), 1))
    z, r = credit(T, G.S, *arg)[0], np.arange(len(a))
    st = np.maximum.accumulate(np.where(np.append(True, np.diff(N.wk[a]) != 0)[:len(a)], r, 0))
    head = (r - st) % LINE == 0  # lines are cut at fixed positions
    s, L = r[head], np.cumsum(head) - 1
    good = (np.bincount(L) == LINE) & (np.bincount(L, z) >= tau)
    s = s[:-1][good[:-1] & good[1:] & (N.wk[a[s[:-1]]] == N.wk[a[s[1:]]])]  # with follow-on
    at = [N.p[np.append(a[i:i + 2 * LINE], b[i + 2 * LINE - 1])] + 1 for i in s]
    return mean[1] - mean[0], mean[1], len(np.unique(N.f[a[s]])), ok.sum(), at

def run(T, G, auth, vals, patch, f, rng):
    keep = lambda k: (T.auth == auth) & (T.fold == k % 3)
    A, N = nodes(T, vals, keep(f + 1), patch), nodes(T, vals, keep(f), patch)
    if min(A.n, N.n) < MIN_LINKS:
        return NS(p=1., z=0., links=0, hits=0, null=0., at=[])
    policies = learn(T, G, A)
    s = np.flatnonzero(keep(f + 1)[:-LINE] & (T.para[:-LINE] == T.para[LINE:]))
    s = rng.choice(s, 50000)
    tau = np.median(sum(credit(T, G.S, T.tok[s + d], T.tok[s + d + 1], T.fam[s], GAP, 1)[0]
                        for d in range(LINE)))  # median line of ordinary prose
    judge = lambda y: score(T, G, N, y, policies, tau)
    gain, level, hits, links, at = judge(N.y)
    C = np.array([judge(N.y[N.draw(rng)])[:3] for _ in range(B)])
    p = (1 + (C[:, 0] >= gain).sum()) / (B + 1) if links >= MIN_LINKS else 1.
    return NS(p=p, z=(level - C[:, 1].mean()) / (C[:, 1].std() + 1e-9), links=int(links),
              hits=hits, null=(1 + C[:, 2].sum()) / (B + 1), at=at)

def plant(T, share, rng):  # hide consecutive AB prose in BH under a rule the detector never sees
    N = nodes(T, GROUNDED, T.auth == 0)
    freq, final = (np.bincount(x, minlength=len(T.words)) for x in (T.tok, T.tok[~T.same]))
    needs = (freq >= 200) & (4 * final < freq * (~T.same).mean())  # rarely ends a paragraph
    state = np.where(needs, 1, np.where([w[:2] == AL for w in T.words], 2, 3))  # 9, 19, 95
    prose = [T.tok[(T.auth == 2) & (T.fold == k)] for k in range(3)]
    prose = [iter(x[~np.isin(T.abj[x], GROUNDED)].tolist()) for x in prose]
    pos, word, hosts = [], [], set()
    for n, end in zip(N.first, N.first[1:] + [N.n]):
        if end - n >= 40 and rng.random() < share:
            n += int(rng.integers(10))
            hosts.add(int(N.f[n]))
            for w in prose[T.fold[N.p[n]]]:
                pos.append(N.p[n] + 1)
                word.append(w)
                n = N.succ[n, state[w]]
                if n < 0:
                    break
    return (np.array(pos, int), np.array(word, int)), hosts

def main(docs, abjad, seed=19):
    t0, rng, T = time.time(), np.random.default_rng(seed), load(docs, abjad)
    share = np.bincount(T.abj[T.tok[T.auth == 2]]) / (T.auth == 2).sum()
    share[0] = 0
    wide = np.argsort(-share * (share <= WIDE_MAX))[:WIDE_N].tolist()  # AB frequency only
    sets, hosts = {'grounded': GROUNDED, 'wide': wide}, {}
    jobs = {(a, s): (AUTH[a], v, None) for a in AUTH for s, v in sets.items()}
    for i in range(3):  # no message, marker grammar intact
        for s, v in sets.items():
            N = nodes(T, v, T.auth == 1)
            jobs[f'NULL{i}', s] = 1, v, (N.p + 1, N.y[N.draw(rng)])
    for q in 1., .4:
        j = f'PLANT{q:.0%}', 'grounded'
        patch, hosts[j] = plant(T, q, rng)
        jobs[j] = 0, GROUNDED, patch
    res = {j: [] for j in jobs}
    for f in range(3):
        G = geometry(T, (f + 2) % 3, rng)
        for j, job in jobs.items():
            res[j].append(run(T, G, *job, f, rng))
    P = {j: min(1, 2 * np.mean([r.p for r in rs])) for j, rs in res.items()}

    def tally(js):  # families with a stretch, number expected, FDR
        rs = [r for j in js for r in res[j]]
        hits, null = sum(r.hits for r in rs), sum(r.null for r in rs)
        return hits, round(null, 2), round(null / hits, 3) if hits else 1.
    for j, rs in res.items():
        print(*j, f'p={P[j]:.4f}', [(r.links, round(r.p, 4), round(r.z, 1)) for r in rs], tally([j]))
        if j in hosts:
            found = {int(T.fam[p[0]]) for r in rs for p in r.at}
            print('  planted among families found:', len(found & hosts[j]), 'of', len(found))
    sane = min(P[j] for j in P if j[0][:4] == 'NULL') > .05 / 6
    live, h = sorted((j for j in jobs if j[0] in ('BH', 'BB')), key=P.get), 0
    for i, j in enumerate(live):
        h = max(h, min(1, P[j] * (4 - i)))  # Holm over the four real tests
        print(*j, f'Holm={h:.4f}',
              'INVALID: control fails' if not sane else
              'THIN: no conclusion' if min(r.links for r in res[j]) < MIN_LINKS else
              'NO POWER' if h > .05 and P['PLANT100%', 'grounded'] > .05 else
              'no effect' if h > .05 else
              'GENERIC: also in AB' if P['AB', j[1]] <= .05 else 'SYNTAX SELECTS THE VALUE')
    real, ab = tally(live), tally([('AB', s) for s in sets])
    print('stretches BH+BB', real, 'AB', ab, f'{time.time() - t0:.0f}s')
    if sane and real[2] <= .05 < ab[2]:
        for j in live:
            for p in (p for r in res[j] for p in r.at):
                print(*j, T.names[T.work[p[0]]], T.no[T.para[p]].tolist(),
                      ' '.join(T.words[i][0] + '.' * (len(T.words[i]) - 1) for i in T.tok[p]))

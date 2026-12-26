"""State-dependent marker walk: the word after a marker picks, by grammatical
class, which marker value is sought next in the same work. Prints no text."""
import itertools, time
from array import array
import numpy as np

# Frozen before any result is seen
VALUES = (5, 9, 19, 95, 361)
HALF, TOKENS = 16, 33              # 17-word line + 16-word continuation = 32 links
REPS, ALPHA, BLOCK = 200, .01, 12  # observed order + 199 shuffles
CONTROLS, MIN_FIT, POWER = 30, 10, .8
SMOOTH, CAP, SEED = .5, 3., 20
CLOSED = set("من في الى الي على علي عن مع ان لا ما لم لن قد اذا لو كل بعد قبل عند بين حتى حتي ثم او "
             "الذي التي الذين الا غير يا از در به با بر كه تا هر اين چون اگر براي بي".split())
NOT_NOUN = set("اليه اليها اليك اليكم اليهم الينا الهي الهنا الواح الطاف الحان الهام التفات البته".split())
# Every class->value map except the 5 constant ones (your colleague's test)
MAPS = np.array([m for m in itertools.product(range(5), repeat=3) if len(set(m)) > 1])


def klass(w):  # 0 needs a continuation, 1 definite noun, 2 other
    if w in CLOSED: return 0
    return 1 if w.startswith("ال") and len(w) > 3 and w not in NOT_NOUN else 2


class Corpus:
    def __init__(self, docs, abjad):
        voc, ids, end, self.meta, fid = {}, array("i"), bytearray(), [], {}
        for work, fam, lang, paras in docs:
            a = len(ids)
            for _, ws in paras:
                if len(ws):
                    ids.extend(voc.setdefault(w, len(voc)) for w in ws)
                    end.extend(bytes(len(ws) - 1) + b"\1")
            self.meta.append((work, work if fam is None else fam, lang, a, len(ids)))
        self.ids, self.end = np.frombuffer(ids, np.int32), np.frombuffer(end, np.uint8) > 0
        self.cls = np.array([klass(w) for w in voc])
        self.val = np.array([VALUES.index(v) if v in VALUES else -1 for v in map(abjad, voc)])
        self.fam = np.array([fid.setdefault(m[1], len(fid)) for m in self.meta])
        self.wk = np.repeat(np.arange(len(self.meta)), [m[4] - m[3] for m in self.meta])
        i = np.flatnonzero(~self.end)                  # neighbours within paragraphs
        a, b, V = self.ids[i], self.ids[i + 1], len(voc)
        self.n = np.bincount(self.ids, minlength=V)
        self.key, inv, self.cnt = np.unique(a.astype(np.int64) * V + b, return_inverse=True, return_counts=True)
        self.fkey, self.fcnt = np.unique(self.fam[self.wk[i]] * len(self.key) + inv, return_counts=True)
        C = np.bincount(self.cls, self.n, 3)
        G = np.bincount(self.cls[a] * 3 + self.cls[b], minlength=9).reshape(3, 3)
        self.rate = G / np.maximum(np.outer(C, C), 1)  # expected counts include class order

    def order_score(self, u, fams):
        """How much more often other families write a-b than b-a, beyond class order."""
        u, rows = u.astype(np.int64), []
        for r in np.array_split(u, len(u) // 256 + 1):
            q = (r[:, None] * len(self.n) + u).ravel()
            p = np.minimum(np.searchsorted(self.key, q), len(self.key) - 1)
            c = np.where(self.key[p] == q, self.cnt[p], 0)
            h = np.flatnonzero(c)
            for f in fams:                             # leave out host (and donor) family
                k = f * len(self.key) + p[h]
                j = np.minimum(np.searchsorted(self.fkey, k), len(self.fkey) - 1)
                c[h] -= np.where(self.fkey[j] == k, self.fcnt[j], 0)
            e = self.rate[self.cls[r][:, None], self.cls[u]] * np.outer(self.n[r], self.n[u])
            rows.append(np.log((c.reshape(e.shape) + SMOOTH) / (e + SMOOTH)).astype(np.float32))
        M = np.vstack(rows)
        return np.clip(M - M.T, -CAP, CAP)

    def scan(self, z, end, fams, rng):
        """Best score over all maps and starts in one work, observed and shuffled."""
        p = np.flatnonzero((self.val[z] >= 0) & ~end); n = len(p)
        if n < TOKENS: return None
        v, f, ar = self.val[z[p]], z[p + 1], np.arange(n + 1)
        c = np.append(self.cls[f], 0)
        nxt = np.full((5, n + 1), n)                   # n = ran out of markers
        for k in range(5):
            h = np.flatnonzero(v == k)
            nxt[k, :n] = np.append(h, n)[np.searchsorted(p[h], p + 2)]
        succ = far = nxt[MAPS[:, c], ar]
        for _ in range(5): far = np.take_along_axis(far, far, 1)
        ok = far[:, :n] < n                            # 32 further steps exist
        if not ok.any(): return None
        u, x = np.unique(f, return_inverse=True)
        M = self.order_score(u, fams)
        # Shuffle only among same marker word, same class, nearby: the walk never changes
        key = z[p].astype(np.int64) * 3 + c[:n]
        o = np.argsort(key, kind="stable"); xo = x[o]
        new = np.append(True, np.diff(key[o]) != 0)
        rank = ar[:n] - np.maximum.accumulate(np.where(new, ar[:n], 0))
        grp = np.cumsum(new | (rank % BLOCK == 0))
        X = np.tile(x[:, None], REPS)
        protected = self.val[f] >= 0
        if getattr(self, "protect", False):
            move = np.flatnonzero(~protected[o])
            for r in range(1, REPS):
                X[o[move], r] = xo[move[np.lexsort((rng.random(n)[move], grp[move]))]]
            assert np.all(X[protected] == x[protected, None])
        else:
            for r in range(1, REPS): X[o, r] = xo[np.lexsort((rng.random(n), grp))]
        assert np.all(self.cls[u[X]] == c[:n, None])
        E = np.full((5, n + 1, REPS), -1e9, np.float32)
        for k in range(5):
            i = np.flatnonzero(nxt[k, :n] < n)
            if not len(i): continue
            a, b = X[i], X[nxt[k, i]]
            q = ((a * len(u) + b) * REPS + np.arange(REPS)).ravel()
            _, inv, m = np.unique(q, return_inverse=True, return_counts=True)
            E[k, i] = M[a, b] / m[inv].reshape(a.shape)  # a repeated pair shares one vote
        best, at = np.full(REPS, -np.inf), None
        for m in np.flatnonzero(ok.any(1)):
            S, s = E[MAPS[m][c], ar], succ[m]
            for _ in range(4): S, s = S + S[s], s[s]   # 1 -> 16 links
            T = np.minimum(S, S[s]); t = T.max(0)      # weaker of line and continuation
            if t[0] > best[0]: at = (int(m), int(p[T[:, 0].argmax()]))
            best = np.maximum(best, t)
        return best, at, ok, p

    def order_p(self, w, fams, rng):
        """The same 33 words in 999 jumbled orders."""
        u, x = np.unique(w, return_inverse=True)
        P = np.vstack([x, rng.permuted(np.tile(x, (999, 1)), axis=1)])
        L = self.order_score(u, fams)[P[:, :-1], P[:, 1:]]
        T = np.minimum(L[:, :HALF].sum(1), L[:, HALF:].sum(1))
        return float((T >= T[0] - 1e-4).mean())

    def walk(self, z, end, q, g, line=None):
        """Plain reader from marker q; given a line, writes it. None = does not fit."""
        out = []
        for t in range(TOKENS):
            if q is None: return None
            if line is not None: z[q + 1] = line[t]
            out.append(q + 1)
            hit = (self.val[z[q + 2:]] == g[self.cls[z[q + 1]]]) & ~end[q + 2:]
            q = q + 2 + int(hit.argmax()) if hit.any() else None
        return out

    def donor(self, w, rng):
        """33 consecutive words, one paragraph, other family, same language."""
        for t in rng.integers(len(self.ids) - TOKENS, size=100000).tolist():
            d = self.wk[t]
            if (self.fam[d] != self.fam[w] and self.meta[d][2] == self.meta[w][2]
                    and not self.end[t:t + TOKENS - 1].any()):
                return t


def run(docs, abjad, protect=False, trace=None):
    t0, rng, C = time.process_time(), np.random.default_rng(SEED), Corpus(docs, abjad)
    C.protect = protect
    cut = lambda w: slice(*C.meta[w][3:5])
    marks = dict(zip(VALUES, np.bincount(C.val[C.ids] + 1, minlength=6)[1:].tolist()))
    res = {}
    for w in range(len(C.meta)):
        r = C.scan(C.ids[cut(w)], C.end[cut(w)], {int(C.fam[w])}, rng)
        if r: res[w] = r
    if not res:
        return {"verdict": "NOT TESTABLE: no work holds a 33-marker walk", "markers": marks}
    W, B = list(res), np.array([r[0] for r in res.values()])

    if trace is not None:
        trace.add(C, W, res, B)

    def judge(h, z, end, fams, r):
        t, (m, q) = r[:2]
        null = np.vstack([np.delete(B, h, 0), t]).max(0)[1:]  # max over works, maps, starts
        p = (1 + int((null >= t[0]).sum())) / REPS
        pos = C.walk(z, end, q, MAPS[m])
        o = C.order_p(z[pos], fams, rng)
        return p <= ALPHA and o <= ALPHA, p, o, pos, m

    n = dict.fromkeys(("no_fit", "missed", "recovered", "jumbled", "jumbled_alarms"), 0)
    for _ in range(CONTROLS):
        m = int(rng.integers(len(MAPS))); g = MAPS[m]
        hosts = [h for h, w in enumerate(W) if res[w][2][m].any()]
        h = int(rng.choice(hosts)) if hosts else 0
        w = W[h]; src, end = C.ids[cut(w)], C.end[cut(w)]
        t, z, put = C.donor(w, rng), src.copy(), None
        if hosts and t is not None:
            q, line = int(rng.choice(res[w][3][res[w][2][m]])), C.ids[t:t + TOKENS]
            put = C.walk(z, end, q, g, line)
        if put is None:
            n["no_fit"] += 1; continue
        assert (z[C.walk(z, end, q, g)] == line).all()        # reader returns the exact line
        fams = {int(C.fam[w]), int(C.fam[C.wk[t]])}
        j = judge(h, z, end, fams, C.scan(z, end, fams, rng))
        if trace is not None:
            trace.sample(C, w, m, z, put, j)
        n["recovered" if j[0] and len(set(j[3]) & set(put)) >= 25 else "missed"] += 1
        pairs = set(zip(line[:-1].tolist(), line[1:].tolist()))
        for _ in range(500):                                  # same words, no original neighbours
            y, z = rng.permutation(line), src.copy()
            if pairs.isdisjoint(zip(y[:-1].tolist(), y[1:].tolist())) and C.walk(z, end, q, g, y):
                n["jumbled"] += 1
                n["jumbled_alarms"] += judge(h, z, end, fams, C.scan(z, end, fams, rng))[0]
                break

    h = int(B[:, 0].argmax()); w = W[h]
    flag, p, o, pos, m = judge(h, C.ids[cut(w)], C.end[cut(w)], {int(C.fam[w])}, res[w])
    if trace is not None:
        trace.end(C,w,pos,m)
    fit = n["missed"] + n["recovered"]; power = n["recovered"] / max(fit, 1)
    if n["jumbled_alarms"] > max(1, .1 * n["jumbled"]): v = "INVALID: jumbled controls raise alarms"
    elif flag: v = "CANDIDATE ORDER SIGNAL: needs blind reading and replication; not evidence of meaning"
    elif fit < MIN_FIT or power < POWER: v = "INCONCLUSIVE: too sparse or too insensitive"
    else: v = "NO SIGNAL for this rule family where controls fit"
    return {"verdict": v, "p_search": p, "p_order": o, "best_work": C.meta[w][0],
            "best_map": [VALUES[i] for i in MAPS[m]], "follower_positions": pos,
            "markers": marks, "works_testable": len(W),
            "maps_testable": int(np.any([r[2].any(1) for r in res.values()], 0).sum()),
            "controls": n, "power_given_fit": round(power, 2), "cpu_s": round(time.process_time() - t0)}


def toy(works, lo, hi, seed):
    """Invented word codes: 70% of steps take one of ten habitual successors."""
    rng, k = np.random.default_rng(seed), len(CLOSED)
    words = (sorted(CLOSED) + ["ال%03d" % i for i in range(200)] + ["w%d" % i for i in range(340)]
             + ["m%d.%d" % (v, j) for v in VALUES for j in range(3)])
    P = np.repeat([.25 / k, .25 / 200, .427 / 340, .005, .005, .005, .0083, .001], [k, 200, 340] + [3] * 5)
    P /= P.sum(); V = len(P)
    habit = np.array([rng.choice(V, 10, False, P) for _ in range(V)])
    s, seq = rng.choice(V, works, p=P), []
    for _ in range(hi):
        s = np.where(rng.random(works) < .7, habit[s, rng.integers(10, size=works)], rng.choice(V, works, p=P))
        seq.append(s)
    for i, row in enumerate(np.array(seq).T):
        t = [words[x] for x in row[:rng.integers(lo, hi)]]
        yield (("BH", "BB", "AB")[i % 3] + str(i), "F%d" % (i // 2), "toy",
               [(j, t[j:j + 100]) for j in range(0, len(t), 100)])


def selftest():
    code = lambda w: int(w[1:].split(".")[0]) if w[0] == "m" else 1
    r = run(toy(40, 3000, 9000, SEED), code); print(r)
    c = r["controls"]; fit = c["missed"] + c["recovered"]
    assert fit >= MIN_FIT and c["recovered"] >= POWER * fit, "planted lines not recovered"
    assert c["jumbled_alarms"] <= 1, "jumbled words raise alarms"
    assert r["verdict"].startswith("NO SIGNAL"), "unplanted corpus raised an alarm"
    assert run(toy(40, 100, 300, SEED), code)["verdict"].startswith("NOT TESTABLE")
    print("self-test passed")


if __name__ == "__main__":
    selftest()                     # real use: print(run(docs, abjad))

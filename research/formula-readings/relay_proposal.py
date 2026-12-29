# Claude Code’s proposed word relay. See relay-plan.md for changes to the evaluation.
import re, sys, unicodedata, numpy as np
AB = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
              [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
FOLD = str.maketrans(dict("ٱا ىي یي ەه کك".split()))  # spelling variants
LOAN = dict("ةه گك پب چج ژز".split())  # letters that borrow another letter's value
L, M, TOP, KEYS, PLANTS = 10, 8, 100, 99, 20  # opening, unseen continuation, finalists
rng = np.random.default_rng(108)

def words(s):  # a standalone و joins the next word
    s = "".join(c for c in unicodedata.normalize("NFD", s).translate(FOLD) if c in AB or c in LOAN or c.isspace())
    return re.sub(r"(?<!\S)و\s+", "و", s).split()
def toy():  # smoke test only: each word depends on the two before it
    lex = sorted({"".join(rng.choice(list(AB)[:12], rng.integers(2, 5))) for _ in range(700)})
    succ = rng.integers(len(lex), size=(len(lex), 6))
    def text():
        s = list(rng.integers(len(lex), size=2))
        for _ in range(60): s.append(succ[s[-1], (s[-2] + rng.integers(2)) % 6])
        return " ".join(lex[i] for i in s)
    return [(k, f"{k}{i // 100}", text()) for k, n in dict(train=4000, test=800, prose=40).items() for i in range(n)]
def H(*cols):  # hash of aligned word columns
    h = np.zeros(len(cols[0]), np.uint64)
    for c in cols: h = h * np.uint64(0x9E3779B97F4A7C15) + c.astype(np.uint64) + np.uint64(1)
    return h
def look(table, h):
    i = np.minimum(np.searchsorted(table[0], h), len(table[0]) - 1)
    return np.where(table[0][i] == h, table[1][i], 0)
def gain(v, w, x):  # lift of x after w over chance; extra lift from knowing v
    p1 = (C[x] + .5) / (C.sum() + .5 * V); n = look(T2, H(v, w))
    p2 = .8 * look(T2, H(w, x)) / (C[w] + 5) + (1 - .8 * C[w] / (C[w] + 5)) * p1
    p3 = .6 * look(T3, H(v, w, x)) / (n + 2) + (1 - .6 * n / (n + 2)) * p2
    return np.array([np.clip(np.log(p2 / p1), -2, 4), np.clip(np.log(p3 / p2), -1, 3)])
def links(tok, val, same=False, shift=0):  # word -> the word after its next numeric equal
    n = hi = len(tok); nxt = [n] * (n + 1); near = {}
    pa, sq, vl, sg = (a.tolist() for a in (para, seq, val[tok], sig[tok]))
    while hi:
        lo = hi - 1
        while lo and pa[lo - 1] == pa[lo]: lo -= 1
        if hi < n and sq[hi] != sq[lo]: near = {}
        for t in range(lo, hi):  # only later passages are indexed so far
            nxt[t] = next((p for s, p in near.get(vl[t], ()) if same or s != sg[t]), n)
        for t in range(hi - 2 - shift, lo - 1, -1):
            near[vl[t]] = [(sg[t], t + 1 + shift)] + [e for e in near.get(vl[t], ()) if e[0] != sg[t]][:1]
        hi = lo
    return np.array(nxt)
def transfer(tok, nxt):  # does w predict the role of x, found after u? one vote per w
    t = np.flatnonzero((nxt[:-1] < len(tok)) & (C[tok] >= 20))
    w, u, x = tok[t], tok[nxt[t] - 1], tok[nxt[t]]
    _, i, j = np.unique(H(w, u), return_index=True, return_inverse=True)
    pair = np.bincount(j, LIFT[w, ROLE[x]]) / np.bincount(j)
    k = np.unique(w[i], return_inverse=True)[1]
    return (np.bincount(k, pair) / np.bincount(k)).mean()
def read(tok, nxt):  # rank openings, then judge only their unseen continuations
    n, T = len(tok), np.append(tok, 0); g = gain(T, T[nxt], T[nxt[nxt]])
    P = np.tile(np.arange(n + 1), (L + M, 1))
    for i in range(1, L + M): P[i] = nxt[P[i - 1]]
    score = np.where(P[-1] < n, gain(T, T, T[nxt])[0] + g.sum(0)[P[:L - 2]].sum(0), -np.inf)
    order = np.argsort(-score)[:np.sum(P[-1] < n)]
    best = order[np.sort(np.unique(P[L - 1, order], return_index=True)[1])][:TOP]
    if not len(best): return -9., -9., T[:0], 0
    con = g[:, P[L - 2:L + M - 2][:, best]].mean(1); k = con.sum(0).argmax()
    return con[:, k].sum(), con[1, k], T[P[:, best[k]]], len(order)
def plant(msg):  # hide real prose under the same rule
    tok = TOK.copy(); t = rng.choice(np.flatnonzero(np.r_[True, seq[1:] != seq[:-1]])); tok[t] = msg[0]
    for m in msg[1:]:
        q = np.arange(t + 1, len(tok) - 1)
        q = q[(para[q] != para[t]) & (seq[q] == seq[t]) & (para[q + 1] == para[q])]
        eq = (val == val[tok[t]]) & (sig != sig[tok[t]]); hit = q[eq[tok[q]]]
        if not len(q) or not eq.any(): return None
        if not len(hit): tok[q[0]] = rng.choice(np.flatnonzero(eq)); hit = q
        t = hit[0] + 1; tok[t] = m
    return tok

if __name__ == '__main__':
    raw = toy() if len(sys.argv) < 2 else [r.rstrip("\n").split("\t") for r in open(sys.argv[1], encoding="utf-8")]
    rows = [(k, q, w) for k, q, x in raw if (w := words(x))]
    lex = [""] + sorted({w for r in rows for w in r[2]}); V = len(lex); ix = {w: i for i, w in enumerate(lex)}
    part = lambda k: [(q, np.array([ix[w] for w in ws])) for s, q, ws in rows if s == k]
    test = part("test"); prose = [x for _, x in part("prose") if len(x) >= L + M + 4]
    t = np.concatenate([np.append(0, x) for _, x in part("train")]); C = np.bincount(t, minlength=V) * 1.
    T2 = np.unique(H(t[:-1], t[1:]), return_counts=True)
    T3 = np.unique(H(t[:-2], t[1:-1], t[2:]), return_counts=True)
    pick = np.array([look(T2, H(np.full(V, f), np.arange(V))) / C[f] for f in np.argsort(-C)[:40]])
    ROLE = np.where(pick.max(0) > 0, pick.argmax(0), 40)  # the frequent word x most characteristically follows
    R = np.zeros((V, 41)); np.add.at(R, (t[:-1], ROLE[t[1:]]), 1); base = (R.sum(0) + 1) / (R.sum() + 41)
    LIFT = np.log((R + 10 * base) / (R.sum(1, keepdims=True) + 10) / base)
    TOK = np.concatenate([x for _, x in test]); size = [len(x) for _, x in test]
    para = np.repeat(np.arange(len(test)), size)
    seq = np.repeat(np.unique([q for q, _ in test], return_inverse=True)[1], size)
    sig = np.unique(["".join(sorted(LOAN.get(c, c) for c in w)) for w in lex], return_inverse=True)[1]  # anagrams
    value = lambda key: np.array([sum(key[LOAN.get(c, c)] for c in w) for w in lex]); val = value(AB)
    strata = np.log2(np.bincount(TOK, minlength=V) + 1).astype(int) * 10 + np.minimum([len(w) for w in lex], 9)

    def labels():  # values shuffled among words matched on frequency and length
        return val[np.lexsort((rng.random(V), strata))][np.argsort(np.argsort(strata, kind="stable"))]
    def letters():  # letter values shuffled within units, tens, hundreds
        v = np.array([*AB.values()]); new = [rng.permutation(v[i:j]) for i, j in ((0, 9), (9, 18), (18, 28))]
        return value(dict(zip(AB, np.concatenate(new))))
    def run(v, **kw):
        nxt = links(TOK, v, **kw); return transfer(TOK, nxt), *read(TOK, nxt)
    obs, word, place = run(val), run(np.arange(V), same=True), run(val, shift=2); bar = -np.inf
    for name, make in (("matched words", labels), ("other letter codes", letters)):
        null = [run(make()) for _ in range(KEYS)]; mid = np.mean([r[0] for r in null])
        p = [(1 + sum(r[k] >= obs[k] for r in null)) / (KEYS + 1) for k in (0, 1)]
        bar = max(bar, *(r[1] for r in null))
        print(f"vs {name}: role p={p[0]:.2f}, share={(obs[0] - mid) / (word[0] - mid):.2f}; reading p={p[1]:.2f}")
    for name, r in (("abjad", obs), ("same word", word), ("two words on", place)):
        print(name, "role/continuation/trigram", np.round(r[:3], 2), "chains", r[4], "|", " ".join(lex[i] for i in r[3]))
    made = hits = 0
    for _ in range(50 * PLANTS):
        x = prose[rng.integers(len(prose))]; s = rng.integers(len(x) - L - M - 3); msg = x[s:s + L + M + 4]
        t = plant(msg) if made < PLANTS else None
        if t is None: continue
        total, tri, out, _ = read(t, links(t, val)); made += 1
        hits += bool(total > bar and tri > word[2] and any(np.array_equal(msg[i:i + L + M], out) for i in range(5)))
    print(f"control: {hits}/{made} unseen passages read verbatim above every threshold")

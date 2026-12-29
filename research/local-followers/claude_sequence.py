"""Claude Code’s second reader. Segregate duplicate pairs by run, as in sequence-plan.md."""
import numpy as np

# --- a-priori hyper-parameters: set by reasoning, NOT tuned on the target
# --- manuscripts (see CAVEATS). Units are nats of evidence. ---
_K       = 0.5    # additive smoothing inside every observed/expected ratio
_CAP_POS = 4.0    # max reward from one join   (anti "lucky formula"; bounds score)
_CAP_NEG = -4.0   # max penalty from one join  (keeps every score finite/bounded)
_W_AFFIX = 0.5    # weight of the morphological-junction signal per join
_W_TRI   = 1.5    # weight of positive trigram surprise per run step
_ISO     = 0.5    # positive-side down-weight for an isolated eligible join
_REP_TOK = 1.0    # penalty per adjacent duplicate token on an eligible join
_REP_BG  = 0.75   # penalty per repeated identical eligible bigram in a window
_REP_CAP = 8.0    # cap on total repetition penalty per window
_AFFIX_N = 2      # chars taken as prefix / suffix class


def make_reader(train, vocab):
    """train: list[str] (space-split paragraphs; separate non-overlapping works).
       vocab: list[str] of normalized words, index 0 == "" (unknown/empty).
       Returns evaluate(X, ok)."""
    V  = len(vocab)
    Vb = np.uint64(V)

    # id lookup (used ONLY to read `train`; evaluate() receives ids directly).
    str2id = {w: i for i, w in enumerate(vocab)}

    # ---- affix classes straight from the vocab strings (data-induced) -------
    pre_cls = np.zeros(V, dtype=np.int64)
    suf_cls = np.zeros(V, dtype=np.int64)
    pre_map = {"": 0}
    suf_map = {"": 0}
    for i, w in enumerate(vocab):
        if i == 0 or not w:
            continue
        p, s = w[:_AFFIX_N], w[-_AFFIX_N:]
        pc = pre_map.get(p)
        if pc is None:
            pc = len(pre_map); pre_map[p] = pc
        sc = suf_map.get(s)
        if sc is None:
            sc = len(suf_map); suf_map[s] = sc
        pre_cls[i], suf_cls[i] = pc, sc
    P  = len(pre_map)                     # number of prefix classes
    S  = len(suf_map)                     # number of suffix classes
    Pb = np.uint64(P)

    # ---- flatten train into one id stream. id 0 both SEPARATES paragraphs and
    #      marks out-of-vocab words; every n-gram touching a 0 is dropped, so
    #      paragraphs never join and unknowns never pollute counts. -----------
    chunks = []
    for para in train:
        if not para:
            continue
        ids = [str2id.get(w, 0) for w in para.split(" ")]
        chunks.append(np.asarray(ids, dtype=np.int64))
        chunks.append(np.zeros(1, dtype=np.int64))       # separator
    stream = np.concatenate(chunks) if chunks else np.zeros(1, dtype=np.int64)

    N = max(int((stream != 0).sum()), 1)                 # real-token normaliser
    uni = np.bincount(stream, minlength=V).astype(np.float64)
    uni[0] = 0.0                                          # unknown/empty neutral

    # ---- bigram table: sorted packed keys + counts --------------------------
    a, b = stream[:-1], stream[1:]
    m    = (a != 0) & (b != 0)
    bk   = a[m].astype(np.uint64) * Vb + b[m].astype(np.uint64)
    bg_keys, bg_cnt = np.unique(bk, return_counts=True)
    bg_cnt = bg_cnt.astype(np.float64)

    # ---- trigram table ------------------------------------------------------
    a3, b3, c3 = stream[:-2], stream[1:-1], stream[2:]
    m3 = (a3 != 0) & (b3 != 0) & (c3 != 0)
    tk = (a3[m3].astype(np.uint64) * Vb + b3[m3].astype(np.uint64)) * Vb \
         + c3[m3].astype(np.uint64)
    tg_keys, tg_cnt = np.unique(tk, return_counts=True)
    tg_cnt = tg_cnt.astype(np.float64)

    # ---- affix-junction table: (suffix-class of left, prefix-class of right)-
    sa = suf_cls[a[m]]; pb = pre_cls[b[m]]
    jk = sa.astype(np.uint64) * Pb + pb.astype(np.uint64)
    jj_keys, jj_cnt = np.unique(jk, return_counts=True)
    jj_cnt = jj_cnt.astype(np.float64)
    Mj = max(int(m.sum()), 1)
    cs = np.bincount(sa, minlength=S).astype(np.float64)  # left suffix totals
    cp = np.bincount(pb, minlength=P).astype(np.float64)  # right prefix totals

    def _lookup(keys, cnt, q):
        if keys.size == 0:
            return np.zeros(q.shape, dtype=np.float64)
        idx = np.minimum(np.searchsorted(keys, q), keys.size - 1)
        hit = keys[idx] == q
        return np.where(hit, cnt[idx], 0.0)

    # ------------------------------------------------------------------------
    def evaluate(X, ok):
        """X: (n,16) uint32 word ids, original order. ok: (n,15) bool eligible
           joins. Returns (n,) finite float scores; larger = more plausible.
           Scored only over True joins and runs whose joins are all True."""
        X = np.asarray(X)
        n = X.shape[0]
        if n == 0:
            return np.zeros(0, dtype=np.float64)
        Xi  = X.astype(np.uint64)
        okf = np.asarray(ok, dtype=bool)

        left  = Xi[:, :-1]; right = Xi[:, 1:]            # (n,15) each join
        li = np.clip(left.astype(np.int64),  0, V - 1)
        ri = np.clip(right.astype(np.int64), 0, V - 1)

        # per-join WORD evidence  log((obs+K)/(exp+K)) --------------------------
        bkey = left * Vb + right
        obs  = _lookup(bg_keys, bg_cnt, bkey)
        exp  = uni[li] * uni[ri] / N
        ev_b = np.log((obs + _K) / (exp + _K))

        # per-join AFFIX-junction evidence (dense; generalises to unseen pairs)-
        jkey = suf_cls[li].astype(np.uint64) * Pb + pre_cls[ri].astype(np.uint64)
        jobs = _lookup(jj_keys, jj_cnt, jkey)
        jexp = cs[suf_cls[li]] * cp[pre_cls[ri]] / Mj
        ev_a = np.log((jobs + _K) / (jexp + _K))

        edge = ev_b + _W_AFFIX * ev_a                     # raw join evidence

        # isolated eligible join (no eligible neighbour) -> damp its reward -----
        pad = np.zeros((n, okf.shape[1] + 2), dtype=bool)
        pad[:, 1:-1] = okf
        iso = okf & ~pad[:, :-2] & ~pad[:, 2:]

        pos = np.clip(edge, 0.0, _CAP_POS)
        pos = np.where(iso, pos * _ISO, pos)              # anti lucky-formula
        neg = np.clip(edge, _CAP_NEG, 0.0)                # anti-assoc counts full
        s_join = ((pos + neg) * okf).sum(axis=1)          # zero on ineligible

        # TRIGRAM surprise: positive only, only inside a run (both joins True) --
        tri_mask = okf[:, :-1] & okf[:, 1:]               # (n,14)
        b_t  = Xi[:, 1:-1]
        tkey = (Xi[:, :-2] * Vb + b_t) * Vb + Xi[:, 2:]
        o3   = _lookup(tg_keys, tg_cnt, tkey)
        bmid = uni[np.clip(b_t.astype(np.int64), 0, V - 1)]
        e3   = obs[:, :-1] * obs[:, 1:] / np.maximum(bmid, 1.0)   # Markov expect.
        tri  = np.clip(np.log((o3 + _K) / (e3 + _K)), 0.0, _CAP_POS)
        s_tri = (_W_TRI * tri * tri_mask).sum(axis=1)

        # REPETITION penalties: adjacent duplicate tokens + repeated bigrams ----
        dup_tok = ((left == right) & okf).sum(axis=1).astype(np.float64)
        SENT = np.uint64(0xFFFFFFFFFFFFFFFF)
        # Do not compare bigrams on opposite sides of an excluded join.
        run = np.cumsum(~okf, axis=1, dtype=np.uint64)
        kr = np.where(okf, bkey + run * Vb * Vb, SENT)
        kr.sort(axis=1)
        same = (kr[:, 1:] == kr[:, :-1]) & (kr[:, 1:] != SENT)
        dup_bg = same.sum(axis=1).astype(np.float64)
        rep = np.minimum(_REP_TOK * dup_tok + _REP_BG * dup_bg, _REP_CAP)

        score = s_join + s_tri - rep
        return np.nan_to_num(score, nan=0.0,
                             posinf=_CAP_POS * 50, neginf=-_CAP_POS * 50
                             ).astype(np.float64)

    return evaluate


# ============================================================================
# TEST (synthetic, self-contained; no manuscript data touched).
# Builds a tiny sparse Markov vocabulary so bigrams/trigrams carry structure,
# then checks: genuine contiguous windows out-score (i) shuffled words and
# (ii) every-second-word splices; all scores finite; an all-ineligible window
# scores exactly 0 (no context across gaps). Run: `python this_file.py`.
# ============================================================================
if __name__ == "__main__":
    rng = np.random.default_rng(0)
    Ktok = 48
    vocab = [""] + [f"t{i}{chr(97 + (i % 7))}" for i in range(1, Ktok)]  # varied affixes
    succ = {i: [1 + (i * 3 + k * 7) % (Ktok - 1) for k in range(3)]
            for i in range(1, Ktok)}

    def gen(nn, seed):
        r = np.random.default_rng(seed)
        out = np.empty(nn, dtype=np.int64)
        cur = int(1 + r.integers(0, Ktok - 1))
        for t in range(nn):
            out[t] = cur
            nxt = succ[cur]
            cur = int(nxt[r.integers(0, len(nxt))])
        return out

    tr = gen(40000, 1)
    paras = [" ".join(vocab[j] for j in tr[i:i + 200]) for i in range(0, len(tr), 200)]
    ev = make_reader(paras, vocab)

    g = gen(16 * 500 + 1, 2)
    genu = np.stack([g[k * 16:(k + 1) * 16] for k in range(500)]).astype(np.uint32)
    shuf = genu.copy()
    for row in shuf:
        rng.shuffle(row)
    d = gen(16 * 2 * 500 + 2, 3)
    deci = np.stack([d[k * 32:k * 32 + 32:2] for k in range(500)]).astype(np.uint32)

    ok = np.ones((500, 15), dtype=bool)
    sg, ss, sd = ev(genu, ok), ev(shuf, ok), ev(deci, ok)
    assert np.isfinite(sg).all() and np.isfinite(ss).all() and np.isfinite(sd).all()
    assert sg.mean() > ss.mean(), (sg.mean(), ss.mean())          # beats shuffle
    assert sg.mean() > sd.mean(), (sg.mean(), sd.mean())          # beats decimation
    ok0 = np.zeros((1, 15), dtype=bool)
    assert abs(ev(genu[:1], ok0)[0]) < 1e-9                       # no gaps -> 0

    def q(x): return np.percentile(x, [1, 50, 99]).round(2)
    print("genuine   mean %.2f  pct(1/50/99) %s" % (sg.mean(), q(sg)))
    print("shuffled  mean %.2f  pct(1/50/99) %s" % (ss.mean(), q(ss)))
    print("decimated mean %.2f  pct(1/50/99) %s" % (sd.mean(), q(sd)))
    print("Checks passed.")

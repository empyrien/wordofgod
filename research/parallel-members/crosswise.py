"""Pairing successive lists, proposed and implemented by Claude Code in opread41.
python3 -B crosswise.py
No primary texts needed for the synthetic test.
"""
import re, zlib
from collections import Counter, defaultdict
import numpy as np

NMIN, LMAX, GAP, NEAR = 4, 4, 12, 3   # frozen
crc = lambda x: zlib.crc32(str(x).encode())
held = lambda fam: crc(fam) % 5 > 0   # the other fifth: development

def load(corpora):
    vocab, paras = {"و": 0}, []
    for corpus, works in corpora.items():
        for work, fam, lang, ps in works:
            for num, words in ps:
                ids = np.array([vocab.setdefault(w, len(vocab)) for w in words], np.int64)
                paras.append((corpus, str(fam), work, lang, num, ids))
    names = list(vocab)
    freq = np.bincount(np.concatenate([p[5] for p in paras]), minlength=len(names))
    bare = [-1] * len(names)
    for i, w in enumerate(names):
        r = vocab.get(w[1:], -1) if w[:1] == "و" and len(w) > 2 else -1
        if r >= 0 and freq[r] >= freq[i]: bare[i] = r
    return paras, names, bare

def series(ids, bare):
    G = [[]]
    for pos, t in enumerate(ids.tolist()):
        if t == 0: G.append([])
        elif bare[t] >= 0: G.append([(bare[t], pos)])
        else: G[-1].append((t, pos))
    i = 1
    while i < len(G):
        L, j = len(G[i]), i
        while j + 1 < len(G) and len(G[j + 1]) == L: j += 1
        if 1 <= L <= LMAX:
            m = G[i:j + 1]
            if len(G[i - 1]) >= L: m = [G[i - 1][-L:]] + m
            if j + 1 < len(G) and len(G[j + 1]) > L: m = m + [G[j + 1][:L]]
            if len(m) >= NMIN:
                keep = [p for p in range(L)
                        if 2 * max(Counter(x[p][0] for x in m).values()) <= len(m)]
                if 1 <= len(keep) <= 2:
                    yield m[0][0][1], m[-1][-1][1], [[x[p] for p in keep] for x in m]
        i = j + 1

def extract(paras, bare):
    real, planted = {}, {}
    def add(out, meta, A, B):
        a, b = ([tuple(t for t, _ in x) for x in M] for M in (A, B))
        w = min(len(a), 16 // len(a[0] + b[0]))
        out.setdefault((*a, 0, *b), dict(corpus=meta[0], fam=meta[1],
            ref=(*meta[2:5], A[0][0][1], B[0][0][1]), A=a[:w], B=b[:w], more=(a[w:], b[w:])))
    for meta in paras:
        prev = None
        for s in series(meta[5], bare):
            if len(s[2][0]) == 2:
                add(planted, meta, [x[:1] for x in s[2]], [x[1:] for x in s[2]])
            if prev and len(prev[2]) == len(s[2]) and 0 < s[0] - prev[1] <= GAP:
                add(real, meta, prev[2], s[2]); prev = None
            else: prev = s
    return list(real.values()), list(planted.values())

def echo(f, names):   # spelling only, not root analysis
    sk = lambda w: re.sub(r"(.)\1+", r"\1", re.sub("[اويء]", "", w.removeprefix("ال")))
    X, Y = ({sk(names[t]) for m in f[s] for t in m} for s in "AB")
    return any(min(len(x), len(y)) > 1 and (x in y or y in x) for x in X for y in Y)

def foreign(real):
    pool, out = defaultdict(list), []
    for f in sorted(real, key=lambda f: crc(f["ref"])): pool[f["corpus"], len(f["A"])].append(f)
    for q in pool.values():
        out += [f | dict(B=g["B"]) for f, g in zip(q, q[1:] + q[:1]) if f["fam"] != g["fam"]]
    return out

def score(folds, paras, V):
    if not folds: return
    for f in folds:
        f["c"] = np.array([[[min(a, b) * V + max(a, b) for a in x for b in y]
                            for y in f["B"]] for x in f["A"]])
    need = np.unique(np.concatenate([f["c"].ravel() for f in folds]))
    total, own, df, hits = np.zeros(len(need)), np.zeros(len(need)), np.zeros(V), {}
    seqs, mine = defaultdict(list), defaultdict(list)
    for p in paras: seqs[p[1]].append(p[5])
    for f in folds: mine[f["fam"]].append(f)
    for fam, ss in seqs.items():      # a family counts once per word pair
        c = np.unique(np.concatenate([np.minimum(s[:-d], s[d:]) * V + np.maximum(s[:-d], s[d:])
                                      for s in ss for d in range(1, NEAR + 1)]))
        i = np.minimum(np.searchsorted(need, c), len(need) - 1)
        hits[fam] = i[need[i] == c]
        total[hits[fam]] += 1
        df[np.unique(np.concatenate(ss))] += 1
    e = df[need // V] * df[need % V]
    e *= total.sum() / e.sum()
    for fam, fs in mine.items():      # source family withheld
        own[:] = 0; own[hits[fam]] = 1
        for f in fs:
            i = np.searchsorted(need, f.pop("c")); w = len(i); r = np.arange(w)
            W = np.log((total[i] - own[i] + .5) / (e[i] + .5)).mean(2)
            f["T"] = [float(W[r, (r + k) % w].mean()) for k in range(w)]

def stats(folds, corpus):
    g = defaultdict(list)
    for f in folds:
        if f["corpus"] == corpus and held(f["fam"]): g[f["fam"]].append(np.array(f["T"]))
    rng, lead, top, null = np.random.default_rng(1), 0., 0., np.zeros(1999)
    for ts in g.values():
        u, q = rng.random(1999), len(ts) * len(g)   # family rotates together
        for t in ts:
            d = (t - t.mean()) / q
            lead += d[0]; top += (t[0] > t[1:].max()) / q
            null += d[(u * len(t)).astype(int)]
    n = [len(ts) for ts in g.values()]
    return dict(fams=len(n), folds=sum(n), largest=max(n, default=0), lead=float(lead),
                top=float(top), p=(1 + int((null >= lead - 1e-12).sum())) / 2000)

def decide(real, planted, alien, corpus):
    r, p, a = (stats(x, corpus) for x in (real, planted, alien))
    if min(r["fams"], p["fams"]) < 40: v = "INADEQUATE DATA"
    elif p["top"] < .5: v = "INSENSITIVE"
    elif r["p"] > .005 or r["lead"] - max(0, a["lead"]) < p["lead"] / 4: v = "NO ASSIGNMENT EFFECT"
    else: v = "READ"
    return v, dict(real=r, planted=p, foreign=a)

def run(corpora):
    paras, names, bare = load(corpora)
    real, planted = extract(paras, bare)
    real, planted, alien = ([f for f in x if not echo(f, names)]
                            for x in (real, planted, foreign(real)))
    score(real + planted + alien, paras, len(names))
    return {c: decide(real, planted, alien, c) for c in corpora}, real, planted, names

def cards(real, planted, names, ok, drop=()):
    say = lambda a, b: " ".join(names[t] for t in a + b)
    def widest(fs):
        d = {}
        for f in sorted(fs, key=lambda f: np.mean(f["T"]) - max(f["T"])):
            if f["corpus"] in ok and held(f["fam"]) and f["ref"] not in drop: d.setdefault(f["fam"], f)
        return list(d.values())
    out = []
    for f in widest(real)[:24] + widest(planted)[:8]:
        w, k = len(f["A"]), 1 + int(np.argmax(f["T"][1:]))
        arms = dict(T=[(i, i) for i in range(w)], S=[(i, (i + k) % w) for i in range(w)],
                    O=[(i, i) for i in (*range(1, w, 2), *range(0, w, 2))])
        lines = [(" / ".join(say(f["A"][i], f["B"][j]) for i, j in q), arm) for arm, q in arms.items()]
        out.append((f["ref"], sorted(lines, key=lambda x: crc(x[0])),
                    [say(a, b) for a, b in zip(*f["more"])]))
    return sorted(out, key=lambda c: crc(c[0]))

def selftest():
    verse = "بريد و دريد و شكست و ببست يلان را سر و سينه و پا و دست".split()
    paras, names, bare = load({"X": [(0, 0, "fa", [(1, verse)])]})
    f = extract(paras, bare)[0][0]
    assert [names[a] + names[b] for (a,), (b,) in zip(f["A"], f["B"])] == [
        "بريدسر", "دريدسينه", "شكستپا", "ببستدست"]
    R = np.random.default_rng(0)
    def corpus(n, ordered):
        for f in range(n):
            v, u = (R.choice(90, 4, replace=False) for _ in "vu")
            b = v if ordered else R.permutation(v)
            body = " ".join(f"x{i:02} y{i:02} z z z" for i in R.choice(90, 40))
            fold = ("q " + " و".join(f"x{i:02}" for i in v) + " q q "
                    + " و".join(f"y{i:02}" for i in b) + " q")
            plain = "q " + " و".join(f"x{i:02} y{i:02}" for i in u) + " q"
            yield f, f"{ordered}{f}", "ar", [(k, s.split()) for k, s in enumerate((body, fold, plain))]
    got, real, planted, names = run({"BB": corpus(150, False), "BH": corpus(150, True)})
    assert (got["BB"][0], got["BH"][0]) == ("NO ASSIGNMENT EFFECT", "READ"), got
    assert len(cards(real, planted, names, {"BH"})) == 32
    assert run({"BB": corpus(20, True)})[0]["BB"][0] == "INADEQUATE DATA"
    print("self-test passed")

if __name__ == "__main__": selftest()

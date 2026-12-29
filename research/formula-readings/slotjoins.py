"""slotjoins.py -> self-test;  slotjoins.py mod:func -> one run on mod.func()"""
import hashlib, importlib, random, sys, zlib
from array import array
from collections import Counter, defaultdict
import numpy as np

FRAME, MAXLEN, GAP, MINP, CAP, FOLDS = 3, 6, 40, 19, 120, 5
NORM = str.maketrans("یىکةأإآ", "ييكهااا")
# Bare "ان" is omitted: Persian "آن" folds onto it.
CLOSE = set("و ثم او ام بل لكن حتي اذ اذا انه انك كه تا يا اي پس اگر چون قل".split())
MUL = np.random.default_rng(1).integers(1, 2**63, 4, dtype=np.uint64)

def h4(cols):  # hash of four-word spans
    return sum(c.astype(np.uint64) * m for c, m in zip(cols, MUL))

def load(it):
    vid, flat, meta = {"": 0}, array("i", [0]), []  # id 0 = break
    for work, fam, lang, paras in it:
        a = len(flat)
        for _, ws in paras:
            flat.extend(vid.setdefault(w.translate(NORM), len(vid)) for w in ws if w)
            flat.append(0)
        meta.append((a, len(flat), zlib.crc32(str(fam).encode()) % FOLDS, fam, work, lang))
    return vid, np.array(flat, np.int32), meta

def series(T, closer):  # picks the formula; never sees a score
    at, best, out = defaultdict(list), (0, 0), []
    for i in range(len(T) - FRAME):
        g = tuple(T[i:i + FRAME])
        if 0 not in g:
            at[g].append(i + FRAME)
    for g, pos in at.items():
        if len(pos) < 2 * MINP:
            continue
        runs, last = [[]], pos[0]
        for i in pos:
            if i - last > GAP:
                runs.append([])
            last = j = i
            while j - i <= MAXLEN and T[j] and T[j] not in closer and tuple(T[j:j + FRAME]) != g:
                j += 1
            if 2 <= j - i <= MAXLEN:
                runs[-1].append(T[i:j])
        r = max(runs, key=len)
        key = min(len({s[0] for s in r}), len({s[-1] for s in r})), len(r)
        if key > best:
            best, out = key, r
    return out

def lift(t, m, prior):  # smoothed observed/expected bigram ratio
    a, b = t[:-1].astype(np.int64), t[1:].astype(np.int64)
    ok = (a > 0) & (b > 0)
    a, b = a[ok], b[ok]
    u, c = np.unique(a * m + b, return_counts=True)
    left, right, n = np.bincount(a, minlength=m), np.bincount(b, minlength=m), len(a)
    def f(x, y):
        q = x * m + y
        i = np.searchsorted(u, q) % len(u)
        got = np.where(u[i] == q, c[i], 0)
        return (got + prior(x, y)) / (left[x] * right[y] / n + 1)
    return f

def contrast(s, prs):  # [j, k]: first slot of pair j, second slot of pair k
    hx, ex, hy, ey = np.array([(x[0], x[-1], y[0], y[-1]) for x, y in prs]).T
    hx, ex = hx[:, None], ex[:, None]
    join = s(ex, hy) - s(ey, hx)
    order = s(hx, hy) - s(hy, hx) + s(ex, ey) - s(ey, ex)
    return join - order / 2

def matrices(flat, fold, cls, ser):
    out = {}
    for f in {f for f, _ in ser.values()}:
        t = flat[fold != f]  # the source family never trains its own scorer
        klass = lift(cls[t], int(cls.max()) + 1, lambda x, y: 1)
        word = lift(t, len(cls), lambda x, y: klass(cls[x], cls[y]))
        for w, (g, p) in ser.items():
            if g == f:
                out[w] = contrast(lambda x, y: np.log(word(x, y)), p)
    return out

def test(w, rng, reps):  # worse of two randomisation p-values
    n, obs = len(w), np.trace(w) - 1e-9
    swap = rng.choice((-1, 1), (reps, n)) @ np.diag(w)
    pair = w[np.arange(n), rng.random((reps, n)).argsort(1)].sum(1)
    return (1 + max((swap >= obs).sum(), (pair >= obs).sum())) / (reps + 1)

def holm(ws, rng):
    ps, out = sorted((test(w, rng, 9999 + 100 * len(ws)), k) for k, w in ws.items()), []
    for i, (p, k) in enumerate(ps):
        if p > .05 / (len(ps) - i):
            break
        out.append(k)
    return out

def run(it, show=False):
    vid, flat, meta = load(it)
    words, cnt = list(vid), np.bincount(flat)
    cnt[0] = 0
    closer = {i for w, i in vid.items() if w in CLOSE or  # wa- if the bare word is commoner
              w[:1] == "و" and cnt[vid.get(w[1:], 0)] > cnt[i]}
    top, ids = set(np.argsort(-cnt)[:200].tolist()), {}
    shape = lambda i, w: i if i in top else w[:1 + (w[:2] == "ال")] + w[-1]
    cls = np.array([0] + [1 + ids.setdefault(shape(i, w), len(ids)) for i, w in enumerate(words) if i])
    fold, keep = np.full(len(flat), -1, np.int8), {}
    for m in sorted(meta, key=lambda m: m[0] - m[1]):  # longest work represents its family
        fold[m[0]:m[1]] = m[2]
        keep.setdefault(m[3], m)
    known = np.sort(h4([flat[i:len(flat) - 3 + i] for i in range(4)]))
    opened, sealed, seen, tally = {}, {}, set(), Counter()
    for a, b, f, _, work, lang in keep.values():
        s, p = series(flat[a:b].tolist(), closer), []
        for x, y in zip(s[::2], s[1::2]):  # every filter ignores slot order
            k = {(x[-1], y[0]), (y[-1], x[0])}
            q = h4(np.array([x[-2:] + y[:2], y[-2:] + x[:2]]).T)
            old = known[np.searchsorted(known, q) % len(known)] == q
            if not (set(x) & set(y) or k & seen or old.any()):
                seen |= k
                p.append((x, y))
        if len(p) >= MINP:
            p = p[:CAP]
            c = (3 * len(p) + 4) // 5
            opened[work], sealed[work] = (f, p[:c]), (f, p[c:])
            tally[work[:2], lang] += 1
    print("eligible", dict(tally), "reserve sha256", hashlib.sha256(repr(sealed).encode()).hexdigest())
    rng = np.random.default_rng(73)
    first = holm(matrices(flat, fold, cls, opened), rng)
    both = holm(matrices(flat, fold, cls, {w: sealed[w] for w in first}), rng)
    print(f"open: {len(first)} of {len(opened)} works pass; reserve: {len(both)} of {len(first)}")
    for w in both if show else []:
        print(w, " ‖ ".join(" | ".join(" ".join(words[t] for t in s) for s in xy)
                            for xy in opened[w][1] + sealed[w][1]))
    return len(both)

def synth(kind, seed):
    r = random.Random(seed)
    W = ["".join(r.choices("بتجدرسعفقكلمنه", k=5)) for _ in range(600)]  # 10 topics of 60
    nxt = [[i // 60 * 60 + r.randrange(60) for _ in range(12)] for i in range(600)]
    word = lambda topic: topic * 60 + r.randrange(60)
    def walk(w, n):
        out = [w]
        while len(out) < n:
            out.append(r.choice(nxt[out[-1]]) if r.random() < .85 else r.randrange(600))
        return out
    for i in range(300):
        yield f"BH{i}", f"b{i}", "ar", [(1, [W[w] for w in walk(r.randrange(600), 300)])]
    for i in range(40):
        T, text, ws = r.sample(range(10), 3), walk(r.randrange(600), 640), []
        for j in range(160):
            n = r.randint(2, 4)
            if kind == "hidden":  # one running text dealt into the slots
                s, text = text[:n], text[n:]
            elif kind == "restate":  # neighbours share a topic
                s = walk(word(j // 4 % 10), n)
            else:  # two slot types alternate
                s = [word(T[j % 2]), word(T[1 + j % 2])]
            ws += "اللهم اني اسالك".split() + [W[w] for w in s] + ["و"]
        yield f"BB{i}", f"f{i}", "ar", [(1, ws)]

if __name__ == "__main__":
    if len(sys.argv) > 1:
        mod, fn = sys.argv[1].split(":")
        run(getattr(importlib.import_module(mod), fn)(), show=True)
    else:
        print("POSITIVE:", run(synth("hidden", 1)), "of 40 works")
        for kind in "restate", "alternate":
            print("NEGATIVE", kind, sum(run(synth(kind, s)) for s in range(10)), "of 400")

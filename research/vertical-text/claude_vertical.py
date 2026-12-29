"""Blind whole-page test for vertical prose in 17 horizontal Arabic lines (Python 3.12 + numpy).
Offsets: 0-based, half-open [start, stop), folded letters without spaces, counted from the right margin.
Score (nats): log prior of the chosen fragments plus 16 capped cross-line gains. Sides: right = first half.
Assumes: top-to-bottom order; one fragment per line, inside one word, at most WMAX letters; inner edge
(facing page centre) near a constant share of each line; connected letters seldom cut."""
import random, time, unicodedata
from types import SimpleNamespace as Rec
import numpy as np

ABC = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
A, IX = len(ABC), {c: i for i, c in enumerate(ABC)}
FOLD = str.maketrans("\u0623\u0625\u0622\u0671\u0649\u0626\u0624\u0629\u06a9\u06cc", "ااااييوهكي", "\u0621\u0640")
JOINS = [c not in "ادذرزو" for c in ABC]        # does the letter connect to its successor?
LINES, N, MINC, WMAX, BEAM = 17, 7, 2, 8, 256   # N-gram order, rarest context kept, widest fragment
GRID = np.arange(0.14, 0.47, 0.04)              # column depth / line length, re-searched in every shuffle
SCALE, CUT, EPS, CAP = 2.5, 2.0, 0.05, 5.0      # jitter (letters), nats per cut join, junction floor and cap
pval = lambda score, null: (1 + int((null >= score - 1e-4).sum())) / (1 + len(null))

def words(text):  # folds alef/ya/waw/ta-marbuta variants; deletes vowels, hamza, tatweel
    t = unicodedata.normalize("NFKC", text).translate(FOLD)
    return "".join(c if c in IX else "" if unicodedata.category(c) in ("Mn", "Cf") else " " for c in t).split()

def train(paragraphs):
    """Witten-Bell letter model on space-free text, compiled to a DFA: flat (log P, next state) tables."""
    x = np.array([-1] + [v for p in paragraphs for v in [*(IX[c] for c in "".join(words(p))), -1]], np.int64)
    t = np.flatnonzero(x >= 0); h = np.zeros(len(t), np.int64); ctx, up, P, nxt = [], [], [], []
    assert A == 28 and len(t) >= 5000, "training text too short"
    for k in range(N):                                      # k = context length, h = base-28 context code
        if k:
            ok = x[t - k] >= 0; t = t[ok]; h = h[ok] + x[t - k] * A ** (k - 1)
        U, inv, n = np.unique(h, return_inverse=True, return_counts=True)
        ok = (n >= MINC)[inv]; U, t, h = U[n >= MINC], t[ok], h[ok]
        if not len(U): break
        C = np.bincount(np.searchsorted(U, h) * A + x[t], minlength=len(U) * A).reshape(-1, A)
        T = (C > 0).sum(1, keepdims=True); up.append(np.searchsorted(ctx[-1], U % A ** (k - 1)) if k else None)
        low = P[-1][up[-1]] if k else 1 / A
        P.append(((C + T * low) / (C.sum(1, keepdims=True) + T)).astype(np.float32)); ctx.append(U)
    off = np.cumsum([0] + [len(U) for U in ctx])
    for k, U in enumerate(ctx):
        F = nxt[-1][up[k]] if k else np.zeros((1, A), np.int64)            # back off to a shorter context
        if k + 1 < len(ctx):
            code = U[:, None] * A + np.arange(A); pos = np.searchsorted(ctx[k + 1][:-1], code)
            F = np.where(ctx[k + 1][pos] == code, (off[k + 1] + pos) * A, F)
        nxt.append(F)
    P = np.concatenate(P); assert np.allclose(P.sum(1), 1)
    return np.log(P).ravel(), np.concatenate(nxt).astype(np.int32).ravel()

def advance(lm, state, q, base=None):
    """LM state x candidate: log P(fragment | state), or its gain over the page baseline, plus next state."""
    cur = np.repeat(state[:, None], len(q.s), 1); lp = np.zeros(cur.shape, np.float32)
    for j, n in enumerate(q.alive):                         # candidates are sorted widest first
        ix = cur[:, :n] + q.letter[j, :n]; lp[:, :n] += lm[0][ix]; cur[:, :n] = lm[1][ix]
    return (lp if base is None else np.minimum(np.log(EPS + (1 - EPS) * np.exp(lp - base)), CAP)), cur

def prepare(lm, page, side):
    """Candidates per line, with a normalised position/join prior and a same-page baseline."""
    out = []; assert len(page) == LINES, "a page needs exactly 17 lines"
    for text in page:
        ws = words(text); z = [IX[c] for c in "".join(ws)]; L, a, cand = len(z), 0, []
        assert 25 <= L <= 180, f"implausible line length: {L} letters"
        for b in np.cumsum([len(w) for w in ws]).tolist():  # word = letters [a, b)
            for s in range(a, b):
                for e in range(s + 1, min(b, s + WMAX) + 1):
                    depth = e if side == "right" else L - s                # outer margin to inner edge
                    cuts = (s > a and JOINS[z[s - 1]]) + (e < b and JOINS[z[e - 1]])
                    if 0.08 * L <= depth <= 0.5 * L: cand.append((s - e, s, e, depth, cuts))
            a = b
        neg, s, e, depth, cuts = np.array(sorted(cand)).T; span = range(-neg[0])
        raw = -np.abs(depth[:, None] - GRID * L) / SCALE - CUT * cuts[:, None]
        out.append(Rec(s=s, e=e, alive=[(-neg > j).sum() for j in span], wt=np.exp(-CUT * cuts),
                       letter=np.array([[z[i + j] if i + j < k else 0 for i, k in zip(s, e)] for j in span]),
                       prior=(raw - np.log(np.exp(raw).sum(0))).astype(np.float32)))
    alone = [advance(lm, np.zeros(1, np.int64), q)[1][0] for q in out]     # LM state after each fragment alone
    for i, q in enumerate(out):
        ref, wt = (np.concatenate(v[:i] + v[i + 1:]) for v in (alone, [r.wt for r in out]))
        q.base = np.log(wt @ np.exp(advance(lm, ref, q)[0].astype(float)) / wt.sum()).astype(np.float32)
    return out

def decode(lm, q, order, trace=False):
    """Beam search over whole pages; the LM state carries up to N-1 letters across any number of lines."""
    state, V, hist = np.zeros(1, np.int64), np.zeros((1, len(GRID)), np.float32), []
    for t, i in enumerate(order):
        J, M = advance(lm, state, q[i], q[i].base); J *= t > 0             # no junction before the first line
        hist.append((V, J, M, state)); m = M.ravel(); o = np.argsort(m, kind="stable"); m = m[o]
        cut = np.flatnonzero(np.diff(m, prepend=-1))                       # merge identical LM states
        S = (V[:, None] + J[:, :, None] + q[i].prior).reshape(-1, len(GRID))
        S = np.maximum.reduceat(S[o], cut, axis=0)
        top = np.argsort(-(S - S.max(0)).max(1), kind="stable")[:BEAM]; state, V = m[cut][top], S[top]
    if not trace: return float(V.max())
    u, g = np.unravel_index(V.argmax(), V.shape); score, goal, path = float(V[u, g]), state[u], []
    for t in reversed(range(LINES)):
        (V, J, M, state), c = hist[t], q[order[t]]
        S = np.where(M == goal, V[:, g, None] + J + c.prior[:, g], -np.inf)
        u, k = np.unravel_index(S.argmax(), S.shape); goal = state[u]
        path.append((int(c.s[k]), int(c.e[k]), float(J[u, k]), float(c.prior[k, g])))
    assert abs(sum(r[2] + r[3] for r in path) - score) < 0.01
    return score, float(GRID[g]), path[::-1]

def run(paragraphs, pages, shuffles=1000, seed=1):
    """Test both inner columns of each page; print and return scores, offsets and permutation p-values."""
    lm, result, corpus = train(paragraphs), {}, "".join(w for p in paragraphs for w in words(p))
    assert not any("".join(words(line))[5:35] in corpus for page in pages for line in page), "page text in training"
    for side, rows in (("right", []), ("left", [])):
        for n, page in enumerate(pages):
            q, rng, order = prepare(lm, page, side), random.Random(seed + n), list(range(LINES))
            score, depth, path = decode(lm, q, order, trace=True); t0 = time.perf_counter()
            null = np.array([decode(lm, q, rng.sample(order, LINES)) for _ in range(shuffles)])
            secs = (time.perf_counter() - t0) * 1000 / shuffles
            rows.append(Rec(score=score, depth=depth, path=path, null=null, p=pval(score, null)))
            print(f"\n{side}, page {n + 1}: score {score:.2f}; shuffled {null.mean():.2f} (sd {null.std():.2f}); p "
                  f"{rows[-1].p:.4f}; reversed-order control {decode(lm, q, order[::-1]):.2f}; {secs:.0f} s/1000 shuffles")
            for i, (line, (s, e, gain, _)) in enumerate(zip(page, path), 1):
                print(f"{i:3d} [{s:2d}, {e:2d})  gain {gain:+.2f}  {''.join(words(line))[s:e]}")
        total, null = sum(r.score for r in rows), sum(r.null for r in rows)
        result[side] = Rec(pages=rows, score=total, p=min(1.0, 2 * pval(total, null)))
        print(f"{side}, all pages pooled, corrected for two sides: p {result[side].p:.4f}")
    return result

def demo():
    """Synthetic control: column planted on the right only, split as in the zad / madkhal / makka example."""
    rng = random.Random(7); pick, page, truth = rng.choice, [], []
    law = "وان كان طاهرا جاز الوضو به ولم يجب غسل عليه عند الشك في حدث بعد نوم من غير مس".split()
    king, town = "المنصور المظفر الاشرف المجاهد الافضل".split(), "مكه زبيد تعز عدن صنعا الجند".split()
    verb, year = "دخل ملك قصد فتح ترك".split(), "خمسين ستين سبعين ثمانين".split()
    tale = lambda: f"ثم {pick(verb)} السلطان {pick(king)} {pick(town)} في سنه {pick(year)} وسار منها الي {pick(town)} "
    training = [tale() for _ in range(400)] + [" ".join(rng.choices(law, k=10)) for _ in range(400)]
    hidden = "".join(words(tale() + tale()))
    for _ in range(LINES):
        n, head, tail = pick((2, 3, 4)), [], []; frag, hidden = hidden[:n], hidden[n:]
        while len("".join(head)) < 11: head.append(pick(law))
        while len("".join(head + tail)) < 44: tail.append(pick(law))
        host = pick(("", "مد", "زا", "دار")) + frag; stop = len("".join(head)) + len(host)
        page.append(" ".join(head + [host] + tail)); truth.append((stop - n, stop))
    found = [r[:2] for r in run(training, [page], shuffles=99)["right"].pages[0].path]
    print(f"planted fragments recovered exactly: {sum(a == b for a, b in zip(found, truth))}/17")

if __name__ == "__main__":
    demo()  # real data: run(paragraphs, pages, shuffles=1000), where pages = [[17 strings], ...]

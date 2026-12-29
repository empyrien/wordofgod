"""
THREAD-90: does one word per tablet, read in manuscript order, make prose?

RULE. In each Arabic tablet, find the first preposition worth 90 (من or في) and
take the word after it. Read those words in the supplied tablet order, one thread
per book. Unlike the earlier tests, only the order of tablets can supply syntax.
Values 5, 9, 19, 95, 361 and occurrences 5, 9, 19 run as declared competitors.

SCORE. Each neighbouring pair (a, b) gets log P(b|a)/P(b), clipped to [-2, 4],
from a bigram model trained on other families. rho rescales the mean: 0 is no
better than the nulls, 1 is as connected as real held-out prose.

GUARDS
- Word frequency, shared role: null 1 shuffles words among a book's tablets.
- Chronology, topic drift: null 2 keeps the order but swaps in the word after
  another occurrence of the marker in the same tablet.
- Drifting opening formulas: the thread is also read backwards. Topical likeness
  is symmetric; syntax is not.
- Preposition effects: a negative control uses الى and عن (41 and 120), which
  have the right role but the wrong number.
- Conjunctions, repeats: a pair scores 0 if a = b, either is a conjunction or
  unseen in training, or b starts with waw.
- Leaked text: words with under 20 source words between them are not linked. A
  tablet sharing 30% of its 8-word runs with an earlier one is dropped and breaks
  the thread. The same overlap rule filters training text.
- Language: one language per thread. A switch breaks it, and Arabic hits near
  Persian function words are ignored.
- Multiple choices: Bonferroni over every language/value/occurrence with at
  least 100 links.
Tablets lacking the marker are skipped without breaking the thread.

THRESHOLD, fixed in advance. SUPPORTED needs all of:
  q (corrected p, the worse of the two nulls) <= .01
  rho >= .5, roughly 70% of words in place
  backward rho (rev) <= half of forward rho
  no single book supplying over half the excess score (share)
  the wrong-number control tested and not passing
TRACE if q <= .01 but another condition fails. An order effect alone cannot demonstrate language.
NOT SUPPORTED means no signal, although real prose planted in 80% of slots passes in
at least 80% of trials (pass80). UNINFORMATIVE means planted prose is missed too.
see50 is the share of trials in which 50% planting reaches q <= .01.
Words are returned only on a pass. Two Arabic readers should then judge them
blind among shuffled threads: the score measures local connection, not meaning.

LIMITS. Unvocalised من is also "who" in Arabic and "I" in Persian, so 90 runs on
Arabic only, and a follower counts only if training shows it after في, الى or عن.
Such words are rarely finite verbs, so full sentences are unlikely from the start.
`feasible` is the share of real prose word pairs that this rule could spell.

INPUTS STILL NEEDED
1. The basis for each book's order (autograph, foliation, dated colophon). Leave
   out books ordered only by an editor or inventory.
2. None in the list wherever a tablet or leaf is missing.
3. Volume order only if the manuscript documents it; otherwise one list each.
4. Books listed earliest witness first: a repeated tablet counts only once.
5. lang "ar" or "fa" per tablet, with mixed tablets split at the switch.
6. Editorial titles removed, and whether attached waw is split (ومن is 96).

Claude Code supplied this implementation. Run the self-test before using real data.
"""
import math, zlib
from collections import Counter
from functools import cache
import numpy as np

F = str.maketrans("\u0649\u06cc\u06a9\u0623\u0625\u0622", "\u064a\u064a\u0643\u0627\u0627\u0627")
def fold(w): return w.translate(F)
def words(s): return set(fold(s).split())
PREP = words("من في")
WRONG = words("الى عن")
SURE = words("في الى عن")
FA = words("از را که است در")
CONJ = words("و ف ثم او ام")
VALUES, ORDINALS = (90, 5, 9, 19, 95, 361, 0), (1, 5, 9, 19)  # 0 = wrong-number control
MIN_LINKS, GAP, M = 100, 20, 8


def shingles(ws):
    return {zlib.crc32(" ".join(ws[i:i + 8]).encode()) for i in range(max(1, len(ws) - 7))}


def dup(s, seen): return len(s & seen) >= .3 * len(s)


class LM:
    def __init__(self, paras):
        self.u, self.b, self.c, self.t = (Counter() for _ in range(4))
        for p in paras:
            self.u.update(p); self.b.update(zip(p, p[1:]))
        for (a, _), k in self.b.items():
            self.c[a] += k; self.t[a] += 1
        self.n, self.role = self.u.total(), {b for a, b in self.b if a in SURE}

    def __call__(self, a, b):
        c, t, u = self.c[a], self.t[a], self.u[b]
        if a == b or a in CONJ or b in CONJ or b[0] == "و" or not c or not u: return 0.
        return min(4., max(-2., math.log((t + self.b[a, b] * self.n / u) / (c + t))))


def hits(ps, lang, V, lm, val):
    """(follower, words before it, words after it) per qualifying marker."""
    out, pos, N, role = [], 0, sum(map(len, ps)), {90: PREP, 0: WRONG}.get(V)
    for p in ps:
        g = [fold(w) for w in p]
        for i in range(len(p) - 1):
            ok = (g[i] in role and g[i + 1] in lm.role) if role else val(p[i]) == V
            if ok and not (lang == "ar" and FA & set(g[max(0, i - 6):i + 8])):
                out.append((g[i + 1], pos + i + 1, N - pos - i - 2))
        pos += len(p)
    return out


def thread(H, k, rng, strict=False):
    """Per book: candidate words per slot (chosen one first), left ends of links."""
    parts = []
    for row in H:
        C, L, prev = [], [], None
        for h in row:
            if h is None: prev = None; continue
            if len(h) < k:
                if strict: prev = None
                continue
            if prev and prev[2] + h[k - 1][1] >= GAP: L.append(len(C) - 1)
            prev, rest = h[k - 1], h[:k - 1] + h[k:]
            C.append([prev[0]] + [rest[i][0] for i in rng.permutation(len(rest))[:M - 1]])
        if L: parts.append((C, np.array(L)))
    return parts


def evaluate(parts, lm, real, rng, m, B):
    A, Z, fwd, back, ex = np.zeros(B), np.zeros(B), 0., 0., []
    E = sum(len(L) for _, L in parts)
    for C, L in parts:
        n, R, W = len(C), L + 1, [c[0] for c in C]
        S = np.array([[lm(a, b) for b in W] for a in W])
        P = rng.permuted(np.tile(np.arange(n), (B, 1)), axis=1)
        shuf = S[P[:, L], P[:, R]].sum(1)                       # null 1
        T = np.zeros((len(L), M, M))
        for e, l in enumerate(L):
            for i, a in enumerate(C[l]):
                for j, b in enumerate(C[l + 1]): T[e, i, j] = lm(a, b)
        J = (rng.random((B, n)) * [len(c) for c in C]).astype(int)
        Z += T[np.arange(len(L)), J[:, L], J[:, R]].sum(1)      # null 2
        obs = S[L, R].sum()
        A += shuf; fwd += obs; back += S[R, L].sum(); ex.append(obs - shuf.mean())
    tails = [(1 + (N >= fwd - 1e-9).sum()) / (B + 1) for N in (A, Z)]
    p = max(tails)
    base = max(A.mean(), Z.mean())
    rho, rev = ((x - base) / (real * E - base) for x in (fwd, back))
    q = min(1., m * p)
    share = max(ex)/sum(ex) if sum(ex) > 0 else None
    ok = bool(real * E > base and q <= .01 and rho >= .5 and rev <= rho / 2 and share is not None and share <= .5)
    return dict(links=E, q=q, rho=rho, rev=rev, share=share, ok=ok,
                p_order=tails[0],p_slot=tails[1],fwd=fwd/E,back=back/E,real=real,
                order=A.mean()/E,slot=Z.mean()/E)


def plant(parts, flat, rate, rng):
    """Positive control: overwrite chosen words with running held-out prose."""
    out = []
    for C, L in parts:
        s = rng.integers(len(flat))
        out.append(([[flat[(s + i) % len(flat)]] + c[1:] if rng.random() < rate else c
                     for i, c in enumerate(C)], L))
    return out


def run(books, train_docs, value, seed=1, B=4999, reps=5, strict=False, audit=None):
    rng, val = np.random.default_rng(seed), cache(value)
    assert val("من") == val("في") == 90, "value() and folding disagree"
    seen, fams, lib, data, jobs = set(), set(), [], {}, []
    for book in books:
        lib.append([])
        for t in book:
            ps = [[w for w in p if w] for _, p in t[3]] if t else []
            s = shingles([fold(w) for p in ps for w in p])
            lib[-1].append((t[2], ps) if any(ps) and not dup(s, seen) else None)
            seen |= s
            if t: fams.add(t[1])
    for _, fam, lang, paras in train_docs:
        for _, p in paras:
            q = [fold(w) for w in p if w]
            if fam not in fams and len(q) > 1 and not dup(shingles(q), seen):
                data.setdefault(lang, {}).setdefault(str(fam), []).append(q)
    for lang, d in data.items():
        fs = sorted(d); rng.shuffle(fs); n = max(1, len(fs) // 8)
        if len(fs) < 2 or lang not in ("ar", "fa"): continue
        lm = LM([p for f in fs[n:] for p in d[f]])
        held = [p for f in fs[:n] for p in d[f]]
        pairs = [ab for p in held for ab in zip(p, p[1:])]
        real = np.mean([lm(*ab) for ab in pairs])
        feas = np.mean([set(ab) <= lm.role for ab in pairs])
        flat = [w for p in held for w in p]
        for V in VALUES:
            if V in (90, 0) and lang != "ar": continue
            H = [[hits(t[1], lang, V, lm, val) if t and t[0] == lang else None
                  for t in row] for row in lib]
            if audit is not None and hasattr(audit, "capture"):
                audit.capture(lang, V, H, lm, held)
            for k in ORDINALS:
                parts = thread(H, k, rng, strict)
                if audit: audit.design(lang, V, k, H, parts, fs, n, feas, real)
                if sum(len(L) for _, L in parts) >= MIN_LINKS:
                    jobs.append((dict(lang=lang, V=V, k=k, feasible=feas), parts, lm, real, flat))
    if not any(j[0]["V"] == 90 for j in jobs):
        print("value 90: UNINFORMATIVE (under 100 links, or no lang 'ar')")
    m = max(1, sum(j[0]["V"] != 0 for j in jobs))
    for r, parts, lm, real, flat in jobs:
        ev = lambda ps: evaluate(ps, lm, real, rng, m, B)
        sim = lambda rate: [ev(plant(parts, flat, rate, rng)) for _ in range(reps)]
        r |= ev(parts)
        r["pass80"] = np.mean([s["ok"] for s in sim(.8)])
        r["see50"] = np.mean([s["q"] <= .01 for s in sim(.5)])
    if audit: audit.inspect(jobs, m, B)
    ctrl = [j[0]["ok"] for j in jobs if j[0]["V"] == 0]
    for r, parts, *_ in jobs:
        good = r["ok"] and ctrl and not any(ctrl)
        r["verdict"] = ("CONTROL" if r["V"] == 0 else "SUPPORTED" if good else
                        "TRACE" if r["q"] <= .01 else
                        "NOT SUPPORTED" if r["pass80"] >= .8 else "UNINFORMATIVE")
        if r["verdict"] == "SUPPORTED": r["words"] = [[c[0] for c in C] for C, _ in parts]
    return [j[0] for j in jobs]


def selftest():
    g = np.random.default_rng(7)
    nx, mk = g.integers(300, size=(300, 4)), "من في الى عن".split()

    def prose(n):
        x, out = g.integers(300), []
        for _ in range(n):
            out.append(f"w{x}")
            x = nx[x, g.integers(4)] if g.random() < .9 else g.integers(300)
        return out

    def tab(fam, msg=None):
        ws = []
        for j, w in enumerate(prose(120)):
            if j % 6 == 5:
                first = msg and j == 5
                ws.append("من" if first else mk[g.integers(4)])
                w = msg if first else w
            ws.append(w)
        return ("t", fam, "ar", [(0, ws)])

    train = [tab(f"f{i % 20}") for i in range(200)]
    plain = [[tab("a") for _ in range(60)] for _ in range(4)]
    coded = [[tab("b", w) for w in prose(60)] for _ in range(4)]
    # coded books are supplied twice: the repeats must add no links
    for books, want in ((plain, set()), (coded + coded, {(90, 1)})):
        rows = run(books, train, lambda w: 90 if w in mk[:2] else 1000, B=999, reps=3)
        assert {(r["V"], r["k"]) for r in rows if r["verdict"] == "SUPPORTED"} == want, rows
        r = next(r for r in rows if (r["V"], r["k"]) == (90, 1))
        assert r["links"] == 236 and r["pass80"] == 1, r
    print("self-test passed")


if __name__ == "__main__":
    selftest()
    # Real data: for row in run(books, train_docs, value): print(row)

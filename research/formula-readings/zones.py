"""Latent-key order test. Run directly for the self-test.
analyse(records): records() must return a fresh iterator of
(work, family, lang, [(number, tokens), ...]); it is called twice."""
import re
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import numpy as np

ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
FOLD = str.maketrans("أإآٱىیئةکؤپچژگ", "اااايييهكوبجزك", "ءـ")
NAME = re.compile("[وف]?(?:[بك]?ال|لل)?(?:" + "|".join(
    "الف با تا ثا جيم حا خا دال ذال را زا زاي سين شين صاد ضاد طا ظا عين غين "
    "فا قاف كاف لام ميم نون ها واو يا نقطه".split()) + ")$")
LEX = ["بسم الله الامنع الاقدس", "بسم الله الرحمن الرحيم", "من يظهره الله",
       "علي قبل محمد", "حسين قبل علي", "يا بهاء الابهى"]
ATOM, LO, HI = 20, 8, 40  # words per atom; shortest and longest key

def fold(w):
    return w.translate(FOLD)

def code(words):
    return [ABC.index(c) for w in words for c in fold(w) if c in ABC][:HI]

def opening(paras):
    flat = [w for _, t in paras for w in t]
    first = next((t for _, t in paras if t), [])
    return (first if 2 <= len(first) <= 8 else flat[:4]), flat

def evidence(paras, drop):
    """atoms x letters: excess of distinctive word types containing each letter."""
    atoms = []
    for _, toks in paras:
        t, drop = [fold(w) for w in toks[drop:]], max(0, drop - len(toks))
        atoms += [{w for w in t[i:i + ATOM] if not NAME.match(w)}
                  for i in range(0, len(t), ATOM)]
    atoms = [s for s in atoms if s]
    df = Counter(w for s in atoms for w in s)
    row = {w: i for i, w in enumerate(df)}
    has = np.array([[c in w for c in ABC] for w in df], float)
    idf = np.log(len(atoms) / np.array(list(df.values()), float))
    O, N, V = (np.zeros((len(atoms), k)) for k in (28, 1, 1))
    for k, s in enumerate(atoms):
        j = [row[w] for w in s]
        O[k], N[k], V[k] = idf[j] @ has[j], idf[j].sum(), idf[j] @ idf[j]
    p = O.sum(0) / (N.sum() + 1e-9)
    return np.clip((O - N * p) / np.sqrt(V * p * (1 - p) + 1e-9), -3, 3)

def align(Z, K):
    """Best in-order fit per key row: each letter takes 1+ consecutive atoms."""
    D = np.full(K.shape, -np.inf)
    D[:, 0] = Z[0].take(K[:, 0])
    for z in Z[1:]:
        E = D.copy()
        np.maximum(D[:, 1:], D[:, :-1], out=E[:, 1:])
        D = E + z.take(K)
    return D[:, -1]

def score(Z, key, foes, R):
    """Entry 0 = key, 1..R = rivals: forward minus backward fit, median/MAD scaled."""
    foes = foes[(foes != key).any(1)]
    if len(foes) < 50:
        return np.zeros(R + 1)
    pick = np.random.default_rng(key).integers(len(foes), size=R)  # same key, same rivals
    K = np.vstack([key, foes[pick]])
    G = align(Z, K) - align(Z, K[:, ::-1])
    G -= np.median(G)
    return G / (1.4826 * np.median(abs(G)) + 1e-9)

def analyse(records, watch=(), R=999):
    rep = {}
    for work, fam, lang, paras in records():  # pass 1: longest record per family
        flat = opening(paras)[1]
        if len(flat) > rep.get((work[:2], fam), [0])[0]:
            rep[work[:2], fam] = [len(flat), work, lang, code(flat[:HI]),
                                  code(flat[len(flat) // 2:][:HI])]

    @lru_cache(None)
    def rivals(kind, corpus, lang, n):  # kind 3 = openings, 4 = mid-text phrases
        return np.unique(np.array([r[kind][:n] for (c, _), r in rep.items() if c == corpus
                                   and r[2] == lang and len(r[kind]) >= n], np.int8), axis=0)

    acc = defaultdict(lambda: [0, np.full(R + 1, -np.inf), np.zeros(R + 1), []])
    for work, fam, lang, paras in records():  # pass 2: score
        if rep.get((work[:2], fam), [0, 0])[1] != work:
            continue
        head, S = opening(paras)[0], {}
        Z, own = evidence(paras, len(head)), "OWN " + " ".join(head)
        for k, kind, key in [(own, 3, code(head))] + [(k, 4, code(k.split())) for k in LEX]:
            if LO <= len(key) <= len(Z):
                S[k] = score(Z, key, rivals(kind, work[:2], lang, len(key)), R)
        if S:
            best, a = np.max(list(S.values()), axis=0), acc[work[:2]]
            a[0] += 1
            a[1] = np.maximum(a[1], best)
            a[2] += S.get(own, 0)
            a[3].append((best[0], work, max(S, key=lambda k: S[k][0]),
                         np.mean(best >= best[0])))
    for corpus, (n, top, tot, rows) in sorted(acc.items()):
        print(f"{corpus}: {n} families  p_one_strong={np.mean(top >= top[0]):.3f}"
              f"  p_many_weak={np.mean(tot >= tot[0]):.3f}")
        rows.sort(reverse=True)
        for i, (s, work, key, raw) in enumerate(rows):
            if i < 5 or work in watch:
                adj = np.mean(np.r_[s, top[1:]] >= s)
                print(f"  {work} S={s:.2f} raw={raw:.3f} adj={adj:.3f} {key}")
    return acc

def selftest():
    rng = np.random.default_rng(7)
    Z, K = rng.normal(size=(9, 28)), rng.integers(0, 28, (5, 4))
    brute = max(sum(Z[i, K[0, sum(c <= i for c in cut)]] for i in range(9))
                for cut in combinations(range(1, 9), 3))
    assert np.isclose(brute, align(Z, K)[0])
    assert NAME.match(fold("والباء")) and not NAME.match(fold("بهاء"))
    vocab = sorted({"".join(rng.choice(list(ABC), rng.integers(3, 7))) for _ in range(3000)})

    def pick(pool, n):
        return [pool[i] for i in rng.integers(len(pool), size=n)]

    def make(planted):  # letter-bearing words planted in each 40-word section
        head = pick(vocab, 6)
        return [(0, head)] + [(i, rng.permutation(
            pick(vocab, 40 - planted) + pick([w for w in vocab if ABC[a] in w], planted)
        ).tolist()) for i, a in enumerate(code(head), 1)]

    recs = [(f"{c}{i}", i, "ar", make(16 if c == "BH" and i < 3 else 0))
            for c in ("AB", "BH") for i in range(70)]
    acc = analyse(lambda: iter(recs), R=199)
    _, top, _, rows = acc["BH"]
    assert {r[1] for r in rows[:3]} == {"BH0", "BH1", "BH2"}
    assert np.mean(top[1:] >= rows[2][0]) < .02
    assert np.mean([r[3] <= .1 for r in acc["AB"][3]]) < .25
    print("self-test passed")

if __name__ == "__main__":
    selftest()

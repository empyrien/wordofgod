"""python3 syntax_proposal.py data.json    data = {"train": [W], "cal": [W], "sites": [S]}    W = {"fam": [id], "pars": [text, ...]}
S = {"fam": [id, id], "vol": 1, "pos": 1, "L": text, "X": text, "R": text, "D": text}"""
import functools, itertools, json, re, sys, unicodedata, zlib
import numpy as np

K, TAIL, DIM, rng = 3, 12, 1 << 18, np.random.default_rng(114)
FW = """و ف ل ب في من علي الي عن مع بين عند لدي حتي قبل بعد دون غير ان بان لان انما لكن بل ثم او ام اذا اذ لو لولا لما
اما كما كلما حين حيث كي لا لم لن ما ليس الا قد سوف الذي التي الذين هذا هذه ذلك تلك كذلك هو هي هم انت انتم انا نحن
يا ايها اله اللهم لله كل بعض كان كانت كانوا يكون قال قل""".split()
PRON, SUF = "كما هما هم هن كم نا ها ه ك ي".split(), "كما هما تما هم هن كم تم نا ها وا ون ين ان ات ه ك ي ة ا ت ن".split()
FUN = {w + s: w + "+" + s if s else w for s in [*PRON, ""] for w in FW}  # function words, bare or with a pronoun
DEBT = {"اذا": "ف&", "اما": "ف&", "لو": "ل~|لم", "لولا": "ل~|لم", "كما": "(و&)?كذلك",  # opener: what answers it
        **dict.fromkeys("ما لا لم لن ليس".split(), "(و&)?(الا|بل|لكن)")}
TR = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ی": "ي", "ئ": "ي", "ؤ": "و", "ک": "ك"})

def toks(t):  # pointing and punctuation go, so an editor's habits cannot help
    t = re.sub("[\u0610-\u061a\u0640\u064b-\u065f\u0670\u06d6-\u06ed]", "", unicodedata.normalize("NFKC", t))
    return re.findall("[\u0621-\u064a\u0671-\u06d3]+", t.translate(TR))
@functools.cache
def shape(w):  # function words survive; content words keep only their affixes
    if w in FUN: return FUN[w]
    if w[0] in "وف" and (w[1:] in FUN or w[1:3] in ("ال", "لل") or len(w) > 4): return w[0] + "&" + shape(w[1:])
    p = next((x for x in ("بال", "كال", "لل", "ال") if w.startswith(x) and len(w) > len(x) + 1), "")
    s = next((x for x in SUF if w.endswith(x) and len(w) > len(p) + len(x) + 1), "")
    return (p or (w[0] if w[0] in "يتناسبل" else "")) + "~" + s
def ids(f): return np.unique([zlib.crc32(x.encode()) % DIM for x in f])
def owed(a):  # shapes, nearest the join first: correlatives opened and not yet answered
    b = [x.split("&")[-1] for x in a]
    return [o for o in DEBT if o in b and not any(re.match(DEBT[o], x) for x in a[:b.index(o)])]
def cross(l, r):  # every feature spans the join
    a, b = [shape(w) for w in l[-TAIL:]][::-1], [shape(w) for w in r[:K]]
    f = [f"{i}{j}|{x}|{y}" for i, x in enumerate(a[:K]) for j, y in enumerate(b) if i + j < K]
    f += [f"o|{o}|{any(re.match(DEBT[o], y) for y in b)}" for o in owed(a)]
    return ids(f + [f"s|{a[0].split('~')[-1]}|{b[0].split('~')[0]}"])
def edge(t, side):  # one edge; whole words are allowed because this can only silence a join
    t = t[-K:][::-1] if side == "E" else t[:K]
    return ids([f"{side}{i}{x}" for i, w in enumerate(t) for x in (w, shape(w))] + [side + " ".join(t)])
def fit(rows):  # logistic regression by AdaGrad; even rows are real, odd rows false
    w, g = np.zeros(DIM), np.ones(DIM)
    for i in np.concatenate([rng.permutation(len(rows)) for _ in range(4)]):
        f = rows[i]; e = 1 / (1 + np.exp(-w[f].sum())) - (1 - i % 2)
        g[f] += e * e; w[f] -= .1 * (e + 1e-4 * w[f]) / np.sqrt(g[f])
    return w
def learn(works):  # inside a paragraph, each tail and each head serves once truly and once falsely
    J, E = [], []
    for p in (p for w in works for p in w if len(p) >= 4 * K):
        c = rng.permutation(len(p) - K - 3)[:len(p) // 6] + 4
        for i, j in zip(c, np.roll(c, 1)): J += [cross(p[:i], p[i:]), cross(p[:i], p[j:])]
        E += [edge(p, "E"), edge(p[:i], "E"), edge(p, "S"), edge(p[i:], "S")]
    return fit(J), fit(E)
def closed(t, side): return 1 / (1 + np.exp(-C[edge(t, side)].sum()))
def complete():  # unseen works: does a real paragraph edge look more closed than a cut halfway?
    return float(np.mean([closed(p, s) > closed(q, s) for w in cal for p in w
                          for s, q in (("E", p[:len(p) // 2]), ("S", p[len(p) // 2:]))]))
def join(t, h):  # zero if the four spanning words are known; fades to zero as both edges close
    if hash(tuple(t[-2:] + h[:2])) in SEEN: return 0.
    return W[cross(t, h)].sum() * (1 - closed(t, "E") * closed(h, "S"))
def gain(tails, heads):  # one volume: forward minus backward joins
    S = np.array([[join(t, h) for h in heads] for t in tails])
    np.fill_diagonal(S, np.nan)
    for _ in range(60):  # double-centring cancels endings and openings that suit everything
        S -= np.nanmean(S, 1, keepdims=True); S -= np.nanmean(S, 0, keepdims=True)
    return np.trace(S, 1) - np.trace(S, -1)
def cut_like(flat, X, L):  # removability proxy: last word has the same shape as the word before the fragment
    def look(t, h, before): return np.array([closed(t, "E"), closed(h, "S"), shape(t[-1]) == shape(before[-1])], float)
    out, a = [], K
    for x, nxt, l in zip(X, X[1:] + X[:1], L):
        b = min(range(a + max(4, len(x) - 3), a + len(x) + 4), key=lambda q:
                abs(look(flat[a:q], flat[q:q + K], flat[a - K:a]) - look(x, nxt, l)).sum())
        out.append(flat[a:b]); a = b
    return out
def pval(d): return float((1 + (rng.choice([-1, 1], (99999, len(d))) @ d >= d.sum() - 1e-9).sum()) / 100000)
def judge(d, ref):  # the same rule for the adverse control and for X
    i = rng.integers(0, len(d), (9999, len(d)))
    lo, hi = np.quantile(d[i].sum(1) / ref[i].sum(1), [.05, .95])
    return "YES" if pval(d) <= .01 and lo > .5 else "NO" if hi < .5 else "UNDECIDED", float(lo), float(hi)

if __name__ == "__main__":
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    T, Q, S = ({f for r in data[k] for f in r["fam"]} for k in ("train", "cal", "sites"))
    assert not (T & Q or (T | Q) & S), "families overlap"
    train, cal = ([[p for p in map(toks, w["pars"]) if len(p) > 3] for w in data[k]] for k in ("train", "cal"))
    SEEN = {hash(tuple(p[i:i + 4])) for w in train for p in w for i in range(len(p) - 3)}
    W, C = learn(train)
    vols = [tuple(zip(*([toks(s[k]) for k in "LXRD"] for s in v))) for _, g in itertools.groupby(
        sorted(data["sites"], key=lambda s: (s["vol"], s["pos"])), lambda s: s["vol"]) if len(v := list(g)) > 2]
    spare, G = sorted(cal, key=lambda w: sum(map(len, w))), []
    for L, X, R, D in vols:  # one unseen work per volume; StopIteration here means the calibration corpus is too small
        need, n = sum(len(x) + 3 for x in X) + 2 * K, len(X)
        w = spare.pop(next(i for i, w in enumerate(spare) if sum(map(len, w)) > need and len(w) >= n))
        F, H = cut_like([t for p in w for t in p], X, L), (X[0],) + R[:-1]  # forward in (X, H) is X then its own R
        G.append([gain(X, H), gain(D, H), gain(F, F), gain(w[:n], w[:n])])
    host, hostD, cut, par = np.array(G).T
    c, h, hd, u, adverse = complete(), pval(host), pval(host - hostD), pval(cut), judge(par, cut)
    print(f"completeness {c:.2f} | X then R p={h:.5f} | over D then R p={hd:.5f} | real prose p={u:.5f} | paragraphs {adverse}")
    if not (c >= .7 and h <= .01 and hd <= .05 and u <= .01 and adverse[0] == "NO"):
        sys.exit("NO VERDICT: calibration failed, X chain not scored")
    x, d = (np.array([gain(v[k], v[k]) for v in vols]) for k in (1, 3))
    (verdict, lo, hi), over = judge(x, cut), pval(x - d)
    print("UNDECIDED" if verdict == "YES" and over > .05 else verdict, "strength", (lo, hi), "p", pval(x), "over D p", over)

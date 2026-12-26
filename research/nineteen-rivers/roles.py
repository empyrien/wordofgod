import hashlib, math, random, sys
from collections import Counter, defaultdict
from itertools import combinations, product

SEEN = set("BH11741 BH00181 BH07539 BH01771 BH02531 BB00240 BB00007 BB00155 BB00021".split())
STOP = set("اللهم اليوم الذين اليهم اليها الينا اليكم".split())
NEAR, GAP, EPS, MINFAM = 6, 8, 1e-3, 110

def load(corpus):
    rows = sorted(((w, f or w, [[sys.intern(t) for t in ws] for _, ws in ps])
                   for w, f, _, ps in corpus), key=lambda r: r[0])
    ban = SEEN | {f for w, f, _ in rows if w in SEEN}
    bad = {tuple(p[i:i+8]) for _, f, ps in rows if f in ban for p in ps for i in range(len(p)-7)}
    def blank(p):  # erase text shared with excluded families, whatever its label
        hit = {j for i in range(len(p)-7) if tuple(p[i:i+8]) in bad for j in range(i, i+8)}
        return ["" if j in hit else t for j, t in enumerate(p)]
    return [(w, f, [blank(p) for p in ps]) for w, f, ps in rows if f not in ban]

def lexicon(rows):
    df = Counter(t for _, _, ps in rows for t in set().union(*ps))
    ok = lambda t: df[t] > 1
    V = {t[1:] for t in df if t[:1] == "ي" and len(t) > 3 and ok(t) and ok("ت"+t[1:])} - {"كون"}
    V = {s for s in V if any(map(ok, ("ا"+s, "ن"+s, "ي"+s+"ون", "ت"+s+"ون")))}
    N = {t for t in df if t[:2] == "ال" and len(t) > 4 and ok(t) and ok(t[2:])} - STOP
    def verb(t):  # (agreement letter, stem, attached conjunction?)
        for c, u in ((0, t), (1, t[1:] if t[:1] in ("و", "ف") else "")):
            if u[:1] in ("ي", "ت") and u[1:] in V: return u[0], u[1:], c
            for s in (u[:-1], u[1:-1] if u[:1] == "ا" else ""):
                if u[-1:] == "ت" and s in V: return "ت", s, c
    def noun(t):
        j = t.find("ال", 0, 4)
        return t[j:] if j >= 0 and t[j:] in N else None
    return {t: x for t in df if (x := verb(t))}, {t: x for t in df if (x := noun(t))}

def index(rows, VM, NM, train, test):
    g, h, near = defaultdict(dict), defaultdict(dict), defaultdict(set)
    copies, items = set(), {}
    for w, f, ps in rows:
        fit = w[:2] in train
        for k, p in enumerate(ps):
            last = None
            for i, t in enumerate(p):
                if t not in VM: continue
                a, s, c = VM[t]
                if fit:
                    for u in p[max(0, i-NEAR):i+NEAR+1]:
                        if u in NM: near[s, NM[u]].add(f)
                n = p[i+1] if i+1 < len(p) else ""
                if NM.get(n) != n: continue
                if fit:
                    ctx = (s, n, 0, *p[max(0, i-2):i]), (s, n, 1, *p[i+2:i+4])
                    if copies.isdisjoint(ctx):  # a repeated context votes once
                        e = h[n][s] = g[s].setdefault(n, set())
                        if len(e) < 4: e.add(f)
                    copies.update(ctx)
                if (last and i-last[0] <= GAP and (c or p[i-1] in ("و", "ف", "ثم"))
                        and s != last[1][0] and n != last[1][1] and w.startswith(test)):
                    items.setdefault((f, *sorted((last[1], (s, n, a)))), (w, k))
                last = i, (s, n, a)
    return g, h, near, items

def chain(v, n, f, g, h):  # v-m, u-m, u-n in three different outside families
    tot, hn = 0.0, h.get(n, {})
    for m, A in g.get(v, {}).items():
        if m == n: continue
        for u in h[m].keys() & hn.keys():
            X, Y, Z = A-{f}, h[m][u]-{f}, hn[u]-{f}
            if (u != v and X and Y and Z and len(X|Y|Z) > 2
                    and min(len(X|Y), len(X|Z), len(Y|Z)) > 1):
                tot += 1/(len(h[m])*len(g[u]))
    return tot

def ending(n):
    return n[-2:] if n[-2:] in ("ون", "ين") else "F" if n[-1] == "ة" or n[-2:] == "ات" else "O"

def kin(v, n):  # shared root letters
    a, b = ([c for c in x if c not in "اوي"] for x in (v, n[2:]))
    k = min(3, len(a), len(b))
    return not set(combinations(a, k)).isdisjoint(combinations(b, k))

def bounds(by, total, B=2000):  # families, accuracy, 1% and 99% bounds, share decided
    x, r = [sum(a)/len(a) for a in by.values()], random.Random(7)
    if not x: return 0, .5, 0., 1., 0.
    m = sorted(sum(r.choices(x, k=len(x)))/len(x) for _ in range(B))
    return len(x), sum(x)/len(x), m[B//100], m[-B//100], sum(map(len, by.values()))/total

def run(corpus, test="BH", train=("BH", "BB"), witness=()):
    rows = load(corpus)
    VM, NM = lexicon(rows)
    g, h, near, items = index(rows, VM, NM, train, test)
    W = {(a[:2], b[:2]) for _, a, b in index(load(witness), VM, NM, (), "")[3]}
    guess, truth, unstable = [], [], []
    for (f, (v1, n1, a1), (v2, n2, a2)), loc in sorted(items.items()):
        own, swap = ((v1, n1), (v2, n2)), ((v1, n2), (v2, n1))
        if swap in W and own not in W:
            unstable.append((loc, own)); continue
        away = lambda q: near.get(q, set()) - {f}
        x, y = sorted((n1, n2))
        if a1 != a2:
            if (ending(n1) == "F") == (ending(n2) == "F"): continue
            arm, z = "grammar", 1 if (a1 == "ت") == (ending(x) == "F") else -1
        else:
            if (ending(n1) != ending(n2) or any(kin(*q) for q in own+swap)
                    or any(map(away, swap))): continue
            if not any(map(away, own)): arm = "sealed"
            elif all(g.get(v, {}).get(n, set()) - {f} for v, n in own): arm = "masked"
            else: continue
            a, b, c, d = (chain(v, n, f, g, h)+EPS
                          for v, n in ((v1, x), (v2, y), (v1, y), (v2, x)))
            q = math.log(a*b/(c*d))
            z = (q > 1e-9) - (q < -1e-9)
        guess.append((arm, f, loc, v1, v2, x, y, z))
        truth.append(1 if x == n1 else -1)
    print("seal", hashlib.sha256(repr(guess).encode()).hexdigest())
    res = {"unstable": unstable, "audit": list(zip(guess, truth))}
    for arm in ("grammar", "masked", "sealed"):
        sel, by = [(r, t) for r, t in res["audit"] if r[0] == arm], defaultdict(list)
        for r, t in sel:
            if r[-1]: by[r[1]].append(r[-1] == t)
        res[arm] = bounds(by, len(sel))
    k, _, lo, hi, cov = res["sealed"]
    res["verdict"] = ("UNDERPOWERED" if k < MINFAM else
        "INSTRUMENT FAILED" if min(res["grammar"][2], res["masked"][2]) <= .6 else
        "NEAR-FORCED" if lo > .9 and cov > .9 else "TRANSFER ONLY" if lo > .5 else
        "NO TRANSFER ABOVE 60%" if hi < .6 else "INCONCLUSIVE")
    return res

def synth(purity, seed=1):
    r = random.Random(seed)
    mk = lambda ab: ["".join(c) for c in r.sample(list(product(ab, repeat=3)), 200)]
    fill = lambda: "".join(r.choices("طعغقكهمخ", k=6))
    vs, ns = mk("بجدرسشصض"), [x+"ة"*(i//4 % 2) for i, x in enumerate(mk("طعغقكهمخ"))]
    def clause(c):  # semantic class = index % 4
        n = ns[4*r.randrange(50) + (c if r.random() < purity else r.randrange(4))]
        return ("ت" if n[-1] == "ة" else "ي") + vs[4*r.randrange(50)+c], "ال"+n
    lex = [(1, [a+s for s in vs for a in "يتا"]), (2, [a+n for n in ns for a in ("", "ال")])]
    for i in (1, 2): yield f"BB9000{i}", None, "ar", lex
    for i in range(3000):
        (v1, n1), (v2, n2) = map(clause, r.sample(range(4), 2))
        yield f"BH{i:05d}", None, "ar", [
            (1, [fill(), fill(), v1, n1, fill(), "و"+v2, n2, fill(), fill()])]

if __name__ == "__main__":
    for purity in (.9, 0):  # role structure present, then absent
        o = run(synth(purity))
        print(purity, o["verdict"], o["grammar"], o["masked"], o["sealed"])
        assert (o["verdict"] in ("NEAR-FORCED", "TRANSFER ONLY")) == (purity > 0)
        assert o["sealed"][1] > .8 if purity else abs(o["sealed"][1]-.5) < .12

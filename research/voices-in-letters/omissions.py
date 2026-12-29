"""Test proposed by Claude Code in opread39. See omissions-plan.md for implementation notes."""
import random, re
from array import array
from bisect import bisect_left as at
from collections import Counter, defaultdict
from itertools import groupby
from math import comb

K, MAXFAM, SIDE, TOL, F0 = 18, 12, 300, 60, .25
EXCLUDE = {"BH01771"}
FOLD = str.maketrans("ىیکة", "ييكه")
SAY = re.compile("قوله|قال|يقول|نزل|نازل|فرمود|فرماي|مرقوم|الياخر")

class Corpus:
    """One letter stream without spaces. A key is the K letters from a word start."""
    def __init__(s, works):
        parts, fams, rows, n = [], {}, [], 0
        s.W, s.wk, s.par, s.meta, s.post = array("I"), array("I"), array("i"), [], []
        for wid, fam, _, paras in works:
            if wid in EXCLUDE: continue
            a, buf = n, []
            for no, words in paras:
                for t in words:
                    s.W.append(n); s.wk.append(len(s.meta)); s.par.append(no)
                    buf.append(t.translate(FOLD)); n += len(t)
            parts.append("".join(buf))
            s.meta.append((wid, fams.setdefault(fam or wid, len(fams)), a, n))
        s.X = "".join(parts)
        assert len(s.W) < 1 << 24
        for i, a in enumerate(s.W):
            if a + K <= s.meta[s.wk[i]][3]:
                rows.append((hash(s.X[a:a+K]) & (1 << 40) - 1) << 24 | i)
        rows.sort()
        s.gid = array("i", [-1]) * len(s.W)  # -1 one family only, -2 common or Qur'an
        for _, g in groupby(rows, lambda r: r >> 24):
            g = [r & 0xFFFFFF for r in g]
            if len(g) < 2: continue
            # The 40-bit key is an index, never a test for equality.
            same = defaultdict(list)
            for i in g: same[s.X[s.W[i]:s.W[i]+K]].append(i)
            for group in same.values():
                who = {s.fam(i) for i in group}
                if len(who) > 1:
                    ok = len(who) <= MAXFAM and len(group) <= 60 and fams.get("QU") not in who
                    for i in group: s.gid[i] = len(s.post) if ok else -2
                    if ok: s.post.append(group)

    def fam(s, i): return s.meta[s.wk[i]][1]

    def ref(s, pos):
        i = at(s.W, pos + 1) - 1
        return s.meta[s.wk[i]][0], s.par[i], s.fam(i)

    def keys(s, a, b):
        i = at(s.W, a)
        while i < len(s.W) and s.W[i] + K <= b:
            if s.gid[i] >= 0: yield s.W[i], s.post[s.gid[i]]
            i += 1

    def seam(s, e, le, b, lb, fams, barred):
        """Where does another work run straight from the text ending at e into that starting at b?"""
        left = defaultdict(list)
        for x, g in s.keys(e - le, e):
            for j in g: left[s.wk[j]].append((s.W[j] + e - x, s.W[j] + K))
        for x, g in s.keys(b, b + lb):
            for j in g:
                y = s.W[j]
                if s.wk[j] not in barred and s.fam(j) not in fams and any(
                        y >= end and abs(y + b - x - z) <= TOL for z, end in left.get(s.wk[j], ())):
                    return y

    def omissions(s, q, tally):
        _, fam, a, b = s.meta[q]
        seeds, cand, out = defaultdict(list), [], []
        for x, g in s.keys(a, b):
            for j in g:
                if s.fam(j) != fam: seeds[s.wk[j]].append((x, s.W[j]))
        for src, pts in seeds.items():
            B = []  # blocks: [letter start, end, source start, end]
            for x, y in pts:
                for c in B[-6:]:
                    if x - c[1] <= 24 and abs(y - c[3] - x + c[1]) <= 6:
                        c[1], c[3] = x + K, y + K
                        break
                else: B.append([x, x + K, y, y + K])
            B = [c for c in B if c[1] - c[0] >= 24]
            cover = sum(c[1] - c[0] for c in B)
            if 2 * cover > b - a:
                tally["recension"] += 1
                continue
            for A, C in zip(B, B[1:]):
                gap, L = C[0] - A[1], C[2] - A[3]
                if not (-12 <= gap <= 60 and max(48, 3 * gap) <= L <= 1200): continue
                tally["skip alignments"] += 1
                if not (SAY.search(s.X, max(a, A[0] - 200), A[0]) or SAY.search(s.X, A[1], C[0])):
                    tally["unmarked"] += 1
                elif any(s.gid[i] != -1 for i in
                         range(at(s.W, A[1] - K + 1), at(s.W, min(A[1] - 3, C[0])))):
                    tally["short form elsewhere"] += 1
                else: cand.append((-cover, A[1], src, A, C))
        for c in sorted(cand):  # best-covering source wins each junction
            if all(abs(c[1] - o[1]) > 40 for o in out): out.append(c)
        return sorted(out, key=lambda c: c[1])

def run(s, quoters, log=None, sites=None):
    tally, seen, cases, units, nat = Counter(), set(), [], {}, defaultdict(list)
    def look(arm, z, fams, barred, x):
        y = s.seam(*z, fams, barred)
        if log is not None: log(arm, x, z, y)
        if y: cases.append((arm, *map(s.ref, (x, z[0] - 1, z[2], y))))
        return bool(y)
    for q, (wid, qf, _, _) in enumerate(s.meta):
        if wid[:2] not in quoters: continue
        ev = []
        for _, x, src, A, C in s.omissions(q, tally):
            _, sf, lo, hi = s.meta[src]
            l, m = min(C[2] - A[3], SIDE), (A[3] + C[2]) // 2
            if A[2] - l < lo or C[3] + l > hi:
                tally["no room for controls"] += 1
                continue
            quoted = {s.wk[j] for u in (A, C) for _, g in s.keys(*u[2:]) for j in g}
            if sites is not None: sites(x, src, A, C)
            ev.append((x, src, sf, A, C, l, quoted))
            h, spot = min(m - A[3], SIDE), (src, A[3] // 300)
            if spot not in seen:
                seen.add(spot)
                nat[sf].append(look("natural", (m, h, m, h), {qf, sf}, quoted, x))
        for (x, s1, f1, A, C, l, u), (y, s2, f2, D, E, k, v) in zip(ev, ev[1:]):
            spot = s1, A[3] // 300, s2, D[3] // 300
            if f1 == f2 and (s1 != s2 or abs(A[3] - D[3]) < 2500) or y - x > 6000 or spot in seen:
                tally["pair near, split or repeated"] += 1
                continue
            seen.add(spot)
            unit = units.setdefault(qf, [0, set()])
            unit[0] += 1
            arms = dict(F=(C[2], l, D[3], k),      # omitted 1, omitted 2
                        R=(E[2], k, A[3], l),      # omitted 2, omitted 1
                        P=(A[2], l, D[2] - k, k),  # words before each quotation
                        N=(C[3] + l, l, E[3], k))  # words after each quotation
            for a, z in arms.items():
                if look(a, z, {qf, f1, f2}, u | v, x): unit[1].add(a)
    G, hit = list(nat.values()), Counter(a for _, v in units.values() for a in v)
    n, good, F = sum(map(len, G)), sum(map(sum, G)), hit["F"]
    r = good / max(n, 1)  # detection rate, then its lower 95% limit clustered by source
    r -= 1.645 * sum((sum(v) - r * len(v)) ** 2 for v in G) ** .5 / max(n, 1)
    T = F + hit["P"] + hit["N"]
    p = sum(comb(T, i) * 2 ** (T - i) for i in range(F, T + 1)) / 3 ** T
    expected = sum(1 - (1 - F0 * r) ** c for c, _ in units.values())
    limit = F + 1.645 * F ** .5 + 3  # conservative Poisson upper 95%
    third = {c[-1][2] for c in cases if c[0] == "F"}
    verdict = ("INSTRUMENT FAILS" if good < 20 else
               "REOPEN NULL" if min(F, len(third)) >= 5 and p <= .01 and F >= 5 * hit["R"] else
               "REJECT consistent recovery" if expected > limit else "UNDECIDED")
    return dict(verdict=verdict, families=len(units), pairs=sum(c for c, _ in units.values()),
                natural=(good, n), r_low=r, hits=dict(hit), p=p, expected=expected, limit=limit,
                tally=dict(tally), cases=cases)

def selftest():
    rnd = random.Random(7)
    vocab = ["".join(rnd.choices("ابتجحدرسصطعفقكلمنهوي", k=rnd.randint(3, 6))) for _ in range(4000)]
    txt = lambda n: rnd.choices(vocab, k=n)
    for plant in (False, True):
        works = []
        add = lambda *p: works.append((f"BH{len(works):05}", None, "ar", [(1, sum(p, []))]))
        for u in range(60):
            a, b, say = txt(300), txt(300), ["قال"]
            add(a); add(b)
            add(txt(60), say, a[100:110], a[140:150], txt(20), say, b[100:110], b[140:150], txt(60))
            add(txt(40), a[115:135], txt(40))                           # ordinary reuse
            if u % 3 == 0: add(txt(40), a[95:155], b[95:155], txt(40))  # fuller copy, must not count
            if plant: add(txt(40), a[125:140], b[110:125], txt(40))     # genuine recovery
        got = run(Corpus(works), ("BH",))
        assert got["verdict"].startswith("REOPEN" if plant else "REJECT"), got

if __name__ == "__main__":
    selftest(); print("self-test passed")
    # s = Corpus(chain(BH, BB, AB, QU)); run(s, ("BH", "BB")); run(s, ("AB",))

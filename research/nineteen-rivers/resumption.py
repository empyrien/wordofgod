"""Do words from a long wa-series come back in series order? Python 3.12, standard library only."""
import re
from collections import Counter, defaultdict
from statistics import mean, stdev

WA, EXIT, COMMON = "و", 60, 0.10  # words read after a series; ignore words found in >10% of families
GATE, MARGIN = 200, 10            # fewest usable families; smallest effect that matters, in points
SERIES = re.compile(r"(?:10{1,4}(?=1|$)){6,}")  # six or more members, each wa (1) plus 1-4 words (0)

def famfreq(works):
    fams = defaultdict(set)
    for _, fam, ts in works:
        fams[fam].update(ts)
    return Counter(t for words in fams.values() for t in words)

def prepare(records, discovery):
    raw = [(w, f or w, [t for _, ts in sorted(ps, key=lambda p: p[0]) for t in ts if t]) for w, f, ps in records]
    skip = {f for w, f, _ in raw if w in discovery}
    kept = [r for r in raw if r[1] not in skip]
    print(f"works removed with the discovery passage: {len(raw) - len(kept)}")
    df = famfreq(kept)
    def cut(t):  # detach wa only when the remainder is the commoner word
        return [WA, t[1:]] if len(t) > 2 and t[0] == WA and df[t[1:]] > df[t] else [t]
    return [(w, f, [u for t in ts for u in cut(t)]) for w, f, ts in kept]

def series(ts):
    return [m.span() for m in SERIES.finditer("".join("01"[t == WA] for t in ts))]

def links(ts, a, end, df, cap):
    """Words x, y first used in ts[a:end], each reused once in new company: +1 if x..y again, -1 if y..x."""
    where = defaultdict(list)
    for i in range(a, min(end + EXIT, len(ts))):
        where[ts[i]].append(i)
    def near(i):  # closest word on each side, looking past one wa
        return {*[t for t in ts[max(i - 2, 0):i] if t != WA][-1:], *[t for t in ts[i + 1:i + 3] if t != WA][:1]}
    twice = sorted((*p, w) for w, p in where.items() if len(p) == 2 and p[0] < end and w != WA and df[w] <= cap
                   and near(p[0]).isdisjoint(near(p[1])))
    return [(x, y, 1 if x2 < y2 else -1) for n, (x1, x2, x) in enumerate(twice)
            for y1, y2, y in twice[n + 1:] if x2 > y1 and WA in ts[x1:y1]]

def sites(works, df, cap):
    out, seen = [], set()  # a word pair counts once per arm in the whole corpus
    def fresh(arm, ts, s, src):
        return [p for p in links(ts, s, s + src, df, cap) if (arm, *sorted(p[:2])) not in seen]
    for wid, fam, ts in works:
        for a, end in (runs := series(ts)):
            src, span = end - a, end - a + EXIT  # control: same work and length, nearest, clear of every series
            starts = (s for d in range(0, len(ts), 10) for s in (a - span - d, end + EXIT + d)
                      if 0 <= s <= len(ts) - span and all(s + span <= x or s >= y + EXIT for x, y in runs))
            mine = fresh(0, ts, a, src)
            plain = mine and next((hit for s in starts if (hit := fresh(1, ts, s, src))), [])
            if plain:
                out.append((fam, wid, a, mine, plain))
                seen |= {(arm, *sorted(p[:2])) for arm, got in enumerate((mine, plain)) for p in got}
    return out

def analyse(records, discovery=("BH11741",)):
    works = prepare(records, discovery)
    found = sites(works, famfreq(works), COMMON * len({f for _, f, _ in works}))
    n = len({s[0] for s in found})
    print(f"usable families: {n}; expected 95% interval about +/-{98 * (2 / max(n, 1)) ** 0.5:.0f} points")
    if n < GATE:
        return "NO-GO", []  # direction deliberately withheld
    occ = {w: defaultdict(list) for *_, mine, plain in found for p in mine + plain for w in p[:2]}
    for k, (_, _, ts) in enumerate(works):
        for i, t in enumerate(ts):
            if t in occ:
                occ[t][k].append(i)
    def usual(x, y, fam):  # order of the same two words, close together, in other families: one vote each
        votes = Counter()
        for k in occ[x].keys() & occ[y].keys():
            votes[works[k][1]] += sum((q > p) - (q < p) for p in occ[x][k] for q in occ[y][k] if abs(p - q) <= EXIT)
        return mean([1 if v > 0 else -1 for f, v in votes.items() if v and f != fam] or [0])
    scores, rows = defaultdict(list), []
    for fam, _, _, *arms in found:
        s, o = (50 * mean(sign - usual(x, y, fam) for x, y, sign in arm) for arm in arms)
        scores[fam].append((s, s - o))
    for col, name in enumerate(("series, order kept above chance", "series minus ordinary prose")):
        v = [mean(r[col] for r in rs) for rs in scores.values()]
        m, h = mean(v), 1.96 * stdev(v) / n ** 0.5
        rows.append((m, m - h, m + h))
        print(f"{name}: {m:+.1f} points [{m - h:+.1f}, {m + h:+.1f}]")
    size, low, high = map(min, zip(*rows))
    return "SUPPORT" if low > 0 and size >= MARGIN else "AGAINST" if high < MARGIN else "INCONCLUSIVE", found

def make(kind, nfam):
    ids, out = iter(range(10**7)), []
    def new(k):  # k unused words in Arabic letters, none beginning with wa
        return ["".join("بتجدرسصطعفقكلمنه"[int(h, 16)] for h in f"{next(ids):x}") for _ in range(k)]
    def again(x, y, kept=True):
        return [*new(5), x if kept else y, *new(5), y if kept else x, *new(5)]
    keys = [new(2) for _ in range(nfam)]
    for f in range(nfam):
        (x, y), (p, q) = new(2), keys[f]
        text = [*new(15), x, *new(5), WA, *new(5), y, *again(x, y, f // 2 % 2 == 0), *new(80)]
        if kind == "custom":  # three other families use the same two words in the same order
            text += [t for g in (1, 2, 3) for t in again(*keys[(f + g) % nfam])]
        run = [t for s, v in zip(new(8), [*new(1), p, *new(2), q, *new(3)]) for t in (WA, s, v)]
        kept = {"planted": f % 10 > 0, "none": f % 2 == 0, "custom": True}[kind]
        out.append((f"T{f}", f"F{f}", [(2, [*run, WA, *again(p, q, kept), *new(60)]), (1, text)]))
    return out

def selftest():
    head = "و الطير شدا و تشدا و الغصن مال و تمايل و النهر جري و تجري و الورد فاح و تفوح"
    for mid, want in (("و النجم شدا و كفا و البدر مال و دفا", [1]),   # order kept
                      ("و البدر مال و دفا و النجم شدا و كفا", [-1]),  # order reversed
                      ("و الطير شدا و كفا و الغصن مال و دفا", [])):   # old phrases repeated, so ignored
        ts = f"{head} {mid} و قالا بان الامر في الامر للامر قد ظهر".split()
        assert [p[2] for p in links(ts, *series(ts)[0], Counter(), 0)] == want
    recs = [("A", "F1", [(1, ["والطير"])]), ("B", "F2", [(1, ["الطير"])]), ("C", "F3", [(1, ["الطير", "وجه"])]),
            ("BH11741", "F4", [(1, ["سر"])]), ("D", "F4", [(1, ["سر"])])]
    assert [r[2] for r in prepare(recs, ("BH11741",))] == [[WA, "الطير"], ["الطير"], ["الطير", "وجه"]]
    for kind, size, want in (("planted", 240, "SUPPORT"), ("none", 240, "AGAINST"),
                             ("custom", 240, "AGAINST"), ("planted", 50, "NO-GO")):
        assert analyse(make(kind, size))[0] == want, kind
    print("selftest passed")

if __name__ == "__main__":
    selftest()

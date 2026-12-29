"""Can the words added at a return be named from returns in other works? Python 3.12, standard library only."""
import random
from collections import Counter, defaultdict
from statistics import fmean

WA, COMMON, REACH = "و", 0.10, 60  # as before: ignore words found in >10% of families; farthest return
SPAN, EDGE, DONORS = 4, 20, 3      # words read on each side; words skipped at each end; fewest other families
GATE, MARGIN, SWAPS = 200, 5, 200  # fewest usable families; smallest gain that matters, in points; blind runs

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
    def cut(t):  # detach wa only when the remainder is the commoner word, then drop the article
        t = t[1:] if len(t) > 2 and t[0] == WA and df[t[1:]] > df[t] else t
        return t[2:] if len(t) > 4 and t.startswith("ال") else t
    return [(w, f, [cut(t) for t in ts if t != WA]) for w, f, ts in kept]

def returns(ts, df, cap):
    """Words used exactly twice, apart: word, does another come back too, 3-word runs, (dropped, added)."""
    where = defaultdict(list)
    for i, t in enumerate(ts):
        where[t].append(i)
    for w, p in where.items():
        if (len(p) != 2 or df[w] > cap or not 2 * SPAN < p[1] - p[0] <= REACH
                or p[0] - SPAN < EDGE or p[1] + SPAN >= len(ts) - EDGE):
            continue
        views = [ts[i - SPAN:i + SPAN + 1] for i in p]
        first, second = ({t for t in v if t != w and df[t] <= cap} for v in views)
        if first - second and second - first:
            runs = {tuple(v[i:i + 3]) for v in views for i in range(len(v) - 2)}
            yield w, bool(first & second), runs, (first - second, second - first)

def link(works):
    """Each recapitulation with other families' returns to its word, leaving out any that share wording."""
    df, seen, out = famfreq(works), defaultdict(dict), []
    cap = COMMON * len({f for _, f, _ in works})
    for _, f, ts in works:
        for w, *site in returns(ts, df, cap):
            seen[w].setdefault(f, site)  # one vote per family
    found = {f for sites in seen.values() for f, site in sites.items() if site[0]}
    print(f"families with a recapitulation: {len(found)}")
    for w, sites in seen.items():
        for f, (recap, runs, pair) in sites.items():
            donors = [(g, two) for g, (_, other, two) in sites.items() if g != f and runs.isdisjoint(other)]
            if recap and len(donors) >= DONORS:
                out.append((w, f, pair, donors))
    return out

def named(votes, target):  # chance that one guess, the commonest word, is right; tied words share the guess
    top = max(votes.values())
    best = [t for t, n in votes.items() if n == top]
    return sum(t in target for t in best) / len(best)

def score(links, flip):
    """Per cent of recapitulations with an added word named from other openings, and from other returns."""
    got = defaultdict(list)
    for _, f, pair, donors in links:
        votes = Counter(), Counter()
        for g, two in donors:
            votes[flip[g]].update(two[0])
            votes[1 - flip[g]].update(two[1])
        got[f].append([named(v, pair[1 - flip[f]]) for v in votes])
    return [100 * fmean(fmean(row[k] for row in rows) for rows in got.values()) for k in (0, 1)]

def analyse(records, discovery=("BH11741",)):
    links = link(prepare(records, discovery))
    n = len({f for _, f, *_ in links})
    print(f"usable families: {n}")
    if n < GATE:
        return "NO-GO", []
    rng = random.Random(1)  # swap first use and return at random in whole families: precision, not direction
    blind = (score(links, defaultdict(lambda: rng.randrange(2))) for _ in range(SWAPS))
    half = sorted(abs(back - opening) for opening, back in blind)[int(0.95 * SWAPS)]
    print(f"expected 95% interval about +/-{half:.1f} points")
    if half > MARGIN:
        return "NO-GO", []  # direction deliberately withheld
    opening, back = score(links, Counter())
    gain = back - opening
    print(f"named from openings {opening:.1f}%, from returns {back:.1f}%, gain {gain:+.1f} points")
    return "SUPPORT" if gain >= MARGIN else "AGAINST" if gain + half < MARGIN else "INCONCLUSIVE", links

def make(kind, nfam):
    ids, out = iter(range(10**7)), []
    def new(k):  # k unused words in Arabic letters, none beginning with wa or the article
        return ["".join("بتجدرسصطعفقكلمنه"[int(h, 16)] for h in f"{next(ids):x}") for _ in range(k)]
    stock = [new(3) for _ in range(12)]  # twelve groups: returning word, companion, added word
    for f in range(nfam):
        (w, s, z), turn = stock[f % 12], f // 12
        s = s if kind == "copied" else new(1)[0]
        late = {"planted": turn % 5 > 0, "ordinary": turn % 2 > 0, "copied": True}[kind]
        early = kind == "ordinary" and not late
        one, two = ([*new(3), z if put else new(1)[0], WA, w, s, *new(3)] for put in (early, late))
        out.append((f"T{f}", f"F{f}", [(2, [*new(20), *two, *new(25)]), (1, [*new(25), *one])]))
    return out

def selftest():
    pad = ["حرف"] * 30  # treated as common, so ignored
    line = "الطير شدا تشدا الغصن مال تمايل النهر جري تجري الورد فاح تفوح الطير شدا كفا".split()
    got = {w: (recap, *pair) for w, recap, _, pair in returns(pad + line + pad, Counter(pad), 0)}
    assert got["شدا"] == (True, {"تشدا", "الغصن", "مال", "تمايل"}, {"الورد", "فاح", "تفوح", "كفا"})
    recs = [("A", "F1", [(1, ["والطير"])]), ("B", "F2", [(1, ["الطير"])]), ("C", "F3", [(1, ["الطير", WA, "وجه"])]),
            ("BH11741", "F4", [(1, ["سر"])]), ("D", "F4", [(1, ["سر"])])]
    assert [r[2] for r in prepare(recs, ("BH11741",))] == [["طير"], ["طير"], ["طير", "وجه"]]
    for kind, size, want in (("planted", 240, "SUPPORT"), ("ordinary", 240, "AGAINST"),
                             ("copied", 240, "NO-GO"), ("planted", 60, "NO-GO")):
        assert analyse(make(kind, size))[0] == want, kind
    print("selftest passed")

if __name__ == "__main__":
    selftest()

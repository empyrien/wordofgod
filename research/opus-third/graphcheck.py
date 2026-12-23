"""Independent literal construction of shared contexts on invented witnesses.

The oracle uses no rolling summary, leave-family-out optimization, or code
from the production graph. It handles both directions in reading order.
"""
from collections import defaultdict, Counter
from random import Random


def neighbours(samples, k, drop):
    possible, support = defaultdict(dict), defaultdict(set)
    for pin, family, spans in samples:
        if family == drop:
            continue
        for line in spans:
            for start in range(len(line)-k+1):
                end = start+k
                c = tuple(line[start:end])
                support[c].add(family)
                if start > 0:
                    ext = tuple(reversed(line[max(0,start-10):start]))
                    possible[c, False].setdefault(ext[0],[]).append((family, pin, ext))
                if end < len(line):
                    ext = tuple(line[end:end+10])
                    possible[c, True].setdefault(ext[0],[]).append((family, pin, ext))
    return possible, support


def choose(ways, stock):
    if stock > 24:
        return None, "s"
    alive = {w:rows for w,rows in ways.items() if len({f for f,_,_ in rows}) >= 2}
    if len(alive) <= 1:
        return (next(iter(alive)), "1") if alive else (None, "0")
    ranks = {}
    trigrams = {}
    for w, rows in alive.items():
        families = defaultdict(set)
        for fam, _, phrase in rows:
            families[phrase].add(fam)
        valid = {p for p,s in families.items() if len(p)==10 and len(s)>=2}
        if not valid:
            continue
        seen = [(f,r) for f,r,p in rows if p in valid]
        ranks[w] = -len({f for f,_ in seen}), min(r for _,r in seen), w
        trigrams[w] = {v[t:t+3] for v in valid for t in range(8)}
    if not ranks:
        return None, "e"
    best = min(ranks, key=ranks.get)
    connected = {best}
    while True:
        expanded = connected | {v for v,s in trigrams.items()
                                if any(s & trigrams[u] for u in connected)}
        if len(expanded)==len(connected):
            break
        connected = expanded
    if len(connected) != len(ranks):
        return None, "f"
    return best, ("v" if len(ranks)>1 else "t")


def direct(samples, k, drop):
    options, context = neighbours(samples, k, drop)
    return {(c, forward):choose(options[c,forward], len(holders))
            for c,holders in context.items() for forward in (False,True)}


def toy(seed, k):
    r = Random(seed)
    letters = "بتجحخدذرزسشصضطظعغفقكلمن"
    def word(n):
        return "ب" + letters[n//len(letters)]+letters[n%len(letters)]
    def phrase(n, low, high):
        return tuple(word(r.randrange(low,high)) for _ in range(n))
    samples = []
    def put(seq, fam=None):
        i = len(samples)+1
        pin = f"BB{i:05d}"
        samples.append((pin,fam or pin,seq))
    # The same adjacent extension in two records of one family is insufficient.
    prefix = phrase(k, 0, 50)
    a,b,c,d = (word(t) for t in (221,222,223,224))
    short = prefix + (d,)
    put([short])
    put([short], samples[0][1])
    # Multiway variant chain has no direct link between its end runs.
    p = phrase(3,50,60)
    q = phrase(3,65,71)
    for x, m, n in [(a,p,phrase(3,100,112)),(b,p,q),(c,phrase(3,125,130),q)]:
        text = phrase(k,131,170) + prefix + (x,) + m + n + phrase(3,90,97)
        for _ in range(2):
            put([text,tuple(reversed(text))])
    # A fork in which both branches have witnesses and even share a family.
    s = phrase(k,75,90)
    left, right = s+(b,)*10, s+(d,)*10
    put([left]);put([left,right]);put([right])
    stop = phrase(k,270,301)
    put([stop+(a,),stop+(b,)])
    put([stop+(a,),stop+(b,)])
    single = phrase(k,240,251)
    put([single+(a,),single+(b,)*10])
    put([single+(a,),single+(b,)*10])
    # A stock string becomes available after removal of its 25th family.
    everywhere = phrase(k,320,355)
    for _ in range(25):
        put([everywhere + phrase(1,14,18)])
    # Several overlapping and divergent fragments with many exact repeats.
    backbone = list(phrase(45,0,24))
    for i in range(14):
        line = backbone[r.randrange(9):45-r.randrange(10)]
        for _ in range(r.randrange(5)):
            line[r.randrange(len(line))] = word(r.randrange(25))
        if r.randrange(2):
            line.insert(r.randrange(len(line)),word(r.randrange(5)))
        put([line, tuple(reversed(line))], "repeated" if i in (3,5,8) else None)
    return samples


def check(implementation, n=3):
    counts = Counter()
    for k in (6,7,9):
        for i in range(n):
            rows = toy(20261222+i,k)
            corp = implementation.Corpus([(p,f,[(1," … ".join(" ".join(z) for z in spans))])
                                          for p,f,spans in rows])
            g = implementation.Graph(corp,k)
            lookup = {c:tuple(corp.names[v] for v in corp.ids[positions[0]:positions[0]+k])
                      for c, positions in enumerate(g.context_places)}
            assert len(set(lookup.values()))==len(lookup)
            # Compare the entire graph and every removal, not selected matches.
            for drop in [None]+corp.family_names:
                known = direct(rows,k,drop)
                omit = None if drop is None else corp.family_names.index(drop)
                left = None if omit is None else implementation.Left(g,omit)
                for c, words in lookup.items():
                    for forward in (False,True):
                        hit, why = g.step(c, forward, left)
                        actual = None if hit is None else g.new_word(hit,forward)
                        expected = known.pop((words,forward),(None,"0"))
                        if (actual,why)!=expected:
                            raise AssertionError((k,i,drop,words,forward,(actual,why),expected))
                        counts[why] += 1
                assert all(z[0] is None for z in known.values())
    assert set(counts)==set("01esftv")
    print("Each step and stop agreed", dict(sorted(counts.items())))
    return counts


if __name__ == "__main__":
    import study
    check(study)

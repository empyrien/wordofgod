"""Independent checks on the relaxed membership predicate in plan.md.

A join presents four context words, an uninterrupted spine, then four more.
A witness may omit different words in the three blocks. No contiguous exact
run, even of length two, is required. Matches never cross a record or break.
This module takes only the comparable tokens as input.
"""
from bisect import bisect_left
from collections import defaultdict
from itertools import combinations, product
from random import Random


def quotas(keys):
    k = len(keys) - 8
    if k < 1:
        raise ValueError("Empty spine")
    return 3, (4*k+4)//5, 3


def triplets(side):
    return tuple(combinations(side, 3))


def after(positions, token, lo, absent):
    """First position >= lo, or absent."""
    rows = positions.get(token, ())
    i = bisect_left(rows, lo)
    return rows[i] if i < len(rows) else absent


def before(positions, token, hi):
    """Last position < hi, or -1."""
    rows = positions.get(token, ())
    i = bisect_left(rows, hi)
    return rows[i-1] if i else -1


def positions_of(source):
    positions = defaultdict(list)
    for idx, word in enumerate(source):
        positions[word].append(idx)
    return positions


def presence(keys, positions, width=None):
    """Return a half-open witness interval, or None. Slots indexed from zero.

    Every feasible witness can discard any above-quota words. For each last
    slot of each left triplet the latest preceding pair can only *decrease*
    width. For each number of matches to any processed prefix of the middle,
    the earliest possible finish is enough, as any continuation available
    later remains feasible from there. This is independent of left width.
    Traversing possible counts backwards prevents duplicate use of words.
    Appending the earliest right triplet is the same greedy argument.
    """
    if width is None:
        width = 5 * len(keys) // 4
    _, m, _ = quotas(keys)
    starts = {}
    for u, v, w in triplets(keys[:4]):
        for last in positions.get(w, ()):
            mid = before(positions, v, last)
            if mid < 1:
                continue
            first = before(positions, u, mid)
            if first >= 0 and last + m + 3 < first + width:
                starts[last] = max(first, starts.get(last, -1))
    middle = keys[4:-4]
    right = triplets(keys[-4:])
    for last, first in sorted(starts.items()):
        limit = first + width
        ends = [last] + [limit]*m
        for j, word in enumerate(middle, 1):
            for n in range(min(j,m), max(0,m-(len(middle)-j))-1, -1):
                if n == 0 or ends[n-1] >= limit:
                    continue
                e = after(positions, word, ends[n-1]+1, limit)
                if e < ends[n]:
                    ends[n] = e
        a = ends[m]
        if a >= limit-3:
            continue
        for tail in right:
            j = a
            for word in tail:
                j = after(positions, word, j+1, limit)
                if j >= limit:
                    break
            if j < limit:
                return first, j+1
    return None


def slow(keys, source, width=None):
    """Literal enumeration of retained subsequences, for short fixtures."""
    if width is None:
        width = 5 * len(keys) // 4
    _, m, _ = quotas(keys)
    for left, centre, right in product(triplets(keys[:4]),
            combinations(keys[4:-4], m), triplets(keys[-4:])):
        for i, t in enumerate(source):
            if t != left[0]:
                continue
            p = iter(source[i+1:i+width])
            if all(word in p for word in left[1:]+centre+right):
                return True
    return False


def fixtures(seed=20261222, n=500):
    r = Random(seed)
    for k in (6, 7, 9, 10, 12, 17, 24, 75):
        ks = tuple(range(k+8))
        m = quotas(ks)[1]
        cap = 5*len(ks)//4
        short = ks[1:4]+ks[4:4+m]+ks[-3:]
        sep = (-1,)*(cap-len(short))
        yield ks, short[:2]+sep+short[2:], True
        yield ks, short[:2]+sep+(-1,)+short[2:], False
        yield ks, ks[:2]+ks[4:], False
        yield ks, ks[2:], False
        yield ks, ks[:-2], False
        yield ks, ks[:4]+ks[4:4+m-1]+ks[-4:], False
        yield ks, ks[:4]+ks[4:4+m]+ks[-4:], True
        yield ks, (1,)*(len(ks)-1), False
        yield (1,)*len(ks), (1,)*(m+5), False
        yield (1,)*len(ks), (1,)*(m+6), True
    for i in range(n):
        k = r.choice((6,7,8,9,10))
        abc = r.choice((2,3,4,30))
        word = lambda:r.randrange(abc)
        ks = tuple(word() for _ in range(k+8))
        seq = [word() for _ in range(r.randint(0,8))]
        for w in ks:
            if r.random() < .8:
                seq.append(w)
            if r.random() < .28:
                seq.append(word())
        seq.extend(word() for _ in range(r.randint(0,8)))
        seq = tuple(seq)
        yield ks, seq, slow(ks, seq)


def check():
    n = hits = 0
    for keys, source, expected in fixtures():
        found = presence(keys, positions_of(source))
        if (found is not None) != expected:
            raise AssertionError((keys,source,found,expected))
        n += 1
        if found is not None:
            hits += 1
            a, b = found
            assert 0 <= a < b <= len(source) and b-a <= len(keys)*5//4
            if len(keys)<21:
                assert slow(keys,source[a:b])
    print("Independent ordered membership", hits, "positive and", n-hits,
          "negative fixtures passed")


def comparison(implementation,n=500):
    """Both direct decision and indexed lookup compared with exact cases.

    Dummy IDs begin at one, so zero can be a boundary. A second line
    has a gap between otherwise perfectly matching blocks. Missing terms
    occur in the query only, represented by None.
    """
    from array import array
    from types import SimpleNamespace
    score = 0
    for keys, source, expected in fixtures(n=n):
        keys = tuple(3+i for i in keys)
        source = tuple(3+i for i in source)
        found = implementation.has(source,keys[:4],keys[4:-4],keys[-4:])
        assert bool(found)==expected, (keys,source,found,expected)
        if found:
            a,b = found
            assert b-a <= 5*len(keys)//4 and presence(keys,positions_of(source[a:b]))
        pool = source+(0,)+keys[:4]+(0,)+keys[-4:]+(0,)+keys+(0,)
        where = [0]*(len(source)+1)+[1]*10+[2]*(len(keys)+1)
        data = SimpleNamespace(ids=array("I",pool),rec_at=array("H",where),names=range(max(pool)+1))
        lookup = implementation.Finder(data)
        for drop in ((),(0,4,len(keys)-1),(0,2)):
            query = tuple(None if j in drop else x for j,x in enumerate(keys))
            answer = lookup.holders(query,len(keys)-8)
            targets = {j for j,line in ((0,source),(2,keys))
                       if presence(query,positions_of(line))}
            if set(answer)!=targets:
                raise AssertionError((query,source,answer,targets))
            for a,b in answer.values():
                assert 0 not in pool[a:b+1]
                assert presence(query,positions_of(pool[a:b+1]))
            score += 1
    print("Production and independent lookup agreed for",score,"queries")


if __name__ == "__main__":
    check()

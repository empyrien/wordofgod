"""Whole-number statistics and repeatable draws. Python 3.9, standard library only.

Every share is a whole number of ONE-ths, so that all versions of Python write the same files.
Draws use random.random() alone, whose series for a whole-number seed does not change between versions.
"""
from hashlib import sha256
from math import comb
import random

ONE = 10 ** 12
SEED = 20261223            # fixed by the plan
ALPHA = ONE // 100         # p <= .01
READING_ALPHA = ONE // 20  # p <= .05, for the readers
BITS = 1 << 52


def digest(*parts):
    """SHA-256 of a named choice, used wherever the plan says 'by hash'."""
    return sha256("/".join(("opus-fifth",) + tuple(str(p) for p in parts)).encode("utf-8")).hexdigest()


class Draw:
    """A stream of draws. Without a name it is the plan's seed itself."""

    def __init__(self, *name):
        seed = int(digest(SEED, *name)[:16], 16) if name else SEED
        self.random = random.Random(seed).random

    def below(self, n):
        return int(self.random() * n)

    def shuffle(self, items):
        for i in range(len(items) - 1, 0, -1):
            j = int(self.random() * (i + 1))
            items[i], items[j] = items[j], items[i]
        return items


def share(part, whole):
    return part * ONE // whole


def show(value, places=4):
    """A whole number of ONE-ths as a decimal, rounded half away from zero."""
    if value is None:
        return ""
    unit = ONE // 10 ** places
    n = (abs(value) + unit // 2) // unit
    text = str(n).rjust(places + 1, "0")
    return ("-" if value < 0 and n else "") + text[:-places] + "." + text[-places:]


def p_of(hits, draws):
    """hits and draws already include the observed order. Rounded up, so never too small."""
    return -(-hits * ONE // draws)


# Test 1: each work's two numbers trade places

def swap_test(differences, draws, draw):
    """How often is the sum at least as large if every work's two numbers trade places at random?

    A swap turns the sign of a work's difference. The new sum reaches the old one exactly when
    the turned differences add up to zero or less. Ties count against the theory.
    """
    size = 13 if draws > 5000 else 4
    tables = []
    for lo in range(0, len(differences), size):
        part = differences[lo:lo + size]
        sums = [0]
        for d in part:
            sums += [s + d for s in sums]
        tables.append(sums * (1 << (size - len(part))))
    per = 52 // size
    rows = [tables[i:i + per] for i in range(0, len(tables), per)]
    mask, hits, rnd = (1 << size) - 1, 0, draw.random
    for _ in range(draws):
        turned = 0
        for row in rows:
            bits = int(rnd() * BITS)
            for table in row:
                turned += table[bits & mask]
                bits >>= size
        hits += turned <= 0
    return hits + 1, draws + 1


def habit(difference, plain, n):
    """The registered habit: the difference divided by one minus the plain share."""
    room = n * ONE - plain
    if room <= 0:
        return 0
    return difference * ONE // room


def picks(groups):
    """Groups of rows that are drawn again separately, one group for each author."""
    return [g for g in groups if g]


def habit_limits(groups, draws, draw):
    """Percentile limits of the habit. Whole works are drawn again within each author."""
    groups, rnd, out = picks(groups), draw.random, []
    n = sum(map(len, groups))
    for _ in range(draws):
        d = q = 0
        for g in groups:
            m = len(g)
            for _ in range(m):
                a, b = g[int(rnd() * m)]
                d += a
                q += b
        out.append(habit(d, q, n))
    return ends(out)


def ends(values):
    """The 2.5th and 97.5th percentiles."""
    values.sort()
    n = len(values) + 1
    return values[max(0, n * 25 // 1000 - 1)], values[min(len(values) - 1, -(-n * 975 // 1000) - 1)]


# Test 2: the kinds are dealt out again among the works of one author

def gap(works):
    """Mean of the explained votes less mean of the cited votes."""
    e = [w[1] for w in works if w[1] is not None]
    c = [w[2] for w in works if w[2] is not None]
    if not e or not c:
        return None
    return (sum(e) * len(c) - sum(c) * len(e)) // (len(e) * len(c))


def deal_test(works, draws, draw):
    """works: (author, explained vote or None, cited vote or None).

    A work that has both kinds keeps one vote for each, so its two votes swap or stay. The other works
    of an author share out their kinds, and the number of each kind stays. All counts are then fixed, and
    the difference of the means grows with the sum of the explained votes, which is what is compared.
    """
    both = [e - c for _, e, c in works if e is not None and c is not None]
    single, start = [], 0
    for author in sorted({w[0] for w in works}):
        e = [w[1] for w in works if w[0] == author and w[1] is not None and w[2] is None]
        c = [w[2] for w in works if w[0] == author and w[2] is not None and w[1] is None]
        if e and c:
            total = sum(e) + sum(c)
            few = min(len(e), len(c))
            single.append((sorted(e + c), few, len(e) <= len(c), total, sum(e)))
    hits, rnd = 0, draw.random
    for _ in range(draws):
        gain = start
        for d in both:
            if rnd() < 0.5:
                gain -= d
        for values, few, direct, total, seen in single:
            m, s = len(values), 0
            for i in range(few):
                j = i + int(rnd() * (m - i))
                values[i], values[j] = values[j], values[i]
                s += values[i]
            gain += (s if direct else total - s) - seen
        hits += gain >= 0
    return hits + 1, draws + 1


def gap_limits(works, draws, draw):
    """Percentile limits of the difference. Whole works, with all their votes, are drawn again by author."""
    groups = [[w for w in works if w[0] == a] for a in sorted({w[0] for w in works})]
    rnd, out = draw.random, []
    for _ in range(draws):
        es = en = cs = cn = 0
        for g in groups:
            m = len(g)
            for _ in range(m):
                _, e, c = g[int(rnd() * m)]
                if e is not None:
                    es += e
                    en += 1
                if c is not None:
                    cs += c
                    cn += 1
        if en and cn:
            out.append((es * cn - cs * en) // (en * cn))
    return ends(out) if out else (None, None)


def holm(first, second):
    """Holm's step for tests 1 and 2 at .01. A test without a p-value counts as p = 1."""
    p = [ONE if x is None else x for x in (first, second)]
    low = 0 if p[0] <= p[1] else 1
    adjusted = [0, 0]
    adjusted[low] = min(ONE, 2 * p[low])
    adjusted[1 - low] = min(ONE, max(adjusted[low], p[1 - low]))
    return adjusted


# Test 3 and the readers

def fisher(a, n1, b, n2):
    """One-sided exact test: a of n1 against b of n2, a or more. Rounded up."""
    k = a + b
    top = sum(comb(n1, x) * comb(n2, k - x) for x in range(a, min(n1, k) + 1) if k - x <= n2)
    return -(-top * ONE // comb(n1 + n2, k))


HUGE = 10 ** 6 * ONE


def ratio(a, n1, b, n2):
    """(a / n1) / (b / n2). Without a single case in the second group it has no upper bound."""
    if not n1 or not n2:
        return None
    if not b:
        return HUGE if a else None
    return a * n2 * ONE // (n1 * b)


def ratio_limits(sets, draws, draw):
    """sets: (work, work, is explanation, is in step).

    Two sets that share a work are not independent. Works are therefore drawn again, and a set counts as
    often as both of its works were drawn together (the product of the two counts).
    """
    names = sorted({w for s in sets for w in s[:2]})
    at = {w: i for i, w in enumerate(names)}
    rows = [(at[a], at[b], 0 if e else 2, 1 if s else 0) for a, b, e, s in sets]
    n, rnd, out = len(names), draw.random, []
    for _ in range(draws):
        count = [0] * n
        for _ in range(n):
            count[int(rnd() * n)] += 1
        total = [0, 0, 0, 0]
        for a, b, kind, step in rows:
            w = count[a] * count[b]
            if w:
                total[kind] += w
                if step:
                    total[kind + 1] += w
        r = ratio(total[1], total[0], total[3], total[2])
        out.append(HUGE if r is None else r)
    return ends(out) if out else (None, None)

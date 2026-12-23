"""Whole-number statistics and repeatable draws. Python 3.9, standard library only.

Every share is a whole number of ONE-ths, so that all versions of Python write the same files.
Draws use random.random() alone, whose series for a whole-number seed does not change between versions.

Shares are rounded down, so a work's vote can be too small by less than three units of 1/ONE. Two votes that are
equal can then differ by a few units. Sums that differ by no more than TIE units for each work count as equal,
and equal sums count against the theory.
"""
from fractions import Fraction
from hashlib import sha256
from math import comb, factorial, floor
import random

ONE = 10 ** 12
SEED = 20261223            # fixed by the plan
ALPHA = ONE // 100         # p <= .01
READING_ALPHA = ONE // 20  # p <= .05, for the readers
BITS = 1 << 52
TIE = 4                    # units of 1/ONE for each work
HUGE = 10 ** 6 * ONE       # stands for "no upper bound"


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


def ends(values, lowest=-HUGE):
    """(2.5th, 97.5th, 95th percentile). A draw without a value, None, counts as the worst case at either end."""
    n = len(values) + 1
    low = sorted(lowest if v is None else v for v in values)
    high = sorted(HUGE if v is None else v for v in values)
    return (low[max(0, n * 25 // 1000 - 1)], high[min(len(high) - 1, -(-n * 975 // 1000) - 1)],
            high[min(len(high) - 1, -(-n * 950 // 1000) - 1)])


# Test 1: each work's two numbers trade places

def swap_test(differences, draws, draw):
    """How often is the sum at least as large if every work's two numbers trade places at random?

    A swap turns the sign of a work's difference. The new sum reaches the old one exactly when
    the turned differences add up to zero or less. Ties count against the theory.
    """
    size, limit = 13 if draws > 5000 else 4, TIE * len(differences)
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
        hits += turned <= limit
    return hits + 1, draws + 1


def habit(difference, plain, n):
    """The registered habit: the difference divided by one minus the plain share. None if nothing is left to gain."""
    room = n * ONE - plain
    return difference * ONE // room if room > 0 else None


def habit_limits(groups, draws, draw):
    """Limits of the habit. Whole works are drawn again within each author (one group for each)."""
    groups, rnd, out = [g for g in groups if g], draw.random, []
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


# Test 2: the kinds are dealt out again among the works of one author

def gap(works):
    """The plan's own measure: mean of all explained votes less mean of all cited votes. works: (author, e, c)."""
    e = [w[1] for w in works if w[1] is not None]
    c = [w[2] for w in works if w[2] is not None]
    if not e or not c:
        return None
    return (sum(e) * len(c) - sum(c) * len(e)) // (len(e) * len(c))


def strata(works):
    """author -> (works with both kinds, sum of their differences, explained only, cited only, sum, sum)."""
    out = {}
    for author in sorted({w[0] for w in works}):
        mine = [w[1:] for w in works if w[0] == author]
        both = [e - c for e, c in mine if e is not None and c is not None]
        e = [x for x, c in mine if c is None and x is not None]
        c = [x for e_, x in mine if e_ is None and x is not None]
        out[author] = (len(both), sum(both), len(e), len(c), sum(e), sum(c))
    return out


def dealt(rows):
    """The contrast that the deal tests, from rows of strata().

    It is the sum of the explained votes less what the deal gives on average, for each vote that can change its
    kind. A work with both kinds is compared with itself, the others with works of the same author. An author
    who has one kind only cannot be dealt and adds nothing. If kind adds the same to every vote, this is that
    amount, whatever the authors score and however the kinds are spread.
    """
    top = bottom = Fraction(0)
    for both, difference, e, c, sum_e, sum_c in rows:
        top += Fraction(difference, 2)
        bottom += Fraction(both, 2)
        if e and c:
            top += Fraction(c * sum_e - e * sum_c, e + c)
            bottom += Fraction(e * c, e + c)
    return floor(top / bottom) if bottom else None


def contrast(works):
    return dealt(strata(works).values())


def deal_test(works, draws, draw):
    """works: (author, explained vote or None, cited vote or None).

    A work that has both kinds keeps one vote for each, so its two votes swap or stay. The other works
    of an author share out their kinds, and the number of each kind stays. All counts are then fixed, and
    both gap() and contrast() grow with the sum of the explained votes, which is what is compared.
    """
    both = [e - c for _, e, c in works if e is not None and c is not None]
    single, limit = [], -TIE * len(works)
    for author in sorted({w[0] for w in works}):
        e = [w[1] for w in works if w[0] == author and w[1] is not None and w[2] is None]
        c = [w[2] for w in works if w[0] == author and w[2] is not None and w[1] is None]
        if e and c:
            total = sum(e) + sum(c)
            single.append((sorted(e + c), min(len(e), len(c)), len(e) <= len(c), total, sum(e)))
    hits, rnd = 0, draw.random
    for _ in range(draws):
        gain = 0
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
        hits += gain >= limit
    return hits + 1, draws + 1


def deal_limits(works, draws, draw):
    """(limits of gap(), limits of contrast()). Whole works, with all their votes, are drawn again by author.

    A draw that lacks one of the kinds has no value and counts as the worst case at either end.
    """
    groups = [[w[1:] for w in works if w[0] == a] for a in sorted({w[0] for w in works})]
    rnd, pooled, exchanged = draw.random, [], []
    for _ in range(draws):
        es = en = cs = cn = 0
        rows = []
        for g in groups:
            m = len(g)
            both = difference = e_n = c_n = e_s = c_s = 0
            for _ in range(m):
                e, c = g[int(rnd() * m)]
                if c is None:
                    e_n += 1
                    e_s += e
                elif e is None:
                    c_n += 1
                    c_s += c
                else:
                    both += 1
                    difference += e - c
                    es += e
                    cs += c
            en += both + e_n
            cn += both + c_n
            es += e_s
            cs += c_s
            rows.append((both, difference, e_n, c_n, e_s, c_s))
        pooled.append((es * cn - cs * en) // (en * cn) if en and cn else None)
        exchanged.append(dealt(rows))
    return ends(pooled), ends(exchanged)


def holm(first, second):
    """Holm's step for tests 1 and 2 at .01. A test without a p-value, or whose checks failed, counts as p = 1."""
    p = [ONE if x is None else x for x in (first, second)]
    low = 0 if p[0] <= p[1] else 1
    adjusted = [0, 0]
    adjusted[low] = min(ONE, 2 * p[low])
    adjusted[1 - low] = min(ONE, max(adjusted[low], p[1 - low]))
    return adjusted


# Test 3 and the readers

def fisher(a, n1, b, n2):
    """One-sided exact test: a of n1 against b of n2, a or more. Rounded up, so the smallest is one unit, not 0."""
    k = a + b
    top = sum(comb(n1, x) * comb(n2, k - x) for x in range(a, min(n1, k) + 1) if k - x <= n2)
    return -(-top * ONE // comb(n1 + n2, k))


def ratio(a, n1, b, n2):
    """(a / n1) / (b / n2). None if it cannot be formed, HUGE if only the second group has no case."""
    if not n1 or not n2 or not a and not b:
        return None
    if not b:
        return HUGE
    return a * n2 * ONE // (n1 * b)


def ratio_limits(sets, draws, draw):
    """sets: (work, work, is explanation, is in step). Returns ends() of the ratio.

    Two sets that share a work are not independent. Works are therefore drawn again, and a set counts as
    often as both of its works were drawn together (the product of the two counts). For sets that share
    nothing this makes the limits wider than needed, up to 1.7 times. A draw without a ratio counts as 0 at the
    lower end and as unbounded at the upper.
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
        out.append(ratio(total[1], total[0], total[3], total[2]))
    return ends(out, 0)


def size_ratio(table):
    """The ratio with sets compared only with sets of the same size (Mantel-Haenszel).

    table: size -> (in step, sets) of the first kind and of the second. None if no size has both kinds or
    nothing is in step.
    """
    top = bottom = Fraction(0)
    for (a, n1), (b, n2) in table.values():
        if n1 and n2:
            top += Fraction(a * n2, n1 + n2)
            bottom += Fraction(b * n1, n1 + n2)
    if not bottom:
        return HUGE if top else None
    return floor(top / bottom * ONE)


def by_chance(sizes):
    """How many sets of these sizes would be in step if their order were random: one in 120, 720, 5,040, 40,320."""
    return floor(sum(Fraction(n, factorial(size)) for size, n in sizes.items()) * ONE)


def groups(sets):
    """Sets linked through a common work, directly or by other sets: [(number of sets, how many are in step)]."""
    parent = {}

    def root(w):
        while parent.setdefault(w, w) != w:
            parent[w] = parent[parent[w]]
            w = parent[w]
        return w

    for a, b, _ in sets:
        x, y = sorted((root(a), root(b)))
        parent[y] = x
    out = {}
    for a, _, step in sets:
        held = out.setdefault(root(a), [0, 0])
        held[0] += 1
        held[1] += bool(step)
    return sorted(tuple(x) for x in out.values())

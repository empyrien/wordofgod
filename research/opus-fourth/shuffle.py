"""Shuffle the orders of free pairs among their own places, count what is in step, plant habits.

An edge is (a, b, s): two places and the way their members sort. s is 0 if the members that
come first in the alphabet belong together, 1 if they cross. The edge is in step when the
first members as written belong together, that is when order(a) ^ order(b) == s.
"""

from array import array
from bisect import bisect_left
from collections import defaultdict
from hashlib import sha256
import math
from random import Random
import sys

SEED = 20261223
ROUNDS = 9999
SWEEPS = 10
DIGITS = bytes.maketrans(b"\0\1", b"01")


def generator(*label):
    """A random source fixed by the seed and a label, alike on every machine."""
    text = "/".join(map(str, (SEED, *label)))
    return Random(int(sha256(text.encode()).hexdigest(), 16))


def draws(rng, n):
    """n random numbers of 32 bits."""
    out = array("I")
    if n:
        out.frombytes(rng.getrandbits(32 * n).to_bytes(4 * n, "little"))
        if sys.byteorder == "big":
            out.byteswap()
    return out


def arrange(n, ones, rounds, rng):
    """n rows of bits. In every round exactly this many rows, drawn at random, hold a one."""
    few = min(ones, n - ones)
    rows = [bytearray(rounds) for _ in range(n)]
    order, numbers, t = list(range(n)), draws(rng, few * rounds), 0
    for r in range(rounds):
        for j in range(few):
            k = j + (numbers[t] * (n - j) >> 32)
            t += 1
            order[j], order[k] = order[k], order[j]
            rows[order[j]][r] = 1
    bits = [int(row.translate(DIGITS), 2) for row in rows]
    return bits if few == ones else [b ^ ((1 << rounds) - 1) for b in bits]


def tally(rows, rounds):
    """Add rows of bits, column by column. One count for every round."""
    planes = []
    for row in rows:
        i = 0
        while row:
            if i == len(planes):
                planes.append(0)
            planes[i], row = planes[i] ^ row, planes[i] & row
            i += 1
    out = [0] * rounds
    for i, plane in enumerate(planes):
        worth = 1 << i
        out = [c + worth if d == "1" else c for c, d in zip(out, bin(plane)[2:].zfill(rounds))]
    return out


def upper(seen, totals):
    """Share of the shuffles that reach what was seen, ties counted against."""
    return (1 + sum(t >= seen for t in totals)) / (1 + len(totals))


def lower(seen, totals):
    return (1 + sum(t <= seen for t in totals)) / (1 + len(totals))


def least(totals, level):
    """The smallest count that upper() would put at the level or below."""
    room = int(level * (1 + len(totals)) + 1e-9) - 1  # shuffles that may reach it
    ranked = sorted(totals, reverse=True)
    return ranked[room] + 1 if 0 <= room < len(ranked) else None


def spread(parts, keys):
    """Standard error of a sum whose parts may depend on each other if they share a key."""
    sharing = defaultdict(list)
    for i, ks in enumerate(keys):
        for k in ks:
            sharing[k].append(i)
    total = []
    for i, ks in enumerate(keys):
        near = set().union(*(sharing[k] for k in ks))
        total.append(parts[i] * math.fsum(parts[j] for j in near))
    return math.sqrt(max(0.0, math.fsum(total)))


class Shuffles:
    """The orders of the places in use, in 9,999 rounds that keep each pair's own two counts."""

    def __init__(self, places, used, free, title, by_form=False, rounds=ROUNDS):
        self.places, self.rounds, self.full = places, rounds, (1 << rounds) - 1
        self.rows, self.chance, self.pools = {}, {}, []
        groups = defaultdict(list)
        for n in sorted(used):
            p = places[n]
            self.rows[n] = self.full if p.order else 0
            self.chance[n] = float(p.order)
            if p.type in free:
                label = title(p.type), p.author, p.language, p.tag, p.form.hex() if by_form else ""
                groups[label].append(n)
        for label, pool in sorted(groups.items()):
            ones = sum(places[n].order for n in pool)
            if 0 < ones < len(pool):
                self.pools.append(pool)
                rows = arrange(len(pool), ones, rounds, generator("shuffle", *label))
                for n, row in zip(pool, rows):
                    self.rows[n], self.chance[n] = row, ones / len(pool)

    def moves(self, edge):
        """Can the shuffle turn either pair? If not, nothing can be learned from the edge."""
        return any(0 < self.chance[n] < 1 for n in edge[:2])

    def seen(self, edge):
        a, b, s = edge
        return int(self.places[a].order ^ self.places[b].order == s)

    def hope(self, edge):
        """The exact share of the shuffles in which the edge is in step."""
        a, b, s = edge
        p, q = self.chance[a], self.chance[b]
        apart = p * (1 - q) + q * (1 - p)
        return apart if s else 1 - apart

    def custom(self, edge):
        """1 if each pair's usual order would put the edge in step, -1 if out of step, 0 if none is usual."""
        a, b, s = edge
        p, q = self.chance[a], self.chance[b]
        if p == 0.5 or q == 0.5:
            return 0
        return 1 if (p > 0.5) ^ (q > 0.5) == s else -1

    def totals(self, edges):
        """In every round, the number of these edges that are in step."""
        rows = []
        for a, b, s in edges:
            row = self.rows[a] ^ self.rows[b]
            rows.append(row if s else row ^ self.full)
        return tally(rows, self.rounds)

    def compare(self, edges, keys=None):
        """What was written against the shuffles, over a fixed list of edges."""
        n = len(edges)
        if not n:
            return {"n": 0}
        parts = [self.seen(e) - self.hope(e) for e in edges]
        seen, totals = sum(map(self.seen, edges)), self.totals(edges)
        out = {
            "n": n, "in_step": seen, "expected": round(math.fsum(map(self.hope, edges)), 3),
            "gain": math.fsum(parts) / n, "p": upper(seen, totals), "p_out_of_step": lower(seen, totals),
        }
        if keys:
            error = spread(parts, keys) / n
            out["interval"] = [out["gain"] - 1.96 * error, out["gain"] + 1.96 * error]
        return out


class Weighed:
    """Lists of edges, each with a weight, against the same shuffles.

    Lists hold numbers into edges, and flags say for every edge whether it is in step. So the
    same check can be put to the written orders and to planted ones.
    """

    def __init__(self, shuffles, edges, lists, weights):
        self.lists, self.weights = lists, weights
        self.hopes = [[shuffles.hope(edges[i]) for i in some] for some in lists]
        parts = [shuffles.totals([edges[i] for i in some]) for some in lists]
        self.totals = sorted(sum(w * t for w, t in zip(weights, row)) for row in zip(*parts))

    def p(self, flags):
        seen = sum(w * sum(flags[i] for i in some) for w, some in zip(self.weights, self.lists))
        return (1 + len(self.totals) - bisect_left(self.totals, seen)) / (1 + len(self.totals))

    def told(self, flags):
        gains = [
            (sum(flags[i] for i in some) - math.fsum(hopes)) / len(some) if some else 0.0
            for some, hopes in zip(self.lists, self.hopes)
        ]
        return {"n": list(map(len, self.lists)), "gains": gains, "p": self.p(flags)}


def balanced(shuffles, edges):
    """Equal weight where custom itself is in step and where it is not.

    If some passages keep to custom more than others, neighbours follow custom together. That
    alone puts them in step wherever custom is in step, and out of step wherever it is not.
    """
    sides = [[i for i, e in enumerate(edges) if shuffles.custom(e) == side] for side in (1, -1)]
    return Weighed(shuffles, edges, sides, [len(sides[1]), len(sides[0])])


def trim(edges, parts, types, drop=20):
    """The gain without the pairs that add most to it."""
    adds = defaultdict(list)
    for e, d in zip(edges, parts):
        for n in e[:2]:
            adds[types[n]].append(d)
    worth = sorted(((math.fsum(d), t) for t, d in adds.items()), key=lambda x: (-x[0], x[1]))
    gone = {t for _, t in worth[:drop]}
    left = [d for e, d in zip(edges, parts) if types[e[0]] not in gone and types[e[1]] not in gone]
    return math.fsum(left) / len(left) if left else 0.0


class Planter:
    """Set a share of the choices for the neighbours' sake without changing any pair's counts.

    A round of the shuffle is taken as it is. Then two places of one pair, in one pool, are
    offered each other's orders again and again (Metropolis). With beta = ln((1+h)/(1-h)) a
    lone pair with even counts ends in step (1+h)/2 of the time: a share h by choice and the
    rest by lot. What the pairs' true sorting is, the counts tell only with the accuracy given.
    Along a passage each true sorting is drawn given the earlier ones, so that three pairs that
    are all neighbours never ask for the impossible. Silent edges draw no habit. A trial only
    tells whether they are in step too.
    """

    def __init__(self, shuffles, edges, where, silent=()):
        self.shuffles = shuffles
        ends = [*edges, *silent]
        nodes = sorted({n for e in ends for n in e[:2]}, key=lambda n: (where[n], n))
        number = {n: i for i, n in enumerate(nodes)}
        self.nodes, self.ends = nodes, [(number[a], number[b], s) for a, b, s in ends]
        self.near = [[] for _ in nodes]
        self.earlier = [[] for _ in nodes]
        for a, b, s in self.ends[: len(edges)]:
            self.near[a].append(b), self.near[b].append(a)
            self.earlier[max(a, b)].append((min(a, b), s))
        self.pools = [[number[n] for n in pool if n in number] for pool in shuffles.pools]

    def trial(self, habit, accuracy, rng, start):
        """Return, for every edge, whether the counts would call it in step."""
        truth = [0] * len(self.nodes)
        for n, before in enumerate(self.earlier):
            one = zero = 1.0
            for m, s in before:
                if truth[m] ^ s:
                    one, zero = one * accuracy, zero * (1 - accuracy)
                else:
                    one, zero = one * (1 - accuracy), zero * accuracy
            truth[n] = int(bool(before) and rng.random() * (one + zero) < one)
        shift = self.shuffles.rounds - 1 - start
        order = [self.shuffles.rows[n] >> shift & 1 for n in self.nodes]
        near = self.near

        def pull(n):
            """Edges gained less edges lost, in truth, if this pair were turned."""
            wish = order[n] ^ truth[n]
            return sum(1 if wish ^ order[m] ^ truth[m] else -1 for m in near[n])

        ease = [((1 - habit) / (1 + habit)) ** k for k in range(200)]
        for _ in range(SWEEPS):
            for pool in self.pools:
                size = len(pool)
                for i in pool:
                    j = pool[int(rng.random() * size)]
                    if order[i] != order[j]:
                        change = pull(i) + pull(j)
                        if change >= 0 or rng.random() < ease[min(-change, 199)]:
                            order[i], order[j] = order[j], order[i]
        return [int(order[a] ^ order[b] == s) for a, b, s in self.ends]

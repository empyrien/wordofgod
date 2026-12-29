"""Small independent checks. No private texts or model required."""

import unittest
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from random import Random

from conditional import combination, design, draw, hit_score
from distances import direct, every_score
from edits import expand, key, measure, orbit, pairs
from earlier import segments
from edges import letters, reads
from residue import cuts, positions as residue_positions, sums
from audit_positions import instruction as independent
from extend import control_sets
from lengths import search, summarize
from columns import amount, step, reverse
from variants import openings, revise
from birdsong import decisions
from phase import stats as phase_stats, unique as one_cut
from nineteen import closure
from anchored import selection, swap, endings
from near import nearest
from rearranged import exchange
from seven import variations, route as extend_seven
from witness import locate
from placements import variants as locations
from meaning import CALIBRATE
from fourth import retained
from uncertainty import estimate, event, convolution
from math import gcd
from itertools import accumulate
from switch_fit import apply, constraints, infer, bestscore, calibration, valid, cell, states
from switch_read import moves, forced
from address import edges as new_edges, grades as new_grades, score as new_score
from fold import counterpart, score
from fold_edit import positions, codes
from patterns import small, shortcode
from persian_pairs import route


class TestReadings(unittest.TestCase):
    def test_digits(self):
        for value, want in [(0, 0), (66, 3), (134, 8), (361, 1), (18, 9), (1, 1), (95, 5), (19, 1)]:
            self.assertEqual(small(value), want)
        self.assertEqual(shortcode(9, 7), 97)
        for gap, width in ((0, 5), (10, 5), (2, 1), (2, 8)):
            self.assertEqual(shortcode(gap, width), 0)

    def test_preserve(self):
        answer = ((8, 3), (1, 5), (8, 4))
        self.assertEqual(measure((9, 11, 13, 17, 26, 29)), ("ok", answer))
        self.assertEqual(pairs(key(answer)), answer)
        self.assertEqual(expand(answer), (9, 10, 11, 13, 14, 15, 16, 17, 26, 27, 28, 29))
        self.assertEqual(len(orbit(answer)), 18)
        for o in orbit(answer):
            self.assertEqual(len(expand(o)), 12)
            self.assertEqual(expand(o)[-1], 29)
            self.assertEqual(
                tuple(sorted(x) for x in zip(*o)), tuple(sorted(x) for x in zip(*answer))
            )

    def test_rejections(self):
        for result, idx in [
            ("missing", ()),
            ("gap", (1, 4, 12, 17, 24, 31)),
            ("gap", (2, 6, 17, 23, 31, 34)),
            ("short", (10, 12, 20, 22, 29, 32)),
            ("width", (2, 9, 15, 20, 26, 31)),
            ("end", (3, 7, 10, 14, 19, 25)),
            ("end", (10, 16, 26, 32, 38, 40)),
        ]:
            self.assertEqual(measure(idx)[0], result)

    def test_pair(self):
        lens = [3, 2, 1, 9, 2, 2, 1, 2, 4] + [1] * 60
        pos, gaps = route(lens)
        self.assertEqual(pos[:6], (1, 2, 8, 9, 16, 17))
        self.assertEqual(gaps[:2], (5, 6))
        b, check = route([4] * 100, gaps)
        self.assertEqual((pos, gaps), (b, check))
        self.assertLess(len(route(lens[:19])[0]), 14)

    def test_labels(self):
        for size in (60, 61, 106, 139):
            a, b = positions(size)
            self.assertEqual(a[0], 6)
            self.assertEqual(b[-1], size - 5)
            self.assertEqual(len(a), len(b))
            self.assertEqual(set(a) & set(b), set())
            self.assertTrue(all(i + j == size + 1 for i, j in zip(a, b[::-1])))
            tags = codes("H33", len(a) * 2, 2)
            self.assertEqual(len(set(tags)), 2 * len(a))

    def test_target_weight(self):
        pool = [("a", 1, (2, 3)), ("a", 2, (1, 3)), ("b", 1, (2,))]
        weights, den = combination(pool)
        self.assertEqual(sum(weights.values()), 0)
        self.assertEqual(Fraction(hit_score({1}, weights), den), Fraction(5, 8))
        self.assertEqual(Fraction(hit_score({3}, weights), den), Fraction(-1, 4))

    def test_condition(self):
        sample = [(1, 2), (3, 2), (1, 0), (1, 4)]
        requested = set(product([1, 3], [5], [2, 4]))
        must, jobs, seen = design([(5, sample)], requested)
        self.assertEqual(must, {(1, 5, 2)})
        self.assertEqual(seen, {(1, 5, 2), (3, 5, 2), (1, 5, 4)})
        exact = Counter()
        for perm in permutations([b for a, b in sample]):
            v = frozenset({(a, 5, y) for (a, _), y in zip(sample, perm)} & requested)
            exact[v] += 1
        rng = Random(1)
        observed = Counter(frozenset(draw(must, jobs, rng)) for _ in range(10000))
        self.assertEqual(set(observed), set(exact))
        for events, n in exact.items():
            self.assertAlmostEqual(observed[events] / 10000, n / 24, delta=0.02)

    def test_extension(self):
        initial = ((8, 3), (1, 5), (8, 4))
        added = ((9, 5), (4, 2), (7, 1), (3, 3), (6, 5), (5, 6))
        short = control_sets("unit", initial, added[:3])
        full = control_sets("unit", initial, added)
        for arm, row in full.items():
            self.assertEqual(len(row), 34)
            self.assertEqual(row[:20], short[arm])
            self.assertEqual(len(row), len(set(row)))
            if arm != "prose":
                self.assertEqual(row[:12], expand(initial))
        self.assertNotEqual(full["main"], full["reordered"])
        self.assertEqual(full["main"][-1], full["reordered"][-1])
        self.assertEqual(sorted(full["scrambled"]), list(full["main"]))
        self.assertEqual(full["append"][12], 30)
        self.assertEqual(full["prose"], tuple(range(9, 43)))

    def test_reflection(self):
        self.assertEqual(counterpart((1, 8, 15), 24, "mirror"), (10, 17, 24))
        self.assertEqual(score(24, [((1, 8, 15), (10, 17, 24))]), (0, 3))
        self.assertEqual(score(24, [((1, 8, 15), (1, 8, 15))]), (3, 0))
        self.assertEqual(score(24, [((1, 8, 15), (2, 9, 16))], -1), (3, 0))

    def test_letter_order(self):
        self.assertEqual(letters("الله"), (1, 5))
        self.assertEqual(letters("صمد"), (90, 4))
        self.assertEqual(letters("ل"), (30, 30))
        self.assertEqual(reads((4, 8, 3, 10, 1, 1), 15), (4, 8, 3))
        self.assertEqual(reads((5, 0, 1), 100), (5,))
        self.assertEqual(independent("اللّه"), (3, 4))
        self.assertEqual(independent("صمد"), (8, 3))

    def test_maximal_spans(self):
        self.assertEqual(segments((1, 2, 5, 8, 9)), ((0, 2), (2, 1), (2, 2)))
        self.assertEqual(segments((4, 5, 6)), ((3, 3),))

    def test_unique_cuts(self):
        self.assertEqual(cuts([1] * 19), [])
        # One exact deletion in the center, with an independent spelling of the margins.
        q = [1] * 19
        q[5:7] = [10, 9]
        self.assertEqual(cuts(q), [(5, 7, 19)])
        self.assertEqual(len(cuts([19] * 19)), 45)
        blocks = [(5, 7, 19)] * 3
        self.assertEqual(len(residue_positions(blocks, 0)), 51)
        for shift in (-1, 0, 1):
            pos = residue_positions(blocks, shift)
            self.assertEqual((pos[0], pos[-1]), (1, 57))
            self.assertTrue(all(i + shift not in pos for i in (6, 7, 25, 26, 44, 45)))
        self.assertEqual(sums(q, ((1, 4), (2, 3), (3, 2))), (1, 19, 3))

    def test_five(self):
        spec = ((3, 6), (5, 5), (5, 4), (6, 7), (6, 6))
        bounds = (4, 9, 15, 19, 25, 28, 35, 41, 48, 53)
        self.assertEqual(measure(bounds, True), ("ok", spec))
        self.assertEqual(measure(bounds)[0], "missing")
        self.assertEqual(measure(bounds[:-2] + (51, 53), True)[0], "ok")
        self.assertEqual(measure(bounds[:-2] + (43, 45), True)[0], "end")
        self.assertEqual(measure((9, 11, 20, 22, 31, 33, 42, 44, 53, 55), True)[0], "short")
        answer = bytes([36, 55, 54, 67, 66])
        data = [
            ("p", "f", j, offset, s, s)
            for j, offset, s in [(1, 0, [36, 55]), (2, 2, [54, 67, 66, 0]), (3, 6, answer)]
        ]
        totals, hist, sites = search(data, {answer: key(spec)})
        self.assertEqual(sites, [(key(spec), "p", "f", 3, 1, 7)])
        self.assertEqual(totals[3], 5)
        self.assertEqual(hist[2][answer[:2]], 2)
        self.assertEqual(hist[2][answer[1:3]], 1)
        self.assertNotIn(bytes([66, 0]), hist[2])
        rows = list(summarize(spec, spec[::-1], hist))
        self.assertEqual(rows[-1][1:3], [1, 0])
        self.assertEqual(rows[-1][3:], [1799, 0, 1799, 0])

    def test_new_edges(self):
        start = ((1, 2), (1, 2), (3, 2))
        extra = ((2, 1), (2, 1), (2, 3))
        self.assertEqual(new_edges(start + extra), (6, 7, 8))
        dest = tuple(range(1, 50))
        r = expand(start + extra)
        self.assertEqual(new_score(r, (6, 7, 8), ({r[5:7]}, {r[5:8]})), 3)
        two = set(zip(r, r[1:]))
        three = set(zip(r, r[1:], r[2:]))
        a, b = new_grades(dest, start, extra, (two, three))
        self.assertEqual(a[0], 9)
        self.assertEqual(a[2], a[0])
        self.assertGreater(a[0], a[5])
        self.assertLess(b[0], a[0])

    def test_middle(self):
        self.assertEqual((amount("الله"), amount("صمد"), amount("واحد")), (12, 17, 19))
        self.assertEqual(amount("ھ"), 0)
        self.assertEqual(step(0), (0, 0))
        self.assertEqual(step(9), (9, 1))
        self.assertEqual(step(10), (1, 2))
        self.assertEqual(step(17), (8, 2))
        self.assertEqual(step(19), (1, 3))
        for i in range(1, 1001):
            self.assertEqual(reverse([step(i)]), (i,))
        for s in ["الله", "صمد", "واحد", "كلشيء"]:
            self.assertEqual(step(amount(s))[0], independent(s)[0])
            self.assertLessEqual(step(amount(s))[1], len(s))

    def test_changes(self):
        text = "ايهٴ و من و و".split()
        self.assertEqual(
            revise(text, [17, 6, 90, 6, 6], True, True),
            ([0, 1, 3, 4], [1, 3, 4, 5], [16, 96, 6, 6]),
        )
        self.assertEqual(revise(["و", "و", "من"], [6, 6, 90], False, True), ([0], [3], [102]))
        rng = Random(19)
        for _ in range(200):
            vals = [rng.randint(1, 990) for i in range(19)]
            self.assertEqual(sorted(openings(vals)), cuts(vals))

    def test_state_switch(self):
        r = tuple(states((19, 1, 1, 17, 19, 1, 2, 10, -1)))
        self.assertEqual(r, (0, 1, 2, 0, 0, 1, 3, 13))
        # Omit through zero, leave at two.
        route = ((1, 2),)
        req = infer(r, route)
        self.assertTrue(valid(req))
        self.assertEqual(req, (cell(0, 0) | cell(2, 1), cell(1, 1)))
        self.assertEqual(moves(r, req[0]), route)
        self.assertEqual(forced(r, route, req, 3), (5, 1, 1, 1))
        impossible = infer((0, 1, 2, 0, 0, 1, 3, 13), ((1, 2), (2, 1)))
        self.assertFalse(valid(impossible))
        self.assertEqual(bestscore([("a", req), ("b", req), ("b", req), ("c", impossible)]), 2)
        self.assertEqual(calibration(r)[:4], [8, 6, 32, 2])

    def test_invert(self):
        rng = Random(803)
        for n in (8, 38, 60):
            for i in range(50):
                residues = tuple(rng.randrange(19) for _ in range(n))
                flip = rng.randrange(2**38)
                steps = tuple(apply(residues, flip))
                on, off = constraints(residues, tuple(t[0] for t in steps), steps[-1][1])
                self.assertEqual(on & off, 0)
                self.assertEqual(tuple(apply(residues, on)), steps)
                self.assertEqual(tuple(apply(residues, ((1 << 38) - 1) ^ off)), steps)

    def test_closed_unit(self):
        self.assertEqual(phase_stats(1463, 836, 1672, 1881), [209, 1, 1, 1, 1])
        self.assertEqual(phase_stats(1463, 836, 1672, 1872), [209, 0, 0, 0, 0])
        self.assertEqual(closure(1463, 836), 1672)
        self.assertEqual(closure(1254, 2299), 418)
        self.assertEqual(len(retained(range(4))), 65)
        self.assertEqual(len(retained(range(3))), 68)
        rng = Random(64)
        for i in range(500):
            vals = [rng.randint(1, 2300) for _ in range(24)]
            prefix = [q % 19 for q in accumulate(vals, initial=0)]
            self.assertEqual(one_cut(prefix, 3), len(cuts(vals[3:22])) == 1)
        atoms = [1] * 19
        atoms[7] = 19
        self.assertEqual(len(decisions(atoms * 4, 19)[0]), 4)
        self.assertEqual(len(decisions(atoms * 4, 38)[0]), 2)

    def test_post_selection_bound(self):
        columns = [(1463, 1463, 418), (836, 836, 837), (1672, 1672, 19), (1881, 1881, 1)]
        events = event(columns)
        mu, pairs = estimate(3, events)
        hist = Counter()
        for b, c, d in product(*(list(permutations(v)) for v in columns[1:])):
            count = 0
            for x, y, z, q in zip(columns[0], b, c, d):
                unit = gcd(x, y)
                count += int(unit >= 209 and x + y + z == unit * 19 and q % unit == 0)
            hist[count] += 1
        n = sum(hist.values())
        self.assertEqual(mu * n, sum(k * v for k, v in hist.items()))
        self.assertEqual(pairs * n, sum(k * (k - 1) * v // 2 for k, v in hist.items()))
        self.assertLessEqual((mu - pairs) * n, n - hist[0])
        self.assertGreaterEqual(mu * n, n - hist[0])
        self.assertEqual(
            convolution([Counter({(1, 1): 2, (0, 1): 1}), Counter({(1, 0): 3})]),
            Counter({(2, 1): 6, (1, 1): 3}),
        )

    def test_location_and_word_division(self):
        self.assertEqual(list(endings("الذينهم و الذين هم".split())), [(0, 1), (3, 2)])
        self.assertEqual(list(endings(["هم", "الذين"])), [])
        initial = [2, 836, 9]
        other, k, w = swap(initial, 1, 1)
        self.assertEqual((other, k, w), ([2, 791, 45, 9], 2, 2))
        self.assertEqual(swap(other, k, w), (initial, 1, 1))
        self.assertEqual(locate(initial, [836, 9]), 1)
        with self.assertRaises(ValueError):
            locate(initial, [8])
        with self.assertRaises(ValueError):
            locate(initial * 2, [2])

    def test_single_interval(self):
        # One solution per block with 7, 4 and 8 units of 209.
        seq = [1] * 57
        for j, val in [(5, 1463), (25, 836), (45, 1672)]:
            seq[j] = val
        self.assertEqual(
            selection(seq, 26, 1), ("hit", [(5, 6, 1463), (6, 7, 836), (7, 8, 1672)], 209, 1)
        )
        self.assertEqual(selection(seq, 27, 1)[0], "other")
        self.assertEqual(selection(seq[:-1], 26, 1)[0], "short")
        seq[45] += 10
        self.assertEqual(selection(seq, 26, 1)[0], "no-third")
        self.assertEqual(nearest(seq[-19:], 1672)[0], (10, 8, 8, 1682))
        seq[45] = 0
        self.assertEqual(selection(seq, 26, 1)[0], "unknown")

    def test_inner_intervals(self):
        # Two incidental hits for the target are not a unique answer.
        seq = [1] * 57
        for j, val in [(5, 1463), (25, 836), (45, 1672), (48, 1672)]:
            seq[j] = val
        self.assertEqual(selection(seq, 26, 1)[0], "no-third")
        order = nearest(seq[-19:], 1672)
        self.assertEqual(len(order), 45)
        self.assertEqual(order[:2], [(0, 8, 8, 1672), (0, 11, 11, 1672)])
        self.assertEqual(nearest([1] * 19, 9)[0], (0, 6, 14, 9))
        with self.assertRaises(ValueError):
            nearest([1] * 18, 9)

    def test_comparison_signs(self):
        self.assertEqual(
            exchange([Fraction(1, 2), Fraction(1, 2), Fraction(0)]), ["1/3", 0, 2, 8, 0.25]
        )
        self.assertEqual(exchange([Fraction(1, 2), -Fraction(1, 2)]), ["0", 1, 2, 4, 0.75])

    def test_all_sevens(self):
        first, both = variations()
        self.assertEqual((len(first), len(set(both))), (3, 18))
        for gaps in both:
            before = ((5, 3), (7, 7), (2, 7))
            spans = before + tuple((n, 7) for n in gaps)
            status, pos = extend_seven(9, spans, 10, 99)
            self.assertEqual(
                (status, len(pos), pos[16], pos[37], pos[-1]), ("available", 59, 41, 71, 109)
            )
            self.assertEqual(extend_seven(9, spans, 0, 98)[0], "target exhausted")
            self.assertEqual(extend_seven(9, spans[:-1], 0, 100)[0], "source exhausted")

    def test_placement_window(self):
        for width in (2, 3, 5):
            pos = tuple(
                i
                for i in range(1, 77)
                if i != 6 and i != 26 and not 45 <= i < 45 + width and i != 66
            )
            choices = list(locations(pos))
            self.assertEqual(len(choices), 10 - width)
            self.assertEqual(sum(trial == pos for _, _, _, trial in choices), 1)
            for start, skip, ref, trial in choices:
                self.assertEqual(len(trial), len(pos))
                self.assertEqual(len(skip), width)
                self.assertEqual(skip[0], 38 + start)
                self.assertGreaterEqual(skip[0], 44)
                self.assertLessEqual(skip[-1], 52)
                self.assertEqual(set(trial) | set(skip), set(ref))
                self.assertFalse({6, 26, 66} & set(ref))
                self.assertEqual(set(trial) - set(range(44, 53)), set(pos) - set(range(44, 53)))

    def test_calibration(self):
        self.assertEqual(Counter(c for c, _, _ in CALIBRATE), {i: 2 for i in range(4)})
        for _, base, abridged in CALIBRATE:
            it = iter(base.split())
            self.assertLess(len(abridged.split()), len(base.split()))
            for word in abridged.split():
                self.assertIn(word, it)

    def test_constant_order(self):
        must, jobs, seen = design(
            [(6, [(1, 3), (2, 3), (1, 3)])], {(1, 6, 3), (2, 6, 3), (9, 6, 3)}
        )
        self.assertEqual(must, {(1, 6, 3), (2, 6, 3)})
        self.assertEqual(jobs, [])
        self.assertEqual(must, seen)


class DistanceTests(unittest.TestCase):
    def test_repeated_distance(self):
        # One admissible label for the repeated gap, all other labels free.
        labels = (1, 2, 3, 4)
        orders = list(permutations(labels))
        scores = every_score({(32, 33, 34)}, {(12, 13, 14): 1}, labels, orders)
        self.assertEqual(scores.count(1), 6)
        self.assertEqual(scores, [int(q[0] == 3) for q in orders])

    def test_signed_weights(self):
        # Positive and negative contributions, shared roots, identical widths,
        # and two sets of three distinct gaps. Check every assignment directly.
        labels = (1, 2, 3, 4)
        orders = list(permutations(labels))
        seen = {(32, 34, 13), (12, 24, 33), (32, 24, 13), (42, 24, 13)}
        weights = {(32, 34, 13): 9, (12, 24, 33): 3, (32, 24, 13): -1, (42, 24, 13): -2}
        scores = every_score(seen, weights, labels, orders)
        self.assertEqual(scores[0], 9)
        self.assertEqual(scores, [hit_score(direct(seen, q), weights) for q in orders])


if __name__ == "__main__":
    unittest.main()

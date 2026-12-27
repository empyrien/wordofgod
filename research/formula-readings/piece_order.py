"""Do separate pieces of Arabic or Persian text follow one another better than chance?

study(gaps, make_scorer(training)) judges the joins between the pieces, not the prose inside
them. Python 3.12, standard library only; running this file runs its test.
"""
import random
import unittest
from fractions import Fraction
from functools import cache
from itertools import pairwise, permutations
from math import factorial, sqrt
from statistics import fmean, pvariance

HALF = 13       # letters read on each side of a join, so at most 26 in all
EXACT = 8       # up to this many pieces, p counts every order (8! = 40,320)
DRAWS = 19_999  # with more pieces, p is estimated from this many random orders
SEED = 1        # fixed, so that the estimate is reproducible
UNIT = 10 ** 9  # gains are rounded to billionths of a nat and kept as integers: exact sums


def study(gaps, score):
    """Compare the given order of n pieces with all n! orders of the same pieces.

    gaps: two or more nonempty pieces, each a list of words normalized like the training text.
    score: the function made by make_scorer(training). It is only called, about n * n times.

    The gain at a join is score(tail + head) - score(tail) - score(head), where tail is the
    last 13 letters of one piece and head the first 13 of the next, without spaces. A shorter
    piece is used whole and not topped up from its other neighbour, so that each gain depends
    on two pieces only. The total of an order is the sum of its n - 1 gains.

    Returns a dict (gains in nats; orders equally likely; repeated pieces count separately):
        gains     gain at each join of the given order
        observed  total of the given order
        expected  exact mean total of all orders
        variance  exact population variance of the total over all orders
        z         (observed - expected) / sqrt(variance), or None if all orders tie;
                  totals need not be normally distributed, so rely on p instead
        p         share of orders whose total is at least the observed one (one-sided)
        exact     True if p counts every order, False if it is a Monte Carlo estimate

    Limits of the score:
    - It knows which words and word classes were neighbours in its training text, that is,
      grammar and set phrases. It is blind to meaning, plot, rhyme and metre, and here to
      everything beyond 13 letters from a join.
    - It has to guess the word divisions and may read a word across a join.
    - It is not calibrated. A half scored alone may break off mid-word at the join, while the
      joined text may not, so zero gain is not a neutral point. Only compare orders.
    - It favours the genre and period of its training text. If that text contains this work or
      quotations from it, the comparison is circular.
    """
    texts = ["".join(piece) for piece in gaps]
    n = len(texts)
    if n < 2 or not all(texts):
        raise ValueError("need at least two pieces, none of them empty")

    @cache
    def value(text):  # pieces may repeat, so score each distinct text only once
        return score(text)

    # gain[i][j] belongs to the join i-j: piece j directly after piece i
    tails, heads = [t[-HALF:] for t in texts], [t[:HALF] for t in texts]
    gain = [[0 if i == j else round(UNIT * (value(a + b) - value(a) - value(b)))
             for j, b in enumerate(heads)] for i, a in enumerate(tails)]

    def total(order):
        return sum(gain[i][j] for i, j in pairwise(order))

    # A random order contains a given join i-j with probability 1/n, and two different joins
    # with probability 1/(n(n-1)), unless they clash: same first piece, same second piece, or
    # i-j with j-i. This covers all covariances, also between joins that share a piece.
    lines = [*gain, *zip(*gain)]  # joins with the same first piece, then the same second piece
    whole = sum(map(sum, gain))
    squares = sum(g * g for row in gain for g in row)
    mirrored = sum(gain[i][j] * gain[j][i] for i, j in permutations(range(n), 2))
    compatible = whole ** 2 - sum(sum(line) ** 2 for line in lines) + squares - mirrored
    mean = Fraction(whole, n)
    variance = Fraction(squares, n) + Fraction(compatible, n * (n - 1)) - mean ** 2

    observed = total(range(n))
    if n <= EXACT:
        p = sum(total(order) >= observed for order in permutations(range(n))) / factorial(n)
    else:  # + 1 counts the given order itself, so p is never 0
        rng = random.Random(SEED)
        hits = sum(total(rng.sample(range(n), n)) >= observed for _ in range(DRAWS))
        p = (hits + 1) / (DRAWS + 1)

    return {
        "gains": [gain[i][j] / UNIT for i, j in pairwise(range(n))],
        "observed": observed / UNIT,
        "expected": float(mean / UNIT),
        "variance": float(variance / UNIT ** 2),
        "z": float(observed - mean) / sqrt(variance) if variance else None,
        "p": p,
        "exact": n <= EXACT,
    }


class StudyTest(unittest.TestCase):
    def test_moments_against_enumeration(self):  # recomputes all totals from the definition
        def toy(text):  # stands in for a trained score; whole numbers keep the sums exact
            return sum(i * ord(letter) for i, letter in enumerate(text, 1)) % 101

        pieces = "من|في البيت|من|خرج الرجل من المدينه الى الجبل|وصل الملك".split("|")
        gaps = [piece.split() for piece in pieces]  # short, long and repeated pieces
        for n in range(2, len(gaps) + 1):
            texts = ["".join(piece) for piece in gaps[:n]]
            totals = [sum(toy(a[-13:] + b[:13]) - toy(a[-13:]) - toy(b[:13])
                          for a, b in pairwise(order)) for order in permutations(texts)]
            result = study(gaps[:n], toy)
            self.assertEqual(result["observed"], totals[0])
            self.assertAlmostEqual(result["expected"], fmean(totals))
            self.assertAlmostEqual(result["variance"], pvariance(totals))
            self.assertEqual(result["p"], sum(t >= totals[0] for t in totals) / len(totals))
        self.assertEqual(study(gaps * 2, toy), study(gaps * 2, toy))  # Monte Carlo repeats


if __name__ == "__main__":
    unittest.main()

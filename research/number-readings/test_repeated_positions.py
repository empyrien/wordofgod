"""Compare the fast search against direct enumeration with repeated tokens and invalid steps."""
from itertools import accumulate
from random import Random
import unittest

from restart import ORIGINAL, CASES, around, address


class RepeatedPositions(unittest.TestCase):
    def test_against_all_starts(self):
        rng = Random(32)
        for trial in range(250):
            n = rng.randrange(12, 55)
            tokens = [rng.randrange(7) for _ in range(n)]
            seed = sorted(rng.sample(range(n), 9))
            allowed = {x: {k+1 for k, v in enumerate(tokens) if v == tokens[pos]}
                       for x, pos in zip(ORIGINAL, seed)}
            left = [allowed[x] for x in ORIGINAL[:4][::-1]]
            right = [allowed[x] for x in ORIGINAL[5:]]
            # Plant an entire path, then allow incidental matches at every other occurrence.
            values = ([rng.randrange(-1, 9) for _ in range(4)]
                      + [b-a for a,b in zip(seed, seed[1:])]
                      + [rng.randrange(-1, 9) for _ in range(9)])
            expected = set()
            for length, case in CASES.items():
                for i in range(len(values)-length+2):
                    steps = values[i:i+length-1]
                    if min(steps) <= 0:
                        continue
                    for start in allowed[case[0]]:
                        p = tuple(accumulate(steps, initial=start))
                        if all(y in allowed[x] for y,x in zip(p, case)):
                            origins = [j+1 for j in range(i) if min(values[j:i]) > 0
                                       and sum(values[j:i]) == start]
                            self.assertEqual(address(values, i, start), origins[0] if origins else "")
                            expected.add((length, i, p))
            result = [row for i, step in enumerate(values) for x in allowed[1703]
                      if step > 0 and x+step in allowed[1709]
                      for row in around(values, i, x, left, right)]
            self.assertEqual(len(result), len(expected), trial)
            self.assertEqual(set(result), expected, trial)


if __name__ == "__main__":
    unittest.main()

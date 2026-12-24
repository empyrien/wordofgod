"""Exercise forward, backward and prefix boundaries without any historical text."""
import unittest
from restart import reach, around, address


class Restart(unittest.TestCase):
    def test_positive_and_missing(self):
        self.assertEqual(address([3, 6, 5, 3], 3, 11), 2)
        self.assertEqual(address([3, 6, 5, 3], 3, 5), 3)
        self.assertEqual(address([3, 6, 5, 3], 3, 14), 1)
        self.assertEqual(address([3, 0, 5, 3], 3, 8), "")
        self.assertEqual(address([5, 6], 0, 5), "")
        self.assertEqual(address([5, 6], 1, 4), "")

    def test_letter_options(self):
        self.assertEqual(list(reach([{1, 5}, {3, 6, 7}, {5, 8}, {22}], {0, 1, 2})), [2, 3, 2, 0])

    def test_overlapping_matches(self):
        a = [3, 4, 2, 1, 7, 6, 8, 5]
        before = [{12}, {10}, {6}, {3}]
        after = [{20}, {26}, {34}, {39}]
        def match(steps, i=4):
            return {n: (offset, pos) for n,offset,pos in around(steps, i, 13, before, after)}
        full = match(a)
        self.assertEqual(set(full), {5, 6, 7, 9})
        self.assertEqual(full[9], (0, (3, 6, 10, 12, 13, 20, 26, 34, 39)))
        self.assertEqual(full[6], (2, (10, 12, 13, 20, 26, 34)))
        self.assertEqual(set(match(a[:-1])), {6})
        self.assertEqual(set(match(a[4:], 0)), {5})
        self.assertFalse(match(a[:-2]))
        self.assertFalse(match(a[:6]+[-1, 5]))
        self.assertEqual(set(match(a[:3]+[0]+a[4:])), {5})


if __name__ == "__main__":
    unittest.main()

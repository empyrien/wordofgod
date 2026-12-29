"""Small independent checks. Run as a script without a corpus or model."""

import csv
import unittest
from collections import Counter, defaultdict
from itertools import accumulate, pairwise, permutations, product
from math import factorial
from pathlib import Path

from blocks import score
from echo import extend
from exact import evaluate
from handoff import complete
from links import parts
from scales import balance, common

D = Path(__file__).parent / "data"


def table(name):
    with (D / (name + ".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Study(unittest.TestCase):
    def test_balance(self):
        for seq in product((1, 2, 5), repeat=6):
            naive = [
                (l - r, i, l, r)
                for i in range(1, 5)
                for l, r in [(sum(seq[:i]), sum(seq[i + 1 :]))]
                if 0 <= l - r <= 1
            ]
            self.assertEqual(naive, list(balance(seq)))

    def test_running_totals(self):
        for a, b, d in product(product((1, 2), repeat=4), product((1, 2), repeat=4), (0, 1)):
            eq = {
                (i, j)
                for i, l in enumerate(accumulate(a), 1)
                for j, r in enumerate(accumulate(b), 1)
                if l + d == r
            }
            expected = [
                (i, j, sum(a[:i]), sum(b[:j])) for i, j in sorted(eq) if (i - 1, j - 1) not in eq
            ]
            self.assertEqual(expected, list(common(a, b, d)))

    def test_join_at_midpoint(self):
        self.assertEqual(score(tuple(range(24)), {(11, 12)}), (0, 1))
        self.assertEqual(score(tuple(range(24)), {(1, 2), (11, 12)}), (11, 2))
        self.assertEqual(score(tuple(range(24)), set(pairwise(range(24)))), (132, 23))

    def test_markers(self):
        self.assertEqual(
            list(parts("و من اقترنه بوصف فقد ضاد الله في حكمه و نازعه".split(), "consequence")),
            [(0, 4, 9)],
        )
        self.assertEqual(
            list(parts("و من جاء و خرج فقد ضاد الله في حكمه".split(), "consequence")), []
        )
        self.assertEqual(
            list(parts("اسئلك يا رب ان تفعل لي كذا انك انت الكريم".split(), "petition")),
            [(0, 3, 7, 10)],
        )
        self.assertEqual(list(parts("اسئلك يا رب ان تفعل لي كذا".split(), "petition")), [])

    def test_only_later_work(self):
        p = ("BB1", 1, 3, 9, 22)

        def entry(n, x, y=4):
            return (0, [(n, 1, 3, 5, 1), (n, 4, 8, x, y)])

        pool = [entry("BB1", 22), entry("BB2", 4), entry("BB3", 41), entry("BB4", 3)]
        for d, end in [(None, "BB2"), (0, "BB3"), (1, "BB2")]:
            self.assertEqual(extend([p], [0, 1], pool, d, 2)[-1][0], end)
        self.assertEqual(extend([p], [0, 1], pool, 3, 2), [p])
        # Only the first jump into the next author takes a new difference.
        pool = [entry("BH1", 4, 24), entry("BH2", 4, 9)]
        self.assertEqual([a[0] for a in complete([p], pool, 0, 1)], ["BB1", "BH1", "BH2"])

    def test_reduced_permutation_count(self):
        # Compare the reduction to complete shuffling with an irrelevant book.
        seq = [
            (0, [(p, 1, 3, idx, idx), (p, 4, 7, idx, idx)])
            for p, idx in zip("ABCDE", [1, 1, 1, 1, 2])
        ]
        required = [seq[i][1][i % 2] for i in range(4)]
        keys, counts = evaluate(seq, [required])
        self.assertEqual(len(keys), 4)
        good = 0
        for order in permutations(seq):
            chain = [required[0]]
            for _, row in order[order.index(seq[0]) + 1 :]:
                step = row[len(chain) % 2]
                if (step[3] - chain[-1][4]) % 19 == 0:
                    chain.append(step)
            good += chain == required
        self.assertEqual(good, 5)
        self.assertEqual(
            good * factorial(len(keys)),
            factorial(len(seq)) * sum(n for (v, q), n in counts.items() if v),
        )

    def test_exhaustive_echo(self):
        # Reconstruct all choices from the exported catalogue, using no traversal code above.
        record = [r for r in table("exact-orders") if r["author"] == "BB"][0]
        keys = record["relevant"].split()
        by = defaultdict(list)
        for r in table("links-parts"):
            if r["method"] == "consequence" and r["author"] == "BB":
                by[r["work"], int(r["slot"]), int(r["entry"]) % 19].append((r["work"], r["start"]))
        want = {
            tuple((r[k], r["at" + str(i)]) for i, k in enumerate("abcd", 1))
            for r in table("echo-tuples")
        }
        self.assertEqual(len(want), 2)
        self.assertEqual(
            {k[0] for k in by if k[1:] == (1, 16) or k[1:] == (2, 7)} | {"BB00012"}, set(keys)
        )
        ok = 0
        for order in permutations(keys):
            chain = [("BB00012", "3348")]
            j = order.index("BB00012") + 1
            for slot, rem in [(2, 7), (1, 16), (2, 7)]:
                while j < len(order) and (order[j], slot, rem) not in by:
                    j += 1
                if j >= len(order):
                    break
                chain.append(by[order[j], slot, rem][0])
                j += 1
            ok += tuple(chain) in want
        self.assertEqual(ok, 520)
        self.assertEqual(ok, int(record["with_echo"]))

    def test_release_counts(self):
        checked = table("checked")
        self.assertEqual(len(checked), 546)
        self.assertEqual(len(set(r["id"] for r in checked)), 546)
        self.assertEqual(sum(int(r["same"]) for r in table("letter-edit")), 9750)
        self.assertTrue(all(r["name"] == "0" for r in table("letter-edit")))
        self.assertEqual(
            Counter(r["joint"] for r in table("exchange-ranks")), {"1": 60, "2": 48, "3": 12}
        )
        self.assertEqual(
            Counter((r["kind"] == "order", r["complete"]) for r in table("next-cycle")),
            {(True, "1"): 32, (False, "0"): 32},
        )
        self.assertEqual(sum(int(r["complete"]) for r in table("handoff-counts")), 1)
        self.assertEqual(
            sum(
                r["joint"] == "1"
                for r in checked
                if r["stage"] == "winners" and r["kind"] == "winner"
            ),
            0,
        )


if __name__ == "__main__":
    unittest.main()

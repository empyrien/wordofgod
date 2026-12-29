"""Short, independent, corpus-free checks of the released selections and exact null."""

import sys
import unittest
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))

from difference import profile, quantities
from exchange import read
from last import outcomes
from marks import props, sites
from quotations import locate, strict
from trails import numeric, score

D = HERE / "data"


class TestReadings(unittest.TestCase):
    def test_ends(self):
        self.assertFalse(list(numeric([0, 0, 19, 0, 0, 0, 0])))
        self.assertEqual(
            list(numeric([0] * 3 + [19] * 9 + [0] * 4)), [("19", 3, 4), ("19", 11, 12)]
        )
        self.assertEqual(
            list(numeric([0] * 3 + [361, 95, 361] + [0] * 4)), [("361", 3, 4), ("95", 4, 5)]
        )

    def test_classes(self):
        self.assertEqual(props("بنت")[0], 1)
        self.assertEqual(props("حمل")[0], 0)
        self.assertTrue(props("بلبلب")[1])
        self.assertTrue(props("باب")[2])
        self.assertFalse(props("ببب")[2])
        self.assertEqual(props("في")[0], 1)
        self.assertEqual(props("في", True)[0], -1)
        v = [props(t) for t in ("ا", "ا", "ا", "بنت", "حمل", "ا", "ا", "ا", "ا")]
        self.assertEqual(list(sites(v)), [("opposite", 3, 5)])
        self.assertEqual(list(sites(v[:-1])), [])

    def test_expanded_anchor(self):
        q = tuple("ABCDEFGH")
        anchors = {q[i : i + 4]: ("ref", i) for i in (1, 3)}
        self.assertEqual(
            list(locate(tuple("...ABCDEFGH...."), {"ref": q}, anchors)), [(3, 11, "ref", 0)]
        )
        self.assertEqual(list(locate(tuple("ABCD"), {"ref": q}, anchors)), [])

    def test_clause(self):
        self.assertEqual(strict(["الف"] * 4, ["او", "است", "او", "است"]), 2)
        self.assertEqual(strict(["الف"] * 4, ["كه", "است", "او", "است"]), 0)
        self.assertEqual(strict(["از"] * 4, ["او", "است", "او", "است"]), 0)

    def test_crossing_only(self):
        a, b = (1, 2, 3), (4, 5, 6)
        self.assertEqual(score(a, b, ({(1, 2), (4, 5)}, {a, b})), 0)
        self.assertEqual(score(a, b, ({(3, 4)}, {(2, 3, 4), (3, 4, 5)})), 3)

    def test_exact(self):
        rng = Random(312)
        for lim in (1, 2, 4):
            m = [[rng.randrange(lim) for i in range(8)] for j in range(8)]
            by = Counter(sum(m[k][j] for k, j in zip(ps, ps[1:])) for ps in permutations(range(8)))
            self.assertEqual(profile(m), [by[i] for i in range(22)])
            truth = sum(m[k][k + 1] for k in range(7))
            q, mean, gain, n = quantities(m)
            self.assertEqual(q, truth)
            self.assertEqual(n, sum(v for s, v in by.items() if s >= q))
            self.assertEqual(gain / 8, q - sum(k * v for k, v in by.items()) / 40320)
        self.assertEqual(profile([[3] * 8 for _ in range(8)])[-1], 40320)

    def test_fixed_start(self):
        seq = [(i,) * 3 for i in range(5)]
        first, m, g, n, flag = outcomes(seq, ({(0, 1)}, set()))
        self.assertEqual((first, m, g, n, flag), (1, 0.25, 0.75, 6, 0))
        self.assertEqual(outcomes([(0,) * 3] * 5, ({(0, 0)}, set())), (4, 4, 0, 24, 1))

    def test_groups(self):
        skipped = {r["work"] for r in read(D, "trail-excluded")}
        seen = defaultdict(set)
        blocks = read(D, "trail-blocks")
        self.assertEqual(len(blocks), 2660)
        for r in blocks:
            self.assertNotIn(r["work"], skipped)
            key = r["work"], r["mark"], r["language"]
            nums = list(map(int, r["end_positions"].split()))
            self.assertEqual(len(nums), 12)
            self.assertEqual(nums, sorted(set(nums)))
            self.assertTrue(set(nums).isdisjoint(seen[key]))
            seen[key].update(nums)
        for r in read(D, "trail-counts"):
            self.assertEqual(int(r["marks"]), 12 * int(r["trials"]) + int(r["rest"]))

    def test_choice(self):
        rows = {r["id"]: r for r in read(D, "trail-blocks")}
        for t in ("trail", "difference"):
            by = {(r["mark"], r["language"], r["shift"]): r for r in read(D, t + "-winners")}
            for k in read(D, ("trail" if t == "trail" else "gain") + "Long-key"):
                if k["kind"] not in ["main", "late"]:
                    continue
                group = k["group"].split("-")
                shift = int(k["kind"] == "late")
                pick = next(
                    v
                    for (m, lang, h), v in by.items()
                    if m == (group[0] if t == "trail" else group[1])
                    and (t != "trail" or lang == group[1])
                    and int(h) == shift
                )
                expected = rows[pick["id"]]
                self.assertEqual(expected["work"], k["work"])
                positions = [
                    int(x) + shift + i for x in expected["end_positions"].split() for i in (1, 2, 3)
                ]
                self.assertEqual(positions, list(map(int, k["positions"].split())))

    def test_repeated_readings(self):
        by_id = {}
        counts = Counter()
        for study in ("places", "marks", "trail", "gain"):
            for step in ("Start", "Long"):
                for r in read(D, study + step + "-key"):
                    self.assertNotIn(r["id"], by_id)
                    by_id[r["id"]] = r["sha256"]
                    counts[step, r["sha256"]] += 1
        self.assertEqual(len(by_id), 372)
        self.assertEqual(Counter(step for step, digest in counts), {"Start": 174, "Long": 174})
        groups = defaultdict(lambda: defaultdict(list))
        seen = set()
        for r in read(D, "outcomes"):
            hashes = []
            passes = []
            for stage in ("start", "full"):
                ident = r[stage + "_id"]
                self.assertNotIn(ident, seen)
                seen.add(ident)
                hashes.append(by_id[ident])
                passes.append(all(r[stage + "_panel" + p] == "3" for p in ("1", "2")))
                self.assertEqual(int(r[stage + "_joint"]), passes[-1])
            self.assertEqual(int(r["both"]), all(passes))
            groups[r["arm"]][tuple(hashes)].append(all(passes))
        self.assertEqual(seen, set(by_id))
        for arm, expected in [
            ("main", (41, 0, 37, 0, 0)),
            ("random", (41, 0, 41, 0, 0)),
            ("prose", (41, 32, 37, 28, 29)),
        ]:
            cards = list(groups[arm].values())
            self.assertEqual(
                (
                    sum(map(len, cards)),
                    sum(map(sum, cards)),
                    len(cards),
                    sum(map(all, cards)),
                    sum(map(any, cards)),
                ),
                expected,
            )

    def test_reserved_example(self):
        ident = "BH00169-9-fa-2"
        for file, prefix, expected in [
            ("difference-blocks", "", (10, 4.75, 59)),
            ("last-blocks", "late_", (1, 1.25, 24)),
        ]:
            (r,) = [x for x in read(D, file) if x["id"] == ident and x.get("shift", "1") == "1"]
            self.assertEqual(
                tuple(float(r[prefix + col]) for col in ("score", "mean", "at_least")), expected
            )

    def test_histograms(self):
        for group in ["trail", "difference"]:
            hist = read(D, group + "-hist")
            self.assertEqual(sum(int(row["frequency"]) for row in hist), 999)
            for r in read(D, group + "-maxima"):
                limit = float(r.get("score", r.get("gain")))
                c = sum(
                    int(row["frequency"])
                    for row in hist
                    if (
                        max(float(row["main"]), float(row["late"]))
                        if r["arm"] == "both"
                        else float(row[r["arm"]])
                    )
                    >= limit
                )
                self.assertEqual(float(r["plus_one"]), (1 + c) / 1000)


if __name__ == "__main__":
    unittest.main()

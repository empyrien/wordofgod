"""Additional checks for study.py, using artificial inputs only.

Run in this folder:  python3 -B -m unittest tests_extra

There are two classes, and a pass means something different in each:

  Confirmations  a pass supports the stated behaviour of the program.
  KnownLimits    a pass shows that a limitation described in audit.md is
                 present. If study.py is later corrected, the matching test
                 here should fail and then be replaced.

No corpus file is read. Temporary files are made inside this folder and removed.
"""
import contextlib
import csv
import gzip
import hashlib
import io
import os
import random
import tempfile
import unittest
from itertools import accumulate, permutations
from unittest import mock

import study as s

HERE = os.path.dirname(os.path.abspath(__file__))
SHIFT = 21                      # stated packing width, written out on purpose
BAND_SLOTS = (11, 19, 36)       # forward slot pairs in each distance band

STEP_LISTS = (
    [5, 1, 2, 2, 3, 3, 4, 4, 2, 2, 3, 3],
    [1, 6, 1, 1, 3, 9, 2, 1, 8, 4, 1, 7],
    [4] * 12,
    [7] + [1] * 10 + [3],
)


def packed(band, view, left, right):
    return ((band * 3 + view) << (2 * SHIFT)) | (left << SHIFT) | right


def pack_table(table):
    return {packed(*key): value for key, value in table.items()}


def random_table(rng, size=6):
    return {(b, v, l, r): rng.randrange(-300, 301)
            for b in range(3) for v in range(3)
            for l in range(size) for r in range(size)}


def slow_value(table, left, right, gap):
    """left and right are (form id, head code, tail code)."""
    band = 0 if gap == 1 else (1 if gap <= 3 else 2)
    fid, head, tail = left
    target = right[1]
    return (2 * table.get((band, 0, tail, target), 0)
            + table.get((band, 1, head, target), 0)
            + 2 * table.get((band, 2, fid, target), 0))


def slow_score(table, codes):
    """Third implementation of the score, written from the wording of plan.md."""
    joined = []
    for k in range(12):
        earlier = [slow_value(table, codes[p], codes[k], k - p) for p in range(k)]
        later = [slow_value(table, codes[k], codes[q], q - k)
                 for q in range(k + 1, 12)]
        sides = []
        for side in (earlier, later):
            if side:
                top = sorted(side)[-2:]
                sides.append(top[-1] + (top[0] // 2 if len(top) == 2 else 0))
        joined.append(min(sides))
    ten_smallest = sorted(joined)[:10]
    return sum(ten_smallest) + min(sum(joined[k:k + 3]) for k in range(10))


def trial_order(method, trial):
    def digest(i):
        label = "new-paragraphs-v1/%s/%d/%d" % (method, trial, i)
        return hashlib.sha256(label.encode("utf-8")).digest()
    return sorted(range(12), key=digest)


def moved_positions(steps, order, method):
    if method == "fixed":
        held = [k == 0 or steps[k] == 1 for k in range(12)]
        moving = [k for k in order if not held[k]]
        order = [k if held[k] else moving.pop(0) for k in range(12)]
    return list(accumulate(steps[k] for k in order))


def gaps(positions):
    return [b - a for a, b in zip(positions, positions[1:])]


def even_matrix(value, loose=None):
    """Every forward pair has one value; the word in slot `loose` joins nothing."""
    return [[0 if p >= q or loose in (p, q) else value for q in range(12)]
            for p in range(12)]


def scratch():
    return tempfile.TemporaryDirectory(prefix="tests-extra-", dir=HERE)


class Confirmations(unittest.TestCase):

    def test_expectation_with_overlapping_classes(self):
        # Tokens 1, 2, 3 share a tail; tokens 3, 4 share a head. Token 3 is in
        # both classes and must not be paired with itself.
        heads = [0, 21, 22, 9, 9, 25, 26, 27, 28, 29, 30, 31, 32]
        tails = [0, 7, 7, 7, 44, 45, 46, 47, 48, 49, 50, 51, 52]
        _, pop, _ = s.train({"art": ([12], list(range(1, 13)))}, heads, tails)
        pool = pop[packed(0, 0, 7, 9)]
        self.assertEqual(pool, 5)
        pairs = [(x, y) for x in (0, 1, 2) for y in (2, 3) if x != y]
        totals = [0, 0, 0]
        placements = 0
        for seats in permutations(range(12), 4):
            placements += 1
            for x, y in pairs:
                gap = seats[y] - seats[x]
                if gap > 0:
                    totals[0 if gap == 1 else (1 if gap <= 3 else 2)] += 1
        for band in range(3):
            self.assertEqual(totals[band] * 132,
                             pool * BAND_SLOTS[band] * placements)
            self.assertAlmostEqual(s.conditional_mean(pool, band),
                                   totals[band] / placements)

    def test_blocks_are_not_pooled(self):
        # Word 1 is only in the first block, word 2 only in the second. A
        # corpus-wide estimate would expect them together; this must not.
        codes = [0, 1, 2, 3, 4]
        words = [1] + [3] * 11 + [2] + [4] * 11 + [1, 2, 1, 2, 1, 2]
        obs, pop, blocks = s.train({"art": ([30], words)}, codes, codes)
        self.assertEqual(blocks, 2)          # the last six words are not a block
        self.assertNotIn(packed(0, 2, 1, 2), pop)
        for band in range(3):
            self.assertNotIn(packed(band, 2, 1, 2), obs)

    def test_score_against_third_implementation(self):
        rng = random.Random(311)
        for _ in range(60):
            table = random_table(rng)
            assoc = pack_table(table)
            codes = [tuple(rng.randrange(6) for _k in range(3)) for _j in range(12)]
            expected = slow_score(table, codes)
            self.assertEqual(s.score_codes(assoc, codes), expected)
            self.assertEqual(s.reference(assoc, codes), expected)

    def test_every_trial_preserves_what_it_should(self):
        for trial in range(1, 1000):
            for method in ("steps", "fixed", "words"):
                order = trial_order(method, trial)
                self.assertEqual(list(s.perm_for(method, trial)), order)
                self.assertEqual(sorted(order), list(range(12)))
                if method == "words":
                    continue
                for steps in STEP_LISTS:
                    if method == "steps":
                        pos = s.steps_perm_positions(steps, order)
                    else:
                        pos = s.fixed_perm_positions(steps, order)
                    self.assertEqual(pos, moved_positions(steps, order, method))
                    self.assertEqual(pos[-1], sum(steps))
                    self.assertTrue(all(g > 0 for g in gaps(pos)))
                    self.assertEqual(sorted([pos[0]] + gaps(pos)), sorted(steps))
                    if method == "fixed":
                        self.assertEqual(pos[0], steps[0])
                        self.assertEqual(sorted(gaps(pos)), sorted(steps[1:]))
                        for k in range(1, 12):
                            if steps[k] == 1:
                                self.assertEqual(pos[k] - pos[k - 1], 1)

    def test_control_maxima_and_ranks(self):
        rng = random.Random(11)
        heads = [0, 1, 2, 3, 4, 5]
        tails = [0, 2, 3, 4, 5, 1]
        table = random_table(rng)
        ids = [rng.randrange(1, 6) for _ in range(70)]
        base = 3
        sites = []
        for n in range(4):
            steps = [rng.randrange(1, 5) for _ in range(12)]
            sites.append({"id": 100 + n, "target": "T", "base": base, "size": 60,
                          "steps": steps, "continuous": list(accumulate(steps)),
                          "source": "S", "start": n})
        sites[2]["source"], sites[2]["start"] = s.NOTICED[0]

        def score_at(offsets):
            chosen = [ids[base + off - 1] for off in offsets]
            return slow_score(table, [(f, heads[f], tails[f]) for f in chosen])

        actual = [score_at(x["continuous"]) for x in sites]
        leader = {"score": max(actual),
                  "noticed": [{"id": 102, "score": actual[2]}, None]}
        with mock.patch.object(s, "TRIALS", 6), \
                contextlib.redirect_stdout(io.StringIO()):
            results, worst, noticed = s.run_controls(
                pack_table(table), {"T": ([3, 70], ids)},
                s.make_coder(heads, tails), sites, leader)
        self.assertEqual(noticed, [[2], []])
        ranks = []
        for method in ("steps", "fixed", "words"):
            at_least = 0
            at_least_noticed = 0
            maxima = []
            for trial in range(1, 7):
                order = trial_order(method, trial)
                scores = []
                for site in sites:
                    if method == "words":
                        offsets = [site["continuous"][k] for k in order]
                    else:
                        offsets = moved_positions(site["steps"], order, method)
                    scores.append(score_at(offsets))
                maxima.append(max(scores))
                at_least += max(scores) >= leader["score"]
                at_least_noticed += scores[2] >= actual[2]
            got = results[method]
            self.assertEqual([row[0] for row in got["trial_site_maximum"]],
                             [1, 2, 3, 4, 5, 6])
            self.assertEqual([row[2] for row in got["trial_site_maximum"]], maxima)
            self.assertEqual(got["ge_global"], at_least)
            self.assertAlmostEqual(got["rank_global"], (1 + at_least) / 7)
            self.assertAlmostEqual(got["rank_noticed"][0], (1 + at_least_noticed) / 7)
            self.assertIsNone(got["rank_noticed"][1])
            ranks.append(got["rank_global"])
        self.assertEqual(worst, max(ranks))

    def test_heldout_reads_only_ab_split_zero(self):
        rng = random.Random(5)
        books = {
            "AB1": ([240], [5] * 240),
            "AB2": ([132], [rng.randrange(1, 4) for _ in range(132)]),
            "BH1": ([240], [4] * 240),
        }
        codes = [0, 1, 2, 3, 4, 5]
        coder = s.make_coder(codes, codes)
        used = set()

        def recording(fid):
            used.add(fid)
            return coder(fid)

        result = s.heldout_sensitivity(pack_table(random_table(rng)), books,
                                       {"AB1": 1, "AB2": 0, "BH1": 0}, recording)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["n"], 11)
        self.assertTrue(used <= {1, 2, 3})

    def test_shortlist_skips_a_reused_label_in_either_role(self):
        rows = [
            {"id": 1, "score": 9, "family": "F1", "target": "T1"},
            {"id": 2, "score": 8, "family": "F2", "target": "T1"},
            {"id": 3, "score": 7, "family": "T1", "target": "T9"},
            {"id": 4, "score": 6, "family": "F4", "target": "T4"},
        ]
        for row in rows:
            row.update(paragraph=1, source="S%d" % row["id"], start=1)
        self.assertEqual([r["id"] for r in s.freeze_shortlist(rows)], [1, 4])


class KnownLimits(unittest.TestCase):
    """A pass here means that the limitation is present in study.py."""

    def test_strong_avoidance_is_scored_as_neutral(self):
        # Expected count 50. Seeing the pair 3 times is penalized; seeing it
        # twice is not scored at all, although it is stronger avoidance.
        key = packed(0, 0, 5, 6)
        pool = {key: 600}
        self.assertAlmostEqual(s.conditional_mean(600, 0), 50.0)
        three, _ = s.finalize_assoc({key: 3}, pool)
        two, _ = s.finalize_assoc({key: 2}, pool)
        self.assertLess(three[key], 0)
        self.assertEqual(two.get(key, 0), 0)

    def test_one_block_can_create_an_association(self):
        # MINCOUNT counts word pairs, not separate contexts.
        words = [1, 1, 1, 1, 3, 4, 5, 6, 7, 8, 9, 2]
        codes = list(range(10))
        obs, pop, blocks = s.train({"art": ([12], words)}, codes, codes)
        assoc, _ = s.finalize_assoc(obs, pop)
        self.assertEqual(blocks, 1)
        self.assertGreater(assoc[packed(2, 2, 1, 2)], 0)

    def test_id_zero_words_attract_each_other(self):
        # Applies to the real run only if records.tsv uses 0 for unknown words.
        words = [0, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8]
        codes = list(range(9))
        obs, pop, _ = s.train({"art": ([12], words)}, codes, codes)
        assoc, _ = s.finalize_assoc(obs, pop)
        outside = s.make_coder(codes, codes)(999)
        self.assertEqual(outside, (0, 0, 0))
        self.assertGreater(s._pair_value(assoc, 0, outside, outside[1]), 0)

    def test_id_zero_is_coded_differently_in_training_and_scoring(self):
        # Applies to the real run only if forms-index.tsv assigns id 0.
        heads = [4, 1]
        _, pop, _ = s.train({"art": ([12], [0] + [1] * 11)}, heads, heads)
        self.assertIn(packed(0, 1, 4, 1), pop)
        self.assertEqual(s.make_coder(heads, heads)(0), (0, 0, 0))

    def test_steps_control_changes_the_number_of_adjacent_words(self):
        # A unit step in slot 0 selects word one of the paragraph and does not
        # join two words. Moving it in or out of slot 0 changes the exposure.
        loses = [5, 1, 2, 2, 3, 3, 4, 4, 2, 2, 3, 3]
        gains = [1, 5, 2, 2, 3, 3, 4, 4, 2, 2, 3, 3]
        self.assertEqual(gaps(list(accumulate(loses))).count(1), 1)
        self.assertEqual(gaps(list(accumulate(gains))).count(1), 0)
        for trial in range(1, 1000):
            order = s.perm_for("steps", trial)
            self.assertEqual(
                gaps(s.steps_perm_positions(loses, order)).count(1),
                0 if order[0] == 1 else 1)
            self.assertEqual(
                gaps(s.steps_perm_positions(gains, order)).count(1),
                0 if order[0] == 0 else 1)

    def test_fixed_control_can_repeat_the_actual_path(self):
        # With one movable step every fixed trial is the original path, so the
        # rank is 1 however the words read.
        steps = [7] + [1] * 10 + [3]
        path = list(accumulate(steps))
        for trial in range(1, 1000):
            self.assertEqual(
                s.fixed_perm_positions(steps, s.perm_for("fixed", trial)), path)
        rng = random.Random(29)
        table = random_table(rng)
        codes = [0, 1, 2, 3, 4, 5]
        ids = [rng.randrange(1, 6) for _ in range(30)]
        site = {"id": 1, "target": "T", "base": 0, "size": 30, "steps": steps,
                "continuous": path, "source": "S", "start": 1}
        chosen = [(ids[p - 1],) * 3 for p in path]
        leader = {"score": slow_score(table, chosen), "noticed": [None, None]}
        with mock.patch.object(s, "TRIALS", 5), \
                contextlib.redirect_stdout(io.StringIO()):
            results, worst, _ = s.run_controls(
                pack_table(table), {"T": ([30], ids)},
                s.make_coder(codes, codes), [site], leader)
        self.assertEqual(results["fixed"]["ge_global"], 5)
        self.assertEqual(worst, 1.0)

    def test_one_unconnected_word_does_not_cap_the_score(self):
        connected = s.combine12(even_matrix(800))
        one_loose = s.combine12(even_matrix(1000, loose=5))
        self.assertEqual(connected, 14400)
        self.assertEqual(one_loose, 15500)
        self.assertGreater(one_loose, connected)

    def test_one_repeated_word_can_reach_the_ceiling(self):
        # 27000 is the largest value the clamp, weights and combiner allow.
        table = {}
        for band in range(3):
            table[(band, 0, 4, 3)] = 300
            table[(band, 1, 3, 3)] = 300
            table[(band, 2, 7, 3)] = 300
        self.assertEqual(s.score_codes(pack_table(table), [(7, 3, 4)] * 12), 27000)

    def test_bootstrap_interval_ignores_the_margin(self):
        # Same field size and one leader: the interval is the same whether the
        # leader is far ahead or barely ahead.
        far = s.bootstrap_rank_interval([10] + [0] * 19, 10, iters=200)
        near = s.bootstrap_rank_interval([1000] + [999] * 19, 1000, iters=200)
        self.assertEqual(far, near)

    def test_shortlist_does_not_use_destination_family(self):
        rows = [
            {"id": 1, "score": 9, "family": "F1", "target": "T1"},
            {"id": 2, "score": 8, "family": "F2", "target": "T2"},
        ]
        for row in rows:
            row.update(paragraph=1, source="S%d" % row["id"], start=1,
                       target_family="G")
        self.assertEqual([r["id"] for r in s.freeze_shortlist(rows)], [1, 2])

    def test_site_validation_gaps(self):
        steps = [2] * 12
        path = " ".join(map(str, accumulate(steps)))
        common = {"target": "T", "lang": "x", "source": "S", "family": "F",
                  "start": 1, "positions": path,
                  "steps": " ".join(map(str, steps)), "continuous": path}
        rows = [
            # the twelfth word is past the end of a 13-word paragraph
            dict(common, id=1, paragraph=1, base=0, size=13),
            # the record has two paragraphs; this row names the ninth
            dict(common, id=2, paragraph=9, base=4, size=30),
        ]
        with scratch() as raw:
            with gzip.open(os.path.join(raw, "sites.csv.gz"), "wt",
                           encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            sites, invalid = s.load_sites(raw, {"T": ([13, 40], [1] * 40)}, {})
        self.assertEqual([x["id"] for x in sites], [1, 2])
        self.assertEqual(invalid, [])

    def test_training_filter_does_not_check_family_or_second_split(self):
        # pin, family, split in records.csv, split in records.tsv
        records = [
            ("AB1", "F1", 1, 1),
            ("AB2", "F1", 0, 0),     # held out, same family as AB1
            ("AB3", "F3", 0, 2),     # the two files disagree
            ("ABX4", "F4", 1, 1),    # a longer prefix that begins with AB
            ("BH1", "F5", 1, 1),
        ]

        class Stop(Exception):
            pass

        seen = set()

        def capture(books, _code1, _code2):
            seen.update(books)
            raise Stop

        with scratch() as folder:
            with open(os.path.join(folder, "records.csv"), "w",
                      encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["pin", "family", "panel", "lang", "split",
                                 "words", "paragraphs", "unknown"])
                for pin, family, split, _ in records:
                    writer.writerow([pin, family, "p", "x", split, 12, 1, 0])
            with open(os.path.join(folder, "records.tsv"), "w",
                      encoding="utf-8") as f:
                for pin, _, _, split in records:
                    fields = [pin, "0", "0", str(split), "1", "12", "12"]
                    f.write(" ".join(fields + ["1"] * 12) + "\n")
            with open(os.path.join(folder, "forms-index.tsv"), "w",
                      encoding="utf-8") as f:
                f.write("1\t1\tab\n")
            with mock.patch.object(s, "train", side_effect=capture):
                with self.assertRaises(Stop):
                    s.main(folder, os.path.join(folder, "out"))
        # Correct: AB2 (split 0 in the token file) and BH1 are not trained on.
        # Not detected: the shared family, the disagreement and the prefix.
        self.assertEqual(seen, {"AB1", "AB3", "ABX4"})


if __name__ == "__main__":
    unittest.main()

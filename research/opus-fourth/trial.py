"""Invented collections taken through every stage. Run from the repository root.

    python3 -B research/opus-fourth/trial.py                every test, some minutes
    python3 -B research/opus-fourth/trial.py Passes         one class
    python3 -B research/opus-fourth/trial.py --prompts      the end of one prompt of each kind
    python3 -B research/opus-fourth/trial.py --timing 8     each stage at the size of the real collection
    python3 -B research/opus-fourth/trial.py --look genre 6 12 50 3000 12
        the main count and its safeguards in a scene: how many worlds, then groups, pairs in
        each, records, and background paragraphs in each record
"""

import contextlib
import io
import json
from pathlib import Path
import re
import resource
import sys
import tempfile
import time
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from invent import World, pinned, write_collection  # noqa: E402
import packet  # noqa: E402
from shuffle import generator  # noqa: E402
import study  # noqa: E402
from study import Safeguards, Study  # noqa: E402
from wording import GUARDED  # noqa: E402

BOTH = {"languages": {"Arabic": True, "Persian": True}}


# Invented authors


def custom(world, chosen, record):
    """Every pair keeps its own habit and looks at nothing else."""
    return world.by_custom(chosen)


def genre(world, chosen, record):
    """Even records put the a side first in nine pairs of ten, odd ones in one of ten. No pair looks at another."""
    first = 0.9 if record % 2 else 0.1
    return [int(world.rng.random() >= first) for _ in chosen]


def strict(world, chosen, record):
    """Half the passages keep every pair's usual order, the others keep none."""
    usual = world.rng.random() < 0.5
    return [int(p.usual < 0.5) if usual else int(world.rng.random() * 2) for p in chosen]


def alike(a, b):
    """The plan's likeness, for invented words without ا, و and ي."""
    return a[-2:] == b[-2:] or len(a) == len(b)


def ear(share, base=custom):
    """An author who minds how neighbours sound, and who keeps step in this share of the passages."""

    def choose(world, chosen, record):
        if world.rng.random() < share:
            return world.in_step(chosen)
        orders = base(world, chosen, record)
        for i in range(1, len(chosen)):
            p, q = chosen[i - 1], chosen[i]
            first, second = p[orders[i - 1]], p[1 - orders[i - 1]]
            lead = alike(first, q.a) + alike(second, q.b) - alike(first, q.b) - alike(second, q.a)
            if lead:
                orders[i] = int(lead < 0)
        return orders

    return choose


SCENES = {"custom": custom, "genre": genre, "strict": strict}


# Invented readers


def cutter(reader, text):
    return {c: "yes" if c[0] == "C" else "N" for c in re.findall(r"^([CK]\d+)\.", text, re.M)}


def sorter(world, skill):
    """Knows which words belong together as often as skill says, and nothing about any order."""
    side = {"ال" + p[s]: (g, s) for g, group in enumerate(world.groups) for p in group for s in (0, 1)}
    rng = generator("sorter", skill)

    def reply(reader, text):
        out = {}
        for part in text.split("\n### ")[1:]:
            code, letters, last = part.split()[0], "", None
            for one, two in re.findall(r"^\d+\. \{ 1 (.+?) \| 2 (.+?) \}$", part, re.M):
                a, b = side.get(one, one), side.get(two, two)
                take = "12"[int(rng.random() * 2)]
                if last and rng.random() < skill and a != b:
                    take = "1" if a == last[0] or b == last[1] else "2" if b == last[0] or a == last[1] else take
                letters += take
                last = (a, b) if take == "1" else (b, a)
            out[code] = {"A": letters, "same": [], "source": ""}
        return out if reader.startswith("sorter") else dict.fromkeys(out, 1)

    return reply


def answer(prompts, folder, reply):
    """Write a made-up answer for every prompt file."""
    for path in sorted(Path(prompts).rglob("*.md")):
        target = Path(folder) / path.relative_to(prompts).with_suffix(".json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(reply(path.parent.name, path.read_text(encoding="utf8")), ensure_ascii=False), encoding="utf8")


# The stages


def run(module, *argv):
    """One command of commands.md, in this process. Returns what it printed, or how it refused."""
    old, sys.argv = sys.argv, [module.__name__, *map(str, argv)]
    try:
        with contextlib.redirect_stdout(io.StringIO()) as said:
            module.main()
        return said.getvalue()
    except SystemExit as stop:
        return f"refused: {stop}"
    finally:
        sys.argv = old
        study.CHANGED.clear()


class Case:
    """An invented collection and the folders of its stages."""

    def __init__(self, home, records, **more):
        self.home = Path(home)
        write_collection(self.home / "collection", records, **more)

    def at(self, name):
        return self.home / name

    def do(self, module, stage, *names, first=()):
        given = [n if str(n).startswith("--") or isinstance(n, int) else self.at(n) for n in names]
        return run(module, *first, stage, *given)

    def data(self, name):
        return study.load(self.at(name))

    def count(self, folds=300, trials=20):
        """Every stage up to the score. Stops at the first refusal."""
        for module, stage, *names in (
            (study, "census", "collection", "census"), (packet, "cuts", "collection", "census", "cut-prompts", "cut-key"),
            (packet, "cuts-score", "cut-key", "cut-answers", "cuts"), (study, "fold", "collection", "census", "cuts", "fold", "--folds", folds),
            (study, "plant", "collection", "census", "fold", "plant", "--trials", trials),
            (study, "score", "collection", "census", "fold", "plant", "score"),
        ):
            if stage == "cuts-score":
                answer(self.at("cut-prompts"), self.at("cut-answers"), cutter)
            said = self.do(module, stage, *names)
            if said.startswith("refused"):
                raise RuntimeError(f"{stage} {said}")
        return self.data("score/result.json")

    def sort(self, reply, name="sort"):
        """The sorting, from prompts to result."""
        if not self.at("sort-key").exists():
            self.do(packet, "sorting", "collection", "census", "fold", "sort-prompts", "sort-key")
        answer(self.at("sort-prompts"), self.at(f"{name}-answers"), reply)
        return self.sorted(name)

    def sorted(self, name):
        said = self.do(packet, "sorting-score", "collection", "census", "fold", "sort-key", f"{name}-answers", f"{name}ed")
        return self.data(f"{name}ed/result.json") if not said.startswith("refused") else said


class Trial(unittest.TestCase):
    """One invented collection for all tests of a class."""

    seed, groups, pairs, n, taught, phrases, choose = "trial", 10, 40, 3600, 8, 1, staticmethod(custom)

    @classmethod
    def setUpClass(cls):
        home = tempfile.TemporaryDirectory(dir=HERE)
        cls.addClassCleanup(home.cleanup)
        cls.world = World(cls.seed, groups=cls.groups, pairs=cls.pairs, noise=0.25)
        cls.records = pinned(cls.world.records(cls.n, cls.choose, taught=cls.taught, phrases=cls.phrases))
        cls.case = Case(home.name, cls.records + cls.others(), **cls.special())
        cls.result = cls.case.count()

    @classmethod
    def others(cls):
        """Records of another author."""
        return []

    @classmethod
    def special(cls):
        """Families set aside and records that cannot be read."""
        return {}

    def limits(self):
        return self.case.data("plant/limits.json")


class Passes(Trial):
    """Half the passages keep step, and the author minds the ear in the others."""

    seed, choose = "passes", staticmethod(ear(0.5))

    @classmethod
    def others(cls):
        second = World("another author", groups=cls.groups, pairs=cls.pairs, noise=0.25)
        second.groups, second.plain = cls.world.groups, cls.world.plain
        return pinned(second.records(900, ear(0), taught=1), "AB")

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.said = {
            stage: cls.case.do(study, stage, "collection", "census", "fold", "score", stage, *more)
            for stage, more in (("author", ()), ("reserve", ("--trials", 20)))
        }
        cls.sorted = cls.case.sort(sorter(cls.world, 1))

    def test_the_searched_part_passes(self):
        self.assertEqual(self.result["verdict"], study.PASSED, self.result)
        self.assertEqual(self.result["as_first_planned"]["verdict"], "support")
        self.assertGreaterEqual(self.result["main"]["n"], 1000)
        self.assertEqual(self.result["main"]["n"], self.limits()["denominator"])
        self.assertTrue(self.result["reserve_unlocked"])

    def test_limits(self):
        limits = self.limits()
        steps = [limits["planted"][str(h)] for h in study.LEVELS]
        self.assertLess(steps[0]["mean_gain"], steps[-1]["mean_gain"])
        self.assertGreaterEqual(steps[-1]["p_reached"], 0.8)
        for s in steps:
            self.assertGreaterEqual(s["p_reached"], s["all_three_reached"])
            self.assertGreaterEqual(s["all_three_reached"], s["safeguards_too"])
        self.assertLessEqual(limits["accuracy_low"], limits["accuracy"])
        usual = limits["mean_of_shuffles"] + limits["gain_of_planted_quarter"]
        self.assertLess(limits["against"], usual * limits["denominator"])

    def test_another_author_who_keeps_custom(self):
        self.assertNotEqual(self.case.data("author/result.json")["does_the_same"], "yes", self.said["author"])

    def test_the_reserve_opens_and_is_scored_once_only(self):
        data = self.case.data("reserve/result.json")
        self.assertGreater(data["main"]["gain"], 0, data)
        here = {(r["pair_a"], r["pair_b"]) for r in study.rows_of(self.case.at("score/orders.csv"))}
        there = {(r["pair_a"], r["pair_b"]) for r in study.rows_of(self.case.at("reserve/orders.csv"))}
        self.assertFalse(here & (there | {(b, a) for a, b in there}))
        homes = {r["record"] for r in study.rows_of(self.case.at("reserve/orders.csv"))}
        self.assertEqual({study.share(h) for h in homes}, {2})
        homes = {r["record"] for r in study.rows_of(self.case.at("census/votes.csv"))}
        self.assertEqual({study.share(h) for h in homes}, {0, 1})

    def test_good_sorters_pass(self):
        s = self.sorted
        self.assertEqual(s["verdict"], "passes", s)
        self.assertGreater(len(s["leads"]["passages"]), s["leads"]["expected"])

    def test_missing_answers_count_as_no_gain(self):
        reply = sorter(self.world, 1)
        answer(self.case.at("sort-prompts"), self.case.at("few-answers"), reply)
        files = sorted(self.case.at("few-answers/sorter-1").iterdir())
        files[0].write_text("I sorted them all, but here is no object.", encoding="utf8")
        few = self.case.sorted("few")
        self.assertEqual(few["broken_files"], [f"sorter-1/{files[0].stem}.md"])
        self.assertEqual(few["denominator"], self.sorted["denominator"])
        self.assertEqual(few["readers"]["sorter-1"]["missing_sets"], packet.ROUND)
        self.assertLess(few["readers"]["sorter-1"]["answered"], few["denominator"])
        self.assertEqual(few["readers"]["sorter-2"]["answered"], few["denominator"])
        answer(self.case.at("sort-prompts"), self.case.at("none-answers"), reply)
        for path in sorted(self.case.at("none-answers/sorter-1").iterdir())[:2]:
            path.unlink()
        self.assertTrue(self.case.sorted("none")["verdict"].startswith("no result"))

    def test_known_texts(self):
        key, reply = self.case.data("sort-key/sorting-key.json"), sorter(self.world, 1)
        code = next(c for c, s in key["sets"].items() if s["sort"] == "passage")
        words = key["sets"][code]["hidden"].split()
        at = next(i for i in range(len(words)) if "|" not in words[i : i + 3])

        def one_known(reader, text):
            out = reply(reader, text)
            if reader == "sorter-2" and code in out:
                out[code]["source"] = "I remember: " + " ".join(words[at : at + 3])
            return out

        got = self.case.sort(one_known, "known")
        self.assertEqual([got["readers"][r]["known_passages"] for r in packet.SORTERS], [[], [code]])

        def all_known(reader, text):
            out = reply(reader, text)
            if reader.startswith("recaller"):
                out = {c: 1 + (key["sets"][c]["orders"][key["asked"][c]] ^ key["shown"][f"{reader}/{c}"]) for c in out}
            return out

        self.assertTrue(self.case.sort(all_known, "void")["verdict"].startswith("void"))

    def test_poor_sorters_have_no_result(self):
        self.assertTrue(self.case.sort(sorter(self.world, 0.1), "poor")["verdict"].startswith("no result"))

    def test_the_prompts_hold_no_key(self):
        key = self.case.data("sort-key/sorting-key.json")
        for folder in ("cut-prompts", "sort-prompts"):
            for path in self.case.at(folder).rglob("*"):
                if path.is_file():
                    self.assertEqual(path.suffix, ".md")
                    self.assertIsNone(re.search(r"B[BH]\d{5}|folded|free|order was", path.read_text(encoding="utf8").split("\n## ")[-1]), path)
        for reader in packet.SORTERS + packet.RECALLERS:
            first = []
            for code, s in key["sets"].items():
                if s["sort"] == "passage" and f"{reader}/{code}" in key["shown"]:
                    turns = key["shown"][f"{reader}/{code}"]
                    turns, orders = (turns, s["orders"]) if reader in packet.SORTERS else ([turns], [s["orders"][key["asked"][code]]])
                    first += [t == o for t, o in zip(turns, orders)]
            self.assertAlmostEqual(sum(first) / len(first), 0.5, delta=0.2 if reader in packet.RECALLERS else 0.1)

    def test_report(self):
        names = "score", "report", "--author", "author", "--reserve", "reserve", "--sorting", "sorted"
        said = self.case.do(study, "report", *names)
        self.assertIn("Reading step 2 is due.", said)
        text = self.case.at("report/report.md").read_text(encoding="utf8")
        for line in ("| Báb |", "| 25% |", "By the plan's first wording of the verdict, on this count: support"):
            self.assertIn(line, text)

    def test_refusals(self):
        again = self.case.do(study, "census", "collection", "census")
        self.assertIn("Choose a new destination", again)
        self.assertIn("exists", self.case.do(packet, "sorting", "collection", "census", "fold", "sort-prompts", "new-key"))
        self.assertFalse(self.case.at("new-key").exists())
        wrong = self.case.do(study, "score", "collection", "census", "plant", "fold", "elsewhere")
        self.assertIn("holds the stage plant, not fold", wrong)
        self.case.do(study, "census", "collection", "second-census")
        votes = self.case.at("second-census/votes.csv")
        text = votes.read_text(encoding="utf8")
        votes.write_text(text.replace("V00001", "V00000"), encoding="utf8")
        self.assertIn("has changed since", self.case.do(packet, "cuts", "collection", "second-census", "p", "k"))
        votes.write_text(text, encoding="utf8")
        seal = self.case.data("second-census/seal.json")
        seal["programs"]["wording.py"] = "0" * 64
        study.write(self.case.at("second-census/seal.json"), seal)
        self.assertIn("Repeat with --changed REASON", self.case.do(packet, "cuts", "collection", "second-census", "p", "k"))
        self.assertIn("prompts:", self.case.do(packet, "cuts", "collection", "second-census", "p", "k", first=("--changed", "a test")))
        self.assertIn("do not belong together", self.case.do(study, "plant", "collection", "second-census", "fold", "q", first=("--changed", "a test")))

    def test_a_repetition_gives_the_same_seals(self):
        for module, stage, folder, *names in (
            (study, "census", "census", "collection", "census-2"),
            (packet, "cuts", "cut-key", "collection", "census-2", "cut-prompts-2", "cut-key-2"),
            (packet, "cuts-score", "cuts", "cut-key-2", "cut-answers", "cuts-2"),
            (study, "fold", "fold", "collection", "census-2", "cuts-2", "fold-2", "--folds", 300),
            (study, "plant", "plant", "collection", "census-2", "fold-2", "plant-2", "--trials", 20),
            (study, "score", "score", "collection", "census-2", "fold-2", "plant-2", "score-2"),
            (packet, "sorting", "sort-key", "collection", "census-2", "fold-2", "sort-prompts-2", "sort-key-2"),
            (packet, "sorting-score", "sorted", "collection", "census-2", "fold-2", "sort-key-2", "sort-answers", "sorted-2"),
        ):
            self.case.do(module, stage, *names)
            one, two = (self.case.at(f"{folder}{again}/seal.json").read_bytes() for again in ("", "-2"))
            self.assertEqual(one, two, stage)


class Fails(Trial):
    """The author minds custom and the ear, and never a neighbour's sense."""

    seed, choose = "fails", staticmethod(ear(0))

    @classmethod
    def special(cls):
        cls.closed = {r[0] for r in cls.records if study.share(r[1]) == 2}
        return {"aside": [r[1] for r in cls.records if study.share(r[1]) < 2][:9], "broken": cls.closed}

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.debug = cls.case.do(study, "debug", "collection", "debug")

    def test_against_a_net_habit(self):
        self.assertEqual(self.result["verdict"], "against a net habit of one in four", self.result)
        self.assertFalse(self.result["reserve_unlocked"])
        self.assertIn("fewer than one trial in twenty", self.result["net_quarter"])

    def test_the_reserve_was_never_read(self):
        """Its records cannot be decoded, and every stage ran."""
        self.assertGreater(len(self.closed), 1000)
        with self.assertRaises(UnicodeDecodeError):
            list(study.Source(self.case.at("collection")).records("reserve"))
        said = self.case.do(study, "reserve", "collection", "census", "fold", "score", "reserve")
        self.assertIn("The reserve stays closed", said)
        self.assertFalse(self.case.at("reserve").exists())

    def test_families_set_aside_are_only_debugged(self):
        aside = set(self.case.data("census/census.json")["set_aside"])
        self.assertEqual(len(aside), 9)
        self.assertEqual({r["record"] for r in study.rows_of(self.case.at("debug/pairs.csv"))}, aside, self.debug)
        self.assertFalse(aside & {r["record"] for r in study.rows_of(self.case.at("census/votes.csv"))})

    def test_the_sorting_can_be_done_after_a_miss(self):
        s = self.case.sort(sorter(self.world, 1))
        self.assertIn(s["verdict"], ("no support", "passes as planned, but custom kept together may explain it"), s)
        self.assertTrue(all(r["able"] for r in s["readers"].values()))
        said = self.case.do(study, "report", "score", "report", "--sorting", "sorted")
        self.assertIn("Reading step 2 is not due", said)

    def test_a_failed_cutting_check(self):
        """The count is inconclusive, Persian is dropped and Arabic stays for the sorting."""
        for path in self.case.at("cut-answers").rglob("cuts-*.json"):
            target = self.case.at("bad-answers") / path.relative_to(self.case.at("cut-answers"))
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(path.read_text(encoding="utf8").replace("yes", "no", 20), encoding="utf8")
        self.case.do(packet, "cuts-score", "cut-key", "bad-answers", "bad-cuts")
        cuts = self.case.data("bad-cuts/cuts.json")
        self.assertEqual((cuts["passed"], cuts["languages"]), ({"Arabic": False, "Persian": False}, {"Arabic": True, "Persian": False}))
        r = self.result
        got = study.verdict(r["main"], r["planned_conditions"], r["limits"], cuts, r["safeguards_hold"], 0)
        self.assertEqual((got["verdict"], got["why"]), ("inconclusive", ["the cutting check fails for Arabic"]))


class Genres(Trial):
    """Whole records lean one way. The planned test passes, and no pair looks at its neighbour."""

    seed, choose = "genres", staticmethod(ear(0, genre))

    def test_a_safeguard_takes_the_pass_away(self):
        r = self.result
        self.assertEqual(r["as_first_planned"]["verdict"], "support", r)
        self.assertEqual(r["verdict"], "passes as planned, but a safeguard leaves another explanation open")
        self.assertFalse(r["safeguards_hold"][Safeguards.DISTANT])
        self.assertFalse(r["reserve_unlocked"])


class Small(Trial):
    """Too little text for any verdict."""

    seed, n, taught, phrases, choose = "small", 500, 4, 0, staticmethod(ear(0.3))

    def test_inconclusive(self):
        self.assertEqual(self.result["verdict"], "inconclusive")
        self.assertTrue(any("combinations can be scored" in why for why in self.result["why"]), self.result["why"])
        self.assertIsNone(self.limits()["against"])
        self.assertIn("unknown", self.result["net_quarter"])
        self.assertIn("inconclusive", self.case.do(study, "report", "score", "report"))

    def test_side_runs(self):
        """The plan's first wording and a wider notion of a copy, with the same answers about cuts."""
        for rules in ("plan", "short"):
            for stage, *names in (
                ("census",), ("fold", f"{rules}-census", "cuts"), ("plant", f"{rules}-census", f"{rules}-fold"),
                ("score", f"{rules}-census", f"{rules}-fold", f"{rules}-plant"),
            ):
                more = {"fold": ("--folds", 100), "plant": ("--trials", 5)}.get(stage, ())
                said = self.case.do(study, stage, "collection", *names, f"{rules}-{stage}", *more, first=("--rules", rules))
                self.assertNotIn("refused", said)
            self.assertEqual(self.case.data(f"{rules}-score/result.json")["rules"], rules)
        self.case.do(study, "report", "score", "three-reports", "--beside", "plan-score", "short-score")
        text = self.case.at("three-reports/report.md").read_text(encoding="utf8")
        self.assertIn("`--rules plan`", text)
        self.assertIn("`--rules short`", text)
        mixed = self.case.do(study, "fold", "collection", "census", "cuts", "mixed", first=("--rules", "plan"))
        self.assertIn("differ from the census", mixed)


class Commands(unittest.TestCase):
    def test_every_line_of_the_list_runs_as_written(self):
        blocks = re.findall(r"```sh\n(.*?)```", (HERE / "commands.md").read_text(encoding="utf8"), re.S)
        lines = [line.split() for block in blocks for line in block.splitlines()]
        more = {"fold": ("--folds", 100), "plant": ("--trials", 5)}
        world, ran = World("commands", groups=10, pairs=40, noise=0.25), []
        with tempfile.TemporaryDirectory(dir=HERE) as home:
            records = pinned(world.records(500, ear(0.3), taught=4, phrases=1)) + pinned(world.records(90, custom), "AB")
            write_collection(Path(home) / "collection", records, aside=[records[0][1], records[1][1]])
            for python, b, program, *words in lines:
                self.assertEqual((python, b, (HERE.parent.parent / program).exists()), ("python3", "-B", True), program)
                module = {"study.py": study, "packet.py": packet}.get(Path(program).name)
                if module:
                    words = [w.replace(".work/collection", f"{home}/collection").replace(".work/opus-fourth", home) for w in words]
                    stage = words[2] if words[0] == "--rules" else words[0]
                    if stage in ("cuts-score", "sorting-score"):
                        number, reply = ("02-cut", cutter) if stage == "cuts-score" else ("09-sort", sorter(world, 1))
                        answer(f"{home}/{number}-prompts", f"{home}/{number}-answers", reply)
                    said = run(module, *words, *more.get(stage, ()))
                    self.assertEqual("refused" in said, stage == "reserve", f"{' '.join(words)}\n{said}")
                    ran.append(stage)
            self.assertIn("`--rules short`", (Path(home) / "11-report/report.md").read_text(encoding="utf8"))
        self.assertEqual(len(ran), 20)


class Turned(unittest.TestCase):
    """What is chosen and counted must not depend on any order."""

    @staticmethod
    def count(turn, copies=0):
        """The same invented text with the same words in the same places, but for the orders."""

        def choose(world, chosen, record):
            return [(record * 7 + i * i) % 5 % 2 ^ turn(p.a) for i, p in enumerate(chosen)]

        records = pinned(World("turned", groups=6, pairs=15, noise=0.25).records(900, choose, taught=4, phrases=1))
        records += [(f"BH{90000 + i}", f"copy {i}", "BH", "Ara", r[4]) for i, r in enumerate(records[:copies], 1)]
        s = Study(records)
        return s, *quick(s)

    def test_turning_every_pair_changes_nothing(self):
        one, rows, count, got = self.count(lambda word: 0)
        two, turned, again, same = self.count(lambda word: 1)
        self.assertGreater(len(rows), 200)
        self.assertEqual((rows, one.why, count.edges), (turned, two.why, again.edges))
        self.assertTrue(all(count.places[n].order != again.places[n].order for e in count.edges for n in e[:2]))
        for name in ("n", "in_step", "expected"):
            self.assertEqual(got["main"][name], same["main"][name])

    def test_turning_some_pairs_turns_their_votes(self):
        _, rows, count, _ = self.count(lambda word: 0)
        _, turned, again, _ = self.count(lambda word: int(word[0] in "جدرزس"))
        self.assertEqual((rows, count.edges), (turned, again.edges))
        one_end = 0
        for edge in count.edges:
            a, b = (count.places[n].order != again.places[n].order for n in edge[:2])
            self.assertEqual(count.shuffles.seen(edge) != again.shuffles.seen(edge), a != b)
            one_end += a != b
        self.assertGreater(one_end, 50)

    def test_copies_change_nothing(self):
        """300 records are copied whole. Only the choice among independent places may differ."""
        one, rows, _, _ = self.count(lambda word: 0)
        two, more, _, _ = self.count(lambda word: 0, copies=300)
        self.assertEqual(len(one.places.all), len(two.places.all))
        self.assertEqual({one.title(t) for t in one.free}, {two.title(t) for t in two.free})

        def facts(rows):
            return {
                (int(r["record"][2:]) % 90000, r["pair_a"], r["pair_b"]): [r[k] for k in ("xu", "xv", "yu", "yv", "clear", "sound")]
                for r in rows
            }

        rows, more = facts(rows), facts(more)
        self.assertTrue({frozenset(k[1:]) for k in rows} == {frozenset(k[1:]) for k in more})
        same = rows.keys() & more.keys()
        self.assertGreater(len(same), 0.6 * len(rows))
        self.assertEqual([k for k in same if rows[k] != more[k]], [])


def quick(s, cut=1):
    """The main count and its safeguards without files. Returns the rows, the count and the results."""
    chosen, rows = s.describe(s.text, s.places, s.votes, "V")
    usable = [r for r in study.scorable(s, rows, BOTH) if r["clear"] >= cut]
    vote, ids = {r["id"]: v for r, v in zip(rows, chosen)}, {r["id"] for r in usable}
    both = [(v, r) for v, r in zip(chosen, rows) if r["id"] in ids]
    count = study.Count(s, s.text, s.places, [v for v, _ in both], [r for _, r in both])
    guard = Safeguards(s, count, study.distant(s, usable, vote, cut))
    flags = list(map(count.shuffles.seen, count.edges + guard.far))
    return rows, count, {"main": count.compare(), **guard.told(flags)}


def look():
    scene, times = sys.argv[2], int(sys.argv[3])
    groups, size, records, taught = map(int, sys.argv[4:8])
    for t in range(times):
        start, world = time.time(), World(f"look {scene} {t}", groups=groups, pairs=size, noise=0.25)
        choose = SCENES.get(scene) or ear(float(scene))
        got = quick(Study(pinned(world.records(records, choose, taught=taught))))[2]
        m = got.pop("main")
        line = f"n {m['n']}  gain {m['gain']:+.3f}  p {m['p']:.4f}  interval {m['interval'][0]:+.3f} {m['interval'][1]:+.3f}"
        for name, c in got.items():
            line += f"  | {name.split()[0]} {'/'.join(map(str, c['n']))} {' '.join(f'{g:+.3f}' for g in c['gains'])} p {c['p']:.4f}"
        print(f"{line}  {time.time() - start:.0f} s", flush=True)


def prompts():
    """Print the end of one prompt of each kind."""
    with tempfile.TemporaryDirectory(dir=HERE) as home:
        world = World("prompts", groups=8, pairs=12, noise=0.25)
        case = Case(home, pinned(world.records(500, ear(0.3), taught=4, phrases=1)))
        case.count(trials=2)
        print(case.do(packet, "sorting", "collection", "census", "fold", "sort-prompts", "sort-key"))
        for kind in ("cuts", "kinds", "sorting", "memory"):
            path = sorted(Path(home).rglob(f"{kind}-01.md"))[0]
            print(f"== {path.parent.name}/{path.name}\n{path.read_text(encoding='utf8')[-700:]}")


def timing():
    """Every counting stage on about this many million words, invented."""
    with tempfile.TemporaryDirectory(dir=HERE) as home:
        start, world = time.time(), World("timing", groups=120, pairs=40, plain=30000, noise=0.25, skew=3)
        case = Case(home, pinned(world.records(int(float(sys.argv[2]) * 2000), ear(0.1), taught=15, passages=6, phrases=1)))
        print(f"written in {time.time() - start:.0f} s", flush=True)
        do = case.do

        def timed(module, stage, *names, first=()):
            start = time.time()
            said = do(module, stage, *names, first=first)
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << (30 if sys.platform == "darwin" else 20))
            print(f"{stage}: {time.time() - start:.0f} s, peak {peak:.2f} GB\n{said[:600]}", flush=True)
            return said

        case.do = timed
        case.count(folds=2000, trials=100)
        case.sort(sorter(world, 0.8))
        print(json.dumps(case.data("census/census.json"), ensure_ascii=False)[:1200])


if __name__ == "__main__":
    {"--look": look, "--prompts": prompts, "--timing": timing}.get("".join(sys.argv[1:2]), unittest.main)()

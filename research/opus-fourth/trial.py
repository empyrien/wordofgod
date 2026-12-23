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
import shutil
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from invent import World, pinned, write_collection  # noqa: E402
import packet  # noqa: E402
from shuffle import Shuffles, generator  # noqa: E402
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
        return out if reader.startswith("sorter") else {code: 1 + int(rng.random() * 2) for code in out}  # recallers guess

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

    def must(self, module, stage, *names, first=()):
        said = self.do(module, stage, *names, first=first)
        if said.startswith("refused"):
            raise RuntimeError(f"{stage} {said}")
        return said

    def count(self, folds=300, trials=20):
        """Every stage of the primary run up to the score."""
        self.must(study, "census", "collection", "census")
        self.must(packet, "cuts", "collection", "census", "cut-prompts", "cut-key")
        answer(self.at("cut-prompts"), self.at("cut-answers"), cutter)
        self.must(packet, "cuts-score", "cut-prompts", "cut-key", "cut-answers", "cuts")
        self.must(study, "fold", "collection", "census", "cuts", "fold", "--folds", folds)
        self.must(study, "plant", "collection", "census", "fold", "plant", "--trials", trials)
        self.must(study, "score", "collection", "census", "fold", "plant", "score")
        return self.data("score/result.json")

    def compare(self, rules, folds=100, trials=5):
        """A comparison run with the primary run's cutting check."""
        first = "--rules", rules
        self.must(study, "census", "collection", f"{rules}-census", first=first)
        self.must(study, "fold", "collection", f"{rules}-census", "cuts", f"{rules}-fold", "--folds", folds, first=first)
        self.must(study, "plant", "collection", f"{rules}-census", f"{rules}-fold", f"{rules}-plant", "--trials", trials, first=first)
        self.must(study, "score", "collection", f"{rules}-census", f"{rules}-fold", f"{rules}-plant", f"{rules}-score", first=first)
        return self.data(f"{rules}-score/result.json")

    def sort(self, reply, name="sort"):
        """The sorting, from prompts to result."""
        if not self.at("sort-key").exists():
            self.must(packet, "sorting", "collection", "census", "fold", "sort-prompts", "sort-key")
        answer(self.at("sort-prompts"), self.at(f"{name}-answers"), reply)
        return self.sorted(name)

    def sorted(self, name):
        self.must(packet, "sorting-score", "collection", "census", "fold", "sort-prompts", "sort-key", f"{name}-answers", f"{name}ed")
        return self.data(f"{name}ed/result.json")


class Trial(unittest.TestCase):
    """One invented collection for all tests of a class."""

    seed, groups, pairs, n, taught, phrases, choose = "trial", 10, 40, 3600, 8, 1, staticmethod(custom)

    @classmethod
    def setUpClass(cls):
        home = tempfile.TemporaryDirectory(dir=HERE)
        cls.addClassCleanup(home.cleanup)
        cls.world = World(f"second pass {cls.seed}", groups=cls.groups, pairs=cls.pairs, noise=0.25)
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
        return pinned(second.records(900, ear(0), taught=2), "AB")

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.case.must(study, "author", "collection", "census", "fold", "score", "author")
        cls.case.must(study, "reserve", "collection", "census", "fold", "plant", "score", "reserve", "--trials", 20)
        cls.sorted = cls.case.sort(sorter(cls.world, 1))

    def test_the_searched_part_passes(self):
        self.assertEqual((self.result["run"], self.result["verdict"]), ("primary", study.PASSED), self.result["why"])
        self.assertEqual(self.result["as_first_planned"]["verdict"], "support")
        self.assertGreaterEqual(self.result["main"]["n"], 1000)
        self.assertEqual(self.result["main"]["n"], self.limits()["denominator"])
        self.assertTrue(self.result["reserve_unlocked"])

    def test_planted_habits_mean_what_the_plan_means(self):
        limits = self.limits()
        steps = {h: limits["planted"][str(h)] for h in study.LEVELS}
        for h, s in steps.items():
            self.assertAlmostEqual(s["reads_as"], h / 100, delta=0.05)
            self.assertGreaterEqual(s["detected"], s["all_three"])
            self.assertGreaterEqual(s["all_three"], s["passing"])
        self.assertGreaterEqual(steps[33]["detected"], 0.8)
        self.assertAlmostEqual(limits["gain_of_planted_quarter"], limits["wanted_gain_of_a_quarter"], delta=0.01)
        self.assertLess(limits["against"], (limits["mean_of_shuffles"] + limits["wanted_gain_of_a_quarter"]) * limits["denominator"])

    def test_another_author_who_keeps_custom(self):
        data = self.case.data("author/result.json")
        self.assertEqual((data["does_it"], data["as_large"]), ("not shown", "no"), data)

    def test_the_reserve_opens_and_is_scored_once_only(self):
        data = self.case.data("reserve/result.json")
        self.assertGreater(data["main"]["gain"], 0, data)
        here = {frozenset((r["pair_a"], r["pair_b"])) for r in study.rows_of(self.case.at("score/orders.csv"))}
        there = {frozenset((r["pair_a"], r["pair_b"])) for r in study.rows_of(self.case.at("reserve/orders.csv"))}
        self.assertFalse(here & there)
        for name, parts in (("reserve/orders.csv", {2}), ("census/votes.csv", {0, 1})):
            self.assertEqual({study.share(r["record"]) for r in study.rows_of(self.case.at(name))}, parts)

    def test_good_sorters_pass(self):
        s = self.sorted
        self.assertEqual(s["verdict"], "passes", s["readers"])
        self.assertGreater(len(s["leads"]["passages"]), s["leads"]["expected"])
        self.assertTrue(s["memory"]["examined"])
        self.assertGreaterEqual(s["memory"]["asked_of_each"], 200)

    def test_missing_answers_count_as_no_gain(self):
        answer(self.case.at("sort-prompts"), self.case.at("few-answers"), sorter(self.world, 1))
        files = sorted(self.case.at("few-answers/sorter-1").iterdir())
        files[0].write_text("I sorted them all, but here is no object.", encoding="utf8")
        few = self.case.sorted("few")
        self.assertEqual({r["problem"] for r in study.rows_of(self.case.at("fewed/problems.csv"))}, {"no JSON object"})
        self.assertEqual(few["denominator"], self.sorted["denominator"])
        self.assertEqual([r["missing_sets"] for r in few["readers"].values()], [packet.ROUND, 0])
        self.assertLess(few["readers"]["sorter-1"]["answered"], few["denominator"])
        self.assertEqual(few["readers"]["sorter-2"]["answered"], few["denominator"])
        for path in files[1:2]:
            path.unlink()
        shutil.rmtree(self.case.at("fewed"))
        self.assertTrue(self.case.sorted("few")["verdict"].startswith("no result: a sorter"))

    def test_no_answers_about_memory_no_pass(self):
        """The recallers send nothing, or too little."""
        for name, gone in (("mute", "*.json"), ("half", "memory-1-*.json")):
            answer(self.case.at("sort-prompts"), self.case.at(f"{name}-answers"), sorter(self.world, 1))
            for path in self.case.at(f"{name}-answers/recaller-2").glob(gone):
                path.unlink()
            got = self.case.sorted(name)
            self.assertEqual(got["verdict"], "no result: memory could not be examined")
            self.assertGreater(got["memory"]["missing_by_each"][1], 0)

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
                out = {c: 1 + (key["sets"][key["asked"][c][0]]["orders"][key["asked"][c][1]] ^ key["shown"][f"{reader}/{c}"]) for c in out}
            return out

        self.assertTrue(self.case.sort(all_known, "void")["verdict"].startswith("void"))

    def test_poor_sorters_have_no_result(self):
        self.assertTrue(self.case.sort(sorter(self.world, 0.1), "poor")["verdict"].startswith("no result: a sorter"))

    def test_the_prompts_hold_no_key(self):
        key = self.case.data("sort-key/sorting-key.json")
        for folder in ("cut-prompts", "sort-prompts"):
            for path in self.case.at(folder).rglob("*"):
                if path.is_file():
                    self.assertEqual(path.suffix, ".md")
                    self.assertIsNone(re.search(r"B[BH]\d{5}|folded|free|order was", path.read_text(encoding="utf8").split("\n## ")[-1]), path)
        self.assertEqual({p.name[:5] for p in self.case.at("cut-prompts/cutter-1").iterdir()}, {"cuts-"})
        self.assertEqual({p.name[:5] for p in self.case.at("cut-prompts/kind-1").iterdir()}, {"kinds"})
        for reader in packet.SORTERS + packet.RECALLERS:
            first = []
            for name, turns in key["shown"].items():
                if name.startswith(reader):
                    code = name.split("/")[1]
                    s, at = (key["sets"][key["asked"][code][0]], key["asked"][code][1]) if code[0] == "M" else (key["sets"][code], None)
                    if s["sort"] == "passage":
                        first += [t == o for t, o in zip(turns, s["orders"])] if at is None else [turns == s["orders"][at]]
            self.assertAlmostEqual(sum(first) / len(first), 0.5, delta=0.1)
        for name, sheets in key["sheets"].items():  # no sheet shows one passage twice
            passages = [key["asked"][c][0] for c in sheets if c[0] == "M"]
            self.assertEqual(len(passages), len(set(passages)), name)

    def test_report(self):
        said = self.case.must(study, "report", "score", "report", "--author", "author", "--reserve", "reserve", "--sorting", "sorted")
        self.assertIn("Reading step 2 is due.", said)
        text = self.case.at("report/report.md").read_text(encoding="utf8")
        for line in ("(primary run)", "| Báb |", "| 25% |", "Detection is no pass.", "By the plan's first wording of the verdict, on this count: support"):
            self.assertIn(line, text)

    def test_a_repetition_gives_the_same_seals(self):
        for module, stage, folder, *names in (
            (study, "census", "census", "collection", "census-2"),
            (packet, "cuts", "cut-key", "collection", "census-2", "cut-prompts-2", "cut-key-2"),
            (packet, "cuts-score", "cuts", "cut-prompts-2", "cut-key-2", "cut-answers", "cuts-2"),
            (study, "fold", "fold", "collection", "census-2", "cuts-2", "fold-2", "--folds", 300),
            (study, "plant", "plant", "collection", "census-2", "fold-2", "plant-2", "--trials", 20),
            (study, "score", "score", "collection", "census-2", "fold-2", "plant-2", "score-2"),
            (packet, "sorting", "sort-key", "collection", "census-2", "fold-2", "sort-prompts-2", "sort-key-2"),
            (packet, "sorting-score", "sorted", "collection", "census-2", "fold-2", "sort-prompts-2", "sort-key-2", "sort-answers", "sorted-2"),
        ):
            self.case.must(module, stage, *names)
            one, two = (self.case.at(f"{folder}{again}/seal.json").read_bytes() for again in ("", "-2"))
            self.assertEqual(one, two, stage)


class Fails(Trial):
    """The author minds custom and the ear, and never a neighbour's sense."""

    seed, choose = "fails", staticmethod(ear(0))

    @classmethod
    def special(cls):
        cls.closed = {r[0] for r in cls.records if study.share(r[1]) == 2}
        return {"aside": [r[1] for r in cls.records if study.share(r[1]) < 2][:9], "broken": cls.closed}

    def test_a_uniform_quarter_would_have_shown(self):
        self.assertEqual(self.result["verdict"], study.LITTLE, self.result["why"])
        self.assertFalse(self.result["reserve_unlocked"])
        self.assertIn("fewer than one trial in twenty", self.result["net_quarter"])
        for word in ("intention", "how many passages", "cancel"):
            self.assertIn(word, self.result["meaning"])

    def test_the_reserve_was_never_read(self):
        """Its records cannot be decoded, and every stage ran."""
        self.assertGreater(len(self.closed), 1000)
        with self.assertRaises(UnicodeDecodeError):
            list(study.Source(self.case.at("collection")).records("reserve"))
        said = self.case.do(study, "reserve", "collection", "census", "fold", "plant", "score", "reserve")
        self.assertIn("The reserve stays closed", said)
        self.assertFalse(self.case.at("reserve").exists())

    def test_a_forged_pass_does_not_open_the_reserve(self):
        """Someone writes a pass into the score and seals it again. The score is worked out anew and differs."""
        forged = self.case.at("forged")
        shutil.copytree(self.case.at("score"), forged)
        study.write(forged / "result.json", {**study.load(forged / "result.json"), "verdict": study.PASSED, "reserve_unlocked": True})
        self.assertIn("has changed since", self.case.do(study, "reserve", "collection", "census", "fold", "plant", "forged", "r"))
        note = study.load(forged / "seal.json")
        note["files"]["result.json"] = study.digest(forged / "result.json")
        study.write(forged / "seal.json", note)
        self.assertIn("does not come out the same", self.case.do(study, "reserve", "collection", "census", "fold", "plant", "forged", "r"))
        self.assertFalse(self.case.at("r").exists())

    def test_families_set_aside_are_only_debugged(self):
        self.case.must(study, "debug", "collection", "debug")
        aside = set(self.case.data("census/census.json")["set_aside"])
        self.assertEqual(len(aside), 9)
        self.assertEqual({r["record"] for r in study.rows_of(self.case.at("debug/pairs.csv"))}, aside)
        self.assertFalse(aside & {r["record"] for r in study.rows_of(self.case.at("census/votes.csv"))})

    def test_guessing_is_seldom_taken_for_memory(self):
        """200 pairs of recallers guess at random on one and the same key. One in twenty may look as if they knew."""
        if not self.case.at("sort-key").exists():
            self.case.must(packet, "sorting", "collection", "census", "fold", "sort-prompts", "sort-key")
        key, args = self.case.data("sort-key/sorting-key.json"), SimpleNamespace(collection=self.case.at("collection"), rules=GUARDED)
        s, rng, found = Study.of(args), generator("guessing"), []
        used = {n for v in s.votes.values() for n in (v.a, v.b)} | {n for one in key["sets"].values() for n in one.get("nodes", ())}
        shuffles = Shuffles(s.places.all, used, s.free, s.title)
        for _ in range(200):
            got = {r: {code: "12"[int(rng.random() * 2)] for code in key["asked"]} for r in packet.RECALLERS}
            found.append(packet.memory(key, got, key["sets"], s.places.all, shuffles)["p"])
        self.assertLess(sum(p <= 0.05 for p in found) / 200, 0.1)
        self.assertAlmostEqual(sum(p <= 0.5 for p in found) / 200, 0.5, delta=0.12)

    def test_the_sorting_can_be_done_after_a_miss(self):
        s = self.case.sort(sorter(self.world, 1))
        self.assertGreater(s["both"]["p"], 0.05)  # and so no pass, however able the readers
        self.assertNotIn("passes", s["verdict"])
        self.assertIn("Reading step 2 is not due", self.case.must(study, "report", "score", "report", "--sorting", "sorted"))

    def test_a_failed_cutting_check(self):
        """The count is inconclusive, Persian is dropped and Arabic stays for the sorting."""
        for path in self.case.at("cut-answers").rglob("cuts-*.json"):
            target = self.case.at("bad-answers") / path.relative_to(self.case.at("cut-answers"))
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(path.read_text(encoding="utf8").replace("yes", "no", 20), encoding="utf8")
        self.case.must(packet, "cuts-score", "cut-prompts", "cut-key", "bad-answers", "bad-cuts")
        cuts, r = self.case.data("bad-cuts/cuts.json"), self.result
        self.assertEqual(cuts["outcome"], {"Arabic": "fails", "Persian": "too few shown"})
        self.assertEqual(cuts["languages"], {"Arabic": True, "Persian": False})
        got = study.verdict("primary", r["main"], r["planned_conditions"], r["limits"], cuts, r["safeguards"], 0)
        self.assertEqual((got["verdict"], got["why"]), (study.OPEN, ["the cutting check fails for Arabic"]))


class Genres(Trial):
    """Whole records lean one way. The planned test passes, and no pair looks at its neighbour."""

    seed, choose = "genres", staticmethod(ear(0, genre))

    def test_a_safeguard_takes_the_pass_away(self):
        r = self.result
        self.assertEqual((r["as_first_planned"]["verdict"], r["verdict"], r["reserve_unlocked"]), ("support", study.UNSAFE, False), r["why"])
        self.assertEqual(r["safeguards"][Safeguards.DISTANT], "fails")


class Runs(unittest.TestCase):
    """Folders of other runs, collections or programs, on staged files."""

    @classmethod
    def setUpClass(cls):
        homes = [tempfile.TemporaryDirectory(dir=HERE) for _ in range(2)]
        for home in homes:
            cls.addClassCleanup(home.cleanup)
        worlds = [World(f"runs {name}", groups=10, pairs=40, noise=0.25) for name in "ab"]
        a, b = ([*pinned(w.records(500, ear(0.3), taught=4))] for w in worlds)
        closed = {r[0] for r in a if study.share(r[1]) == 2}
        cls.a, cls.b = Case(homes[0].name, a, broken=closed), Case(homes[1].name, b)
        cls.result = cls.a.count(folds=100, trials=5)
        cls.b.count(folds=100, trials=5)
        cls.plan, cls.short = cls.a.compare("plan"), cls.a.compare("short")
        for name in ("census", "cuts", "fold", "plant", "score"):
            shutil.copytree(cls.b.at(name), cls.a.at(f"other-{name}"))

    def refused(self, reason, stage, *names, rules=(), module=study):
        """Refused with and without --changed, and nothing is left that a later stage would take."""
        for first in (rules, (*rules, "--changed", "a test")):
            said = self.a.do(module, stage, "collection", *names, "nowhere", first=first)
            self.assertRegex(said, f"^refused: .*{reason}", (stage, names))
            self.assertFalse(self.a.at("nowhere/seal.json").exists())
            shutil.rmtree(self.a.at("nowhere"), ignore_errors=True)

    def test_the_runs_have_names(self):
        self.assertEqual([r["run"] for r in (self.result, self.plan, self.short)], ["primary", "comparison plan", "comparison short"])
        self.assertFalse(self.plan["reserve_unlocked"] or self.short["reserve_unlocked"])
        seal = self.a.data("plan-fold/seal.json")
        self.assertEqual((seal["run"], seal["borrowed"]), ("comparison plan", {"cuts": study.digest(self.a.at("cuts/seal.json"))}))
        self.assertNotIn("cuts", seal["rests"])
        self.assertEqual(self.a.data("fold/seal.json")["borrowed"], {})
        self.assertIn("COMPARISON PLAN RUN", self.a.must(study, "report", "plan-score", "plan-report", first=("--rules", "plan")))

    def test_folders_of_another_collection(self):
        apart, plan = "do not belong together", ("--rules", "plan")
        self.refused(apart, "fold", "census", "other-cuts")
        self.refused("not the primary run's cutting check for this collection", "fold", "plan-census", "other-cuts", rules=plan)
        self.refused(apart, "plant", "census", "other-fold")
        self.refused(apart, "score", "census", "fold", "other-plant")
        self.refused(apart, "score", "census", "other-fold", "plant")
        self.refused(apart, "author", "census", "fold", "other-score")
        self.refused("other archives, families or families set aside", "plant", "other-census", "other-fold")
        self.refused(apart, "sorting", "census", "other-fold", "prompts", module=packet)

    def test_folders_of_another_run(self):
        """A plan fold with a primary census is refused, even where the number of votes would agree."""
        plan = ("--rules", "plan")
        self.refused("belongs to the comparison plan run", "fold", "plan-census", "cuts")
        self.refused("belongs to the comparison plan run", "plant", "census", "plan-fold")
        self.refused("belongs to the comparison plan run", "score", "census", "fold", "plan-plant")
        self.refused("belongs to the primary run", "score", "plan-census", "plan-fold", "plant", rules=plan)
        self.refused("belongs to the comparison short run", "plant", "plan-census", "short-fold", rules=plan)
        self.refused("is not a finished stage|holds the stage", "fold", "census", "plan-fold")

    def test_only_the_primary_run_may_open_the_reserve(self):
        said = self.a.do(study, "reserve", "collection", "plan-census", "plan-fold", "plan-plant", "plan-score", "r", first=("--rules", "plan"))
        self.assertIn("Only the primary run", said)
        for score in ("plan-score", "other-score"):
            said = self.a.do(study, "reserve", "collection", "census", "fold", "plant", score, "r")
            self.assertRegex(said, "belongs to the comparison plan run|do not belong together")
        said = self.a.do(study, "reserve", "collection", "census", "fold", "plant", "score", "r", first=("--changed", "a test"))
        self.assertIn("Only the primary run, with unchanged programs", said)
        self.assertFalse(self.a.at("r").exists())  # and its records, which cannot be decoded, were never touched

    def test_changed_files_prompts_keys_and_answers(self):
        self.a.must(study, "census", "collection", "census-3")
        votes = self.a.at("census-3/votes.csv")
        text = votes.read_text(encoding="utf8")
        votes.write_text(text.replace("V00001", "V00000"), encoding="utf8")
        self.assertIn("has changed since", self.a.do(packet, "cuts", "collection", "census-3", "p", "k", first=("--changed", "a test")))
        votes.write_text(text, encoding="utf8")
        self.a.must(packet, "cuts", "collection", "census-3", "p", "k")
        prompt = next(iter(sorted(self.a.at("p/cutter-1").iterdir())))
        text = prompt.read_text(encoding="utf8")
        prompt.write_text(text.replace("yes", "Yes", 1), encoding="utf8")
        self.assertIn("is not the prompt", self.a.do(packet, "cuts-score", "p", "k", "cut-answers", "c", first=("--changed", "a test")))
        prompt.write_text(text, encoding="utf8")
        shutil.copytree(self.a.at("cut-answers"), self.a.at("a2"))
        one = next(iter(sorted(self.a.at("a2/cutter-1").iterdir())))
        one.write_text(one.read_text(encoding="utf8").replace("yes", "no", 1), encoding="utf8")
        for name, answers in (("c1", "cut-answers"), ("c2", "a2")):
            self.a.must(packet, "cuts-score", "p", "k", answers, name)
        self.assertEqual(self.a.data("c1/seal.json"), self.a.data("cuts/seal.json"))
        self.assertNotEqual(self.a.data("c1/seal.json")["files"], self.a.data("c2/seal.json")["files"])
        # A fold on the altered answers does not go with the limits that rest on the true ones.
        self.a.must(study, "fold", "collection", "census", "c2", "fold-c2", "--folds", 100)
        self.assertIn("do not belong together", self.a.do(study, "score", "collection", "census", "fold-c2", "plant", "x"))

    def test_changed_programs_are_excused_only_by_name(self):
        shutil.copytree(self.a.at("census"), self.a.at("old-census"))
        seal = self.a.data("old-census/seal.json")
        seal["programs"]["wording.py"] = "0" * 64
        study.write(self.a.at("old-census/seal.json"), seal)
        self.assertIn("Repeat with --changed REASON", self.a.do(packet, "cuts", "collection", "old-census", "p4", "k4"))
        self.a.must(packet, "cuts", "collection", "old-census", "p4", "k4", first=("--changed", "a slip in a list"))
        self.a.must(packet, "cuts-score", "p4", "k4", "cut-answers", "c4")
        self.assertEqual(self.a.data("c4/seal.json")["changed"], ["a slip in a list"])  # the reason travels on
        self.assertIn("do not belong together", self.a.do(study, "fold", "collection", "census", "c4", "f4", first=("--changed", "a test")))
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as stop:
            study.opened("primary", (self.a.at("c4"), "cuts"), strict=True)
        self.assertIn("rests on programs that were changed", str(stop.exception))

    def test_folders_may_move(self):
        shutil.copytree(self.a.at("census"), self.a.at("moved/one"))
        shutil.copytree(self.a.at("cuts"), self.a.at("moved/two"))
        self.a.must(study, "fold", "collection", "moved/one", "moved/two", "moved/three", "--folds", 100)
        self.assertEqual(self.a.data("moved/three/seal.json"), self.a.data("fold/seal.json"))

    def test_existing_folders_are_never_touched(self):
        self.assertIn("Choose a new destination", self.a.do(study, "census", "collection", "census"))
        self.assertIn("exists", self.a.do(packet, "cuts", "collection", "census", "cut-prompts", "new-key"))
        self.assertFalse(self.a.at("new-key").exists())

    def test_too_little_text_for_a_verdict(self):
        self.assertEqual(self.result["verdict"], study.OPEN)
        self.assertTrue(any("combinations can be scored" in why for why in self.result["why"]), self.result["why"])
        limits = self.a.data("plant/limits.json")
        self.assertIsNone(limits["against"])
        self.assertIn("unknown", self.result["net_quarter"])

    def test_the_report_keeps_the_runs_apart(self):
        self.a.must(study, "report", "score", "report", "--beside", "plan-score", "short-score")
        text = self.a.at("report/report.md").read_text(encoding="utf8")
        self.assertIn("For comparison only, the plan rules", text)
        self.assertIn("For comparison only, the short rules", text)
        self.assertIn("--beside is for comparison runs", self.a.do(study, "report", "score", "again", "--beside", "other-score"))


def torn(rng, records):
    """The same records with gaps in some paragraphs, and a third of them with a Persian word here and there."""
    out = []
    for n, (pin, family, author, language, paragraphs) in enumerate(records):
        new = []
        for text in paragraphs:
            words = text.split()
            if rng.random() < 0.2:
                at = 1 + int(rng.random() * (len(words) - 1))
                words.insert(at, ("...", "…", "[ ]", "انتهى", "* * *")[int(rng.random() * 5)])
            new.append(" ".join("از" if w == "من" and n % 3 == 0 else w for w in words))
        out.append((pin, family, author, "Per" if n % 3 == 0 else language, new))
    return out


class Commands(unittest.TestCase):
    """The whole list on a fresh collection with explicit gaps and Persian passages."""

    def test_every_line_of_the_list_runs_as_written(self):
        blocks = re.findall(r"```sh\n(.*?)```", (HERE / "commands.md").read_text(encoding="utf8"), re.S)
        lines = [line.split() for block in blocks for line in block.splitlines()]
        more = {"fold": ("--folds", 100), "plant": ("--trials", 5)}
        world, ran = World("second pass commands", groups=10, pairs=40, noise=0.25), []
        with tempfile.TemporaryDirectory(dir=HERE) as home:
            records = torn(world.rng, pinned(world.records(900, ear(0.3), taught=4, phrases=1)) + pinned(world.records(90, custom), "AB"))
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
            home = Path(home)
            self.assertIn("the short rules", (home / "11-report/report.md").read_text(encoding="utf8"))
            self.gaps_hold(home)
        self.assertEqual(len(ran), 20)

    def gaps_hold(self, home):
        """No neighbours, no passage and no next pair reach across a gap, on any stage or sheet."""
        gaps = {}
        for r in study.rows_of(home / "01-census/gaps.csv"):
            gaps.setdefault((r["record"], r["paragraph"]), []).append(r["after_word"])
        told = study.load(home / "01-census/census.json")["gaps"]
        self.assertGreater(told["paragraphs"], 300)
        self.assertEqual(set(told["signs"]), {"...", "[ ]", "انتهي", "* * *"})
        self.assertEqual(study.load(home / "plan-01-census/census.json")["gaps"]["paragraphs"], 0)  # the literal plan reads on
        votes, across = study.rows_of(home / "01-census/votes.csv"), 0
        self.assertIn("Persian", {r["passage"] for r in votes})
        for name in ("01-census/votes.csv", "plan-01-census/votes.csv"):
            across = sum(any(r["word_a"] <= g < r["word_b"] for g in gaps.get((r["record"], r["paragraph"]), ())) for r in study.rows_of(home / name))
            self.assertEqual(across > 0, name.startswith("plan"), name)
        for s in study.load(home / "09-sort-key/sorting-key.json")["sets"].values():
            if s["sort"] == "passage":
                first, last = s["words"][0], s["words"][-1]
                self.assertFalse(any(first <= g <= last for g in gaps.get((s["record"], s["paragraph"]), ())), s["record"])
                later = [g for (pin, n), at in gaps.items() if pin == s["record"] for g in [(n, w) for w in at] if g > (s["paragraph"], last)]
                self.assertTrue(all((p["paragraph"], p["word"]) <= min(later, default=(99, 0)) for p in s["next"]), (s["next"], later))
        extracts = "".join(p.read_text(encoding="utf8").split("## Extracts")[1] for p in (home / "02-cut-prompts/cutter-1").iterdir())
        self.assertIn("[…]", extracts)
        for sign in ("...", "…]…", "* * *", "[ ]"):
            self.assertNotIn(sign, extracts)


class Turned(unittest.TestCase):
    """What is chosen and counted must not depend on any order."""

    @staticmethod
    def count(turn, copies=0):
        """The same invented text with the same words in the same places, but for the orders."""

        def choose(world, chosen, record):
            return [(record * 7 + i * i) % 5 % 2 ^ turn(p.a) for i, p in enumerate(chosen)]

        records = pinned(World("second pass turned", groups=6, pairs=15, noise=0.25).records(900, choose, taught=6, phrases=1))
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
                (int(r["record"][2:]) % 90000, r["pair_a"], r["pair_b"]): [r[k] for k in ("xu", "xv", "yu", "yv", "side", "clear", "sound")]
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
    guard = Safeguards(s, count, study.distant(s, usable, vote, cut), 0)
    flags = list(map(count.shuffles.seen, count.edges + guard.far))
    return rows, count, {"main": count.compare(), **guard.told(flags)}


def look():
    scene, times = sys.argv[2], int(sys.argv[3])
    groups, size, records, taught = map(int, sys.argv[4:8])
    found = {"main": [], Safeguards.CUSTOM: [], Safeguards.DISTANT: []}
    for t in range(times):
        world = World(f"second look {scene} {t}", groups=groups, pairs=size, noise=0.25)
        got = quick(Study(pinned(world.records(records, SCENES.get(scene) or ear(float(scene)), taught=taught))))[2]
        for name in found:
            found[name].append(got[name]["p"])
        if times <= 12:
            m = got["main"]
            line = f"n {m['n']}  gain {m['gain']:+.3f}  p {m['p']:.4f}"
            for name in (Safeguards.CUSTOM, Safeguards.DISTANT):
                c = got[name]
                line += f"  | {name.split()[0]} {'/'.join(map(str, c['n'].values()))} {' '.join(f'{g:+.3f}' for g in c['gains'].values())} p {c['p']:.4f}"
            print(line, flush=True)
    for name, ps in found.items():
        print(f"{name}: of {times} worlds {sum(p <= 0.05 for p in ps)} have p at .05 or below and {sum(p <= 0.01 for p in ps)} at .01, lowest {min(ps):.4f}")


def prompts():
    """Print the end of one prompt of each kind."""
    with tempfile.TemporaryDirectory(dir=HERE) as home:
        world = World("prompts", groups=8, pairs=12, noise=0.25)
        case = Case(home, pinned(world.records(500, ear(0.3), taught=4, phrases=1)))
        case.count(trials=2)
        print(case.must(packet, "sorting", "collection", "census", "fold", "sort-prompts", "sort-key"))
        for kind in ("cuts-01", "kinds-01", "sorting-01", "memory-1-01"):
            path = sorted(Path(home).rglob(f"{kind}.md"))[0]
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
            print(f"{stage}: {time.time() - start:.0f} s, peak {peak:.2f} GB\n{said[:300]}", flush=True)
            return said

        case.do = timed
        case.count(folds=2000, trials=int(sys.argv[3]) if len(sys.argv) > 3 else 100)
        case.sort(sorter(world, 0.8))
        print(json.dumps(case.data("census/census.json"), ensure_ascii=False)[:900])


if __name__ == "__main__":
    {"--look": look, "--prompts": prompts, "--timing": timing}.get("".join(sys.argv[1:2]), unittest.main)()

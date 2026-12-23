"""Quick tests of every rule, on invented lines only. Run from the repository root.

    python3 -B research/opus-fourth/check.py              every test, some seconds
    python3 -B research/opus-fourth/check.py Links        one class

trial.py takes whole invented collections through the stages.
"""

from collections import Counter
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from invent import write_collection  # noqa: E402
import packet  # noqa: E402
from shuffle import Planter, Shuffles, arrange, balanced, generator, least, tally, trim, upper  # noqa: E402
import study  # noqa: E402
from study import Study  # noqa: E402
import wording  # noqa: E402
from wording import GUARDED, PLAN, Cutter, Index, Place, lean, sounds, tokens, written  # noqa: E402


def known(*words, start=900):
    """Three families that hold each word alone in a paragraph, so that it is attested."""
    return [(f"BH{start + i:05}", f"K{i}", "BH", "Ara", list(words)) for i in range(3)]


def texts(*paragraphs, start=1, author="BH", language="Ara"):
    """One family for each paragraph."""
    return [(f"{author}{i:05}", f"F{i}", author, language, [p]) for i, p in enumerate(paragraphs, start)]


def pairs(s, text=None):
    text = text or s.text
    return [s.title(p.type) for p in text.pairs]


class Words(unittest.TestCase):
    def test_every_character_as_in_the_project(self):
        wrong = [hex(n) for n in range(0x10000) if tokens(f"ب{chr(n)}ب") != study.inv.normalize(f"ب{chr(n)}ب").split()]
        self.assertEqual(wrong, [])

    def test_same_words_as_the_project(self):
        for raw in ("قَدْ أَشْرَقَت، الشَّمسُ (۱۲) و القَمَر!", "مى‌نماید گویند ﻻ ـ مؤمن", "غافلهٴ شيء هؤلاء ۀ", "abc 12", ""):
            self.assertEqual(tokens(raw), study.inv.normalize(raw).split())
            self.assertEqual([f for f, _ in written(raw)], tokens(raw))
        self.assertEqual(written("هُوَ العِلْمُ")[1], ("العلم", "العِلْمُ"))

    def setUp(self):
        few = "الارض ارض احد رحمة حكمة قدرة كرم بيان مال عباد حر زيت ذكر بيانك نور سان".split()
        self.vocab = dict.fromkeys(few, 5)
        self.vocab.update({"بحر": 90, "حكمتك": 40, "بحكمتك": 9, "رحمتك": 80, "وحي": 9, "را": 50, "راه": 9, "وزيت": 9, "مالك": 50})
        self.cutter = Cutter(self.vocab)

    def test_joined_and(self):
        for word, answer in {"والارض": 1, "واحد": 0, "وجهك": 0, "ولا": 1, "ولي": 0, "وزيت": 1, "وحي": 0, "وقشف": 0, "وبيانك": 1}.items():
            self.assertEqual(self.cutter.joined(word), bool(answer), word)
        self.assertFalse(Cutter({**self.vocab, "وزيت": 9}, PLAN).joined("وزيت"))  # commoner joined than alone

    def test_keys(self):
        cases = {
            "رحمتك": ("", "ك", "رحمة"), "كرمك": ("", "ك", "كرم"), "مالك": ("", "", "مالك"), "بحر": ("", "", "بحر"),
            "بحكمتك": ("ب", "ك", "حكمة"), "للعباد": ("ل", "ال", "عباد"), "بالبيان": ("ب", "ال", "بيان"),
            "قدره": ("", "", "قدرة"), "قدرت": ("", "", "قدرة"), "الارض": ("", "ال", "ارض"), "الله": ("", "ال", "الله"),
            "الواح": ("", "", "الواح"), "ذكره": ("", "ه", "ذكر"), "راه": ("", "ه", "را"),
        }
        for word, (prep, form, key) in cases.items():
            code = 0 if not form else 1 if form == "ال" else 2 + wording.PRONOUNS.index(form)
            if word == "راه":  # a particle is never a stem, so the road keeps its last letter
                self.assertEqual(self.cutter.cut(word, False), ("", 0, "راه"))
                continue
            self.assertEqual(self.cutter.cut(word, False), (prep, code, key), word)
        self.assertEqual(self.cutter.cut("كرمك", True), ("", 0, "كرمك"))  # Persian words keep theirs
        self.assertEqual(Cutter(self.vocab, PLAN).cut("رحمتك", False)[1], 0)  # the first wording lost this pair


class Pairs(unittest.TestCase):
    """The lines are invented. Several come from the twelve comments in the shape the reviewers gave them."""

    LONE = "الصيف الشتاء الروح الريحان العلم الحكمة البيان السماء الارض حديقتك بستانك حديقة بستان فتحت اغلق الابواب النوافذ بالروح ضيق سعة".split()

    def found(self, *paragraphs, extra=(), rules=GUARDED):
        s = Study(known(*self.LONE, *extra) + texts(*paragraphs), rules)
        return pairs(s), s

    def test_one_word_and_three_words_a_side(self):
        got, s = self.found("يا صاحب الصيف و الشتاء قد فتحت حديقتك الابواب و اغلق بستانك النوافذ لا تنظر الى ضيق بيوتك و سعة من في دارك")
        self.assertEqual(len(got), 2)
        self.assertEqual(sorted(got[0].split(" / ")), ["شتا", "صيف"])
        self.assertIn("حديقة", got[1])  # unequal members, as in the last clause, are missed

    def test_joined_and_separate_alike(self):
        a, b = self.found("قل بالروح و الريحان")[0], self.found("قل بالروح والريحان")[0]
        self.assertEqual(a, b)
        self.assertEqual(len(a), 1)

    def test_a_list_is_no_pair(self):
        got, s = self.found("في العلم و الحكمة و البيان ثم")
        self.assertEqual(got, [])
        self.assertEqual(s.text.tally["longer list", "Arabic"], 2)
        # In ordinary Arabic the plan's invented example repeats و and is lost as a list.
        self.assertEqual(self.found("بارك الصيف و الشتاء و العلم و الحكمة")[0], [])

    def test_what_cannot_be_halved(self):
        self.assertEqual(self.found("ما بين السماء و الارض")[0], [])
        self.assertEqual(len(self.found("في السماء و الارض")[0]), 1)

    def test_words_without_form_need_three_families(self):
        line = "چشم گریست و دل را شست"
        self.assertEqual(self.found(line)[0], [])
        twice = ["دیده دل و جان از او", "بهار دل و جان از تو"]
        self.assertEqual(self.found(*twice)[0], [])
        self.assertEqual(len(self.found(*twice, "نسیم جان و دل از ما")[0]), 3)

    def test_found_in_both_orders_or_not_at_all(self):
        # One member is never attested alone: the pair would be seen in one order only.
        for line in ("قل العلم والقشف ثم", "قل القشف والعلم ثم", "قل بالعلم و القشف ثم", "قل بالقشف و العلم ثم"):
            self.assertEqual(self.found(line)[0], [], line)
        for line in ("قل العلم و القشف ثم", "قل بالعلم و بالقشف ثم", "قل للروح والريحان ثم", "قل للريحان و الروح ثم", "قل بالبيان والحكمة ثم"):
            self.assertEqual(len(self.found(line, extra=("القشف", "بالقشف") if "بالقشف" in line else ())[0]), 1, line)

    def test_persian_words_mark_a_passage(self):
        s = self.found("چون الصيف و الشتاء در " + "في " * 14 + "العلم و الحكمة")[1]
        self.assertEqual([s.text.tag[p.pos] for p in s.text.pairs], [1, 0])


A, B = "في الليل و النهار من النائم و العامل ثم", "في الليل و النهار من العامل و النائم ثم"
FOUR = "الليل النهار النائم العامل ليل نهار نائم عامل".split()


def combination(s, first, second):
    """The words x, y, u, v of two pairs given by their written keys."""
    return [frozenset(s.names[wording.spell(k)] for k in m.split()) for m in (*first, *second)]


class Links(unittest.TestCase):
    def counts(self, s, skip=frozenset(), first=("ليل", "نهار"), second=("نائم", "عامل"), **more):
        words = combination(s, first, second)
        return Index(s.text, {k for w in words for k in w}).links(words, None, skip, **more)

    def test_a_passage_never_teaches_its_own_order(self):
        """Nine families hold only the phrase, in every way of writing و. All counts stay at zero."""
        for line in (A, B):
            joined = line.replace("و ", "و")
            for spelled in (line, joined):
                s = Study(known(*FOUR) + texts(*[f"{'قل ' * i}{spelled}" for i in range(1, 10)]))
                self.assertEqual(self.counts(s), (0, 0, 0, 0), spelled)
            # The same with members that are attested nowhere else, so that a joined و stays uncut.
            s = Study(texts(*[f"{'قل ' * i}{joined}" for i in range(1, 10)]))
            self.assertEqual(self.counts(s), (0, 0, 0, 0), joined)

    def test_the_first_wording_did_leak(self):
        s = Study(known(*FOUR) + texts(*[f"{'قل ' * i}{A}" for i in range(1, 10)]), PLAN)
        self.assertEqual(self.counts(s), (0, 0, 9, 0))  # step is read as a chain
        s = Study(known(*FOUR) + texts(*[f"{'قل ' * i}{B}" for i in range(1, 10)]), PLAN)
        self.assertEqual(self.counts(s), (0, 0, 0, 9))

    def test_one_partner_beyond_the_stretch_spoils_it(self):
        near = "النهار في " + "قل " * 7 + "الليل ثم النائم"
        far = "النهار في " + "قل " * 9 + "الليل ثم النائم"
        s = Study(known(*FOUR) + texts(near))
        self.assertEqual(self.counts(s), (0, 0, 0, 0))
        s = Study(known(*FOUR) + texts(far))
        self.assertEqual(self.counts(s), (1, 0, 0, 0))

    def test_own_family_copies_and_sources_do_not_count(self):
        line = "قد طلع نجم حين هبت ريح الليل على النائم في سكون"
        s = Study(known(*FOUR) + texts(line, "جاء الليل على مهل فهدا النائم بلا حلم", line + " ثم"))
        self.assertEqual(self.counts(s), (2, 0, 0, 0))  # the copy adds nothing
        self.assertEqual(self.counts(s, frozenset(["F2"])), (1, 0, 0, 0))
        self.assertEqual(self.counts(s, frozenset(["F1"])), (1, 0, 0, 0))  # nor does it stand in for its source
        # A folded item leaves out both sources and every copy of the line it was taken from.
        text = s.text
        p = next(i for i, k in enumerate(text.key) if s.names.words[k] == "ليل" and text.record(i)[1] == "F1")
        q = next(i for i in range(p, p + 5) if s.names.words[text.key[i]] == "نايم")
        self.assertEqual(self.counts(s, frozenset(["F1", "F2"]), seeds=((0, text, p, q),)), (0, 0, 0, 0))

    def test_families_that_share_a_line_count_as_one(self):
        """F2 repeats both lines of F1, F3 one of them. Only F4 has a line of its own."""
        one, two = "قد طلع نجم حين هبت ريح الليل على النائم في سكون", "ثم جاء الليل على مهل فهدا النائم بلا حلم هناك"
        s = Study(known(*FOUR) + texts(f"{one} {'قل ' * 30} {two}", f"{two} {'قد ' * 30} {one}", two, "حل الليل ونام النائم في داره وحده"))
        self.assertEqual(self.counts(s), (2, 0, 0, 0))
        for family, left in (("F1", 1), ("F2", 1), ("F3", 1), ("F4", 1)):
            self.assertEqual(self.counts(s, frozenset([family])), (left, 0, 0, 0), family)  # copies of a family's lines go with it

    def test_one_column_may_hold_alone(self):
        """x with u in 40 families and each other link in 5 is clear, though y goes with u as often as with v."""
        class Reach:
            reach = dict.fromkeys(range(4), 60)

        words = [frozenset([k]) for k in range(4)]
        self.assertEqual(lean((40, 5, 5, 5))[3], 2)
        self.assertFalse(wording.held(Reach, words, (40, 5, 5, 5)))
        self.assertTrue(wording.held(Reach, words, (40, 5, 5, 20)))

    def test_a_shared_word_is_removed(self):
        s = Study(known("سعة", "رحمة", "تمام", "نعمة", "قدرة", "قوة") + texts(
            "في سعة الرحمة و تمام النعمة من سعة القدرة و جلال القوة"))
        types = {p.type for p in s.text.pairs}
        self.assertEqual(len(types), 2)
        words, bars = wording.four(s.types, *types)
        self.assertNotIn(s.names["سعة"], frozenset().union(*words))
        self.assertIn(s.names["سعة"], frozenset().union(*bars))
        self.assertTrue(all(words))

    def test_sweep_against_brute_force(self):
        rng = generator("brute")
        letters = "الشمس القمر البحر النجم الدر الزهر الغصن الطير الدرج السطر".split()
        lines = [" ".join(letters[int(rng.random() * 10)] if rng.random() < 0.5 else "في" for _ in range(30)) for _ in range(120)]
        s = Study(texts(*lines), GUARDED._replace(copies=False))
        key, n = s.text.key, s.names
        for trial in range(60):
            four, pool = [], list(range(10))
            for size in (1, 1 + trial % 2, 1, 1 + trial % 3 // 2):
                four.append(frozenset(n[letters[pool.pop(int(rng.random() * len(pool)))][2:]] for _ in range(size)))
            slow = [set() for _ in range(4)]
            for link, (a, b) in enumerate(((0, 2), (0, 3), (1, 2), (1, 3))):
                rivals = frozenset().union(*(four[i] for i in range(4) if i not in (a, b)))
                for para in s.text.paras:
                    for p in range(para.start, para.end):
                        for q in range(p + 1, min(p + 11, para.end)):
                            if (key[p] in four[a] and key[q] in four[b]) or (key[p] in four[b] and key[q] in four[a]):
                                if rivals.isdisjoint(key[p - 10 : q + 11]):
                                    slow[link].add(s.text.record(p)[1])
            index = Index(s.text, frozenset().union(*four))
            self.assertEqual(index.links(four), tuple(map(len, slow)), trial)

    def test_ratio(self):
        self.assertEqual(lean((0, 0, 0, 0)), (0, 0.0, 0.0, -1))
        side, errors, ratio, level = lean((40, 5, 5, 5))
        self.assertEqual((side, level), (1, 2))
        self.assertAlmostEqual(ratio, 1.9966, places=4)  # ln(40.5 / 5.5)
        self.assertAlmostEqual(errors, ratio / (1 / 40.5 + 3 / 5.5) ** 0.5)
        self.assertEqual(lean((0, 0, 8, 0))[0], -1)


class Sound(unittest.TestCase):
    def lean(self, *words, forms=(1, 1)):
        names = wording.Names("")
        return sounds(names, [names[w] for w in words], forms)

    def test_rhyme_on_an_unwritten_vowel(self):
        s = self.lean("شمس", "قمر", "سلسبيل", "كوثر")
        self.assertEqual((s["sound"], s["last"]), (0, 1))  # the first wording kept this case

    def test_long_vowels_rhyme(self):
        s = self.lean("بصير", "ظل", "نور", "حرف")
        self.assertEqual(s["two"], 1)

    def test_a_shared_pronoun_takes_no_side(self):
        s = self.lean("رحمة", "كرم", "قدرة", "عز", forms=(wording.PRONOUNS.index("ك") + 2,) * 2)
        self.assertEqual(s["two"], 0)

    def test_even_links(self):
        self.assertTrue(self.lean("شمس", "درج", "قمر", "حطب")["even"])
        self.assertFalse(self.lean("شمس", "درس", "ظل", "نفس")["even"])


class Copies(unittest.TestCase):
    LINE = "قد جاء في الكتاب ذكر {} في زمن قديم من الدهر"

    def study(self, *lines):
        return Study(known("الليل", "النهار", "النور", "الظل") + texts(*lines))

    def test_a_quoted_line_is_one_place(self):
        one = self.LINE.format("الليل و النهار")
        s = self.study(*[one + " قل" * i for i in range(30)], "في الليل و النهار ثم")
        self.assertEqual(len(s.places.all), 2)
        self.assertEqual(s.places.all[s.places.of[0]].order, s.text.pairs[0].order)
        self.assertEqual(len(s.places.all[s.places.of[0]].families), 30)

    def test_copies_that_disagree_have_no_order(self):
        s = self.study(self.LINE.format("الليل و النهار"), self.LINE.format("النهار و الليل"))
        self.assertEqual([p.order for p in s.places.all], [None])

    def test_free_needs_three_independent_families_each_way(self):
        lines = [f"{'قل ' * i}الليل و النهار ثم" for i in (1, 2, 3)]
        copies = [self.LINE.format("النهار و الليل") + " قل" * i for i in range(9)]
        self.assertFalse(self.study(*lines, *copies).free)
        turned = [f"{'قد ' * i}النهار و الليل ثم" for i in (1, 2, 3)]
        self.assertTrue(self.study(*lines, *turned).free)


def places(*orders, kind=0, family="F"):
    """Bare places for tests of the shuffle."""
    return [Place(kind, o, frozenset([f"{family}{i}"]), f"{family}{i}", "BH", "Ara", 0, b"\1", f"{kind}/{i}", i) for i, o in enumerate(orders)]


class Shuffling(unittest.TestCase):
    def test_every_round_keeps_the_counts(self):
        rows = arrange(7, 5, 999, generator("a"))
        self.assertEqual(set(tally(rows, 999)), {5})
        shares = [bin(r).count("1") / 999 for r in rows]
        self.assertTrue(all(abs(s - 5 / 7) < 0.06 for s in shares), shares)

    def test_all_arrangements_are_equally_likely(self):
        rows = arrange(4, 2, 9999, generator("b"))
        columns = Counter(zip(*(bin(r)[2:].zfill(9999) for r in rows)))
        self.assertEqual(len(columns), 6)
        self.assertLess(sum((n - 1666.5) ** 2 / 1666.5 for n in columns.values()), 20)

    def test_tally_and_p(self):
        rng = generator("c")
        rows = [rng.getrandbits(50) for _ in range(23)]
        self.assertEqual(tally(rows, 50), [sum(r >> (49 - i) & 1 for r in rows) for i in range(50)])
        totals = [int(rng.random() * 40) for _ in range(999)]
        need = least(totals, 0.01)
        self.assertLessEqual(upper(need, totals), 0.01)
        self.assertGreater(upper(need - 1, totals), 0.01)

    def shuffles(self, ps, free, **more):
        return Shuffles(ps, range(len(ps)), free, str, **more)

    def test_a_fixed_pair_never_moves(self):
        ps = places(0, 0, 0, 0) + places(0, 1, 0, 1, kind=1)
        s = self.shuffles(ps, {1})
        edges = [(i, 4 + i, 0) for i in range(4)]
        self.assertTrue(all(map(s.moves, edges)))
        self.assertFalse(s.moves((0, 1, 0)))
        self.assertEqual(set(s.totals(edges)), {2})  # the counts are fixed, so is the sum
        self.assertEqual(s.compare(edges)["p"], 1.0)

    def star(self):
        """Six places of one pair, three each way. Places 0-2 have two neighbours, 3-5 have one."""
        ps = places(0, 0, 0, 1, 1, 1) + [p for k in range(1, 10) for p in places(0, kind=k, family=f"N{k}")]
        edges = [(i, 6 + i, 0) for i in range(6)] + [(i, 12 + i, 0) for i in range(3)]
        return ps, edges

    def test_planting_keeps_every_count(self):
        ps, edges = self.star()
        s = self.shuffles(ps, {0})
        planter = Planter(s, edges, {n: n for n in range(len(ps))})
        gains = []
        for t in range(300):
            flags = planter.trial(0.5, 0.999999, generator("star", t), t)
            self.assertEqual(sum(flags[:6]), 3)  # three of the six places may stand in this order, no more
            gains.append(sum(flags))
        self.assertGreater(sum(gains) / 300, 4.8)  # the shuffles average 4.5

    def test_a_lone_pair_ends_in_step_as_often_as_promised(self):
        orders = [i % 2 for i in range(400)]
        ps = places(*orders) + [p for k in range(1, 401) for p in places(0, kind=k, family=f"N{k}")]
        edges = [(i, 400 + i, i // 2 % 2) for i in range(400)]
        s = self.shuffles(ps, {0}, rounds=99)
        planter = Planter(s, edges, {n: n for n in range(len(ps))})
        for habit in (0.0, 0.25, 0.5):
            share = sum(sum(planter.trial(habit, 0.999999, generator("lone", habit, t), t)) for t in range(40)) / 16000
            self.assertAlmostEqual(share, (1 + habit) / 2, delta=0.02)
        share = sum(sum(planter.trial(0.5, 0.7, generator("poor", t), t)) for t in range(40)) / 16000
        self.assertAlmostEqual(share, 0.5 + 0.25 * 0.4, delta=0.02)  # weaker counts see less of it

    def test_three_neighbours_never_ask_for_the_impossible(self):
        ps = [p for k in range(3) for p in places(0, 1, 0, 1, kind=k, family=f"T{k}")]
        edges = [(i, 4 + i, 0) for i in range(4)] + [(4 + i, 8 + i, 0) for i in range(4)] + [(i, 8 + i, 0) for i in range(4)]
        s = self.shuffles(ps, {0, 1, 2}, rounds=99)
        planter = Planter(s, edges, {n: n % 4 * 10 + n // 4 for n in range(12)})
        flags = [planter.trial(0.98, 0.999999, generator("three", t), t) for t in range(50)]
        self.assertGreater(sum(map(sum, flags)) / 600, 0.9)

    def test_keeping_custom_together_is_not_step(self):
        """Half the passages follow custom in both pairs, the others follow nothing."""
        rng, ps, edges = generator("custom"), [], []
        for i in range(600):
            strict = rng.random() < 0.5
            pair = [0 if strict else int(rng.random() * 2) for _ in range(2)]
            for side, o in enumerate(pair):
                ps.append(Place((side, i // 20), o, frozenset([i]), i, "BH", "Ara", 0, b"\1", f"{i}", i))
            edges.append((2 * i, 2 * i + 1, int(i % 10 < 3)))  # custom is in step in seven of ten
        s = self.shuffles(ps, {p.type for p in ps})
        plain, even = s.compare(edges), balanced(s, edges, [0] * len(ps)).told(list(map(s.seen, edges)))
        self.assertLess(plain["p"], 0.05)
        self.assertGreater(even["p"], 0.05)
        self.assertGreater(even["gains"]["custom in step"], 0)
        self.assertLess(even["gains"]["custom out of step"], 0)

    def test_trim(self):
        edges = [(0, 1, 0), (2, 3, 0), (4, 5, 0)]
        kinds = {0: "a", 1: "b", 2: "c", 3: "d", 4: "e", 5: "f"}
        self.assertAlmostEqual(trim(edges, [0.5, 0.2, -0.1], kinds, drop=2), 0.05)


class Packets(unittest.TestCase):
    """What a reader sees, and what is read from an answer."""

    LINE = "قُلْ يا قَومِ بِالرَّحْمَةِ وَ الحِكْمَةِ ثُمَّ لِلْعِبادِ وَالبِلادِ مِن نُورِكَ وَكَرَمِكَ قالَ وَالأرضُ لَنا"

    @classmethod
    def setUpClass(cls):
        home = tempfile.TemporaryDirectory(dir=HERE)
        cls.addClassCleanup(home.cleanup)
        families = [f"F{i}" for i in range(30) if study.share(f"F{i}") < 2]
        single = "رحمة حكمة عباد بلاد نور كرم ارض".split()
        records = [(f"BH{i:05}", f, "BH", "Ara", single if i else [cls.LINE]) for i, f in enumerate(families[:4])]
        write_collection(Path(home.name) / "collection", records)
        cls.study = Study.of(SimpleNamespace(collection=Path(home.name) / "collection", rules=GUARDED))
        cls.group = cls.study.text.pairs
        cls.pages = packet.Pages(cls.study, [cls.group[0].pos])

    def test_nothing_in_a_member_tells_which_stood_first(self):
        seen = [[self.pages.member(p.pos + i * p.size, p.size) for i in (0, 1)] for p in self.group]
        self.assertEqual([[shown for shown, _ in two] for two in seen], [["الرحمة", "الحكمة"], ["العباد", "البلاد"], ["نورك", "كرمك"]])
        self.assertEqual(seen[1][0][1], "لِلْعِبادِ")  # the page is kept for the key

    def test_the_marked_passage(self):
        p = self.group[1]
        self.assertIn("ثُمَّ ⟦لِلْعِبادِ⟧ و⟦البِلادِ⟧ مِن", self.pages.around(p.pos, p.size))

    def test_one_brace_and_no_other_pair(self):
        """قال و الأرض is no pair, and yet it is blank, since و joins the two."""
        self.assertEqual(self.pages.blanked(self.group, self.group[1], "الف", "باء"), "قُلْ يا قَومِ […] ثُمَّ { 1 الف | 2 باء } مِن […] لَنا")

    def test_recall(self):
        hidden = self.pages.hidden(self.group)
        self.assertEqual(hidden, "قل يا قوم | | ثم | | من | | قال الارض لنا")
        for source, known in (
            ("قال و الأرض لنا", True), ("I know it: قُلْ يَا قَوْمِ", True), ("يا قوم ثم", False), ("", False), ("قل", False),
        ):
            self.assertEqual(packet.recalled(self.study, source, hidden), known, source)

    def test_columns(self):
        valid = packet.sorted_as({"S001": {"members": [0, 0, 0]}})
        for fine in ("121", "1 2 1", ["1", 2, 1]):
            self.assertEqual(valid("S001", {"A": fine, "same": 2})["A"], [0, 1, 0])
        for broken in ({"A": "12"}, {"A": ""}, {}, None, "121", {"A": None}, {"A": "1213"}, {"A": "1:2 1"}, {"A": 121}):
            self.assertIsNone(valid("S001", broken), broken)

    def test_the_packet_never_overwrites(self):
        with tempfile.TemporaryDirectory(dir=HERE) as home:
            with self.assertRaises(SystemExit):
                packet.folders(SimpleNamespace(prompts=home, key=Path(home) / "key"))
            self.assertFalse((Path(home) / "key").exists())


class Gates(unittest.TestCase):
    """The verdict, as a function of numbers alone."""

    CUTS = {"passed": {"Arabic": True, "Persian": False}}
    GOOD = {
        "accuracy": 0.62, "mean_of_shuffles": 0.5, "floor": 0.012, "sound_as_planned": {"n": 9, "p": 0.0001}, "needed": 1062, "against": 1015,
        "smallest": {"detected": 20, "all_three": 25, "passing": None}, "planted": {"25": {"pull": 0.3, "detected": 0.95, "all_three": 0.8, "passing": 0.4}},
    }

    def verdict(self, in_step, p, p_out=0.5, three=True, state="holds", lost=0, cuts=CUTS, n=2000, run="primary", **limits):
        gain = in_step / n - 0.5
        main = {"n": n, "in_step": in_step, "gain": gain, "p": p, "p_out_of_step": p_out, "interval": [gain - 0.02, gain + 0.02]}
        got = study.verdict(run, main, {"all": three}, {**self.GOOD, **limits}, cuts, {"check": state}, lost)
        self.assertEqual(got["reserve_unlocked"], got["verdict"] == study.PASSED and run == "primary")
        return got

    def test_each_outcome(self):
        self.assertEqual(self.verdict(1100, 0.001)["verdict"], study.PASSED)
        for state in ("fails", "cannot be examined"):
            got = self.verdict(1100, 0.001, state=state)
            self.assertEqual((got["verdict"], got["why"]), (study.UNSAFE, [f"check: {state}"]))
        self.assertEqual(self.verdict(1003, 0.4, three=False)["verdict"], study.LITTLE)
        self.assertEqual(self.verdict(930, 0.999, 0.001, three=False)["verdict"], study.CROSSED)
        self.assertEqual(self.verdict(1030, 0.09, three=False)["verdict"], study.OPEN)

    def test_no_comparison_run_unlocks_the_reserve(self):
        self.assertEqual(self.verdict(1100, 0.001, run="comparison plan")["verdict"], study.PASSED)

    def test_detection_is_not_called_a_pass(self):
        """A habit that p alone would show in 95 trials of 100 would pass in 40."""
        self.assertIn("p alone detects it in 95. 80 meet the plan's three conditions and 40 the safeguards too. Only the last would be a pass.", self.verdict(1003, 0.4, three=False)["detection"])

    def test_support_and_against_never_meet(self):
        for in_step in range(900, 1200, 10):
            for p in (0.001, 0.01, 0.02, 0.5):
                for three in (True, False):
                    for lost in (0, 40):
                        got = self.verdict(in_step, p, three=three, lost=lost)
                        if three:
                            self.assertNotEqual(got["verdict"], study.LITTLE)
                        if p <= 0.01 and not three:  # a gain too small or too narrow, but real
                            self.assertEqual(got["verdict"], study.OPEN)

    def test_a_failed_gate_ends_every_claim(self):
        for change in (
            {"n": 900}, {"accuracy": 0.54}, {"floor": None}, {"smallest": {"detected": None}}, {"sound_as_planned": {"n": 0}},
            {"sound_as_planned": {"n": 9, "p": 0.02}}, {"cuts": {"passed": {"Arabic": False}}},
        ):
            for in_step, p, p_out, three in ((1100, 0.001, 1, True), (1003, 0.4, 0.6, False), (930, 1, 0.001, False)):
                got = self.verdict(in_step, p, p_out, three=three, **change)
                self.assertEqual((got["verdict"], got["reserve_unlocked"], len(got["why"])), ("inconclusive", False, 1), change)

    def test_no_limit_no_against(self):
        got = self.verdict(1003, 0.4, three=False, against=None, why_no_against="Accuracy on real pairs is unknown.")
        self.assertEqual((got["verdict"], got["net_quarter"]), ("inconclusive", "Accuracy on real pairs is unknown."))
        self.assertEqual(got["as_first_planned"]["verdict"], "against")  # what the first wording would have said

    def test_an_undefined_habit_is_not_reported(self):
        for mean in (0.60, 0.65):  # the accuracy leads by too little, or not at all
            got = self.verdict(1100, 0.001, mean_of_shuffles=mean, floor=None)["as_first_planned"]
            self.assertEqual((got["verdict"], got["habit"], got["upper_limit"]), ("inconclusive", None, None))


if __name__ == "__main__":
    unittest.main()

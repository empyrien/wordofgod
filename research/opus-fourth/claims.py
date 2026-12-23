"""The auditors' invented examples as tests, one for each material claim. Run from the repository root.

    python3 -B research/opus-fourth/claims.py             every claim, some seconds
    python3 -B research/opus-fourth/claims.py Gaps        one class

decisions.md says which claims were right, which were already settled and which are left open.
Claims about folders and stages are tested in trial.py, on staged files.
"""

from collections import Counter
import contextlib
import io
from itertools import permutations, product
import json
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check import combination, known, pairs, places, texts  # noqa: E402
from invent import invented_words, write_collection  # noqa: E402
import lists  # noqa: E402
import packet  # noqa: E402
from shuffle import Planter, Shuffles, Weighed, custom, even_handed, generator  # noqa: E402
import study  # noqa: E402
from study import Study  # noqa: E402
import wording  # noqa: E402
from wording import GUARDED, PLAN, Cutter, Index, lean, neighbours, sounds, stretches, tokens, written  # noqa: E402

COMMON = (
    "الكتب الصحف البيان العلم العقل الكلام النظر الليل ليل النهار نهار النائم العامل السراج الشمس الصبر الصدق القمر المشرقة "
    "الدين الجمال جمال وجه نرجس النرجس ورد الورد مصباح مراة خان باغ الارض السماء ضياء الفجر الصافي نور قلب رب عباد لقا اللقا "
    "الرجل القوم المنير رحمة نعمة فضل قوة سعة"
).split()


def read(*lines, extra=(), rules=GUARDED):
    return Study(known(*COMMON, *extra) + texts(*lines), rules)


def found(*lines, **more):
    return pairs(read(*lines, **more))


def chains(s):
    return [len(c) for c in neighbours(s.text) if len(c) > 1]


class Gaps(unittest.TestCase):
    """Nothing is read across an explicit gap, and places keep their numbers."""

    def test_the_three_lines_of_the_supervisor(self):
        for line, got in (
            ("الكتب ... و الصحف البيان و العلم", []),  # الكتب and الصحف are no pair, and "the pages of the" may precede البيان
            ("الكتب ... و الصحف في البيان و العلم ثم", ["بيان / علم"]),
            ("في العلم و العقل … الكلام و النظر ثم", []),  # both pairs touch the gap: a member may be cut short
            ("في العلم و العقل ثم … في الكلام و النظر ثم", ["عقل / علم", "كلام / نظر"]),
            ("في العلم و العقل انتهى الكلام و النظر ثم", ["عقل / علم", "كلام / نظر"]),
            ("في العلم و العقل انتهى. قال الكلام و النظر ثم", ["عقل / علم", "كلام / نظر"]),
        ):
            s = read(line)
            self.assertEqual((pairs(s), chains(s)), (got, []), line)

    def test_a_full_stop_is_no_gap(self):
        for line in ("في العلم و العقل. في الكلام و النظر ثم", "في العلم و العقل في الكلام و النظر ثم", "في العلم و العقل، (قال) في الكلام و النظر ثم"):
            self.assertEqual(chains(read(line)), [2], line)

    def test_what_counts_as_a_gap(self):
        for sign in ("...", "…", "..", ". . .", "……", "۔۔۔", "⋯", "***", "* * *", "___", "———", "- - -", "[ ]", "[...]", "( … )", "[؟]", "[ناخوانا]", "(بیاض)", "[محو شده]"):
            parts = stretches(f"العلم {sign} العقل")
            self.assertEqual([(w, b.omits, a.omits) for w, b, a in parts], [(["العلم"], False, True), (["العقل"], True, False)], sign)
        for sign in (".", "!", "؟", "،", "-", "–", "(قال)", "[الكلام]", "(۱۲)", "*", "«", ":"):
            self.assertEqual(len(stretches(f"العلم {sign} العقل")), 1, sign)
        self.assertEqual([w for w, _, _ in stretches("كذا الخ و العقل")], [["كذا", "الخ"], ["و", "العقل"]])

    def test_a_verb_that_looks_like_the_marker_divides_too(self):
        """انتهى الكلام, "the talk ended", loses its neighbours. That is the careful side, and the tally shows it."""
        s = read("في العلم و العقل ثم انتهى الى الكلام و النظر ثم")
        self.assertEqual(chains(s), [])
        self.assertEqual([(g[2], str(g[3]), g[3].omits) for g in s.text.gaps], [(5, "انتهي", False)])

    def test_no_word_is_lost_and_page_and_count_agree(self):
        rng, bits = generator("gaps"), "العلم و العقل ... … انتهى . [ ] (قال) الخ *** والنهار ثم".split() + ["[ ]", "انتهى ..."]
        for _ in range(400):
            line = " ".join(bits[int(rng.random() * len(bits))] for _ in range(12))
            self.assertEqual([w for part, _, _ in stretches(line) for w in part], tokens(line), line)
            self.assertEqual([([f for f, _ in part], b, a) for part, b, a in stretches(line, written)], stretches(line), line)
            self.assertEqual(stretches(line, guarded=False)[0][0], tokens(line))

    def test_paragraph_and_word_are_kept_after_a_gap(self):
        text = "قال قوم ... في العلم و العقل ثم انتهى قال [ ] في الكلام و النظر ثم"
        s = Study(known(*COMMON) + [("BH00001", "F1", "BH", "Ara", ["قال", text])])
        plain = Study(known(*COMMON) + [("BH00001", "F1", "BH", "Ara", ["قال", text])], PLAN)
        at = [s.text.address(p.pos) for p in s.text.pairs]
        self.assertEqual(at, [("BH00001", 2, 4), ("BH00001", 2, 10)])
        self.assertEqual(at, [plain.text.address(p.pos) for p in plain.text.pairs])
        self.assertEqual([(g[1], g[2], g[3].omits) for g in s.text.gaps], [(2, 2, True), (2, 7, False), (2, 8, True)])

    def test_no_link_across_or_beside_a_gap(self):
        words = "الليل النهار النائم العامل".split()
        for line, count in (
            ("جاء الليل على النائم في سكون الدار", 1), ("جاء الليل ... النائم في سكون الدار", 0),
            ("... الليل على النائم في سكون الدار", 0),  # what is missing may be a partner
            (f"... {'قد ' * 10}الليل على النائم {'قد ' * 10}...", 1), (f"... {'قد ' * 9}الليل على النائم {'قد ' * 10}...", 0),
            ("قد انتهى جاء الليل على النائم في سكون الدار", 1),
        ):
            s = Study(known(*words) + texts(line))
            four = combination(s, ("ليل", "نهار"), ("نائم", "عامل"))
            self.assertEqual(Index(s.text, frozenset().union(*four)).links(four), (count, 0, 0, 0), line)

    def test_partners_are_seen_over_the_end_of_a_paragraph_and_words_are_not_joined_over_it(self):
        words = "الليل النهار النائم العامل".split()
        for paragraphs, count in (
            (["جاء الليل على النائم في سكون الدار"], 1), (["قال النهار", "جاء الليل على النائم في سكون الدار"], 0),
            (["قال النهار", "قد " * 9, "جاء الليل على النائم في سكون الدار"], 1), (["جاء الليل", "على النائم"], 0),
        ):
            s = Study(known(*words) + [("BH00001", "F1", "BH", "Ara", paragraphs), ("BH00002", "F2", "BH", "Ara", ["النائم في داره"])])
            four = combination(s, ("ليل", "نهار"), ("نائم", "عامل"))
            self.assertEqual(Index(s.text, frozenset().union(*four)).links(four), (count, 0, 0, 0), paragraphs)

    def test_the_literal_plan_reads_on(self):
        self.assertEqual(chains(read("في العلم و العقل … الكلام و النظر ثم", rules=PLAN)), [2])


class Cutting(unittest.TestCase):
    """A pair is found in both orders or in none."""

    def test_lam_before_a_word_with_lam(self):
        cutter = Cutter({"ليل": 5, "نهار": 5})
        self.assertEqual(cutter.cut("لليل", False), ("ل", wording.UNSURE, "ليل"))  # "for a night" or "for the night"
        self.assertEqual(cutter.cut("للنهار", False), ("ل", 1, "نهار"))
        self.assertEqual((wording.put("ل", "الليل", True), wording.put("ل", "النهار", True), wording.put("ل", "ليل", False)), ("لليل", "للنهار", "لليل"))
        for line in (
            "قل للنهار والليل ثم", "قل لليل والنهار ثم", "قل للنهار و الليل ثم", "قل لليل و النهار ثم", "قل لنهار و ليل ثم", "قل لليل و نهار ثم",
            "قل للنهار و اللقاء ثم", "قل للقاء و النهار ثم",
        ):
            three = line, line.replace("قل", "قد"), line.replace("قل", "عند")
            self.assertEqual(found(*three, "نهار", "ليل", "نهار", "ليل"), [], line)
        for line in ("قل بالليل و النهار ثم", "قل بالنهار والليل ثم", "قل الليل و النهار ثم", "قل للنهار و العباد ثم", "قل للعباد والنهار ثم"):
            self.assertEqual(len(found(line)), 1, line)

    def test_a_joined_word_that_may_be_whole_is_lost_in_both_orders(self):
        """والدين is "parents" or "and the religion". Joined, the pair is lost. Apart, it is found."""
        for line, n in (("قل الدين والعلم ثم", 0), ("قل العلم والدين ثم", 0), ("قل الدين و العلم ثم", 1), ("قل العلم و الدين ثم", 1)):
            self.assertEqual(len(found(line)), n, line)

    def test_a_face_is_not_and_what(self):
        self.assertEqual([Cutter({}).joined(w) for w in ("وجه", "وچه", "ولا", "ودر")], [False, True, True, True])
        three = [f"{'قد ' * i}جمال و وجه را ستود" for i in (1, 2, 3)]
        one, two = read(*three), read(*(t.replace("جمال و وجه", "وجه و جمال") for t in three))
        self.assertEqual((pairs(one), pairs(two)), (["جمال / وجه"] * 3,) * 2)
        self.assertEqual({p.order for p in one.text.pairs} | {p.order for p in two.text.pairs}, {0, 1})

    def test_listed_words_keep_their_first_letter(self):
        cut = {w for w in lists.WAW if Cutter({wording.spell(w)[1:]: 99}).joined(tokens(w)[0])}
        self.assertEqual(cut, {"وكل", "والي"})  # "and all", "and to" are far commoner than "entrusted", "governor"

    def test_a_flower_is_not_all(self):
        s = read(*(f"{'قد ' * i}شمع و گل را ستود و كل را" for i in (1, 2, 3)))
        self.assertEqual(pairs(s), ["شمع / گل"] * 3)
        self.assertNotEqual(s.names["گل"], s.names["كل"])

    def test_half_in_a_persian_passage(self):
        """The last word that در reaches is the first of the pair. The pair is refused either way round."""
        for two in ("خانه و باغ", "باغ و خانه"):
            self.assertEqual(found(*(f"در {'سخن ' * 11}{two} {'ني ' * i}" for i in (1, 2, 3))), [], two)

    def test_thousands_are_no_article(self):
        self.assertEqual(Cutter({"الاف": 9}).cut("الاف", False), ("", 0, "الاف"))

    def test_any_pair_turned_round_is_the_same_pair(self):
        """Random invented lines with every kind of prefix, pronoun and و. Each pair found is written the other way round."""
        rng = generator("turned")
        stems = invented_words(rng, 30) + ["ليل", "وجه", "ورد", "لوح", "دين", "قشف", "وقشف"]  # وقشف may be و and قشف
        vocab = {f"{head}{s}{tail}": 5 for s in stems for head in ("", "ال", "ل") for tail in ("", "ك")}
        cutter, checked = Cutter(vocab), 0

        def pick():
            stem = stems[int(rng.random() * len(stems))]
            return ("ال" + stem, "ال" + stem, stem + "ك", stem, wording.put("ل", "ال" + stem, True), "بال" + stem, "ب" + stem + "ك", "ل" + stem)[int(rng.random() * 8)]

        def lay(words):
            text = wording.Text(cutter, toks, names, types)
            for n in range(3):  # bare pairs need three families
                text.add(f"BH{n:05}", f"F{n}", "BH", "Ara", [(1, [([toks[w] for w in words], wording.Sign(), wording.Sign())])])
            return text.finish()

        toks, names, types = wording.Names(), wording.Names(""), wording.Names()
        for _ in range(3000):
            words = []
            for _ in range(7):
                words += [pick()] if rng.random() < 0.6 else ["في"]
                words += ["و"] if rng.random() < 0.4 else []
            text = lay(words)
            for p in text.pairs[: len(text.pairs) // 3]:
                line = text.line([toks[w] for w in words])
                a, i, b = p.pos - 10, p.pos - 10 + p.size, p.pos - 10 + 2 * p.size
                left, right = ([toks.words[t] for t in line.rest[lo:hi]] for lo, hi in ((a, i), (i, b)))
                if line.prep[a] and not line.prep[i]:
                    left[0], right[0] = wording.lifted(left[0]), wording.put(chr(line.prep[a] + 0x600), right[0], line.form[i] == 1)
                turned = lay([*words[: line.at[a]], *right, "و", *left, *words[line.at[b - 1] + 1 :]])
                again = [q for q in turned.pairs[: len(turned.pairs) // 3] if q.pos == p.pos]
                self.assertEqual([(q.type, q.size, q.order) for q in again], [(p.type, p.size, 1 - p.order)], words)
                checked += 1
        self.assertGreater(checked, 300)


class Rows(unittest.TestCase):
    """The plan's own illustration cannot be read by form alone, and the cutter says so."""

    def test_pairs_without_a_word_between_them(self):
        """ "The night and the day the sleeper and the worker" may also hold "the sleeping day"."""
        row = "الليل و النهار النائم و العامل السراج و الشمس"
        for line in (row, row + " الصبر و الصدق"):
            self.assertEqual(found(line), [], line)
            self.assertEqual(len(found(line, rules=PLAN)), 2, line)  # longest first keeps the outer pairs only
        s = read(row)
        self.assertEqual({k: n for (k, _), n in s.text.tally.items()}, {"beside another such word": 2, "longer list": 1})

    def test_with_a_word_between_them(self):
        s = read("في الليل و النهار على النائم و العامل في السراج و الشمس ثم الصبر و الصدق")
        self.assertEqual((len(s.text.pairs), chains(s)), (4, [4]))
        self.assertEqual(found("بارك الليل و النهار و النائم و العامل و السراج و الشمس"), [])  # joined, it is a list of six

    def test_a_list_with_a_longer_item_is_no_pair(self):
        for line in ("السراج و الشمس المشرقة و القمر", "السراج و الشمس المشرقة و القمر و ضياء الفجر و النهار الصافي و الليل"):
            self.assertEqual(found(line), [], line)
        self.assertEqual(len(found("يا مالك الليل و النهار انت الذي في رب السماء و رب الارض ثم")), 2)

    def test_repeats_make_no_neighbours(self):
        s = read(" في ".join(["الليل و النهار"] * 4))
        self.assertEqual((chains(s), s.votes, dict(s.why)), ([4], {}, {"same pair": 6}))


class Counting(unittest.TestCase):
    def test_every_exact_tie_and_nothing_else(self):
        self.assertEqual(lean((0, 1, 4, 13)), (0, 0.0, 0.0, -1))
        ties = 0
        for a, b, c in product(range(101), repeat=3):
            d, rest = divmod((2 * b + 1) * (2 * c + 1), 2 * a + 1)
            if not rest and d <= 201:
                ties += 1
                self.assertEqual(lean((a, b, c, d // 2))[0], 0)
        self.assertEqual(ties, 31561)
        side, errors, ratio, level = lean((7000, 7001, 6999, 7000))  # 14001 squared against 14003 times 13999
        self.assertEqual((side, level), (1, 0))
        self.assertTrue(0 < ratio < 3e-8 and errors > 0)

    def test_rows_and_columns_may_change_places(self):
        rng = generator("sides")
        for _ in range(3000):
            a, b, c, d = (int(rng.random() ** 3 * 200) for _ in range(4))
            side, errors, ratio, level = lean((a, b, c, d))
            self.assertEqual(lean((c, d, a, b)), (-side, errors, -ratio, level))
            self.assertEqual(lean((b, a, d, c)), (-side, errors, -ratio, level))
            self.assertEqual(lean((a, c, b, d)), (side, errors, ratio, level))
            self.assertEqual(level, -1 if not side else sum(errors >= k for k in (1, 2)))

    def test_a_shared_word_still_bars(self):
        """x is {x1, x2}, y {y1, s}, u {u1, u2} and v {v1, s}. Only the third family may count, and only once."""
        x1, x2, y1, s, u1, u2, v1 = "رحمة فضل نعمة سعة قوة لطف جود".split()
        lines = [
            f"{x1} {y1} {u1} {v1}", f"في {x1} {y1} {u1} {v1}", f"{x1} {x2} {'في ' * 9} {u1} {u2}", f"{x1} {'في ' * 10} {u1}", f"{x1} {s} {u1}",
        ]
        t = Study(known(x1, x2, y1, s, u1, u2, v1) + texts(*lines))
        types = [t.types[tuple(tuple(t.names[w] for w in m) for m in pair)] for pair in (((x1, x2), (y1, s)), ((u1, u2), (v1, s)))]
        words, bars = wording.four(t.types, *types)
        index = Index(t.text, frozenset().union(*words))
        homes = {f"F{i}" for i in range(1, 6)}
        got = {home: index.links(words, bars, homes - {home}) for home in sorted(homes)}
        self.assertEqual(got, {**dict.fromkeys(homes, (0, 0, 0, 0)), "F3": (1, 0, 0, 0)})
        self.assertEqual(index.links(words, skip=homes - {"F5"}), (1, 0, 0, 0))  # what the first draft did

    def test_paragraphs_of_a_family_may_change_places(self):
        words = "الليل النهار النائم العامل".split()
        lines = ["جاء الليل على مهل فهدا النائم بلا حلم في داره", "قد طلع نجم حين هبت ريح الليل على النائم في سكون"]
        got = []
        for one in (lines, lines[::-1]):
            s = Study(known(*words) + [("BH00001", "F1", "BH", "Ara", one), ("BH00002", "F2", "BH", "Ara", lines[:1])])
            four = combination(s, ("ليل", "نهار"), ("نائم", "عامل"))
            got.append(Index(s.text, frozenset().union(*four)).links(four))
        self.assertEqual(got, [(1, 0, 0, 0)] * 2)

    def test_distances_within_a_column(self):
        """From night to sleeper there are three words on the page, and two where the day is not read."""
        for line in ("في الليل و النهار على النائم و العامل في السراج و الشمس ثم", "في الليل والنهار على النائم والعامل في السراج والشمس ثم"):
            s = read(line)
            good, _, _ = wording.votes(s.text, s.places, {p.type for p in s.text.pairs})
            self.assertEqual(sorted((v.pos_b - v.pos_a, v.apart) for v in good.values()), [(3, 2), (3, 2), (6, 4)])

    def test_accuracy_at_the_clearness_of_real_pairs(self):
        """Folded cases are clearer than the 90 real ones at level 0 and 10 at level 2."""
        rows = [{"clear": 0, "side": 1 if n < 5 else -1, "source": n, "other": n} for n in range(10)]
        rows += [{"clear": 2, "side": 1 if n < 81 else -1, "source": n + 10, "other": n + 10} for n in range(90)]
        got = study.accuracy(rows, 0, Counter({0: 90, 2: 10}))
        self.assertAlmostEqual(got["unweighted"], 0.86)
        self.assertAlmostEqual(got["share"], 0.54)
        self.assertAlmostEqual(study.accuracy(rows, 1, Counter({0: 90, 2: 10}))["share"], 0.9)

    def test_limits_allow_for_either_shared_source(self):
        def width(name):
            rows = [{"clear": 1, "side": 1 if n % 10 < 6 else -1, "source": n, "other": -n - 1, name: n % 10} for n in range(200)]
            got = study.accuracy(rows, 0, Counter({1: 5}))
            return got["high"] - got["low"]

        self.assertGreater(width("other"), 2 * width("none"))
        self.assertGreater(width("source"), 2 * width("none"))

    def test_a_feminine_noun_before_a_pronoun(self):
        """رحمته and بيته share their ending ته. Written with ه twice, the first word matched كنهه instead."""
        names, his = wording.Names(""), wording.PRONOUNS.index("ه") + 2
        for v in ("قلب", "كنه"):
            self.assertEqual(sounds(names, [names[w] for w in ("رحمة", "نور", "بيت", v)], (his, his))["sound"], 1, v)

    def test_rhyme_under_a_common_pronoun(self):
        names, their = wording.Names(""), wording.PRONOUNS.index("هم") + 2
        got = sounds(names, [names[w] for w in ("نور", "قلب", "سرور", "ذنب")], (their, their))
        self.assertEqual((got["sound"], got["last"], got["two"]), (0, 2, 1))  # the plan's rule misses it, the guarded ones do not

    def test_letters_that_persian_does_not_tell_apart(self):
        names = wording.Names("")
        words = [names[w] for w in ("اخلاص", "كرم", "اساس", "قلب")]
        self.assertEqual([sounds(names, words, (0, 0), persian)["two"] for persian in (False, True)], [0, 1])

    def test_copies_share_one_author_and_one_language(self):
        line = "قد جاء في الكتاب ذكر الليل و النهار في زمن قديم من الدهر"
        for n in range(20):  # whichever copy has the lower hash
            s = Study(known("الليل", "النهار") + [(f"BB{n:05}", "A", "BB", "Arabic", [line]), (f"BH{n:05}", "B", "BH", "Persian", [line])])
            self.assertEqual([(p.author, p.language, p.home) for p in s.places.all], [("BB", "Arabic", "A")])

    def test_a_line_in_both_samples_is_dropped_from_the_second(self):
        line = "قد جاء في الكتاب ذكر الليل و النهار في زمن قديم من الدهر"
        s = read(line)
        other = s.lay(s.read([("AB00001", "X", "AB", "Ara", [line, "قال في الليل و النهار ثم"])])).finish(s.text.recurrent)
        spots = wording.Places(other, known=s.text)
        self.assertEqual((spots.copied, len(spots.all), len(other.pairs)), (1, 1, 2))


class Shuffled(unittest.TestCase):
    def test_exact_share_in_step(self):
        """Every arrangement of two pairs, three places each, counted by hand."""
        ps = places(1, 0, 0, kind="a") + places(1, 0, 0, kind="b", family="G") + places(1, kind="c", family="H") + places(1, kind="d", family="J")
        edges = [(0, 3, 0), (3, 6, 0), (6, 7, 0)]
        rounds = [(*x, *y, 1, 1) for x in set(permutations((1, 0, 0))) for y in set(permutations((1, 0, 0)))]
        s = Shuffles(ps, range(8), {"a", "b"}, str)
        for edge, share, moves in zip(edges, (5, 3, 9), (True, True, False)):
            self.assertEqual(sum(o[edge[0]] == o[edge[1]] for o in rounds), share)
            self.assertAlmostEqual(s.hope(edge), share / 9)
            self.assertEqual(s.moves(edge), moves)
        spread = Counter(sum(o[a] == o[b] for a, b, _ in edges[:2]) for o in rounds)
        seen = Counter(s.totals(edges[:2]))
        for total in spread:
            self.assertAlmostEqual(seen[total] / 9999, spread[total] / 9, delta=0.02)

    def test_custom_is_the_pairs_and_not_the_places(self):
        """A pinned pair stands 0, 0, 1. At its odd place custom is still 0."""
        s = Study(known("الليل", "النهار", "نهار", "ليل") + texts("قل الليل و النهار ثم", "قد الليل و النهار ثم", "عند النهار و الليل ثم"))
        usual = s.places.usual()
        self.assertEqual(Counter(p.order for p in s.places.all), {0: 2, 1: 1})
        self.assertEqual(set(usual), {0})
        odd = next(n for n, p in enumerate(s.places.all) if p.order)
        self.assertEqual(custom((odd, 0, 0), usual), 1)
        tied = Study(known("الليل", "النهار") + texts("قل الليل و النهار ثم", "قد النهار و الليل ثم")).places.usual()
        self.assertEqual(tied, [None, None])

    def test_places_that_do_not_vote_take_part_in_planting(self):
        """The literal plan shuffles them. Left out, a lone voting place could never be planted."""
        ps = places(0, 0, 1, 1, kind="free") + places(0, kind="fixed", family="G")
        where = {n: n for n in range(5)}
        for used, share in ((range(5), 0.95), ((0, 4), None)):
            s = Shuffles(ps, used, {"free"}, str)
            planter = Planter(s, [(0, 4, 0)], where)
            self.assertEqual(s.moves((0, 4, 0)), share is not None)  # guarded: one place alone cannot move and is not scored
            if share:
                got = sum(planter.trial(0.9, 0.999999, generator("pool", t), t)[0] for t in range(2000)) / 2000
                self.assertGreater(got, 0.8)
        planter.pools = [[n for n in pool if n in (0, 4)] for pool in Planter(Shuffles(ps, range(5), {"free"}, str), [(0, 4, 0)], where).pools]
        planter = Planter(Shuffles(ps, range(5), {"free"}, str), [(0, 4, 0)], where)
        planter.pools = [[0]]  # what the first draft did
        self.assertAlmostEqual(sum(planter.trial(0.9, 0.999999, generator("pool", t), t)[0] for t in range(2000)) / 2000, 0.5, delta=0.05)

    def test_controls_of_unequal_number_weigh_alike(self):
        """200 neighbours have one control each, 160 of each in step. 200 have three, 100 and 300 of 600 in step."""
        near = [1] * 160 + [0] * 40 + [1] * 100 + [0] * 100
        far = [1] * 160 + [0] * 40 + ([1, 1, 1] * 100 + [0, 0, 0] * 100)
        groups = {i: [400 + i] for i in range(200)}
        groups.update({200 + i: [600 + 3 * i + k for k in range(3)] for i in range(200)})
        ps = [p for k in range(400) for p in places(0, 1, kind=f"n{k}")] + [p for k in range(800) for p in places(0, 1, kind=f"f{k}")]
        s = Shuffles(ps, range(len(ps)), {p.type for p in ps}, str, rounds=999)
        edges = [(2 * k, (2 * k + 2) % 800, 0) for k in range(400)] + [(800 + 2 * k, 800 + (2 * k + 2) % 1600, 0) for k in range(800)]
        told = even_handed(s, edges, groups).told(near + far)
        self.assertAlmostEqual(told["gains"]["neighbours"], told["gains"]["distant pairs"])
        self.assertAlmostEqual(told["gains"]["neighbours"], 0.15)
        self.assertGreater(told["p"], 0.4)
        draft = Weighed(s, edges, [("neighbours", 800, list(range(400))), ("distant pairs", -400, list(range(400, 1200)))]).told(near + far)
        self.assertAlmostEqual(draft["gains"]["distant pairs"], 0.075)
        self.assertLess(draft["p"], 0.02)  # the first draft found a difference where there is none

    def test_neighbours_in_one_copy_are_no_control_in_another(self):
        """Two paragraphs open with one long refrain and go on differently. Its pair is one place."""
        refrain = f"{'قد جاء ذكر قديم في كتاب عتيق من زمن بعيد ' * 6}في السراج و الشمس ثم"
        s = read(f"{refrain} في النائم و العامل ثم")
        s = Study(known(*COMMON) + [("BH00001", "F1", "BH", "Ara", [f"{refrain} في النائم و العامل ثم", f"{refrain} في الصبر و الصدق ثم"])])
        self.assertEqual(len(s.places.all), 3)
        s.free = {p.type for p in s.places.all}
        good, _, _ = wording.votes(s.text, s.places, s.free)
        chosen, rows = s.describe(s.text, s.places, good, "V")
        close = {frozenset((v.a, v.b)) for v in chosen}
        self.assertEqual(len(close), 2)
        rows = [{**r, "clear": 0} for r in rows]
        self.assertEqual(study.distant(s, rows, {r["id"]: v for r, v in zip(rows, chosen)}, -1), [])


class Replies(unittest.TestCase):
    """Only the sheet that asked is answered, and nothing is repaired."""

    SHEETS = {"cutter-1/cuts-01.md": ["C001", "C002", "C003"], "cutter-1/cuts-02.md": ["C004"], "cutter-2/cuts-01.md": ["C004", "C001"]}

    def got(self, *replies):
        with tempfile.TemporaryDirectory(dir=HERE) as home:
            for name, reply in zip(self.SHEETS, replies):
                path = (Path(home) / name).with_suffix(".json")
                path.parent.mkdir(exist_ok=True)
                if reply is not None:
                    path.write_text(reply, encoding="utf8")
            got, log, read = packet.answers(home, self.SHEETS, packet.one_of("yes", "no"))
        return {r: dict(a) for r, a in got.items()}, [(e["sheet"][:-3], e["id"], e["problem"]) for e in log], read

    def test_an_answer_never_strays_to_another_sheet(self):
        got, log, _ = self.got('{"C001": "yes", "C002": "no", "C004": "yes"}', '{"C001": "no"}', '{"C001": "Yes.", "C004": " NO ", "C009": "yes"}')
        self.assertEqual(got, {"cutter-1": {"C001": "yes", "C002": "no"}, "cutter-2": {"C001": "yes", "C004": "no"}})
        self.assertEqual(log, [
            ("cutter-1/cuts-01", "C004", "asked on another sheet"), ("cutter-1/cuts-01", "C003", "no answer"),
            ("cutter-1/cuts-02", "C001", "asked on another sheet"), ("cutter-1/cuts-02", "C004", "no answer"), ("cutter-2/cuts-01", "C009", "never asked"),
        ])

    def test_first_reply_only_and_no_repairs(self):
        got, log, read = self.got(
            'Here it is:\n```json\n{"C001": "yes", "C001": "no", "C002": "yes", "C002": "yes", "C003": null}\n```\nCorrected: {"C003": "yes"}',
            '{"answers": {"C004": "yes"}}', None,
        )
        self.assertEqual(got, {"cutter-1": {"C002": "yes"}})
        self.assertEqual(log, [
            ("cutter-1/cuts-01", "", "more than one object, the first counts"), ("cutter-1/cuts-01", "C001", "answered twice"),
            ("cutter-1/cuts-01", "C003", "not a valid answer"), ("cutter-1/cuts-02", "answers", "never asked"), ("cutter-1/cuts-02", "C004", "no answer"),
            ("cutter-2/cuts-01", "", "no reply"),
        ])
        self.assertEqual(set(read), {"cutter-1/cuts-01.md", "cutter-1/cuts-02.md"})
        self.assertEqual(self.got("yes to all", "[1]", "﻿")[0], {})

    def test_values(self):
        cut, kind, side = packet.one_of("yes", "no"), packet.one_of("O", "N"), packet.one_of("1", "2")
        self.assertEqual([cut("", v) for v in ("yes", "Yes.", "NO", "yes!", "yes, both", True, 1, None, ["yes"])], ["yes", "yes", "no"] + [None] * 6)
        self.assertEqual([kind("", v) for v in ("N", "n.", "none", "O/N")], ["N", "N", None, None])
        self.assertEqual([side("", v) for v in (1, "2", "2.", 3, 1.0, True)], ["1", "2", "2", None, None, None])

    def score(self, shown, *said):
        """Two cutters on this many invented pairs. said gives for each a function from number to answer."""
        with tempfile.TemporaryDirectory(dir=HERE) as home:
            home, codes = Path(home), [f"C{n:03}" for n in range(1, shown + 1)]
            prompts, key = study.fresh(home / "prompts"), study.fresh(home / "key")
            sheets = {f"{r}/cuts-01.md": codes for r in packet.CUTTERS}
            for (name, _), reply in zip(sheets.items(), said):
                for folder, ending, text in ((prompts, ".md", "sheet"), (home / "answers", ".json", json.dumps({c: reply(n) for n, c in enumerate(codes)}))):
                    path = (folder / name).with_suffix(ending)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(text, encoding="utf8")
            study.write(key / "cuts-key.json", {"sheets": sheets, "kinds": {}, "cuts": {c: {"language": "Arabic", "sort": "pair"} for c in codes}})
            with contextlib.redirect_stdout(io.StringIO()):
                packet.close(prompts, key, "cuts-key", sheets)
                packet.cuts_score(SimpleNamespace(prompts=prompts, key=key, answers=home / "answers", out=home / "out"))
            return study.load(home / "out/cuts.json")

    def test_each_reader_alone_is_less_than_both_together(self):
        """Each accepts 85 of 100. They agree on 70 only."""
        got = self.score(100, lambda n: "yes" if n < 85 else "no", lambda n: "yes" if n >= 15 else "no")
        table = got["tables"]["Arabic, pair"]
        self.assertEqual((got["outcome"]["Arabic"], table["accepted_by_each"], table["accepted_by_both"], table["both_accept_the_same_85_in_100"]), ("passes", [85, 85], 70, False))

    def test_the_bounds(self):
        yes = lambda n: "yes"  # noqa: E731
        for shown, first, outcome in ((100, lambda n: "yes" if n < 84 else "no", "fails"), (100, lambda n: "yes" if n < 84 else "perhaps", "fails"), (30, yes, "passes"), (29, yes, "too few shown")):
            got = self.score(shown, first, yes)
            self.assertEqual((got["outcome"]["Arabic"], got["passed"]["Arabic"]), (outcome, outcome == "passes"))
        self.assertEqual(got["languages"], {"Arabic": True, "Persian": False})


class Shown(unittest.TestCase):
    """What stands in a brace tells nothing about its place."""

    @classmethod
    def setUpClass(cls):
        home = tempfile.TemporaryDirectory(dir=HERE)
        cls.addClassCleanup(home.cleanup)
        cls.home, families = Path(home.name), [f"F{i}" for i in range(60) if study.share(f"F{i}") < 2]
        cls.lines = [
            "قلم و دفترِ دل، شمع و گلِ جان، باغ و بهارِ عشق، کوه و دشتِ یار را دید", "قلم و دفتر دل، شمع و گل جان، باغ و بهار عشق، کوه و دشت یار را دید",
            "دعا و ثنای او را گفت", "مدحَ الليلَ والنهارَ مضى", f"قال {'قد ' * 13}مدح الليل والنهار {'قد ' * 13}مضى", "قال ... مدح الليل و النهار ثم ... قال",
            "قل لله و للناس ثم", " ثم ".join(f"في ال{a} و ال{b}" for a, b in zip("ليل علم سراج صبر كتب عقل كلام نائم".split(), "نهار عمل شمس صدق صحف قلب نظر عامل".split())),
        ]
        lone = "قلم دفتر شمع گل باغ بهار کوه دشت دعا ثنا الناس ناس للناس".split() + [f"ال{w}" for w in "ليل علم سراج صبر كتب عقل كلام نائم نهار عمل شمس صدق صحف قلب نظر عامل".split()]
        lone += ["قال الرجل المنير و قوم كريم في دار قديمة"]  # unlike in form, so refused
        records = [(f"BH{i:05}", f, "BH", "Ara", [cls.lines[i]] if i < len(cls.lines) else lone + [cls.lines[i % 2]]) for i, f in enumerate(families[:20])]
        write_collection(cls.home / "collection", records)
        cls.study = Study.of(SimpleNamespace(collection=cls.home / "collection", rules=GUARDED))

    def of(self, record):
        found = [p for p in self.study.text.pairs if self.study.text.record(p.pos)[0] == f"BH{record:05}"]
        return found, packet.Pages(self.study, [p.pos for p in found])

    def test_vowel_signs_and_ezafe(self):
        """In the first line only second members carry a sign. The braces are the same as without any."""
        (one, signs), (two, none) = self.of(0), self.of(1)
        a, b = ([[pages.member(p.pos + k, 1) for k in (0, 1)] for p in group] for group, pages in ((one, signs), (two, none)))
        self.assertEqual(len(a), 4)
        self.assertEqual([[shown for shown, _ in m] for m in a], [[shown for shown, _ in m] for m in b])
        self.assertEqual([m[1][1] for m in a], ["دفترِ", "گلِ", "بهارِ", "دشتِ"])
        self.assertEqual(a[3][0], ("كوه", "کوه"))

    def test_ezafe_written_with_a_letter(self):
        text = self.study.text
        pos = next(p for p in range(len(text.key)) if text.key[p] and text.record(p)[0] == "BH00002")
        pages = packet.Pages(self.study, [pos])
        self.assertEqual([pages.member(pos + k, 1)[0] for k in (0, 1)], ["دعا", "ثنا"])

    def test_the_exact_extract(self):
        """Form accepts both readings of the reviewer's line. Only a reader can refuse the second."""
        group, pages = self.of(3)
        self.assertEqual(pages.around(group[0].pos, 1), "مدحَ ⟦الليلَ⟧ و⟦النهارَ⟧ مضى")
        group, pages = self.of(4)
        shown = pages.around(group[0].pos, 1)
        self.assertTrue(shown.startswith("⋯ قد") and shown.endswith("قد ⋯") and "مضى" not in shown, shown)
        group, pages = self.of(5)
        self.assertEqual(pages.around(group[0].pos, 1), "[…] مدح ⟦الليل⟧ و ⟦النهار⟧ ثم […]")

    def test_refused_places_are_marked_as_long_as_pairs(self):
        """Otherwise a long member would tell a cutter that a pair was found."""
        got = packet.rejected(self.study, 50, [1, 2, 3])
        self.assertGreater(len({size for _, _, _, size in got}), 1)
        pages = packet.Pages(self.study, [pos for _, _, pos, _ in got])
        for _, sort, pos, size in got:
            shown = pages.around(pos, size)
            self.assertEqual((sort, shown.count("⟦"), shown.count("⟧")), ("no pair", 2, 2), shown)
            self.assertEqual([len(part.split("⟧")[0].split()) for part in shown.split("⟦")[1:]], [size, size], shown)

    def test_god_with_a_preposition(self):
        text = self.study.text
        pos = next(p for p in range(len(text.key)) if self.study.names.words[text.key[p]] == "الله")
        self.assertEqual(packet.Pages(self.study, [pos]).member(pos, 1)[0], "الله")

    def test_an_eighth_pair_is_blank_too(self):
        group, pages = self.of(7)
        self.assertEqual(len(group), 8)
        shown = pages.blanked(group[:7], group[2], "one", "two")
        self.assertEqual(shown.count("[…]"), 7)
        self.assertFalse(re.search("النائم|العامل|الليل|النهار", shown), shown)

    def test_signs_that_would_sort_the_folded_sets(self):
        """In these sets the second source is typed with vowel signs and Persian letters, and its words are longer."""
        sets = [{"members": [["قلم", "دفترها"], ["كوه", "بهاران"]], "written": [["قلم", "دفترِها"], ["کوه", "بهارِان"]]}] * 4
        got = packet.cues(self.study, sets)
        self.assertEqual((got["shown"]["length"], got["on the page only"]["vowel signs"]), (1.0, 1.0))
        self.assertEqual(got["shown"]["پ چ ژ گ"], 0.5)


class Memory(unittest.TestCase):
    """A check that could not be made is no clean check."""

    def check(self, asked, answered, told=1.0, known=0):
        ps = places(*[i % 2 for i in range(2 * asked)], kind="free")
        shuffles = Shuffles(ps, range(len(ps)), {"free"}, str, rounds=999)
        note = {"asked": {f"M{n:03}": ("S1", n) for n in range(asked)}, "shown": {f"{r}/M{n:03}": 0 for r in packet.RECALLERS for n in range(asked)}}
        got = {r: {f"M{n:03}": str(1 + (ps[n].order if n < known else (n // 2) % 2)) for n in range(answered)} for r in packet.RECALLERS}
        return packet.memory(note, got, {"S1": {"nodes": list(range(asked))}}, ps, shuffles)

    def test_nothing_asked_or_answered(self):
        for asked, answered, examined in ((0, 0, False), (99, 99, False), (100, 100, True), (200, 180, True), (200, 179, False), (200, 0, False)):
            got = self.check(asked, answered)
            self.assertEqual(got["examined"], examined, (asked, answered))
            self.assertGreater(got["p"], 0.05)

    def test_a_few_known_texts_show(self):
        """The reviewer's case: 12 passages of 96 are known and the rest guessed. Three places to each make it plain."""
        self.assertLess(self.check(288, 288, known=36)["p"], 0.05)


if __name__ == "__main__":
    unittest.main()

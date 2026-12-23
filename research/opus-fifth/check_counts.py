"""Checks of letters, words, numbers, runs, quotations and tests 1 and 2, on invented text."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb
import re
import sys
import tracemalloc
import unicodedata

from check_base import ONE, SAID, YANI, near, new, pair, runs, same, shared_of, study, test, true
import fifth_invented as I
import fifth_runs as R
import fifth_stats as S
import fifth_tests as T
import fifth_texts as X
import fifth_words as W
import study as counting


# Letters, words and lists

@test
def letters():
    """The letter table writes what the project's normalize() writes, for every character there is."""
    sys.path.append(str(X.RESEARCH / "blind"))
    from predict import normalize
    everything = unicodedata.unidata_version == "13.0.0"       # the version of Python 3.9
    points = [c for c in range(0x110000 if everything else 0x700) if not 0xD800 <= c < 0xE000]
    for i in range(0, len(points), 5000):
        text = " ".join("د{0}د {0} د{0}".format(chr(c)) for c in points[i:i + 5000])
        found = W.forms(text)
        same("characters from {:X}".format(points[i]), [W.usual(f) for f in found], normalize(text).split())
        same("typed words", [[W.usual(f) for f in W.forms(w)] for w in W.written(text)], [[W.usual(f)] for f in found])
    arabic = [c for a, b in ((0x300, 0x36F), (0x600, 0x6FF), (0x750, 0x77F), (0x8A0, 0x8FF)) for c in range(a, b + 1)]
    same("Arabic marks missing from the table", sorted(set(arabic) & W.OUTSIDE), [])
    same("madda and hamza stay", W.forms("آن أن إن ٱن ان"), ["آن", "أن", "إن", "ان", "ان"])
    for c in W.OUTSIDE:                                  # forget them, or a later census in this process would list them
        W.TABLE.pop(c)
    W.OUTSIDE.clear()
    W.forms("دְ")
    same("a strange mark is noted for the census", W.OUTSIDE, {0x5B0})
    W.TABLE.pop(0x5B0)
    W.OUTSIDE.clear()


@test
def spelling():
    match = W.Lexicon({}).match
    for typed, wanted in (("گفت", "كفت"), ("پژچ", "بزج"), ("مؤمن", "مومن"), ("ئيل", "ييل"), ("لقاء", "لقا"),
                          ("لقای", "لقا"), ("رای", "راي"), ("آن", "ان"), ("أن", "ان"), ("هیئة", "هييه"), ("تأويل", "تاويل")):
        same(typed, match(W.forms(typed)[0]), wanted)
    same("ت with ة elsewhere", W.Lexicon({"رحمة": 1, "رحمت": 9}).match("رحمت"), "رحمه")
    same("ت with ه only", W.Lexicon({"رحمه": 9, "رحمت": 1}).match("رحمت"), "رحمت")
    same("places of ت and ة together", W.Lexicon({"رحمة": 1, "رحمت": 9}).count["رحمه"], 10)


@test
def cutting():
    for counts, typed, wanted in (
            ({"وقلب": 1, "قلب": 9}, "وقلب", ("قلب", True)),
            ({"فقلب": 1, "قلب": 9}, "فقلب", ("قلب", False)),
            ({"وجد": 5, "جد": 90}, "وجد", ("وجد", False)),                 # a root و: only two letters are left
            ({"واصل": 9, "اصل": 9}, "واصل", ("واصل", False)),              # not commoner than the whole
            ({"واصل": 9, "اصل": 10}, "واصل", ("اصل", True)),
            ({"وقمر": 1}, "وقمر", ("وقمر", False)),                         # does not stand alone
            ({"الشمس": 3, "شمس": 9}, "الشمس", ("شمس", False)),
            ({"الشمس": 9, "شمس": 3}, "الشمس", ("الشمس", False)),
            ({"للشمس": 1, "الشمس": 3, "شمس": 9}, "للشمس", ("شمس", False)),
            ({"للشمس": 1, "الشمس": 3}, "للشمس", ("الشمس", False)),
            ({"بالشمس": 1, "الشمس": 3, "شمس": 9}, "بالشمس", ("شمس", False)),
            ({"وبشمسهم": 1, "بشمسهم": 2, "شمسهم": 3, "شمس": 9}, "وبشمسهم", ("شمس", True)),
            ({"كتابها": 2, "كتاب": 9}, "كتابها", ("كتاب", False)),
            ({"رحمتي": 1, "رحمة": 9}, "رحمتي", ("رحمه", False)),
            ({"للغة": 1, "اللغة": 3, "لغة": 2}, "للغة", ("اللغه", False)),  # ل, article and a word with ل: one ل is lost
            ({"للغة": 1, "اللغة": 3, "لغة": 4}, "للغة", ("لغه", False))):
        same(typed, W.Lexicon(counts).parts(typed)[1:], wanted)
    persian = {"جمالش": 1, "جمال": 9}
    same("Persian ش is cut in the diagnostic only", [W.Lexicon(persian, p).parts("جمالش")[1] for p in (W.PRONOUNS, W.PERSIAN)],
         ["جمالش", "جمال"])


@test
def phrases():
    """Every form in the two lists of the plan, what is left out, and what depends on the language."""
    def look(text, arabic):
        words = W.forms(text)
        return W.explanation(lambda i: W.flags(words[i]), 0, len(words), arabic)

    for text, wanted in (
            ("يعني", (0, "back")), ("یعنی", (0, "back")), ("ویعنی", (0, "back")), ("اعنی", (0, "back")),
            ("معناه", (0, "back")), ("تفسیره", (0, "back")), ("تأویله", (0, "back")), ("المراد به", (1, "back")),
            ("والمقصود منه", (1, "back")), ("معنی آن", (1, "back")), ("مضمون آنست", (1, "back")),
            ("مراد آنکه", (1, "back")), ("مقصود اینست", (1, "back")), ("معنی آن است", (2, "back")),
            ("مقصود این است", (2, "back")), ("معنی این", (0, "ahead")), ("مقصود این", None), ("مقصود", None),
            ("المراد", None), ("المراد من", (1, "ahead")), ("مقصود از", (1, "ahead")), ("مراد من", (1, "ahead")),
            ("المقصود من", (1, "ahead")), ("معنی", (0, "ahead")), ("بمعنی", (0, "ahead")), ("تفسیر", (0, "ahead")),
            ("التأویل", (0, "ahead")), ("معناهم", (0, "ahead")), ("معنا", None), ("معنوی", None), ("ای", None),
            ("بیان", None), ("تفسیرات", None), ("معناها", (0, "ahead")), ("المراد بالسماء", None)):
        for arabic in (True, False):
            same(text, look(text, arabic), wanted)
    for text, wanted in (("قال", 0), ("وقال", 0), ("يقول", 0), ("قوله", 0), ("بقوله", 0), ("قيل", 0), ("الحديث", 0),
                         ("فرمود", 0), ("فرموده", 0), ("فرموده‌اند", 0), ("فرمودند", 0), ("می‌فرماید", 0),
                         ("می فرماید", 1), ("ميفرمايند", 0), ("المذكور", 0), ("مسطور", 0),
                         ("اقول", None), ("نازل", None), ("سؤال", None), ("مرقوم", None), ("می", None)):
        words = W.forms(text)
        same(text, W.saying(lambda i: W.flags(words[i]), 0, len(words)), wanted)


@test
def header():
    """The header of study.py names every listed word in the spelling the program uses, as the plan asks."""
    words = set(re.findall("[ؠ-ي]+", counting.__doc__))
    listed = W.BACK | W.WITH_ARTICLE | W.BARE | W.SENSE | W.OF_IT | W.THAT | W.OF | W.SAY_VERB
    same("words of the lists that the header lacks", sorted(listed - words), [])
    for w in ("معني", "معناي", "معنا", "تفسير", "تاويل"):
        true(w, w in words and (w == "معنا" or W.OTHER.fullmatch(w)))
    for w in ("قوله", "حديث", "مذكور", "مسطور"):
        true(w, w in words and W.SAY_NOUN.fullmatch(w))
    for w in sorted(listed):
        same("spelling of the lists is the spelling of matching", W.plain(w), w)


@test
def telling():
    """At least two works, and once in 4,000 words of the author at most."""
    a, b, c, d = new(4)
    draw, few = S.Draw("telling"), I.FILLER[:100]
    s = study(I.record("BH00001", I.page(6000, {10: a, 20: b, 30: d, 5000: b}, draw, few)),
              I.record("BH00002", I.page(1000, {10: a, 20: c, 30: c}, draw, few), work="BH00002"),
              I.record("BH00003", I.page(1000, {10: b}, draw, few), work="BH00002"),
              I.record("BB00001", I.page(3999, {10: a, 50: d}, draw, few)))
    at = {w: i for i, w in enumerate(s.cuts)}
    same("BH, 8,000 words", [s.telling["BH"][at[w]] for w in (a, b, c, d)], [1, 0, 0, 1])   # b thrice, c in one work
    # Once in fewer than 4,000 words is too often. A word the author never writes is rare, but c has one work only.
    same("BB, 3,999 words", [s.telling["BB"][at[w]] for w in (a, b, c, d)], [0, 1, 0, 0])
    s = study(I.record("BH00001", I.page(8000, {10: a, 20: a, 30: b, 40: b, 50: b}, draw, few)),
              I.record("BB00001", I.page(4000, {10: a, 50: b}, draw, few)))
    at = {w: i for i, w in enumerate(s.cuts)}
    same("limits", [s.telling[x][at[w]] for x in ("BH", "BB") for w in (a, b)], [1, 0, 1, 1])
    s = study(I.glossary([a, b]), I.record("BH00001", I.page(900, {}, draw)))
    at = {w: i for i, w in enumerate(s.cuts)}
    true("filler is never telling", not any(s.telling["BH"][at[w]] for w in I.FILLER))


# Numbers

@test
def numbers():
    same("shown", [S.show(x) for x in (0, ONE, -ONE // 2, 123456789012, -10 ** 7)],
         ["0.0000", "1.0000", "-0.5000", "0.1235", "0.0000"])
    same("p rounded up", S.p_of(1, 3), ONE // 3 + 1)
    same("ends", S.ends(list(range(9999, 0, -1))), (250, 9750, 9500))
    same("draws without a value are the worst case at either end", S.ends([5] * 90 + [None] * 9), (-S.HUGE, S.HUGE, S.HUGE))
    same("Holm", [S.holm(ONE // 200, ONE // 100), S.holm(ONE // 100, ONE // 250), S.holm(None, ONE // 300),
                  S.holm(ONE // 2, ONE * 3 // 4)],
         [[ONE // 100, ONE // 100], [ONE // 100, ONE // 125], [ONE, 2 * (ONE // 300)], [ONE, ONE]])
    for a, n1, b, n2 in ((3, 4, 1, 4), (0, 5, 5, 5), (5, 5, 0, 5), (12, 40, 4, 40), (2, 3, 9, 200)):
        exact = sum(Fraction(comb(n1, x) * comb(n2, a + b - x), comb(n1 + n2, a + b))
                    for x in range(a, min(n1, a + b) + 1) if a + b - x <= n2)
        same("Fisher", S.fisher(a, n1, b, n2), -(-exact.numerator * ONE // exact.denominator))
    same("ratio", [S.ratio(4, 10, 1, 5), S.ratio(1, 2, 0, 5), S.ratio(0, 2, 0, 5), S.ratio(1, 2, 0, 0)],
         [2 * ONE, S.HUGE, None, None])
    same("habit", [S.habit(3 * ONE, 10 * ONE, 20), S.habit(-ONE, ONE, 1)], [3 * ONE // 10, None])
    first = [S.Draw("numbers").below(10 ** 6) for _ in range(2)]
    same("a named draw repeats itself", first[0], first[1])
    true("names give different draws", S.Draw("a").random() != S.Draw("b").random())
    same("sets of one size", S.size_ratio({5: ((10, 100), (5, 100)), 6: ((1, 100), (1, 200)), 7: ((3, 9), (0, 0))}),
         int(Fraction(5 + Fraction(200, 300), Fraction(5, 2) + Fraction(100, 300)) * ONE))
    same("one kind only in each size", S.size_ratio({5: ((4, 9), (0, 0)), 6: ((0, 0), (1, 9))}), None)
    same("by chance", S.by_chance({5: 240, 6: 720}), 3 * ONE)
    same("linked sets", S.groups([(1, 2, True), (3, 4, False), (2, 5, False), (6, 7, True), (5, 3, True)]), [(1, 1), (4, 2)])


@test
def swapping():
    """Test 1's chance, against every way of trading the two numbers of each work."""
    for k, rows in enumerate(([3, 1, 2], [5, -1, 2, 2, -3, 4, 0, 1], [1] * 9, [-2, -2, 1], [7, 1, 1, 1, 1, 1, 1, 1, 1, 1])):
        rows = [r * ONE // 10 for r in rows]
        sums = [sum(x) for x in product(*[(r, -r) for r in rows])]
        exact = Fraction(sum(s >= sum(rows) for s in sums), len(sums))
        for draws in (4999, 19999):                      # small and large tables
            near("swaps {}".format(k), S.p_of(*S.swap_test(rows, draws, S.Draw("swapping", k))), exact, draws)


def every_deal(works):
    """All ways of dealing the kinds that the test allows."""
    both = [w for w in works if w[1] is not None and w[2] is not None]
    single = {a: [w for w in works if w[0] == a and w not in both] for a in ("BB", "BH")}
    ways = [list(combinations(range(len(single[a])), sum(w[1] is not None for w in single[a]))) for a in ("BB", "BH")]
    for turns in product((0, 1), repeat=len(both)):
        for bb, bh in product(*ways):
            out = [(a, c, e) if t else (a, e, c) for t, (a, e, c) in zip(turns, both)]
            for author, chosen in (("BB", bb), ("BH", bh)):
                for i, (a, e, c) in enumerate(single[author]):
                    v = e if e is not None else c
                    out.append((a, v, None) if i in chosen else (a, None, v))
            yield out


@test
def dealing():
    """Test 2's chance, against every allowed way of dealing the kinds out again. Both measures rank the deals alike."""
    works = [("BB", 5, None), ("BB", None, 1), ("BB", None, 2), ("BB", 4, 1), ("BH", 9, None), ("BH", 3, None),
             ("BH", None, 4), ("BH", None, 0), ("BH", None, 6), ("BH", 2, 5), ("BH", 7, 6)]
    works = [(a, e if e is None else e * ONE // 10, c if c is None else c * ONE // 10) for a, e, c in works]
    deals = list(every_deal(works))
    for w in deals:
        same("numbers of votes stay", [sum(x[j] is not None for x in w) for j in (1, 2)],
             [sum(x[j] is not None for x in works) for j in (1, 2)])
    for measure in (S.gap, S.contrast):
        seen = measure(works)
        exact = Fraction(sum(measure(w) >= seen - 2 for w in deals), len(deals))
        near("deals", S.p_of(*S.deal_test(works, 20000, S.Draw("dealing"))), exact, 20000)
    same("the contrast is 0 on average over all deals", abs(sum(S.contrast(w) for w in deals)) <= len(deals), True)
    same("one kind only", (S.gap([("BB", 1, None)]), S.contrast([("BB", 1, None)])), (None, None))
    (low, high, _), (low2, high2, _) = S.deal_limits(works, 999, S.Draw("dealing", "limits"))
    true("limits lie around the values", low < S.gap(works) < high and low2 < S.contrast(works) < high2)


@test
def limits():
    """Limits get narrower with more works, hold the value, and draw whole works by author."""
    rows = [(ONE * (k % 7 - 2) // 10, ONE // 2) for k in range(70)]
    wide = S.habit_limits([rows[:14]], 999, S.Draw("limits", 1))
    narrow = S.habit_limits([rows], 999, S.Draw("limits", 2))
    value = S.habit(sum(d for d, _ in rows), sum(q for _, q in rows), len(rows))
    true("value inside", narrow[0] < value < narrow[1] and narrow[2] <= narrow[1])
    true("narrower", narrow[1] - narrow[0] < wide[1] - wide[0])
    same("an author with one work never loses it", S.habit_limits([[(ONE // 10, 0)], [(0, 0)]], 99, S.Draw("x")),
         (ONE // 20,) * 3)
    # Two sets of one work rise and fall together: the limits must be wider than for sets that share nothing.
    apart = [(4 * k, 4 * k + 1, True, k % 3 == 0) for k in range(60)] + \
            [(4 * k + 2, 4 * k + 3, False, k % 6 == 0) for k in range(60)]
    joined = [(k // 12, 100 + k, e, s) for k, (_, _, e, s) in enumerate(apart)]
    a, b = (S.ratio_limits(x, 999, S.Draw("limits", 3)) for x in (apart, joined))
    true("sets of one work are not independent", b[1] - b[0] > a[1] - a[0])


# Test 1

@test
def places():
    """24 words before, 200 after, and plain places on every fortieth word more than 100 words away."""
    draw = S.Draw("places")

    def found(words, kind):
        s = study(I.record("BH00001", words))
        return [(a, why) for k, a, b, why in T.Order(s).places(0) if k == kind]

    same("room", found(I.page(225, {24: YANI}, draw), "explained"), [(24, "")])
    same("too little before", found(I.page(300, {23: YANI}, draw), "explained"), [(23, "before")])
    same("too little after", found(I.page(224, {24: YANI}, draw), "explained"), [(24, "after")])
    same("looking ahead starts no place", found(I.page(400, {50: "تفسير"}, draw), "explained"), [])
    page = I.page(400, {}, draw)
    same("raster", found(page, "plain"), [(a, "" if a <= 199 else "room") for a in range(39, 400, 40)])
    for mark, left_out in ((139, (39, 79, 119, 159, 199, 239)), (140, (79, 119, 159, 199, 239)),
                           (339, (239, 279, 319, 359, 399)), (340, (279, 319, 359, 399))):
        for w in (YANI, "تفسير"):                        # either kind of explanation word
            page = I.page(600, {mark: w}, draw)
            same("distance from {}".format(mark), [a for a, why in found(page, "plain") if why == "explanation word near"],
                 list(left_out))
    page = I.page(600, {338: "مقصود", 339: "از"}, draw)
    same("both words of a phrase count", [a for a, why in found(page, "plain") if why == "explanation word near"],
         [239, 279, 319, 359, 399])
    s = study(I.record("BH00001", page[:300]), I.record("BH00002", I.page(30, {24: YANI}, draw)))
    same("nothing crosses the end of a record", [why for k, _, _, why in T.Order(s).places(1) if k == "explained"], ["after"])


@test
def returning():
    """The limits of test 1 at their very edges: 24 words before, words 9 to 400 after, 60 words apart."""
    a, b = new(2)
    draw = S.Draw("returning")
    for spots, telling_words, pairs, close in (
            ({76: a, 99: b, 109: a, 169: b}, 2, [(1, 1)], []),                    # word 9, and exactly 60 apart
            ({76: a, 99: b, 109: a, 168: b}, 2, [], [(1, 1)]),                    # 59 apart
            ({76: a, 99: b, 109: b, 169: a}, 2, [(0, 1)], []),                    # the other way round
            ({75: a, 99: b, 109: a, 169: b}, 1, [], []),                          # word 25 before
            ({76: a, 99: b, 108: a, 169: b}, 2, [], []),                          # word 8 after
            ({76: a, 99: b, 109: a, 500: b}, 2, [(1, 1)], []),                    # word 400
            ({76: a, 99: b, 109: a, 501: b}, 2, [], []),                          # word 401
            ({76: a, 80: a, 99: b, 109: a, 169: b}, 1, [], []),                   # twice in the sentence
            ({76: a, 99: b, 109: a, 200: b, 300: a, 400: b}, 2, [(3, 4)], [])):   # all pairs of spots count
        s = study(I.record("BH00001", I.page(600, {**spots, 100: YANI}, draw)), I.glossary([a, b]))
        order = T.Order(s)
        rows, _ = order.run()
        row = next((r for r in rows if r["kind"] == "explained"), None)
        if pairs or close:
            same(spots, (row["telling"], row["pairs"], row["near"]), (telling_words, pairs, close))
            same("no plain place this near", [r["kind"] for r in rows], ["explained"])
        else:
            same(spots, row, None)
        same("a work with places of both kinds counts, scored or not", order.with_both, 1)
    # Words whose neighbours have changed. In a litany the phrase comes back whole.
    x, y = I.FILLER[:2]
    for sentence, back, wanted in (((x, a, y), (x, a, y), []), ((x, a, y), (y, a, x), [(1, 1)]), ((x, a, y), (y, a, y), [])):
        page = I.page(600, {100: YANI, 90: b, 180: b}, draw)
        page[80:83], page[109:112] = sentence, back
        page[89], page[91], page[179], page[181] = x, y, y, x
        s = study(I.record("BH00001", page), I.glossary([a, b]))
        row = T.Order(s).run()[0][0]
        same("pairs", row["pairs"], [(1, 1)])
        same("changed neighbours {} {}".format(sentence, back), row["changed"], wanted)


@test
def scored_apart():
    """The other readings of test 1: explanation words as counted words, places close together, a bare ان."""
    a, b = new(2)
    draw = S.Draw("scored apart")
    page = I.page(700, {78: a, 84: "تأويلها", 100: YANI, 110: YANI, 130: a, 200: "تأويلها", 300: b}, draw)
    s = study(I.record("BH00001", page), I.glossary([a, b, "تأويلها"]))
    rows = [r for r in T.Order(s).run()[0] if r["kind"] == "explained"]
    same("the word of a phrase is a word of the sentence, and is left out apart",
         [(r["pairs"], r["unlisted"]) for r in rows if r["first"] == 100], [([(1, 1)], [])])
    page = I.page(700, {88: a, 94: b, 100: YANI, 110: YANI, 130: a, 200: b}, draw)
    s = study(I.record("BH00001", page), I.glossary([a, b]))
    rows = [r for r in T.Order(s).run()[0] if r["kind"] == "explained"]
    same("two explanation words within 24 words", [r["again"] for r in rows], [False, True])
    for language, mark, wanted in (("mixed", "ان", [True]), ("mixed", "آن", [False]), ("mixed", "أن", []), ("Ara", "ان", [])):
        page = I.page(700, {80: a, 90: b, 100: "معنى", 101: mark, 130: a, 200: b}, draw)
        s = study(I.record("BH00001", page, language=language), I.glossary([a, b]))
        same("معنى {} in {}".format(mark, language), [r["doubtful"] for r in T.Order(s).run()[0] if r["kind"] == "explained"], wanted)


@test
def other_forms():
    """A word also returns with a joined و, the article, a preposition or a pronoun, and in another spelling."""
    a, b, c, d = "قمر", "جبل", "سراج", "حجاب"
    draw = S.Draw("forms")
    page = I.page(700, {76: a, 82: b, 88: c, 94: d, 100: YANI, 110: "و" + a, 180: "ال" + b, 250: "ب" + c, 320: d + "هم"}, draw)
    s = study(I.record("BH00001", page), I.glossary([a, b, c, d] * 2))
    row = next(r for r in T.Order(s).run()[0] if r["kind"] == "explained")
    same("all four, in order", (row["telling"], row["returning"], row["pairs"]), (4, 4, [(1, 1)] * 6))
    page[400], page[500] = "و" + a, "و" + a                             # now the whole is commoner than what is left
    s = study(I.record("BH00001", page), I.glossary([a, b, c, d]))
    row = next(r for r in T.Order(s).run()[0] if r["kind"] == "explained")
    same("a form that is commoner than its rest is not cut", row["returning"], 3)
    typed = I.page(400, {76: "گل‌ها", 90: "رأی", 100: YANI, 115: "کلها", 190: "رای"}, draw)
    s = study(I.record("BH00001", typed, language="Per"), I.glossary(["گل‌ها", "رأی"]))
    row = next(r for r in T.Order(s).run()[0] if r["kind"] == "explained")
    same("گ as ك, joiners and hamzas", (row["returning"], row["pairs"]), (2, [(1, 1)]))


@test
def mixed_family():
    """A family with records of both authors is one work. It votes once, with the author of more of its words."""
    a, b = new(2)
    draw = S.Draw("family")
    spots = {76: a, 99: b, 100: YANI, 109: a, 200: b}
    s = study(I.record("BB00001", I.page(600, spots, draw), work="BB00001"), I.record("BH00001", I.page(700, spots, draw), work="BB00001"),
              I.glossary([a, b], "BH90000"), I.glossary([a, b], "BB90000"))
    same("author", s.t.work_author()[s.t.works.index("BB00001")], "BH")
    table = T.votes(s, T.Order(s).run()[0])
    same("one vote from two places", [(s.t.works[v["work"]], v["author"], v["explained_places"], v["explained"]) for v in table],
         [("BB00001", "BH", 2, ONE)])
    same("its records are never compared", shared_of(s).sets("explained")[0], [])


@test
def common_beside_rare():
    """If the order means nothing, the score is one half, however common either word is."""
    draw = S.Draw("common beside rare")
    for m, n in ((1, 1), (1, 12), (12, 1), (5, 30)):
        total = count = 0
        for _ in range(4000):
            spots = draw.shuffle(list(range(392)))[:m + n]
            pairs = T.pair_shares([sorted(spots[:m]), sorted(spots[m:])])
            if pairs:
                total += T.place_score(pairs)
                count += 1
        near("{} beside {}".format(m, n), total // count, Fraction(1, 2), count)


def slow_order(records):
    """Test 1 once more, straight from the plan, on lists of words that are never cut."""
    size, count, works = Counter(), Counter(), {}
    for pin, work, _, text in records:
        for w in text[0][1].split():
            size[pin[:2]] += 1
            count[pin[:2], w] += 1
            works.setdefault(w, set()).add(work)
    out = []
    for pin, work, _, text in sorted(records):
        words = text[0][1].split()
        n, marks = len(words), [i for i, w in enumerate(words) if w == YANI]

        def rare(w):
            return count[pin[:2], w] * 4000 <= size[pin[:2]] and len(works[w]) > 1

        spots = [("explained", i) for i in marks] + \
                [("plain", i) for i in range(39, n, 40) if all(abs(i - m) > 100 for m in marks)]
        for kind, i in spots:
            if i < 24 or n - 1 - i < 200:
                continue
            sentence, shares = words[i - 24:i], []
            chosen = [w for w in sentence if rare(w) and sentence.count(w) == 1]
            later = [(k, words[k]) for k in range(i + 9, min(n, i + 401))]
            for x, y in combinations(chosen, 2):
                pairs = [p < q for p, v in later if v == x for q, w in later if w == y and abs(p - q) >= 60]
                if pairs:
                    shares.append(ONE * sum(pairs) // len(pairs))
            if shares:
                out.append((pin, i + 1, kind, sum(shares) // len(shares)))
    return sorted(out)


@test
def slow_and_fast_order():
    draw, records, pool = S.Draw("slow order"), [], new(300)
    for k in range(24):
        page = I.page(900, {}, draw)
        for _ in range(300):
            page[draw.below(900)] = pool[draw.below(300)]
        for _ in range(draw.below(4)):
            page[draw.below(900)] = YANI
        records.append(I.record("{}{:05d}".format("BB" if k % 3 == 0 else "BH", k), page, work="W{}".format(k // 2)))
    records += [I.glossary(pool, "BH90000", 160000), I.glossary(pool, "BB90000", 80000)]
    s = study(*records)
    rows, counts = T.Order(s).run()
    fast = sorted((s.t.pins[r["record"]], r["first"] - s.t.start[r["record"]] + 1, r["kind"], T.place_score(r["pairs"]))
                  for r in rows if r["pairs"])
    slow = slow_order(records)
    true("enough places to compare", len(slow) > 40 and len({r[2] for r in slow}) == 2)
    same("slow and fast", fast, slow)
    # The table of votes, by hand
    works = {pin: work for pin, work, _, _ in records}
    held = {}
    for pin, _, kind, score in slow:
        held.setdefault(works[pin], {}).setdefault(kind, []).append(score)
    table = T.votes(s, rows)
    same("votes", {s.t.works[v["work"]]: (v["explained"], v["plain"]) for v in table},
         {w: tuple(sum(x) // len(x) if x else None for x in (v.get("explained"), v.get("plain"))) for w, v in held.items()})


@test
def lamp():
    """The example of the plan. Words in their own order score 1, in reverse 0, and a restatement nothing."""
    words = new(4, 7000)
    draw = S.Draw("lamp")
    for order, wanted in ((words, ONE), (words[::-1], 0)):
        page = I.page(600, {80: words[0], 86: words[1], 92: words[2], 98: words[3], 100: YANI,
                            **{120 + 70 * i: w for i, w in enumerate(order)}}, draw)
        s = study(I.record("BH00001", page), I.glossary(words))
        rows = [r for r in T.Order(s).run()[0] if r["kind"] == "explained"]
        same("score", [T.place_score(r["pairs"]) for r in rows], [wanted])
    page = I.page(600, {80: words[0], 86: words[1], 92: words[2], 98: words[3], 100: YANI,
                        **{110 + 9 * i: w for i, w in enumerate(words)}}, draw)
    s = study(I.record("BH00001", page), I.glossary(words))
    rows = T.Order(s).run()[0]
    same("a restatement within 60 words has no pair, only near ones", [(r["pairs"], len(r["near"])) for r in rows], [([], 6)])
    same("and gives no vote", T.votes(s, rows), [])


@test
def verdict_on_order():
    """Every limit of test 1's decision, one step on either side."""
    good = {"works": 150, "habit": ONE // 10, "high": 15 * ONE // 100,
            "authors": {"BB": {"difference": 1}, "BH": {"difference": 1}}}
    for change, p, enough, wanted in (
            ({}, ONE // 100, True, "support"), ({}, ONE // 100 + 1, True, "inconclusive"),
            ({"works": 149}, 0, True, "inconclusive"), ({}, 0, False, "inconclusive"),
            ({"habit": ONE // 10 - 1}, 0, True, "inconclusive"), ({"habit": None}, 0, True, "inconclusive"),
            ({"high": 15 * ONE // 100 - 1}, 0, True, "against"),                  # against wins over support
            ({"authors": {"BB": {"difference": 0}, "BH": {"difference": 1}}}, 0, True, "inconclusive"),
            ({"authors": {"BH": {"difference": 1}}}, 0, True, "inconclusive")):
        same(change or p, T.decide_order({**good, **change}, p, enough)[0], wanted)
    same("no works", T.decide_order(T.order_result([], 9, 9), ONE, True)[0], "inconclusive")
    table = [{"work": k, "author": "BB" if k % 4 else "BH", "explained": ONE * (6 + k % 3) // 10,
              "plain": ONE // 2 if k % 5 else None} for k in range(200)]
    result = T.order_result(table, 999, 199, ("verdict",))
    same("works with one kind only are left out and counted", (result["works"], result["works_without_plain"]), (160, 40))
    same("a clear order", T.decide_order(result, S.holm(result["p"], None)[0], True)[0], "support")
    same("both authors", {a: v["works"] for a, v in result["authors"].items()}, {"BB": 120, "BH": 40})
    for v in table:
        v["explained"] = ONE - v["explained"]
    result = T.order_result(table, 999, 199, ("verdict",))
    same("the opposite order counts against", (result["p"], T.decide_order(result, ONE, True)[0]), (ONE, "against"))
    result = T.order_result([{"work": 0, "author": "BH", "explained": 0, "plain": ONE}], 99, 99)
    same("a habit that cannot be formed", (result["habit"], result["low"], result["high"]), (None, -S.HUGE, S.HUGE))


# Runs and quotations

@test
def shared_runs():
    """Seven words are a shared run and six are not. A و counts for nothing. One work shares nothing with itself."""
    w = new(40)
    for size, wanted in ((6, False), (7, True)):
        s, r = pair(w[:size], w[:size])
        same("run of {}".format(size), (r.unannounced(0, 1), r.further(0, 1)), (wanted, wanted))
        same("blanked words of {}".format(size), sum(r.blank_at(i, 1) for i in range(s.t.start[1])), size if wanted else 0)
    s, r = pair(w[:7], w[:7], work="BH00001")
    same("two records of one work", (len(s.t.works), any(r.group)), (1, False))
    for left in (["و"] + w[:7], w[:3] + ["و"] + w[3:7], ["و" + w[0]] + w[1:7]):
        s, r = pair(left, w[:7])
        same("spacing of و", r.unannounced(0, 1), True)
    s, r = pair(w[:7], w[:3] + ["و"] + w[3:7])
    same("the standing و is not a word of the run", [n for _, _, n in r.between(0, 1)], [7])
    # A word of saying in either text introduces the run, at eight words but not at nine
    for gap, wanted in ((7, False), (8, True)):
        s, r = pair(w[:7], w[:7], lead=[SAID] + I.page(gap, {}, S.Draw("gap", gap)))
        same("word of saying {} words before".format(gap + 1), r.unannounced(0, 1), wanted)
    s, r = pair([SAID] + w[:7], [SAID] + w[:7])
    same("the shared run begins with the word of saying", r.unannounced(0, 1), False)
    # Inside a run, a word of saying introduces only what follows it.
    for before, wanted in ((6, False), (7, True), (9, True)):
        s, r = pair(w[:before] + [SAID] + w[20:32], w[:before] + [SAID] + w[20:32])
        same("{} words before the word of saying".format(before), (r.unannounced(0, 1), r.further(0, 1)), (wanted, wanted))
    # A third work must not be taken for the second
    draw = S.Draw("third")
    s, r = runs(I.record("BH00001", w[:7] + I.page(9, {}, draw)), I.record("BH00002", w[:7]), I.record("BH00003", w[10:19]))
    same("blanked for the work that shares it", [r.blank_at(3, 1), r.blank_at(3, 2)], [True, False])


def slow_next(r, a, b, step):
    """Two of the next five words agree, with nothing, one or two words more on either side. Then every agreeing word, one by one."""
    (la, ha), (lb, hb) = r.ends(a), r.ends(b)

    def agree(x, y):
        return la <= x < ha and lb <= y < hb and r.keys[x] == r.keys[y]

    for more in ((0, 0), (1, 0), (0, 1), (2, 0), (0, 2)):
        pairs = [(a + step * (more[0] + k), b + step * (more[1] + k)) for k in range(1, 6)]
        good = [x for x in pairs if agree(*x)]
        if len(good) >= 2:
            block = good[:1]
            while agree(block[-1][0] + step, block[-1][1] + step):
                block.append((block[-1][0] + step, block[-1][1] + step))
            return min(block) + (len(block),)
    return None


@test
def following():
    """A run goes on while two of the next five words agree, with one or two words more on either side."""
    w, x = new(60), new(60, 9000)
    base = w[:14]
    for tail_a, tail_b, wanted in (
            ([w[20], w[21], w[22]], [x[20], w[21], w[22]], 3),                              # one word changed
            ([w[20], w[21], w[22], w[23]], [x[20], x[21], x[22], w[23]], 0),                # one of the next five agrees
            ([w[20], w[21], w[22], w[23], w[24]], [x[20], x[21], x[22], w[23], w[24]], 5),  # two of the next five agree
            ([w[21], w[22], w[23]], [x[20], w[21], w[22], w[23]], 3),                       # one word more
            ([w[21], w[22], w[23]], [x[20], x[21], w[21], w[22], w[23]], 3),                # two words more
            ([w[21], w[22], w[23]], [x[20], x[21], x[22], w[21], w[22], w[23]], 0)):        # three words more
        for turned in (False, True):
            left, right = base + tail_a, base + tail_b
            if turned:                                                                      # and the same backwards
                left, right = left[::-1], right[::-1]
            s, r = pair(left, right, lead=[SAID], lead_right=[])
            q = r.quotations()
            same("one quotation", len(q), 1)
            same("words of the first text {} {}".format(wanted, turned), q[0]["words"], 14 + wanted)
    # The next block after any two words of texts that are made of few words and so agree often, against a slow count
    draw, met = S.Draw("following"), Counter()
    s, r = runs(*[I.record("BH{:05d}".format(k), I.page(40, {}, draw, I.FILLER[:6])) for k in range(6)])
    for a, b, step in product(range(len(r.keys)), range(0, len(r.keys), 7), (1, -1)):
        found = r._next(a, b, step)
        same("next block after {} and {} by {}".format(a, b, step), found, slow_next(r, a, b, step))
        met[found is None] += 1
    true("both with and without a next block", min(met.values()) > 100)


@test
def quotations():
    """Twelve words after a word of saying, explained within twelve words, with a source that says no one said it."""
    w = new(60)
    for size, wanted in ((11, 0), (12, 1)):
        s, r = pair(w[:size], w[:size], lead=[SAID])
        same("run of {}".format(size), len(r.quotations()), wanted)
    for gap, wanted in ((7, 1), (8, 0)):
        s, r = pair(w[:12], w[:12], lead=[SAID] + I.page(gap, {}, S.Draw("gap", gap)))
        same("word of saying {} words before".format(gap + 1), len(r.quotations()), wanted)
    s, r = pair(w[:12], w[:12])
    same("no word of saying", r.quotations(), [])
    s, r = pair(w[:12], w[:12], lead=[SAID], lead_right=[SAID])
    same("both say it: two quotations without a source", [q["source"] for q in r.quotations()], [None, None])
    s, r = pair([SAID] + w[:12], [SAID] + w[:12])
    q = r.quotations()
    same("the word of saying does not belong to the quotation", [(x["words"], x["source"]) for x in q], [(12, None)] * 2)
    s, r = pair([SAID] + w[:11], [SAID] + w[:11])
    same("twelve words with the word of saying are too few", r.quotations(), [])
    for gap, wanted in ((11, True), (12, False)):
        tail = I.page(gap, {}, S.Draw("tail", gap)) + [YANI]
        s, r = pair(w[:12] + tail, w[:12], lead=[SAID])
        q = r.quotations()[0]
        same("explanation word as word {} after".format(gap + 1), T.is_explained(s, q), wanted)
    # Overlapping runs with several partners: the longest gives the quotation, then the lowest number
    draw = S.Draw("overlap")
    s, r = runs(I.record("BH00001", I.page(30, {}, draw) + [SAID] + w[:20] + I.page(30, {}, draw)),
                I.record("BH00002", w[2:14] + I.page(30, {}, draw)), I.record("BH00003", w[:18] + I.page(30, {}, draw)),
                I.record("BH00004", w[:18] + I.page(30, {}, draw)))
    q = r.quotations()
    same("one row", [(x["words"], x["partner"], x["source"]["record"], x["works"]) for x in q], [(18, 2, 2, 4)])
    same("who has the sentence", [r.stands_in(k, q[0]) for k in range(4)], [True] * 4)
    # A longer partner that says the word itself gives the quotation, a shorter one without it gives the source
    s, r = runs(I.record("BH00001", I.page(30, {}, draw) + [SAID] + w[:20] + I.page(30, {}, draw)),
                I.record("BH00002", [SAID] + w[:20] + I.page(30, {}, draw)), I.record("BH00003", w[:15]))
    q = [x for x in r.quotations() if x["record"] == 0]
    same("quotation and source", [(x["words"], x["partner"], x["source"]["record"], x["source"]["words"]) for x in q],
         [(20, 1, 2, 15)])


def slow_quotations(s, r):
    """Every quotation by comparing all words of all records two by two, and joining them by the letter of the rule.

    Here the runs of possible versions are left out before anything is joined. Also returns how many there were."""
    keys, out, left_out = r.keys, [], 0
    for a in range(s.t.records):
        rows = set()
        for b in range(s.t.records):
            if s.t.work[a] == s.t.work[b]:
                continue
            for p in range(r.start[a], r.start[a + 1]):
                for q in range(r.start[b], r.start[b + 1]):
                    if keys[p] != keys[q] or p > r.start[a] and q > r.start[b] and keys[p - 1] == keys[q - 1]:
                        continue
                    n = r.length(p, q, 0)
                    row = r.sentence(p, q, n) if n >= 12 else None
                    if row and r.further(s.t.work[a], s.t.work[b]):
                        left_out += 1
                    elif row:
                        rows.add(row)
        quotes = []                                      # [(first, last, partner), all rows of the quotation]
        while rows:
            lead = min(rows, key=lambda x: (x[0] - x[1], x[2], x))
            rows.remove(lead)
            home = None
            for quote in quotes:
                overlap = len(set(range(quote[0][0], quote[0][1] + 1)) & set(range(lead[0], lead[1] + 1)))
                if home is None and overlap * 2 >= min(quote[0][1] - quote[0][0], lead[1] - lead[0]) + 1:
                    home = quote
            if home:
                home.append(lead)
            else:
                quotes.append([lead])
        for quote in sorted(quotes):
            lead = quote[0]
            fit = [x for x in quote if not x[4] and
                   2 * len(set(range(x[0], x[1] + 1)) & set(range(lead[0], lead[1] + 1))) >= lead[1] - lead[0] + 1]
            out.append((a, r.token[lead[0]], r.token[lead[1]], lead[1] - lead[0] + 1, r.record_of[lead[2]],
                        r.record_of[fit[0][2]] if fit else None))
    return sorted(out), left_out


def verse_library(seed):
    """Sixteen texts that share nine verses, some with a word changed or a و more, most after a word of saying.

    Some also end with one of two set phrases that no word of saying introduces. Two texts with the same phrase may
    be versions of one text by the plan's rule, so neither can be the other's source."""
    draw, w = S.Draw("slow runs", seed), new(300)
    verses = [[w[draw.below(300)] for _ in range(6 + draw.below(20))] for _ in range(9)]
    phrases_, pages = (new(9, 7600), new(9, 7620)), []
    for k in range(16):
        page = []
        for _ in range(7):
            page += I.page(3 + draw.below(9), {}, draw)
            verse = list(verses[draw.below(9) if draw.random() < .8 else 0])
            if draw.random() < .4:
                verse[draw.below(len(verse))] = I.FILLER[draw.below(200)]
            if draw.random() < .3:
                verse.insert(draw.below(len(verse)), "و")
            page += ([SAID] if draw.random() < .8 else []) + verse
        if draw.random() < .6:
            page += I.page(12, {}, draw) + phrases_[draw.below(2)]
        pages.append(I.record("BH{:05d}".format(k), page, work="W{:02d}".format(k // 2 if k < 6 else k)))
    return pages


def small_litanies():
    """Five texts of 260 words, made of the same four verses."""
    draw = S.Draw("small litanies")
    verses, names = I.formulas(4, draw), new(20, 7700)
    return [I.record("BB{:05d}".format(k), I.litany(260, draw, verses, names, .1)) for k in range(5)]


def slow_answers(r, w1, w2):
    """(unannounced, further, loose stretches of w1) by the letter of the definitions.

    Every two words of the two works are compared, every run of seven words is followed from end to end, and all that
    belongs to it is judged together. Nothing is remembered."""
    keys, said, first, second = r.keys, r.next_said, *r.pair(w1, w2)
    side, open_, covered, spans = (first, second).index(w1), [], (set(), set()), []
    for a in r.s.members[first]:
        for b in r.s.members[second]:
            for p in range(r.start[a], r.start[a + 1]):
                for q in range(r.start[b], r.start[b + 1]):
                    if keys[p] != keys[q] or p > r.start[a] and q > r.start[b] and keys[p - 1] == keys[q - 1]:
                        continue
                    n = r.length(p, q, 0)
                    if n < 7:
                        continue
                    blocks = r._on(p, q, -1)[::-1] + [(p, q, n)] + r._on(p + n - 1, q + n - 1, 1)
                    (x, y, _), (c, d, m) = blocks[0], blocks[-1]
                    end = c + m - 1, d + m - 1
                    spans.append((r.token[(x, y)[side]], r.token[end[side]]))
                    begin, i, j = (x, y) if r.introduced(x) or r.introduced(y) else None, said[x], said[y]
                    if not begin:
                        for c, d, m in blocks:           # up to the first word of saying, and what follows it
                            before = min(m, i - c, j - d)
                            if before >= 7:
                                open_.append((c, d, before))
                            if before < m:
                                break
                        begin = next(((c + k, d + k) for c, d, m in blocks for k in range(m) if c + k > i or d + k > j), None)
                    for held, lo, hi in zip(covered, begin or (), end):
                        held.update(range(lo, hi + 1))
    held = sorted({i for lo, hi in spans for i in range(lo, hi + 1)})
    loose = [[i, j] for i, j in zip([i for i in held if i - 1 not in set(held)], [i for i in held if i + 1 not in set(held)])]
    left = ["".join("x" if p + i in covered[0] or q + i in covered[1] else "." for i in range(n)) for p, q, n in open_]
    return bool(open_), any("." * 7 in x for x in left), loose


def joined(stretches):
    """Stretches that touch each other as one."""
    out = []
    for lo, hi in stretches:
        if out and lo <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return out


@test
def remembered_answers():
    """What is asked about two works is what a slow count gives. It does not depend on the direction, on what was asked
    before, or on eviction."""
    met = Counter()
    for library in (verse_library(0), verse_library(1), small_litanies()):
        s, r = runs(*library)
        works = range(len(s.t.works))
        pairs = [(a, b) for a in works for b in works if a != b]

        def answers(r, pairs):
            return {(a, b): (r.unannounced(a, b), r.further(a, b), [list(x) for x in r.loosely(a, b)]) for a, b in pairs}

        plain = answers(r, pairs)
        for a, b in pairs:
            slow = slow_answers(r, a, b)
            same("slow and fast", (plain[a, b][0], plain[a, b][1], joined(plain[a, b][2])), slow)
            met.update(("open" if slow[0] else "all said", "further" if slow[1] else "none further"))
            same("both directions", plain[a, b][:2], plain[b, a][:2])
            lo, hi = s.t.start[s.members[a][0]], s.t.start[s.members[a][-1] + 1]
            true("the loose stretches are places of the first work", all(lo <= x <= y < hi for x, y in plain[a, b][2]))
            blank = [i for i in range(lo, hi) if r.blank_at(i, b)]
            true("and hold every word of an exact run", all(any(x <= i <= y for x, y in plain[a, b][2]) for i in blank))
        about_works = ("open", "further", "loose")
        same("stores apart: one list for each work, and answers for pairs", (
            sorted(r.places_of), [all(isinstance(name, tuple) for name in r.memo[k]) for k in about_works]), (list(works), [True] * 3))
        keep = dict(R.KEEP)
        try:
            for most in (1, 3):
                R.KEEP.update(dict.fromkeys(keep, most))
                small = R.Runs(s)
                same("asked in another order with {} remembered".format(most), answers(small, pairs[::-1]), plain)
                true("the bound holds", all(len(small.memo[k]) <= most for k in about_works) and sorted(small.places_of) == list(works))
                same("and the quotations stay", small.quotations(), r.quotations())
        finally:
            R.KEEP.update(keep)
    true("answers of every kind were met: {}".format(dict(met)), min(met[x] for x in ("open", "all said", "further", "none further")) >= 10)


@test
def slow_and_fast_runs():
    """Runs of all sizes, stock phrases in many works, small changes and litanies. Every pair of words is compared."""
    found = versions = related = 0
    for library in [verse_library(seed) for seed in range(6)] + [small_litanies()]:
        s, r = runs(*library)
        for size, held in ((7, r.group), (12, r.long)):
            known = {}
            for a in range(s.t.records):
                for p in range(r.start[a], r.start[a + 1] - size + 1):
                    known.setdefault(tuple(r.keys[p:p + size]), set()).add(s.t.work[a])
            same("places of runs of {}".format(size), [p for p, g in enumerate(held) if g],
                 [p for a in range(s.t.records) for p in range(r.start[a], r.start[a + 1] - size + 1)
                  if len(known[tuple(r.keys[p:p + size])]) > 1])
        fast = [(q["record"], q["first"], q["last"], q["words"], q["partner"], q["source"] and q["source"]["record"])
                for q in r.quotations()]
        slow, left_out = slow_quotations(s, r)
        same("slow and fast", sorted(fast), slow)
        found += len(slow)
        versions += len(r.versions)
        related += left_out
    true("enough to compare: {} quotations, {} runs with possible versions, {} quotations only from them".format(
        found, related, versions), found > 40 and related > 40 and versions > 5)


@test
def litanies():
    """Two long litanies share very many runs, and each goes on over many verses. Every step is taken about twice, however
    long the runs are, and the memory grows with the texts, not with the number of runs."""
    draw, keep, seen = S.Draw("litanies"), dict(R.KEEP), []
    verses, names = I.formulas(10, draw), new(60, 7700)
    try:
        R.KEEP.update(before=5000, after=5000)
        for size in (5000, 10000):
            s, r = runs(I.record("BB00001", I.litany(size, draw, verses, names)), I.record("BB00002", I.litany(size // 2, draw, verses, names)))
            tracemalloc.start()
            quotes = r.quotations()
            peak = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            true("they quote each other", len(quotes) + len(r.versions) > 0)
            shared, steps, real = sum(1 for _ in r.between(0, 1)), [], r._next
            r.memo["further"].clear()
            r._next = lambda *place: steps.append(1) or real(*place)
            r.quotations()
            seen.append((shared, len(steps) / (shared + r.counts["runs compared for quotations"]), peak))
    finally:
        R.KEEP.update(keep)
    (few, one, small), (many, two, large) = seen
    true("shared runs, steps for each, memory: {}".format(seen), many > 5 * few and max(one, two) < 4 and large < 2 * small)


# Test 2

def reading_case(after=(), before=(), spots=None, stretch=500, lead=(SAID,), sentence_words=14, mark=True, source_room=60,
                 tail=60, extra=(), source_language="Ara", copies=0):
    """A quoting record and its source. Returns (study, runs, rows of test 2, place of the last quoted word)."""
    draw = S.Draw("reading", stretch, source_room, tail)
    sentence = new(sentence_words, 6000)
    left, right = I.page(source_room, {}, draw), I.page(tail, {}, draw)
    for i, w in dict(before).items():
        left[len(left) - 40 + i] = w
    for i, w in dict(after).items():
        right[i] = w
    source = left + sentence + right
    page = I.page(40, {}, draw) + list(lead) + sentence + I.page(stretch, {}, draw)
    last = 40 + len(lead) + sentence_words - 1
    if mark:
        page[last + 3] = YANI
    for i, w in (spots or {}).items():
        page[last + i] = w
    words = sorted(set(dict(after).values()) | set(dict(before).values()))
    records = [I.record("BH00001", page), I.record("BH00002", source, language=source_language),
               I.glossary(words, length=40000)] + list(extra)
    for k in range(copies):
        records.append(I.record("BH1000{}".format(k), I.page(20, {}, draw) + sentence + I.page(20, {}, draw)))
    s = study(*records)
    r = R.Runs(s)
    return s, r, [x for x in T.ReadingOn(s, r).rows([q for q in r.quotations() if q["record"] == 0]) if x["record"] == 0], last


@test
def reading_on():
    """Words 61 to 460, next against previous, words quoted in a row blanked."""
    n, p = new(4), new(4, 6500)
    after, before = {5: n[0], 15: n[1], 25: n[2], 39: n[3]}, {0: p[0], 15: p[1], 25: p[2], 35: p[3]}

    def score(spots, **named):
        s, r, rows, last = reading_case(after, before, spots, **named)
        same("one usable row", [x["reason"] for x in rows], [""])
        same("lines", (rows[0]["next"], rows[0]["previous"]), (sorted(n), sorted(p)))
        scored = T.score_lines(T.ReadingOn(s, r), rows, {w: i for i, w in enumerate(s.cuts)})
        return scored[0]["found_next"], scored[0]["found_previous"], scored[0]["score"]

    same("nothing", score({}), (0, 0, 0))
    same("word 60 and word 61", (score({60: n[0]})[0], score({61: n[0]})[0]), (0, 1))
    same("word 460 and word 461", (score({460: n[0]})[0], score({461: n[0]})[0]), (1, 0))
    same("three next words, one previous", score({100: n[0], 200: n[2], 300: n[3], 150: p[1]}), (3, 1, ONE // 2))
    same("the other way round", score({100: p[0], 200: p[2], 300: p[3], 150: n[1]}), (1, 3, -ONE // 2))
    same("a word counts once", score({100: n[0], 200: n[0]}), (1, 0, ONE // 4))
    s, r, rows, last = reading_case(after, before)
    beside = s.t.names[s.t.form[rows[0]["source_last"] + 1 + 6]]                            # word 7 of the next line
    same("two words in a row are quoted and blanked", score({100: n[0], 101: beside})[0], 0)
    same("apart they are not", score({100: n[0], 103: beside})[0], 1)
    same("a و between them does not help", score({100: n[0], 101: "و", 102: beside})[0], 0)
    same("nor does the edge of the stretch", score({60: n[0], 61: beside})[0] + score({460: n[0], 461: beside})[0], 0)
    same("kind", [reading_case(after, before, mark=m)[2][0]["kind"] for m in (True, False)], ["explained", "cited"])


@test
def edges_of_the_lines():
    """A quoted row that reaches over the end of a line is blanked too, on both lines alike. Every second word is told apart."""
    n, p, e = new(4), new(4, 6500), new(14, 6000)
    after, before = {0: n[0], 15: n[1], 25: n[2], 39: n[3]}, {0: p[0], 15: p[1], 25: p[2], 39: p[3]}

    def found(spots):
        s, r, rows, last = reading_case(after, before, spots)
        x = T.score_lines(T.ReadingOn(s, r), rows, {w: i for i, w in enumerate(s.cuts)})[0]
        return x["found_next"], x["found_previous"], x["score"] - x["score_loose"]

    same("last word of the sentence and first of the next line", found({100: e[13], 101: n[0]})[:2], (0, 0))
    same("last word of the line before and first of the sentence", found({100: p[3], 101: e[0]})[:2], (0, 0))
    same("the same words apart", found({100: e[13], 105: n[0], 110: p[3], 115: e[0]})[:2], (1, 1))
    s, r, rows, last = reading_case(after, before)
    second = s.t.names[s.t.form[rows[0]["source_last"] + 1 + 17]]                           # two words after n[1]
    same("every second word", found({100: n[1], 102: second}), (1, 0, ONE // 4))


@test
def lines_left_out():
    """Why a quotation has no line, one reason after the other, and what is not taken from a line."""
    n, p = new(4), new(4, 6500)
    after, before = {5: n[0], 15: n[1], 25: n[2], 39: n[3]}, {0: p[0], 15: p[1], 25: p[2], 35: p[3]}

    def reason(**named):
        return [x["reason"] for x in reading_case(after, before, **named)[2]]

    same("exactly 40 words before", reason(source_room=40), [""])
    same("line missing before", reading_case({5: n[0]}, {}, source_room=39)[2][0]["reason"],
         "fewer than 40 words before or after the sentence in the source")
    same("line missing after", reading_case({5: n[0]}, {}, tail=39)[2][0]["reason"],
         "fewer than 40 words before or after the sentence in the source")
    same("140 words to look at", (reason(stretch=200), reason(stretch=199)), ([""], ["fewer than 140 words to look at"]))
    same("three works", (reason(copies=1), reason(copies=2)), ([""], ["sentence in more than three works"]))
    more = new(7, 8000)
    draw = S.Draw("versions")
    s, r, rows, last = reading_case(after, before)
    quoting, source = ([s.t.names[x] for x in s.t.form[s.t.start[k]:s.t.start[k + 1]]] for k in (0, 1))
    two = study(I.record("BH00001", quoting + more), I.record("BH00002", source + I.page(9, {}, draw) + more),
                I.glossary(sorted(n + p), length=40000))
    r2 = R.Runs(two)
    quotes = r2.quotations()
    same("versions of one text do not quote each other", ([q for q in quotes if q["record"] == 0], len(r2.versions)), ([], 1))
    same("and are listed", [x["reason"] for x in T.ReadingOn(two, r2).rows(quotes)], [T.VERSIONS])
    same("no telling word", reading_case(after, {})[2][0]["reason"], "no telling word in one of the lines")
    row = reading_case({5: n[0], 15: n[1], 20: p[1]}, before)[2][0]
    same("a word of both lines is not counted", (row["next"], row["previous"]), (sorted(n[:2]), sorted([p[0], p[2], p[3]])))
    same("but stands in the literal share", (row["next_all"], row["previous_all"]), (sorted(n[:2] + [p[1]]), sorted(p)))
    # The stretch ends before the next quotation from the same source
    page = list(quoting)
    page[last + 300:last + 315] = [SAID] + source[8:22]
    s = study(I.record("BH00001", page), I.record("BH00002", source), I.glossary(sorted(n + p), length=40000))
    r = R.Runs(s)
    rows = T.ReadingOn(s, r).rows([q for q in r.quotations() if q["record"] == 0])
    same("next quotation of the same source", rows[0]["to"], last + 300)


@test
def quoted_words():
    """The score of test 1 for quoted sentences, explained against cited, which is reported apart."""
    w, draw, pages = new(14, 6000), S.Draw("quoted"), []
    for k, back in enumerate(((0, 5, 9), (9, 5, 0))):    # explained and in order, cited and in reverse
        page = I.page(400, {60 + 70 * i: w[x] for i, x in enumerate(back)}, draw)
        page[35:50] = [SAID] + w
        if k == 0:
            page[52] = YANI
        pages.append(I.record("BH0000{}".format(k + 1), page))
    s = study(*pages, I.record("BH00003", w + I.page(300, {}, draw)), I.glossary(w))
    quotes = R.Runs(s).quotations()
    rows = T.Order(s).quotations(quotes)
    same("explained and cited", [(r["record"], r["kind"], r["pairs"], T.place_score(r["pairs"])) for r in rows],
         [(0, "explained", [(1, 1)] * 3, ONE), (1, "plain", [(0, 1)] * 3, 0)])


def reading_library(seed):
    """Quoting texts and their sources, with single words and rows of two or three carried over at random."""
    draw, records, spare, pool = S.Draw("reading library", seed), [], [], iter(range(5000, 9000))
    for k in range(30):
        sentence = [I.word(next(pool)) for _ in range(12 + draw.below(5))]
        source = I.page(35 + draw.below(60), {}, draw) + sentence + I.page(35 + draw.below(60), {}, draw)
        at = source.index(sentence[0])
        for _ in range(20):
            i = draw.below(len(source))
            if not at <= i < at + len(sentence):
                source[i] = I.word(next(pool))
                spare.append(source[i])
        text = I.page(10 + draw.below(30), {}, draw) + [SAID] + sentence
        last = len(text) - 1
        text += I.page(180 + draw.below(500), {}, draw)
        for _ in range(40):                              # rows of up to three words, also across the edges of the stretch
            i, j, n = last + 1 + draw.below(len(text) - last - 4), draw.below(len(source) - 3), 1 + draw.below(3)
            text[i:i + n] = source[j:j + n]
        for i in (last + 60, last + 460):
            if i + 2 < len(text):
                j = at + len(sentence) - 1 + draw.below(30)
                text[i:i + 2] = source[j:j + 2]
        if draw.random() < .5:
            text[last + 1 + draw.below(20)] = YANI
        if draw.random() < .3:                           # the same sentence once more
            i = last + 210 + draw.below(100)
            text[i:i + 1 + len(sentence)] = [SAID] + sentence
        records += [I.record("BH{:05d}".format(2 * k), text), I.record("{}{:05d}".format("BB" if k % 3 else "BH", 2 * k + 1), source)]
    return records + [I.glossary(spare, "BH90000", 40000), I.glossary(spare, "BB90000", 40000)]


@test
def slow_and_fast_lines():
    """Test 2 once more on lists of words, from the quotations on."""
    seen = Counter()
    for seed in range(4):
        records = reading_library(seed)
        s = study(*records)
        r = R.Runs(s)
        words = {pin: text[0][1].split() for pin, _, _, text in records}
        size, count, works = Counter(), Counter(), {}
        for pin, line in words.items():
            size[pin[:2]] += len(line)
            for w in line:
                count[pin[:2], w] += 1
                works.setdefault(w, set()).add(pin)
        quotes, reading = r.quotations(), T.ReadingOn(s, r)
        rows = reading.rows(quotes)
        fast = {(x["record"], x["first"]): x for x in T.score_lines(reading, rows, {w: i for i, w in enumerate(s.cuts)})}
        for row in rows:
            if row["reason"] == T.VERSIONS:
                seen["version"] += 1
                continue
            pin, other = s.t.pins[row["record"]], s.t.pins[row["source"]]
            text, source = words[pin], words[other]
            base, base2 = s.t.start[row["record"]], s.t.start[row["source"]]
            first, last, a, b = row["first"] - base, row["end"] - base, row["source_first"] - base2, row["source_last"] - base2
            same("the sentence, which may go on across small differences", (text[first:first + 12], text[first - 1]),
                 (source[a:a + 12], SAID))
            seen["followed"] += text[first:last + 1] != source[a:b + 1]
            if a < 40 or len(source) - 1 - b < 40:
                same("no line", row["reason"], "fewer than 40 words before or after the sentence in the source")
                seen["no line"] += 1
                continue
            before, after = source[a - 40:a], source[b + 1:b + 41]

            def rare(w):
                return len(works[w]) > 1 and all(count[x[:2], w] * 4000 <= size[x[:2]] for x in (pin, other))

            taken = set(text[first:last + 1]) | set(source[a:b + 1])
            following = sorted({w for w in after if rare(w)} - set(before) - taken)
            previous = sorted({w for w in before if rare(w)} - set(after) - taken)
            end = min([last + 460, len(text) - 1] + [q["first"] - base - 1 for q in quotes
                                                    if q["record"] == row["record"] and q["first"] - base > last])
            if end - (last + 61) + 1 < 140:
                same("too short", row["reason"], "fewer than 140 words to look at")
                seen["too short"] += 1
                continue
            same("lines", (row["next"], row["previous"]), (following, previous))
            same("usable", row["reason"], "" if following and previous else "no telling word in one of the lines")
            if row["reason"]:
                continue
            wide = [source[max(0, a - 41):a + 1], source[b:b + 42]]      # one word more on either side of each line
            pairs = {x for line in wide for x in zip(line, line[1:])}
            stay = {text[i] for i in range(last + 61, end + 1)
                    if not (i + 1 < len(text) and (text[i], text[i + 1]) in pairs) and (text[i - 1], text[i]) not in pairs}
            x = fast[row["record"], row["first"]]

            def share(line):
                return ONE * len(stay & line) // len(line)

            same("score", x["score"], share(set(following)) - share(set(previous)))
            same("score of all words", x["score_all"],
                 share({w for w in after if rare(w)}) - share({w for w in before if rare(w)}))
            seen["scored"] += 1
            seen["blanked"] += x["blanked"]
            seen["next quotation"] += end < min(last + 460, len(text) - 1)
            seen["backward"] += x["score"] < 0
    true("all cases were met: {}".format(dict(seen)), min(seen[x] for x in (
        "scored", "no line", "too short", "blanked", "next quotation", "backward")) >= 3)


@test
def verdict_on_reading():
    """Both measures must say the same, and the literal share must not contradict support."""
    def numbers_(pooled, dealt=None, high=ONE // 10, high2=None, works=60):
        return {"explained_works": works, "pooled": {"value": pooled, "high": high},
                "dealt": {"value": pooled if dealt is None else dealt, "high": high if high2 is None else high2}}

    five = 5 * ONE // 100
    for result, whole, p, enough, wanted in (
            (numbers_(five), numbers_(five), ONE // 100, True, "support"),
            (numbers_(five), numbers_(five), ONE // 100 + 1, True, "inconclusive"),
            (numbers_(five, works=59), numbers_(five), 0, True, "inconclusive"),
            (numbers_(five), numbers_(five), 0, False, "inconclusive"),
            (numbers_(five - 1), numbers_(five), 0, True, "inconclusive"),
            (numbers_(five, five - 1), numbers_(five), 0, True, "inconclusive"),              # the deal's contrast is too small
            (numbers_(five), numbers_(five - 1), 0, True, "inconclusive"),                    # the literal share is too small
            (numbers_(five, high=ONE // 10 - 1), numbers_(five), 0, True, "against"),
            (numbers_(five, high=ONE // 10 - 1, high2=ONE // 10), numbers_(five), 0, True, "inconclusive"),
            (numbers_(None), numbers_(five), ONE, True, "inconclusive")):
        same((result, p), T.decide_reading(result, whole, p, enough)[0], wanted)
    empty = T.reading_result([], 9, 9)
    same("nothing to compare", T.decide_reading(empty, empty, ONE, True)[0], "inconclusive")
    for sign, wanted in ((1, "support"), (-1, "against")):   # words of the next line, or of the previous one
        table = [{"author": "BB" if k % 3 else "BH", "explained": sign * ONE * (2 + k % 3) // 10 if k % 2 else None,
                  "cited": None if k % 2 else ONE * (k % 5 - 2) // 50} for k in range(200)]
        result = T.reading_result(table, 999, 199, ("verdict",))
        same("direction {}".format(sign), T.decide_reading(result, result, S.holm(None, result["p"])[1], True)[0], wanted)
    scored = [{"record": r, "kind": k, "score": v, "source": 9 if v > 3 else 2} for r, k, v in
              ((0, "explained", 4), (0, "explained", 8), (1, "explained", 1), (1, "cited", 3), (2, "cited", 5))]
    draw = S.Draw("votes")
    s = study(I.record("BH00001", I.page(9, {}, draw)), I.record("BH00002", I.page(9, {}, draw), work="BH00001"),
              I.record("BH00003", I.page(9, {}, draw)))
    same("one vote for each work and kind", [(v["explained"], v["cited"]) for v in T.reading_votes(s, scored)],
         [(13 // 3, 3), (None, 5)])

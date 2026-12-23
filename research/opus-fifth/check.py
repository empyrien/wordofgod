"""Checks of the fifth study on invented text. Nothing here opens the collection.

    python3 -B research/opus-fifth/check.py                 all checks
    python3 -B research/opus-fifth/check.py NAME [NAME...]   some of them
    python3 -B research/opus-fifth/check.py --timing         time and memory on invented text of the full size

The last line of a full run is a digest of every file written on the way. Two runs must print the same one:
Python changes its hash seed from run to run, and the checks themselves change the order of the records.
"""
import argparse
from collections import Counter
import contextlib
import csv
from fractions import Fraction
import io
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
import traceback
import types
import unicodedata

import fifth_invented as I
import fifth_plant as P
import fifth_replies as Y
import fifth_runs as R
import fifth_seal as Z
import fifth_sets as T3
import fifth_stats as S
import fifth_tests as T
import fifth_texts as X
import fifth_words as W
import packet
import study as counting

ONE, YANI, SAID = S.ONE, I.YANI, I.SAID
TESTS, DIGESTS = [], {}


def test(function):
    TESTS.append(function)
    return function


def same(what, found, wanted):
    if found != wanted:
        raise AssertionError("{}: found {!r}, wanted {!r}".format(what, found, wanted))


def true(what, value):
    if not value:
        raise AssertionError(what)


def stops(what, words, function, *args, **named):
    """The call must end with a Stop whose message holds these words."""
    try:
        function(*args, **named)
    except X.Stop as error:
        true("{}: stopped for another reason: {}".format(what, error), words in str(error))
        return
    raise AssertionError(what + ": did not stop")


def study(*records):
    return X.Study(X.Texts(records))


def new(n, base=5000):
    """n invented words that are no filler."""
    return [I.word(base + i) for i in range(n)]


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
    same("madda", W.forms("آن أن إن ٱن"), ["آن", "ان", "ان", "ان"])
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
                          ("لقای", "لقا"), ("رای", "راي"), ("آن", "ان"), ("هیئة", "هييه"), ("تأويل", "تاويل")):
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
            ({"بالشمس": 1, "الشمس": 3, "شمس": 9}, "بالشمس", ("شمس", False)),
            ({"وبشمسهم": 1, "بشمسهم": 2, "شمسهم": 3, "شمس": 9}, "وبشمسهم", ("شمس", True)),
            ({"كتابها": 2, "كتاب": 9}, "كتابها", ("كتاب", False)),
            ({"رحمتي": 1, "رحمة": 9}, "رحمتي", ("رحمه", False))):
        lexicon = W.Lexicon(counts)
        same(typed, lexicon.cut(lexicon.match(typed)), wanted)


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
            ("بیان", None)):
        for arabic in (True, False):
            same(text, look(text, arabic), wanted)
    same("معنى ان in Arabic", look("معنى ان", True), (0, "ahead"))
    same("معنی ان in Persian", look("معنی ان", False), (1, "back"))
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
    same("ends", S.ends(list(range(9999, 0, -1))), (250, 9750))
    same("Holm", [S.holm(ONE // 200, ONE // 100), S.holm(ONE // 100, ONE // 250), S.holm(None, ONE // 300),
                  S.holm(ONE // 2, ONE * 3 // 4)],
         [[ONE // 100, ONE // 100], [ONE // 100, ONE // 125], [ONE, 2 * (ONE // 300)], [ONE, ONE]])
    for a, n1, b, n2 in ((3, 4, 1, 4), (0, 5, 5, 5), (5, 5, 0, 5), (12, 40, 4, 40), (2, 3, 9, 200)):
        exact = sum(Fraction(comb(n1, x) * comb(n2, a + b - x), comb(n1 + n2, a + b))
                    for x in range(a, min(n1, a + b) + 1) if a + b - x <= n2)
        same("Fisher", S.fisher(a, n1, b, n2), -(-exact.numerator * ONE // exact.denominator))
    same("ratio", [S.ratio(4, 10, 1, 5), S.ratio(1, 2, 0, 5), S.ratio(0, 2, 0, 5), S.ratio(1, 2, 0, 0)],
         [2 * ONE, S.HUGE, None, None])
    same("habit", S.habit(3 * ONE, 10 * ONE, 20), 3 * ONE // 10)
    first = [S.Draw("numbers").below(10 ** 6) for _ in range(2)]
    same("a named draw repeats itself", first[0], first[1])
    true("names give different draws", S.Draw("a").random() != S.Draw("b").random())


def near(what, found, exact, draws, width=4.5):
    """A simulated share must lie within the error of its draws around the exact one."""
    f, e = found / ONE, float(exact)
    true("{}: {:.4f} is too far from {:.4f}".format(what, f, e),
         abs(f - e) <= width * (e * (1 - e) / draws) ** .5 + 2 / draws)


@test
def swapping():
    """Test 1's chance, against every way of trading the two numbers of each work."""
    for k, rows in enumerate(([3, 1, 2], [5, -1, 2, 2, -3, 4, 0, 1], [1] * 9, [-2, -2, 1], [7, 1, 1, 1, 1, 1, 1, 1, 1, 1])):
        rows = [r * ONE // 10 for r in rows]
        sums = [sum(x) for x in product(*[(r, -r) for r in rows])]
        exact = Fraction(sum(s >= sum(rows) for s in sums), len(sums))
        for draws in (4999, 19999):                      # small and large tables
            near("swaps {}".format(k), S.p_of(*S.swap_test(rows, draws, S.Draw("swapping", k))), exact, draws)


@test
def dealing():
    """Test 2's chance, against every allowed way of dealing the kinds out again."""
    works = [("BB", 5, None), ("BB", None, 1), ("BB", None, 2), ("BB", 4, 1), ("BH", 9, None), ("BH", 3, None),
             ("BH", None, 4), ("BH", None, 0), ("BH", None, 6), ("BH", 2, 5), ("BH", 7, 6)]
    works = [(a, e if e is None else e * ONE // 10, c if c is None else c * ONE // 10) for a, e, c in works]
    seen, hits, total = S.gap(works), 0, 0
    both = [w for w in works if w[1] is not None and w[2] is not None]
    single = {a: [w for w in works if w[0] == a and w not in both] for a in ("BB", "BH")}
    ways = [list(combinations(range(len(single[a])), sum(w[1] is not None for w in single[a]))) for a in ("BB", "BH")]
    for turns in product((0, 1), repeat=len(both)):
        for bb, bh in product(*ways):
            new_works = [(a, c, e) if t else (a, e, c) for t, (a, e, c) in zip(turns, both)]
            for author, chosen in (("BB", bb), ("BH", bh)):
                for i, (a, e, c) in enumerate(single[author]):
                    v = e if e is not None else c
                    new_works.append((a, v, None) if i in chosen else (a, None, v))
            same("numbers of votes stay", [sum(w[j] is not None for w in new_works) for j in (1, 2)],
                 [sum(w[j] is not None for w in works) for j in (1, 2)])
            hits += S.gap(new_works) >= seen
            total += 1
    near("deals", S.p_of(*S.deal_test(works, 20000, S.Draw("dealing"))), Fraction(hits, total), 20000)
    same("one kind only", S.gap([("BB", 1, None)]), None)
    low, high = S.gap_limits(works, 999, S.Draw("dealing", "limits"))
    true("limits lie around the value", low < seen < high)


@test
def limits():
    """Limits get narrower with more works, hold the value, and draw whole works by author."""
    rows = [(ONE * (k % 7 - 2) // 10, ONE // 2) for k in range(70)]
    wide = S.habit_limits([rows[:14]], 999, S.Draw("limits", 1))
    narrow = S.habit_limits([rows], 999, S.Draw("limits", 2))
    value = S.habit(sum(d for d, _ in rows), sum(q for _, q in rows), len(rows))
    true("value inside", narrow[0] < value < narrow[1])
    true("narrower", narrow[1] - narrow[0] < wide[1] - wide[0])
    same("an author with one work never loses it", S.habit_limits([[(ONE // 10, 0)], [(0, 0)]], 99, S.Draw("x")),
         (ONE // 20, ONE // 20))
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
        rows, _ = T.Order(s).run()
        row = next((r for r in rows if r["kind"] == "explained"), None)
        if pairs or close:
            same(spots, (row["telling"], row["pairs"], row["near"]), (telling_words, pairs, close))
            same("no plain place this near", [r["kind"] for r in rows], ["explained"])
        else:
            same(spots, row, None)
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
            ({"habit": ONE // 10 - 1}, 0, True, "inconclusive"),
            ({"high": 15 * ONE // 100 - 1}, 0, True, "against"),                  # against wins over support
            ({"authors": {"BB": {"difference": 0}, "BH": {"difference": 1}}}, 0, True, "inconclusive"),
            ({"authors": {"BH": {"difference": 1}}}, 0, True, "inconclusive")):
        same(change or p, T.decide_order({**good, **change}, p, enough)[0], wanted)
    empty = T.order_result([], 9, 9)
    same("no works", T.decide_order(empty, ONE)[0], "inconclusive")
    table = [{"work": k, "author": "BB" if k % 4 else "BH", "explained": ONE * (6 + k % 3) // 10,
              "plain": ONE // 2 if k % 5 else None} for k in range(200)]
    result = T.order_result(table, 999, 199, ("verdict",))
    same("works with one kind only are left out and counted", (result["works"], result["works_without_plain"]), (160, 40))
    same("a clear order", T.decide_order(result, S.holm(result["p"], None)[0])[0], "support")
    same("both authors", {a: v["works"] for a, v in result["authors"].items()}, {"BB": 120, "BH": 40})
    for v in table:
        v["explained"] = ONE - v["explained"]
    result = T.order_result(table, 999, 199, ("verdict",))
    same("the opposite order counts against", (result["p"], T.decide_order(result, ONE)[0]), (ONE, "against"))


# Runs and quotations

def runs(*records):
    s = study(*records)
    return s, R.Runs(s)


def pair(left, right, lead=(), lead_right=(), work="BH00002"):
    """Two records of two works that hold these stretches, each after 50 words and before 50 more.

    The two have no filler word in common, so nothing but the stretches can agree."""
    draw = S.Draw("pair", len(left), len(right))
    pages = [I.page(50, {}, draw, filler) + list(said) + list(run) + I.page(50, {}, draw, filler)
             for run, said, filler in ((left, lead, I.FILLER[:500]), (right, lead_right, I.FILLER[500:]))]
    return runs(I.record("BH00001", pages[0]), I.record("BH00002", pages[1], work=work))


@test
def shared_runs():
    """Seven words are a shared run and six are not. A و counts for nothing. One work shares nothing with itself."""
    w = new(40)
    for size, wanted in ((6, False), (7, True)):
        s, r = pair(w[:size], w[:size])
        same("run of {}".format(size), r.unannounced(0, 1), wanted)
        same("blanked words of {}".format(size), sum(r.blank_at(i, 1) for i in range(s.t.start[1])), size if wanted else 0)
    s, r = pair(w[:7], w[:7], work="BH00001")
    same("two records of one work", (len(s.t.works), any(r.group)), (1, False))
    for left in (["و"] + w[:7], w[:3] + ["و"] + w[3:7], ["و" + w[0]] + w[1:7]):
        s, r = pair(left, w[:7])
        same("spacing of و", r.unannounced(0, 1), True)
    s, r = pair(w[:7], w[:3] + ["و"] + w[3:7])
    same("the standing و is not a word of the run", [r.length(p, next(r.partners(p, 1)), 7)
                                                    for p in range(len(r.group)) if r.group[p]][0], 7)
    # A word of saying in either text introduces the run, at eight words but not at nine
    for gap, wanted in ((7, False), (8, True)):
        s, r = pair(w[:7], w[:7], lead=[SAID] + I.page(gap, {}, S.Draw("gap", gap)))
        same("word of saying {} words before".format(gap + 1), r.unannounced(0, 1), wanted)
    s, r = pair([SAID] + w[:7], [SAID] + w[:7])
    same("the shared run begins with the word of saying", r.unannounced(0, 1), False)
    # A third work must not be taken for the second
    draw = S.Draw("third")
    s, r = runs(I.record("BH00001", w[:7] + I.page(9, {}, draw)), I.record("BH00002", w[:7]), I.record("BH00003", w[10:19]))
    same("blanked for the work that shares it", [r.blank_at(3, 1), r.blank_at(3, 2)], [True, False])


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
    same("one row", [(x["words"], x["partner"], x["partners"], x["source"]["record"], x["works"]) for x in q],
         [(18, 2, [1, 2, 3], 2, 4)])
    # A longer partner that says the word itself gives the quotation, a shorter one without it gives the source
    s, r = runs(I.record("BH00001", I.page(30, {}, draw) + [SAID] + w[:20] + I.page(30, {}, draw)),
                I.record("BH00002", [SAID] + w[:20] + I.page(30, {}, draw)), I.record("BH00003", w[:15]))
    q = [x for x in r.quotations() if x["record"] == 0]
    same("quotation and source", [(x["words"], x["partner"], x["source"]["record"], x["source"]["words"]) for x in q],
         [(20, 1, 2, 15)])


def slow_quotations(s, r):
    """Every quotation by comparing all words of all records two by two."""
    keys, out = r.keys, {}
    for a in range(s.t.records):
        for b in range(s.t.records):
            if s.t.work[a] == s.t.work[b]:
                continue
            for p in range(r.start[a], r.start[a + 1]):
                for q in range(r.start[b], r.start[b + 1]):
                    if keys[p] != keys[q] or not r.head(p, q):
                        continue
                    n = r.length(p, q, 0)
                    if n < 12:
                        continue
                    p0, p1, q0, q1 = r.spread(p, q, n)
                    if not r.introduced(p0):
                        x = r.inside(p0, p1)
                        if x is None or p1 - x < 12:
                            continue
                        y = r.inside(q0, q1)
                        q0 = y + 1 if y is not None else q0 + x + 1 - p0
                        p0 = x + 1
                    out.setdefault(a, set()).add((p0 - p1 - 1, q0, p0, p1))
    rows = []
    for a in sorted(out):
        kept = []
        for row in sorted(out[a]):
            if all(row[3] < k[2] or row[2] > k[3] for k in kept):
                kept.append(row)
        rows += [(a, r.token[k[2]], r.token[k[3]], -k[0], r.record_of[k[1]]) for k in sorted(kept, key=lambda k: k[2])]
    return rows


@test
def slow_and_fast_runs():
    """Runs of all sizes, stock phrases in many works and small changes. Every pair of words is compared."""
    draw, w = S.Draw("slow runs"), new(300)
    verses = [[w[draw.below(300)] for _ in range(6 + draw.below(20))] for _ in range(9)]
    pages = []
    for k in range(16):
        page = []
        for _ in range(7):
            page += I.page(3 + draw.below(9), {}, draw)
            verse = list(verses[draw.below(9) if draw.random() < .8 else 0])
            if draw.random() < .4:
                verse[draw.below(len(verse))] = I.FILLER[draw.below(200)]
            if draw.random() < .3:
                verse.insert(draw.below(len(verse)), "و")
            page += ([SAID] if draw.random() < .6 else []) + verse
        pages.append(I.record("BH{:05d}".format(k), page, work="W{:02d}".format(k // 2 if k < 6 else k)))
    s, r = runs(*pages)
    for size, held in ((7, r.group), (12, r.long)):
        known = {}
        for a in range(s.t.records):
            for p in range(r.start[a], r.start[a + 1] - size + 1):
                known.setdefault(tuple(r.keys[p:p + size]), set()).add(s.t.work[a])
        same("places of runs of {}".format(size), [p for p, g in enumerate(held) if g],
             [p for a in range(s.t.records) for p in range(r.start[a], r.start[a + 1] - size + 1)
              if len(known[tuple(r.keys[p:p + size])]) > 1])
    fast = [(q["record"], q["first"], q["last"], q["words"], q["partner"]) for q in r.quotations()]
    slow = slow_quotations(s, r)
    true("enough to compare", len(slow) > 40)
    same("slow and fast", fast, slow)
    # For a run with very many places only one partner is followed. It must be one that agrees longest.
    for g in range(1, len(r.long_edge) - 1):
        lo, hi = r.long_edge[g], r.long_edge[g + 1]
        rows = list(zip(r.long_work[lo:hi], r.long_places[lo:hi]))
        for q, x in r._stock(rows).items():
            work = s.t.work[r.record_of[q]]
            same("longest partner", r.length(q, x, 12), max(r.length(q, y, 12) for w2, y in rows if w2 != work))
            true("partner in another work", s.t.work[r.record_of[x]] != work)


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
    return s, r, T.ReadingOn(s, r).rows([q for q in r.quotations() if q["record"] == 0]), last


@test
def reading_on():
    """Words 61 to 460, next against previous, words quoted in a row blanked."""
    n, p, z = new(4), new(4, 6500), I.FILLER[7]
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
    beside = s.t.names[s.t.form[s.t.start[1] + rows[0]["source_last"] - s.t.start[1] + 1 + 6]]     # word 7 of the next line
    same("two words in a row are quoted and blanked", score({100: n[0], 101: beside})[0], 0)
    same("apart they are not", score({100: n[0], 103: beside})[0], 1)
    same("a و between them does not help", score({100: n[0], 101: "و", 102: beside})[0], 0)
    same("nor does the edge of the stretch", score({60: n[0], 61: beside})[0] + score({460: n[0], 461: beside})[0], 0)
    same("kind", [reading_case(after, before, mark=m)[2][0]["kind"] for m in (True, False)], ["explained", "cited"])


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
    rows = T.ReadingOn(two, r2).rows([q for q in r2.quotations() if q["record"] == 0])
    same("versions of one text", [x["reason"] for x in rows], ["a further shared run without a word of saying"])
    same("no telling word", reading_case(after, {})[2][0]["reason"], "no telling word in one of the lines")
    row = reading_case({5: n[0], 15: n[1], 20: p[1]}, before)[2][0]
    same("a word of both lines is not counted", (row["next"], row["previous"]), (sorted(n[:2]), sorted([p[0], p[2], p[3]])))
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
                j = at + len(sentence) + draw.below(30)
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
            pin, other = s.t.pins[row["record"]], s.t.pins[row["source"]]
            text, source = words[pin], words[other]
            base, base2 = s.t.start[row["record"]], s.t.start[row["source"]]
            first, last, a, b = row["first"] - base, row["last"] - base, row["source_first"] - base2, row["source_last"] - base2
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
                                                    if q["record"] == row["record"] and q["first"] > row["last"]])
            if end - (last + 61) + 1 < 140:
                same("too short", row["reason"], "fewer than 140 words to look at")
                seen["too short"] += 1
                continue
            same("lines", (row["next"], row["previous"]), (following, previous))
            same("usable", row["reason"], "" if following and previous else "no telling word in one of the lines")
            if row["reason"]:
                continue
            pairs = set(zip(after, after[1:])) | set(zip(before, before[1:]))
            stay = {text[i] for i in range(last + 61, end + 1)
                    if not (i + 1 < len(text) and (text[i], text[i + 1]) in pairs) and (text[i - 1], text[i]) not in pairs}
            x = fast[row["record"], row["first"]]
            same("score", x["score"], ONE * len(stay & set(following)) // len(following)
                 - ONE * len(stay & set(previous)) // len(previous))
            seen["scored"] += 1
            seen["blanked"] += x["blanked"]
            seen["next quotation"] += end < min(last + 460, len(text) - 1)
            seen["backward"] += x["score"] < 0
    true("all cases were met: {}".format(dict(seen)), min(seen[x] for x in (
        "scored", "no line", "too short", "blanked", "next quotation", "backward")) >= 3)


@test
def verdict_on_reading():
    good = {"explained_works": 60, "reading_on": 5 * ONE // 100, "high": ONE // 10}
    for change, p, enough, wanted in (
            ({}, ONE // 100, True, "support"), ({}, ONE // 100 + 1, True, "inconclusive"),
            ({"explained_works": 59}, 0, True, "inconclusive"), ({}, 0, False, "inconclusive"),
            ({"reading_on": 5 * ONE // 100 - 1}, 0, True, "inconclusive"),
            ({"high": ONE // 10 - 1}, 0, True, "against"), ({"reading_on": None}, ONE, True, "inconclusive")):
        same(change or p, T.decide_reading({**good, **change}, p, enough)[0], wanted)
    same("nothing to compare", T.decide_reading(T.reading_result([], 9, 9), ONE)[0], "inconclusive")
    for sign, wanted in ((1, "support"), (-1, "against")):   # words of the next line, or of the previous one
        table = [{"author": "BB" if k % 3 else "BH", "explained": sign * ONE * (2 + k % 3) // 10 if k % 2 else None,
                  "cited": None if k % 2 else ONE * (k % 5 - 2) // 50} for k in range(200)]
        result = T.reading_result(table, 999, 199, ("verdict",))
        same("direction {}".format(sign), T.decide_reading(result, S.holm(None, result["p"])[1])[0], wanted)
    scored = [{"record": r, "kind": k, "score": v} for r, k, v in
              ((0, "explained", 4), (0, "explained", 8), (1, "explained", 1), (1, "cited", 3), (2, "cited", 5))]
    draw = S.Draw("votes")
    s = study(I.record("BH00001", I.page(9, {}, draw)), I.record("BH00002", I.page(9, {}, draw), work="BH00001"),
              I.record("BH00003", I.page(9, {}, draw)))
    same("one vote for each work and kind", [(v["explained"], v["cited"]) for v in T.reading_votes(s, scored)],
         [(13 // 3, 3), (None, 5)])


# Test 3

@test
def windows():
    """240 words from the words 1, 81 and 161 after an explanation word, and plain windows far from any."""
    draw = S.Draw("windows")
    for length, starts, short in ((451, [51, 131, 211], 0), (450, [51, 131], 1), (290, [], 3)):
        s = study(I.record("BH00001", I.page(length, {50: YANI}, draw)))
        found, missing = T3.explanation_windows(s)
        same("windows in {} words".format(length), (found.get(0, []), sum(missing.values())), (starts, short))
    s = study(I.record("BH00001", I.page(900, {50: "المراد", 51: "به", 131: "تفسير"}, draw)))
    same("both kinds, after the last word of a phrase, none twice", T3.explanation_windows(s)[0][0],
         [52, 132, 212, 292])

    def plain(length, mark, wanted=99):
        s = study(I.record("BH00001", I.page(length, {mark: YANI} if mark is not None else {}, draw)))
        return T3.plain_windows(s, {("BH", "Ara"): wanted})

    same("raster", plain(1000, None)[0][0], list(range(0, 761, 80)))
    same("mark inside or up to 400 words before", plain(1040, 400)[0][0], [0, 80, 160])
    same("mark 401 words before", plain(1040, 399)[0][0], [0, 80, 800])
    found, missing, offered = plain(1000, None, 4)
    same("as many as asked for", (len(found[0]), missing, offered), (4, {("BH", "Ara"): 0}, {("BH", "Ara"): 10}))
    same("chosen by hash", found[0], sorted(sorted(range(0, 761, 80), key=lambda x: S.digest("plain", "BH00001", x + 1))[:4]))
    same("a shortage is reported", plain(500, None, 9)[1], {("BH", "Ara"): 5})
    # Quotas are kept apart by author and language
    s = study(*[I.record(pin, I.page(600, {}, draw), language=lang)
                for pin, lang in (("BH00001", "Ara"), ("BH00002", "Per"), ("BB00001", "Ara"), ("BH00003", "Ara"))])
    found, missing, _ = T3.plain_windows(s, {("BH", "Per"): 3, ("BB", "Ara"): 7})
    same("author and language", (sorted(found), missing), ([0, 2], {("BH", "Per"): 0, ("BB", "Ara"): 2}))


def shared_of(s, r=None, found=None):
    if found is None:
        explained = T3.explanation_windows(s)[0]
        found = {"explained": explained, "plain": T3.plain_windows(s, T3.by_class(s, explained))[0]}
    return T3.Shared(s, r or R.Runs(s), found)


@test
def choosing():
    """Rarest first, six words apart in both windows, words that stand once, five to eight of them."""
    s = study(I.record("BH00001", new(12) + I.FILLER))
    shared, w = shared_of(s, found={"explained": {}, "plain": {}}), {x: i for i, x in enumerate(s.cuts)}
    c = [w[x] for x in new(12)]
    shared.in_windows = Counter({x: 2 for x in c})

    def chosen(matches):
        found = shared.choose(matches)
        return found and [c.index(x) for x, _, _ in found[1]]

    line = [(10 * k, 300 + 10 * k, c[k]) for k in range(5)]
    names = sorted(range(5), key=lambda k: s.cuts[c[k]])
    same("five words, ties by spelling", chosen(line), names)
    same("four words", chosen(line[:4]), None)
    same("five words apart is too near", chosen(line[:4] + [(35, 340, c[4])]), None)
    same("six is not", sorted(chosen(line[:4] + [(36, 340, c[4])])), [0, 1, 2, 3, 4])
    same("nor may they be near in the other window", chosen(line[:4] + [(40, 335, c[4])]), None)
    same("a word that stands twice", chosen(line + [(200, 340, c[4])]), None)
    many = [(10 * k, 300 + 10 * k, c[k]) for k in range(12)]
    same("eight at most", len(chosen(many)), 8)
    shared.in_windows[c[7]] = 1
    same("the rarest first", chosen(many)[0], 7)
    shared.in_windows = Counter({x: 2 for x in c})
    shared.in_windows[c[4]] = 1                          # the rarer word wins the place, whatever comes first on the page
    same("the rarer of two neighbours stays", set(chosen(line + [(43, 200, c[5])])) & {4, 5}, {4})
    for step, wanted in ((1, True), (3, False)):         # a list is three words in a row with و
        words = [c[0], w[I.FILLER[0]], c[1]]
        page = I.page(300, {}, S.Draw("list"))
        for k in range(3):
            page[20 + 2 * k * step] = new(12)[k]
            page[21 + 2 * k * step] = "و"
        page[21 + 4 * step] = I.FILLER[1]
        t = study(I.record("BH00001", page))
        x = shared_of(t, found={"explained": {}, "plain": {}})
        at = {v: i for i, v in enumerate(t.cuts)}
        rows = [(at[new(12)[k]], 20 + 2 * k * step, 900 + 50 * k) for k in range(3)]
        same("list with steps of {}".format(step), x.is_list(rows), wanted)
        same("in the other window", x.is_list([(c_, j, i) for c_, i, j in rows]), wanted)
        same("two are no list", x.is_list(rows[:2]), False)
    joined = [new(12)[0], "و" + new(12)[1], "و" + new(12)[2]]
    t = study(I.record("BH00001", I.page(9, {}, S.Draw("a")) + joined + new(12) * 2))
    at = {v: i for i, v in enumerate(t.cuts)}
    same("a joined و", shared_of(t, found={"explained": {}, "plain": {}}).is_list(
        [(at[new(12)[k]], 9 + k, 900 + 50 * k) for k in range(3)]), True)


@test
def alike():
    """Windows that share more than a quarter of all their different words are skipped. A quarter is allowed."""
    for both, wanted in ((96, False), (97, True)):       # 96 of 384 different words is a quarter
        a, b = new(240), new(both) + new(240 - both, 9000)
        s = study(I.record("BH00001", a), I.record("BH00002", b[::-1]))
        same("{} words shared".format(both), shared_of(s, found={"explained": {0: [0], 1: [240]}, "plain": {}}).alike(0, 240), wanted)


@test
def stock():
    """Four of the words within 240 words in more than 24 other works, or in more than nine of the Báb's."""
    w = new(5)
    for author, number, wanted in (("BH", 24, False), ("BH", 25, True), ("BB", 9, False), ("BB", 10, True)):
        for spread, words in ((59, 4), (80, 4), (59, 3)):   # four words within 178 words, over 241 words, only three
            draw = S.Draw("stock", author, number, spread)
            pages = [I.record("BH00001", I.page(9, {}, draw)), I.record("BH00002", I.page(9, {}, draw))]
            pages += [I.record("{}{:05d}".format(author, 100 + k), I.page(300, {3 + spread * i: w[i] for i in range(words)}, draw))
                      for k in range(number)]
            pages += [I.record(a + "90000", I.page(120000, {5 + 1000 * i: x for i, x in enumerate(w)}, draw)) for a in ("BB", "BH")]
            s = study(*pages)
            at = {x: i for i, x in enumerate(s.cuts)}
            shared = shared_of(s, found={"explained": {}, "plain": {}})
            mine = (s.t.work[s.t.pins.index("BH00001")], s.t.work[s.t.pins.index("BH00002")])
            same("{} works of {}, {} words {} apart".format(number, author, words, spread),
                 shared.is_stock([at[x] for x in w], mine), wanted and spread == 59 and words == 4)


def slow_sets(s, r, found, kind):
    """Test 3 once more: every pair of windows of unrelated works, straight from the plan."""
    t, works = s.t, {}
    for k in T3.KINDS:
        for a, starts in found[k].items():
            for sa in starts:
                for i in range(sa, sa + 240):
                    works.setdefault(s.cut[i], set()).add(t.work[a])
    total = Counter()
    for a in range(t.records):
        total[t.author[a]] += t.start[a + 1] - t.start[a]
    often = {x: Counter(c for a in range(t.records) if t.author[a] == x for c in s.cut[t.start[a]:t.start[a + 1]]) for x in total}
    best = {}
    for (a, sa), (b, sb) in combinations([(a, x) for a, starts in sorted(found[kind].items()) for x in starts], 2):
        pair_ = (t.work[a], t.work[b])
        if pair_[0] == pair_[1] or r.unannounced(*pair_):
            continue
        keys = [{s.key[i] for i in range(x, x + 240)} - {0} for x in (sa, sb)]
        if 4 * len(keys[0] & keys[1]) > len(keys[0] | keys[1]):
            continue
        sides = []
        for x, other in ((sa, pair_[1]), (sb, pair_[0])):
            words = [(i, s.cut[i]) for i in range(x, x + 240) if not r.blank_at(i, other)]
            number = Counter(c for _, c in words)
            sides.append({c: i for i, c in words if number[c] == 1})
        listed = sorted((len(works[c]), s.cuts[c], c) for c in set(sides[0]) & set(sides[1])
                        if c and len(works[c]) <= 100 and all(often[t.author[x]][c] * 4000 <= total[t.author[x]] for x in (a, b)))
        kept = []
        for _, _, c in listed:
            if len(kept) < 8 and all(abs(side[c] - side[x]) >= 6 for side in sides for x in kept):
                kept.append(c)
        if len(kept) < 5:
            continue
        names = {c for _, _, c in listed}
        if any(all(s.cut[side[c] + 2 * k] in names and side.get(s.cut[side[c] + 2 * k]) == side[c] + 2 * k
                   for k in range(3) if side[c] + 2 * k < len(s.cut))
               and all(t.names[t.form[side[c] + 2 * k + 1]] == "و" for k in range(2)) for side in sides for c in names):
            continue
        numbers_ = sorted(len(works[c]) for c in kept)
        quality = (-len(kept), sum(numbers_), numbers_, sorted(s.cuts[c] for c in kept),
                   min((sides[0][c], sides[1][c]) for c in kept))
        words = [(c, sides[0][c], sides[1][c]) for c in kept]
        name = tuple(sorted(pair_))
        if name not in best or quality < best[name][0]:
            best[name] = (quality, a, b, words)
    kept = []
    for quality, a, b, words in sorted(best.values()):
        if all(len({c for c, _, _ in words} & {c for c, _, _ in other[3]}) < 3 for other in kept):
            kept.append((quality, a, b, words))
    return [(a, b, sorted(words)) for _, a, b, words in kept]


def set_library(seed):
    """Works whose windows share five to twelve words at random places, lists, long runs and repeated words."""
    draw, pages, pool = S.Draw("sets", seed), [], iter(range(5000, 9000))
    n = 26
    for k in range(n):
        pages.append(I.page(1100, {40: YANI}, draw) if k % 2 else I.page(480, {}, draw))
    spare = []
    for k in range(90):
        a, b = draw.below(n), draw.below(n)
        if k % 3:
            b = b - b % 2 + a % 2                        # two explanations, or two plain texts
        words = [I.word(next(pool)) for _ in range(5 + draw.below(8))]
        spare += words
        group = {a, b} | ({(a + 2) % n} if k % 9 == 4 else set())     # sometimes three works share the words
        for x in sorted(group):
            for w in words[3:] if k % 4 == 0 and x == a else words:
                pages[x][45 + draw.below(400)] = w
        if k % 4 == 0:                                   # a list in one of the two
            at = 50 + draw.below(300)
            pages[a][at:at + 5] = [words[0], "و", words[1], "و", words[2]]
        if k % 5 == 0:                                   # a run that must be blanked, or that keeps two works apart
            at, to = 50 + draw.below(300), 50 + draw.below(300)
            pages[a][at:at + 8] = [SAID if k % 15 else I.FILLER[k]] + words[:3] + I.FILLER[k:k + 4]
            pages[b][to:to + 7] = words[:3] + I.FILLER[k:k + 4]
    records = [I.record("{}{:05d}".format("BB" if k % 5 == 0 else "BH", k), p, work="W{:02d}".format(k // 2 if k < 4 else k))
               for k, p in enumerate(pages)]
    return study(*records, I.glossary(spare, "BH90000", 100000), I.glossary(spare, "BB90000", 100000))


@test
def slow_and_fast_sets():
    seen = Counter()
    for seed in range(4):
        s = set_library(seed)
        r = R.Runs(s)
        shared = shared_of(s, r)
        for kind in T3.KINDS:
            fast, tally = shared.sets(kind)
            slow = slow_sets(s, r, shared.windows, kind)
            same("slow and fast, {}".format(kind), [(x["a"], x["b"], sorted(x["words"])) for x in fast], slow)
            seen[kind] += len(fast)
            seen.update(tally)
        seen["blanked"] += sum(r.touched)
    true("enough was met on the way: {}".format(dict(seen)),
         min(seen["explained"], seen["plain"], seen["sets set aside, list"], seen["blanked"],
             seen["pairs of records skipped, unannounced run"], seen["pairs of works with a set"] - seen["sets"]) >= 3)


@test
def turned_round():
    """Turning one window round exchanges in step and mirrored and changes no set."""
    draw, w = S.Draw("turned"), new(24)
    seen = []
    for order in ("in step", "mirrored", "neither"):
        pages = [I.page(700, {60: YANI}, draw) for _ in range(2)]
        words = w[:7]
        there = {"in step": words, "mirrored": words[::-1], "neither": words[3:] + words[:3]}[order]
        for page, line in zip(pages, (words, there)):
            for i, x in enumerate(line):
                page[70 + 30 * i] = x
        s = study(I.record("BH00001", pages[0]), I.record("BH00002", pages[1]), I.glossary(w))
        r = R.Runs(s)
        found = {"explained": {0: [61], 1: [700 + 61]}, "plain": {}}
        a = T3.Shared(s, r, found)
        cut, key = s.cut[:], s.key[:]
        for x in (cut, key):
            x[761:1001] = x[761:1001][::-1]
        b = T3.Shared(s, r, found, cut, key)
        one, two = (x.sets("explained")[0] for x in (a, b))
        same("one set each", (len(one), len(two)), (1, 1))
        same("same words", [c for c, _, _ in one[0]["words"]], [c for c, _, _ in two[0]["words"]])
        seen.append((T3.status(one[0]["words"]), T3.status(two[0]["words"])))
    same("exchange", seen, [("in step", "mirrored"), ("mirrored", "in step"), ("neither", "neither")])


@test
def joined_sets():
    """Each pair of works has one set, and sets that share three words are one, the best of them."""
    sets = [{"words": [(c, 0, 0) for c in words]} for words in ([1, 2, 3, 4, 5], [1, 2, 6, 7, 8], [3, 4, 5, 9, 10], [6, 7, 8, 9, 10])]
    same("three in common", [x["words"][0][0] for x in T3.different(sets)], [1, 1])
    same("two in common", len(T3.different(sets[:2])), 2)
    draw, w = S.Draw("joined"), new(12)
    pages = [I.page(1500, {60: YANI, 800: YANI}, draw) for _ in range(2)]
    for page in pages:
        for i in range(5):
            page[70 + 40 * i] = w[i]
        for i in range(7):
            page[810 + 30 * i] = w[5 + i]
    s = study(I.record("BH00001", pages[0]), I.record("BH00002", pages[1]), I.glossary(w))
    found, tally = shared_of(s).sets("explained")
    same("the larger set of the pair", [sorted(s.cuts[c] for c, _, _ in x["words"]) for x in found], [sorted(w[5:])])
    s = study(I.record("BH00001", pages[0]), I.record("BH00002", pages[1], work="BH00001"), I.glossary(w))
    same("two records of one work are never compared", shared_of(s).sets("explained")[0], [])


@test
def pieces():
    """A word with the neighbours both windows share, six in a row at most, in the order of one window."""
    draw, w, near_ = S.Draw("pieces"), new(6), new(12, 8000)
    pages = [I.page(700, {60: YANI}, draw, filler) for filler in (I.FILLER[:500], I.FILLER[500:])]
    order = [0, 1, 2, 3, 4, 5]
    for page, line in zip(pages, (order, [2, 0, 1, 3, 4, 5])):
        for i, k in enumerate(line):
            page[80 + 35 * i] = w[k]
    for page, line in zip(pages, (order, [2, 0, 1, 3, 4, 5])):
        at = 80 + 35 * line.index(0)
        page[at - 1], page[at + 1] = near_[0], near_[1]                 # one word on either side
        at = 80 + 35 * line.index(1)
        page[at - 2:at] = near_[2:4]                                    # two words before
        page[at + 1:at + 4] = near_[4:7]                                # and three after: six in a row
    s = study(I.record("BH00001", pages[0]), I.record("BH00002", pages[1]), I.glossary(w))
    shared = shared_of(s)
    found = shared.sets("explained")[0]
    same("one set of six", [len(x["words"]) for x in found], [6])
    one, two = (T3.pieces(shared, found[0], side) for side in (1, 2))
    same("lengths", [p["a"][1] - p["a"][0] + 1 for p in one], [3, 6, 1, 1, 1, 1])
    same("the same pieces in the order of the other window", [p["words"] for p in two],
         [one[k]["words"] for k in (2, 0, 1, 3, 4, 5)])
    same("the same words in both texts", [[s.key[i] for i in range(p["a"][0], p["a"][1] + 1)] for p in one],
         [[s.key[i] for i in range(p["b"][0], p["b"][1] + 1)] for p in one])


@test
def verdict_on_sets():
    good = {"explained": {"in step": 40, "mirrored": 39, "sets": 100}, "plain": {"sets": 200}, "ratio": 2 * ONE,
            "p": ONE // 100, "high": 2 * ONE, "without busiest": {"same direction": True}}
    for change, enough, wanted in (
            ({}, True, "support"), ({}, False, "inconclusive"), ({"p": ONE // 100 + 1}, True, "inconclusive"),
            ({"ratio": 2 * ONE - 1}, True, "inconclusive"), ({"high": 2 * ONE - 1}, True, "against"),
            ({"explained": {"in step": 39, "mirrored": 0, "sets": 100}}, True, "inconclusive"),
            ({"explained": {"in step": 40, "mirrored": 40, "sets": 100}}, True, "inconclusive"),
            ({"plain": {"sets": 199}}, True, "inconclusive"),
            ({"without busiest": {"same direction": False}}, True, "inconclusive")):
        same(change, T3.decide_sets({**good, **change}, enough)[0], wanted)
    # Work 0 has most sets in step. Without it and the next two the direction changes.
    rows = [{"kind": "explained", "status": "in step", "works": (0, 10 + k)} for k in range(9)] + \
           [{"kind": "explained", "status": "neither", "works": (30 + k, 50 + k)} for k in range(9)] + \
           [{"kind": "plain", "status": "in step" if k < 3 else "neither", "works": (70 + k, 90 + k)} for k in range(20)]
    result = T3.compare(rows, 99)
    same("shares", (result["ratio"], result["busiest"], result["without busiest"]["same direction"]),
         (S.ratio(9, 18, 3, 20), [0, 10, 11], False))
    same("nothing found", T3.decide_sets(T3.compare([], 9))[0], "inconclusive")


# Planted checks

@test
def planted_order():
    """The planted check loses the real order, finds nothing at 0 in 100 and everything at 100, and keeps its limit."""
    draw = S.Draw("planted order")
    # The real pairs are all in order. If that leaked through, a trial with nothing planted would find it.
    material = [(k, "BB" if k % 3 == 0 else "BH", [[ONE] * (1 + draw.below(9)) for _ in range(1 + draw.below(3))],
                 [[ONE] * (1 + draw.below(9)) for _ in range(1 + draw.below(9))]) for k in range(300)]
    real = P.order_material
    try:
        P.order_material = lambda study_, rows: material
        found = P.plant_order(None, None, shares=(0, 15, 100), trials=40)["found"]
        true("0 in 100: {}".format(found), found["0"] <= 2)
        same("100 in 100", found["100"], 40)
        P.order_material = lambda study_, rows: material[:149]
        same("fewer than 150 works can never be support", P.plant_order(None, None, (100,), 3)["found"], {"100": 0})
        for n, wanted in ((79, False), (80, True)):
            real_decision, left = T.decide_order, [n]

            def decide(result, p, enough=True):
                left[0] -= 1
                return ("support" if left[0] >= 0 else "inconclusive"), ""
            T.decide_order = decide
            try:
                same("{} of 100 trials".format(n), P.plant_order(None, None, (15,), 100)["passed"], wanted)
            finally:
                T.decide_order = real_decision
    finally:
        P.order_material = real
    trial = P.order_trial(material, 0, 1)
    near("a work's vote without any order", sum(v["explained"] for v in trial) // len(trial), Fraction(1, 2), 300)
    same("no p is the worst p", (P.strict(None), P.strict(ONE), P.strict(ONE // 200)), (ONE, ONE, ONE // 100))


@test
def planted_lines():
    """Test 2: kinds are dealt out by whole works, planted words go into explained texts alone and can be blanked."""
    records = I.library()[0]
    s = study(*[r for r in records if r[1] != "BB00003"])
    r = R.Runs(s)
    reading = T.ReadingOn(s, r)
    rows, words = reading.rows(r.quotations()), {w: i for i, w in enumerate(s.cuts)}
    lines = P.Lines(s, reading, rows, words)
    true("lines to plant in", len(lines.units) >= 20)
    before = Counter((lines.authors[w], k) for w, k in lines.units)
    both = {w for w, _ in lines.units if (w, "explained") in lines.units and (w, "cited") in lines.units}
    changed = 0
    for n in range(20):
        dealt = lines.deal(S.Draw("dealt", n))
        same("the numbers of each author stay", Counter((lines.authors[w], k) for (w, _), k in dealt.items()), before)
        same("a work never has one kind twice", len({(w, k) for (w, _), k in dealt.items()}), len(dealt))
        changed += dealt != {u: u[1] for u in lines.units}
    true("and the kinds do change", changed == 20)
    usable = [x for x in rows if not x["reason"]]
    for row, x in zip(lines.rows, usable):
        same("nothing planted", lines.planted(row, 0, S.Draw("x")), row["score"])
        full = lines.planted(row, 1, S.Draw("x"))
        true("words of the next line raise the score", full > row["score"])
        before = range(x["source_first"] - T.LINE, x["source_first"])
        back = dict(row, line=sorted(row["previous"]), typed={s.cut[i]: s.key[i] for i in before})
        true("words of the previous line lower it", lines.planted(back, 1, S.Draw("x")) < row["score"])
        # A planted word that lands beside its neighbour of the source line is quoted, and is blanked like one.
        c = row["line"][0]
        i = next(i for i in range(x["source_last"] + 1, x["source_last"] + T.LINE) if s.cut[i] == c)
        cuts, keys = list(row["cuts"]), list(row["keys"])
        spot = row["inner"][0] + 70
        cuts[spot], keys[spot], cuts[spot + 1], keys[spot + 1] = s.cut[i], s.key[i], s.cut[i + 1], s.key[i + 1]
        stands = [T.standing(cuts, keys, row["inner"], pairs, {c})[0] for pairs in (row["pairs"], set())]
        same("blanked when quoted", stands, [row["found"] & {c}, {c}])
        # Ten in 100 are ten more in 100, however many already stand there.
        half = dict(row, found=set(row["line"][:2]) | row["found"])
        for i, c in zip((40, 90), row["line"][:2]):
            half["cuts"], half["keys"] = list(half["cuts"]), list(half["keys"])
            half["cuts"][row["inner"][0] + i], half["keys"][row["inner"][0] + i] = c, row["typed"][c]
        base = T.line_score(half["found"], row["next"], row["previous"])
        gain = sum(lines.planted(half, .1, S.Draw("gain", n)) - base for n in range(400)) // 400
        true("planted ten in 100, found {}".format(S.show(gain)), abs(gain - ONE // 10) < ONE // 25)
    row = lines.rows[0]
    trial = {v["work"]: v for v in lines.trial(100, 1)}
    dealt = lines.deal(S.Draw("plant", "lines", 100, 1))
    for (w, old), kind in dealt.items():
        true("cited texts are not touched", kind == "explained"
             or trial[w]["cited"] == T.mean([lines.rows[i]["score"] for i in lines.units[w, old]]))
    same("fewer than 60 works can never be support", P.plant_lines(s, reading, rows, words, (100,), 3)["found"], {"100": 0})
    least = T.LEAST_EXPLAINED
    try:
        T.LEAST_EXPLAINED = 10
        found = P.plant_lines(s, reading, rows, words, (0, 100), 20)["found"]
        true("sees all of it and nothing in nothing: {}".format(found), found["100"] >= 18 and found["0"] <= 1)
    finally:
        T.LEAST_EXPLAINED = least


@test
def hidden_sentences():
    """Test 3: a sentence is wiped out at home, opened in two unrelated works and found again in order."""
    records = I.library()[0]
    s = study(*[r for r in records if r[1] != "BB00003"])
    r, found = R.Runs(s), {}
    found["explained"] = T3.explanation_windows(s)[0]
    found["plain"] = T3.plain_windows(s, T3.by_class(s, found["explained"]))[0]
    real = T3.Shared(s, r, found).sets("explained")[0]
    summary, rows = P.plant_sets(s, r, found, real, wanted=20)
    same("planted", (summary["hidden"], summary["planted"], len(rows)), (20, 20, 20))
    true("most come back: {}".format(summary), summary["back"] >= 18)
    same("20 of 20 is still below the limit of 48", summary["passed"], False)
    hosts = [s.t.work[x[0]] for row in rows for x in row["sides"]]
    homes = [s.t.work[row["home"]] for row in rows]
    same("no work is used twice, as home or as host", len(set(hosts + homes)), 60)
    for row in rows:
        true("enough words", P.LEAST_WORDS <= len(row["places"]) <= T3.MOST)
        for _, first, spots in row["sides"]:
            gaps = [b - a for a, b in zip(spots, spots[1:])]
            true("8 to 40 words apart, inside the window", min(gaps) >= 8 and max(gaps) <= 40
                 and first <= spots[0] <= first + 20 and spots[-1] < first + 240)
    # Wiped out at home and nowhere else, and the texts themselves stay as they were.
    for row in rows:
        words = {s.cut[i] for i in row["places"]}
        kept = [i for i, c in enumerate(s.cut) if c in words and not row["start"] <= i < row["start"] + P.WORDS]
        true("its words still stand elsewhere", kept)
    limit, spaced, calls = P.BACK, P.spaced, []
    try:
        def turning(draw, n):                            # the second text of every pair gets the words the other way round
            calls.append(n)
            return spaced(draw, n)[::-1 if len(calls) % 2 == 0 else 1]
        P.spaced = turning
        summary_, rows_ = P.plant_sets(s, r, found, real, wanted=20)
        true("mirrored sentences do not count as found", summary_["back"] == 0
             and sum(row["result"] == "not in step" for row in rows_) >= 18)
        P.spaced = spaced
        P.BACK = summary["back"]
        true("at the limit", P.plant_sets(s, r, found, real, wanted=20)[0]["passed"])
        P.BACK += 1
        true("below the limit", not P.plant_sets(s, r, found, real, wanted=20)[0]["passed"])
    finally:
        P.BACK, P.spaced = limit, spaced


# Loading

@test
def loader():
    """The way through the project's loader, with invented stand-ins for its modules and its two tables."""
    inclusion, commentary = types.ModuleType("inclusion"), types.ModuleType("commentary")
    inclusion.GROUPS = {pin: {"main": pin} for pin in X.ASIDE}
    inclusion.GROUPS["BH00005"] = {"main": "BB00060"}
    held = [("BB00060", "BB00060", [(1, "درس")]), ("BH00005", "BB00060", [(1, "درس"), (2, "صدر")]),
            ("BH00007", "BH00007", [(1, "عدد")]), ("BB00003", "BB00003", []), ("BH00009", "BH00007", [(1, "سطر")])]
    inclusion.readings = lambda folder: iter(held)
    files = {"original-0.tar": [("AB00001.txt", "درس\n\nصدر"), ("BH00007.txt", "عدد")], "original-1.tar": [("AB00002.txt", "سطر"), ("AB00009.txt", "x")]}
    commentary.SNAPSHOT = {"sha256": dict.fromkeys(["metadata.tar"] + sorted(files))}
    commentary.ab_catalog = lambda folder: {"AB00001": {"Language": "Per "}, "AB00002": {}}
    commentary.contents = lambda folder, name: iter(files[name])
    commentary.paragraphs = lambda raw: raw.split("\n\n")
    research, modules, path = X.RESEARCH, {n: sys.modules.get(n) for n in ("inclusion", "commentary")}, list(sys.path)
    with tempfile.TemporaryDirectory() as folder:
        table = Path(folder) / "partial-inventory"
        table.mkdir()
        (table / "snapshot.json").write_text("{}")
        (table / "coverage.csv").write_text("pin,catalogue_language\n" + "".join("{},{}\n".format(p, l) for p, l in (
            ("BB00060", "Ara"), ("BH00005", "mixed"), ("BH00007", "Per"), ("BB00003", "Ara"), ("BH00009", ""))))
        try:
            X.RESEARCH = Path(folder)
            sys.modules.update(inclusion=inclusion, commentary=commentary)
            source = X.Source(collection="somewhere")
            same("kind", (source.identity["kind"], source.data), ("collection", None))
            same("families set aside", source.aside(), {"BB00003", "BB00015", "BH00002", "BB00060", "BH00012"})
            same("counted", list(source.records("counted")), [("BH00007", "BH00007", "Per", [(1, "عدد")]), ("BH00009", "BH00007", "other", [(1, "سطر")])])
            same("aside", [r[0] for r in source.records("aside")], ["BB00060", "BH00005", "BB00003"])
            same("third", list(source.records("third")), [("AB00001", "AB00001", "Per", [(1, "درس"), (2, "صدر")]), ("AB00002", "AB00002", "other", [(1, "سطر")])])
            same("an empty record is kept", X.Texts(source.records("aside")).records, 3)
            files["original-1.tar"].append(("AB00001.txt", "درس"))
            stops("one record twice", "Two original files for AB00001", list, source.records("third"))
            data = types.SimpleNamespace(texts=X.Texts(source.records("counted")))
            stops("not the whole collection", "not the one in the plan", counting.check_totals, source, data, X.Texts(source.records("aside")))
        finally:
            X.RESEARCH, sys.path[:] = research, path
            for name, module in modules.items():
                sys.modules.pop(name)
                if module is not None:
                    sys.modules[name] = module
    stops("no texts named", "either --collection or --fixture", X.Source)
    stops("both named", "either --collection or --fixture", X.Source, "a", "b")
    with tempfile.TemporaryDirectory() as folder:
        real = Path(folder) / "x.json"
        real.write_text('{"records": [], "third": [], "aside": []}')
        stops("a fixture that does not say so", "invented", X.Source, None, real)
        shown = io.StringIO()
        with contextlib.redirect_stderr(shown):
            same("a command without texts", counting.main(["debug", "--run", str(Path(folder) / "run")]), 2)
        true("says why", "either --collection or --fixture" in shown.getvalue() and not (Path(folder) / "run").exists())


# Seals

def tiny(folder, name="tiny.json", seed="tiny"):
    draw = S.Draw(seed)
    return I.write(Path(folder) / name, [I.record("BH00001", I.page(50, {}, draw)), I.record("BB00003", I.page(50, {}, draw))],
                   ("BB00003",), [I.record("AB00001", I.page(50, {}, draw))])


@test
def seals():
    """No stage can be skipped, repeated or half written, and nothing may change afterwards."""
    with tempfile.TemporaryDirectory() as folder:
        source = X.Source(fixture=tiny(folder))
        run = Z.Run(Path(folder) / "run", quiet=True)

        def do(name, content="1", texts=source, r=run):
            with r.stage(name, texts) as out:
                out.text("index/x.txt", content)
                if name == "freeze":
                    out.json("index/program.json", Z.program())

        stops("skipping", "'debug' has not been sealed", do, "freeze")
        stops("skipping far", "'debug' has not been sealed", do, "score")
        do("debug")
        stops("skipping freeze", "'freeze' has not been sealed", do, "census")
        do("debug", "2")
        true("debug may be repeated and the old one stays", (run.folder / "01-debug.old-1").is_dir())
        do("freeze")
        stops("debug after freeze", "already sealed", do, "debug")
        stops("freeze twice", "already sealed", do, "freeze")
        other = X.Source(fixture=tiny(folder, "other.json", "other"))
        stops("other texts", "not the texts", do, "census", "1", other)
        try:
            with run.stage("census", source) as out:
                out.text("index/half.txt", "half")
                raise RuntimeError("broken off")
        except RuntimeError:
            pass
        true("a broken stage leaves no output", not run.path("census").exists() and not list(run.folder.glob(".part*")))
        same("but a diagnostic", sorted(p.name for p in (run.folder / "failed").iterdir())[:1], ["census-1.txt"])
        real = Z.program
        try:
            Z.program = lambda: dict(real(), **{"opus-fifth/study.py": "changed"})
            stops("changed program", "opus-fifth/study.py", do, "census")
        finally:
            Z.program = real
        do("census")
        (run.folder / ".part-places").mkdir()
        stops("left over", "did not end", do, "places")
        (run.folder / ".part-places").rmdir()
        path = run.path("census") / "index" / "x.txt"
        path.write_text("2")
        stops("changed file", "was changed after it was sealed", do, "places")
        path.write_text("1")
        (run.path("census") / "index" / "new.txt").write_text("")
        stops("added file", "added or missing", do, "places")
        (run.path("census") / "index" / "new.txt").unlink()
        seal = run.path("freeze") / "seal.json"
        text = seal.read_text()
        seal.write_text(text.replace('"stage"', '"Stage"'))
        stops("changed seal", "does not follow the seal", do, "places")
        seal.write_text(text)
        do("places")
        try:
            with run.stage("plant", source) as out:
                out.text("elsewhere/x.txt", "")
        except ValueError:
            pass
        true("only known folders", not run.path("plant").exists())
        same("every step is in the log", len((run.folder / "log.txt").read_text().splitlines()),
             len(list((run.folder / "failed").iterdir())) + 5)


# Replies

@test
def replies():
    """Missing, doubled, unknown and malformed answers stop the stage. An absent answer is written out."""
    fields = (Y.Field("answer", choices=("yes", "no")), Y.Field("rate", low=0, high=4), Y.Field("why", text=True),
              Y.Field("parts", many=("1", "2"), length=2), Y.Field("note", text=True, optional=True))
    good = {"id": "AA01", "answer": "yes", "rate": 4, "why": "x", "parts": ["1", "1"]}
    other = dict(good, id="AA02")

    def read(*items, text=None, name="s-1", extra=None, session="s-1"):
        with tempfile.TemporaryDirectory() as folder:
            raw = json.dumps({"session": session, "items": list(items)}) if text is None else text
            if name:
                (Path(folder) / (name + ".json")).write_text(raw, encoding="utf-8")
            if extra:
                (Path(folder) / extra).write_text("{}")
            return Y.read(folder, {"s-1": {"AA01", "AA02"}}, fields)

    found, raw = read(other, good)
    same("a full reply", (found["s-1"]["AA01"]["rate"], sorted(raw)), (4, ["s-1"]))
    found, _ = read(good, {"id": "AA02", "answered": False})
    same("an absent answer", found["s-1"]["AA02"], None)
    without = {k: v for k, v in good.items() if k != "rate"}
    twice = '{"session": "s-1", "items": [{"id": "AA01", "id": "AA02"}]}'
    for what, words, items, named in (
            ("no file", "no reply file", (), {"name": None}), ("an item missing", "AA02 is missing", (good,), {}),
            ("an item twice", "answered twice", (good, good, other), {}),
            ("an unknown item", "no known id", (good, other, dict(good, id="ZZ99")), {}),
            ("an item without id", "no known id", (good, other, {"answer": "yes"}), {}),
            ("a field missing", "lacks 'rate'", (other, without), {}),
            ("not a choice", "must be one of", (other, dict(good, answer="Yes")), {}),
            ("too high", "whole number from 0 to 4", (other, dict(good, rate=5)), {}),
            ("a decimal", "whole number", (other, dict(good, rate=3.0)), {}),
            ("true is no number", "whole number", (other, dict(good, rate=True)), {}),
            ("a number as text", "whole number", (other, dict(good, rate="3")), {}),
            ("no text", "must be text", (other, dict(good, why=None)), {}),
            ("a list too short", "must be a list of 2", (other, dict(good, parts=["1"])), {}),
            ("a list with something else", "may only hold", (other, dict(good, parts=["1", "3"])), {}),
            ("an optional field of the wrong kind", "must be text", (other, dict(good, note=1)), {}),
            ("cut off", "not readable as JSON", (), {"text": '{"session": "s-1", "items": [{"id": "AA01"'}),
            ("a field twice", "stands twice", (), {"text": twice}), ("empty", "not readable", (), {"text": ""}),
            ("a list alone", "must be an object", (), {"text": "[]"}),
            ("another session", "this session name", (good, other), {"session": "s-2"}),
            ("a file too many", "belong to no session", (good, other), {"extra": "s-9.json"}),
            ("a wrong file name", "no reply file", (good, other), {"name": "s1"})):
        stops(what, words, read, *items, **named)
    try:
        read(good, good, dict(good, id="ZZ99"))
    except X.Stop as error:
        true("all problems are told at once", all(w in str(error) for w in ("twice", "ZZ99", "AA02 is missing")))
    stops("no folder", "needs the readers' replies", Y.read, None, {"s-1": set()}, fields)


@test
def prompts():
    for text in ("a control group", "from the Báb", "by Bahá’u’lláh", "genuine", "the KEY", "BH00012", "is it unknown?"):
        stops(text, "too much", Y.prompt, text, "")
    stops("a catalogue number in the body", "too much", Y.prompt, "Read this.", "BB00012")
    true("an absent answer may be explained", Y.prompt('Write "answered": false.', "متن").endswith("متن\n"))
    names = Y.codes(480, "test")
    same("codes differ and repeat themselves", (len(set(names)), names), (480, Y.codes(480, "test")))
    true("and say nothing", all(re.fullmatch("[B-DF-HJ-NP-TV-XZ]{2}[0-9]{2}", n) for n in names))


@test
def batching():
    """Eight displays in a session at most, never an item twice, all kinds mixed, every display once."""
    for n in (1, 2, 24, 25, 40):
        shown = [(k + str(i), k, d) for k in ("u", "g", "f") for i in range(n) for d in ("own", "own", "rival", "rival")]
        out = Y.sessions(shown)
        same("every display, n = {}".format(n), Counter((i, d) for x in out for i, _, d in x), Counter((i, d) for i, _, d in shown))
        true("size", max(map(len, out)) <= 8 and len(out) == 4 * -(-3 * n // 8))
        true("no item twice", all(len({i for i, _, _ in x}) == len(x) for x in out))
        for x in out:
            kinds = Counter(k for _, k, _ in x)
            true("kinds mixed: {}".format(kinds), len(kinds) == min(3, len(x)) and max(kinds.values()) - min(kinds.values()) <= 1
                 or n < 3)
    same("nothing to read", Y.sessions([]), [])


# Look-up

@test
def looking_up():
    """Four of the words within 40 words of one record, the longest and tightest stretch first."""
    w = new(6)
    for step, wanted in ((13, 40), (14, None)):          # four words over 40 words, or over 43
        s = study(I.record("BH00001", I.page(100, {5 + step * i: w[i] for i in range(4)}, S.Draw("look", step))))
        at = [s.cuts.index(x) if x in s.cuts else -1 for x in w]
        spots = {c: [i for i, x in enumerate(s.cut) if x == c] for c in at if c > 0}
        found = T3.best_stretch(s.t, spots, at[:4])
        same("steps of {}".format(step), found and found["last"] - found["first"] + 1, wanted)
    draw = S.Draw("look")
    s = study(I.record("BH00001", I.page(98, {}, draw) + w[:2]), I.record("BH00002", w[2:4] + I.page(98, {}, draw)),
              I.record("BH00003", I.page(200, {10: w[3], 20: w[1], 30: w[2], 40: w[0], 100: w[0], 105: w[1], 110: w[1],
                                               115: w[2], 120: w[3], 125: w[4]}, draw)))
    at = [s.cuts.index(x) for x in w[:5]]
    spots = {c: [i for i, x in enumerate(s.cut) if x == c] for c in at}
    found = T3.best_stretch(s.t, spots, at)
    same("not across two records, most words first", (found["first"], found["last"], found["words"], found["agrees"], found["works"]),
         (300, 325, 5, True, 1))
    spots = {c: [i for i in places if i < 250] for c, places in spots.items()}
    found = T3.best_stretch(s.t, spots, at)
    same("another order is told", (found["words"], found["agrees"]), (4, False))
    same("three words are not enough", T3.best_stretch(s.t, {c: spots[c] for c in at[:3]}, at), None)


# The reading packet

def invented(*library):
    """A Source of invented texts. It reads its file at once, so the file need not stay."""
    with tempfile.TemporaryDirectory() as folder:
        return X.Source(fixture=I.write(Path(folder) / "texts.json", *library))


@test
def rival():
    """The rival is another order of the same pieces, with the neighbours that are best attested in other works."""
    w = new(4)
    draw = S.Draw("rival")
    records = [I.record("BH00001", I.page(90, {10: w[2], 14: w[0], 40: w[0], 45: w[1]}, draw)),
               I.record("BH00002", I.page(90, {10: w[2], 14: w[0], 60: w[0], 71: w[3]}, draw)),
               I.record("BH00003", I.page(90, {10: w[0], 20: w[1]}, draw)), I.record("BH00004", w),
               I.record("BH00005", I.page(8, {}, draw) + w[3:]), I.record("BH00006", w[1:2] + I.page(8, {}, draw))]
    s = study(*records)
    at = {x: i for i, x in enumerate(s.cuts)}
    spots = {at[x]: [i for i, c in enumerate(s.cut) if c == at[x]] for x in w}
    joins = packet.neighbours(s.t, spots, [[at[x]] for x in w], {3})     # work 3 is the item's own
    same("ten words apart count, eleven do not, nor does the next record", {k: n for k, n in joins.items() if n},
         {(2, 0): 2, (0, 1): 2})
    same("two attested neighbours", packet.rival_order(3, joins, "x"), (2, 0, 1))
    none = dict.fromkeys(joins, 0)
    for name in range(20):
        order = packet.rival_order(3, none, name)
        true("without any evidence it is still another order", sorted(order) == [0, 1, 2] and order != (0, 1, 2))
    same("two pieces", packet.rival_order(2, none, "x"), (1, 0))


@test
def false_beside_unknown():
    sequences = {i: {"pieces": [0] * n} for i, n in (("U1", 5), ("U2", 7), ("U3", 5), ("F1", 7), ("F2", 4), ("F3", 5), ("F4", 6))}
    same("same number of pieces, else the nearest, none twice",
         packet.twins(["U1", "U2", "U3"], ["F1", "F2", "F3", "F4"], sequences), ["F3", "F1", "F2"])
    same("too few", packet.twins(["U1", "U2"], ["F2"], sequences), ["F2"])


@test
def genuine():
    """Sentences of one work alone, cut to the same number and length. No work twice, none of the item's own."""
    source = invented(*I.library())
    data = counting.Texts(source)
    pool = packet.sentences(source, data)
    t = data.texts
    for (author, language), rows in pool.items():
        for _, r, first, last in rows:
            same("author and language", (t.author[r], t.language[r]), (author, language))
            true("inside the record", t.start[r] <= first and last < t.start[r + 1])
    r = data.at["BB05003"]
    same("a full stop and a paragraph end a sentence", sorted((a - t.start[r], b - t.start[r]) for _, x, a, b in pool["BB", "Ara"] if x == r),
         [(0, 69), (70, 89), (90, 149)])
    avoid = {t.work[r]}
    wanted = [("S{:04d}".format(k), "BB", "Ara", avoid, [1, 2, 1, 3]) for k in range(5)]
    for gaps in ([], [4] * 12):
        found = packet.genuine_items(data, pool, wanted, gaps)
        works = [t.work[r] for r, _ in found]
        true("another work each time", len(set(works)) == 5 and not avoid & set(works))
        for r, places in found:
            same("lengths", [b - a + 1 for a, b in places], [1, 2, 1, 3])
            true("distance", all(1 <= b[0] - a[1] - 1 <= (6 if gaps else 7) for a, b in zip(places, places[1:])))
            true("a telling word in each", all(any(data.study.telling["BB"][c] for c in data.study.cut[a:b + 1]) for a, b in places))
            true("one work alone has it", not any(data.runs.touched[places[0][0]:places[-1][1] + 1]))
    everyone = {t.work[r] for _, r, _, _ in pool["BB", "Ara"]}
    same("nothing left", packet.genuine_items(data, pool, [("S0001", "BB", "Ara", everyone, [1, 1])], []), [None])
    same("no such language", packet.genuine_items(data, pool, [("S0001", "BB", "none", set(), [1, 1])], []), [None])


@test
def wrong_pieces():
    """As long as the right piece, from the same passages, and with none of its words while there is a choice."""
    draw, w, own = S.Draw("wrong"), new(4), new(60, 8000)
    for rich in (True, False):                           # rare words in between, or nothing but the item's own word
        pages = [I.page(100, {}, draw) for _ in range(2)]
        for page in pages:
            for i in range(0, 100, 3):
                page[i] = own.pop() if rich and own else w[3]
            page[20], page[21], page[50] = w[0], w[1], w[2]
            if not rich:
                page[:] = [w[3] if i not in (20, 21, 50) else x for i, x in enumerate(page)]
        s = study(I.record("BH00001", pages[0]), I.record("BH00002", pages[1]), I.glossary(w + new(60, 8000)))
        data = types.SimpleNamespace(study=s, texts=s.t, pin=lambda r: s.t.pins[r], offset=lambda i: i - s.t.start[s.t.record(i)] + 1)
        at = {x: i for i, x in enumerate(s.cuts)}
        taken = [(20, 21), (50, 50), (120, 121), (150, 150)]
        found = packet.wrong_pieces(data, [(0, 99), (100, 199)], taken, [at[x] for x in w], (20, 21), "x")
        same("two words each", [b - a for a, b in found], [1, 1, 1])
        same("one from each passage", (found[0][1] < 100, found[1][0] >= 100), (True, True))
        spans = sorted(found + taken)
        true("nothing overlaps", all(a[1] < b[0] for a, b in zip(spans, spans[1:])))
        if rich:
            true("none of the item's words, but one of its own", all(
                not {at[x] for x in w} & set(s.cut[a:b + 1]) and any(s.telling["BH"][c] for c in s.cut[a:b + 1]) for a, b in found))


@test
def outside_texts():
    ids = {"S0001", "S0002"}
    with tempfile.TemporaryDirectory() as folder:
        def read(data):
            path = Path(folder) / "o.json"
            path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
            return packet.read_outside(path, ids)[0]
        good = {"searched": [{"name": "Qur’an"}], "found": [{"id": "S0002", "where": "2:255"}]}
        same("good", read(good), {"S0002": "2:255"})
        for what, words, data in (
                ("nothing searched", "'searched'", dict(good, searched=[])), ("no list", "'searched'", []),
                ("no JSON", "cannot be read", "{"), ("no found", "'found'", {"searched": ["x"]}),
                ("unknown id", "entry 1", dict(good, found=[{"id": "S0009", "where": "x"}])),
                ("an id that is a list", "entry 1", dict(good, found=[{"id": ["S0001"], "where": "x"}])),
                ("twice", "entry 2", dict(good, found=good["found"] * 2)),
                ("no place", "entry 1", dict(good, found=[{"id": "S0001", "where": " "}])),
                ("not an entry", "entry 1", dict(good, found=["S0001"]))):
            stops(what, words, read, data)
        stops("no file named", "needs the file", packet.read_outside, None, ids)
        stops("no such file", "cannot be read", packet.read_outside, Path(folder) / "none.json", ids)


@test
def further_reader():
    letters = {"A": "rival", "B": "own", "C": "rival", "D": "own"}
    for numbers_, wanted in (((2, 1, 3, 1), True), ((0, 1, 0, 1), True), ((2, 1, 2, 1), True), ((1, 1, 2, 1), False),
                             ((2, 1, 1, 1), False), ((2, 1, 3, 4), False), ((2, 0, 3, 0), False)):
        same(numbers_, packet.agrees(dict(zip("ABCD", numbers_)), letters), wanted)
    same("no answer", packet.agrees(None, letters), False)


@test
def counting_the_reading():
    def rows(**read):
        return {"{}{}".format(k, i): {"kind": k, "reads": i < x} for k, (n, x) in read.items() for i in range(n)}
    a = packet.count(rows(unknown=(24, 9), genuine=(24, 12), false=(24, 1)))
    same("genuine and unknown read more often", (a["valid"], a["unknown against false"]["more"], a["enough"]), (True, True, True))
    a = packet.count(rows(unknown=(23, 23), genuine=(23, 1), false=(23, 1)))
    same("23 are not enough", (a["valid"], a["enough"]), (False, False))
    a = packet.count(rows(unknown=(3, 1)))
    same("nothing to compare with", (a["genuine against false"]["p"], a["valid"]), (None, False))
    same("nothing at all", packet.count({})["enough"], False)
    # p = .05 is still enough: 5 of 5 against 0 of 1 has 1/6, 3 of 3 against 0 of 3 has exactly 1/20
    a = packet.count(rows(unknown=(3, 3), genuine=(3, 3), false=(3, 0)))
    same("exactly .05", (a["valid"], a["unknown against false"]["p"]), (True, ONE // 20))


@test
def table_of_the_plan():
    """Every line of the plan's table, and every case it leaves open."""
    full = {"unknown": {"items": 30, "read": 5}, "enough": True, "valid": True, "unknown against false": {"more": True}, "passed": ["S1"]}
    none = dict(full, unknown={"items": 30, "read": 0}, passed=[])
    for tests_, reading, wanted in (
            (("against", "support", "support"), full, "against"), (("inconclusive", "support", "support"), full, "inconclusive"),
            (("support", "against", "against"), full, "against"), (("support", "support", "inconclusive"), full, "inconclusive"),
            (("support", "support", "support"), full, "supported"), (("support", "against", "support"), full, "supported"),
            (("support", "inconclusive", "support"), none, "ordinary"),
            (("support", "support", "support"), dict(none, unknown={"items": 0, "read": 0}, enough=False), "ordinary"),
            (("support", "support", "support"), dict(full, enough=False), "no verdict"),
            (("support", "support", "support"), dict(full, valid=False), "inconclusive"),
            (("support", "support", "support"), dict(none, valid=False), "inconclusive"),
            (("support", "support", "support"), dict(full, **{"unknown against false": {"more": False}}), "inconclusive"),
            (("support", "support", "support"), dict(full, passed=[]), "inconclusive")):
        same((tests_, wanted), packet.conclude(*tests_, reading)[0], wanted)
    for later, words in ((False, "none of them also goes on"), (True, "They are known")):
        said = packet.conclude("support", "support", "support", dict(full, passed=[], later=later))
        true("why nothing is left", said[0] == "inconclusive" and words in said[1][-1])
    for word in ("against", "inconclusive", "support"):
        said = " ".join(packet.conclude("support", word, "support", full)[1])
        true("test 2 is told", {"against": "does not read on", "inconclusive": "not decided", "support": "also read on"}[word] in said)


@test
def copies():
    """Other typed copies of a passage: found by half of its runs, and scored as they are typed."""
    draw, w = S.Draw("copies"), new(5)
    page = I.page(400, {60 + 40 * i: x for i, x in enumerate(w)}, draw)
    turned = list(page)
    turned[60], turned[180] = page[180], page[60]
    changed = list(page)
    changed[100] = "درد"
    half = page[50:160] + I.page(200, {}, draw)          # 104 of the 234 runs, less than half
    records = [I.record("BH00001", page), I.record("BH00002", I.page(30, {}, draw) + page, work="BH00001"),
               I.record("BH00003", turned), I.record("BH00004", changed), I.record("BH00005", half),
               I.record("BB00003", I.page(9, {}, draw) + page), I.glossary(w)]
    source = invented(records, ["BB00003"])
    data = counting.Texts(source)
    found = packet.typed_copies(source, data, {"S1a": (0, 50, [60, 100, 140, 180, 220])})
    same("copies", [(c["record"], c["part"], c["found"], c["in step"], c["places"]) for c in found],
         [("BH00002", "counted", 5, True, [91, 131, 171, 211, 251]), ("BH00003", "counted", 3, True, [None, 101, 141, None, 221]),
          ("BH00004", "counted", 4, True, [61, None, 141, 181, 221]), ("BB00003", "aside", 5, True, [70, 110, 150, 190, 230])])


# Everything from beginning to end

class Trial:
    """One run of all stages through the real commands, with invented answers. They stand for no reader."""

    def __init__(self, folder, fixture):
        self.folder, self.run = Path(folder), Z.Run(Path(folder) / "run", quiet=True)
        self.fixture = str(I.write(self.folder / "texts.json", *fixture))

    def go(self, program, stage, *more, code=0):
        shown = io.StringIO()
        with contextlib.redirect_stdout(shown), contextlib.redirect_stderr(shown):
            found = program.main([stage, "--run", str(self.run.folder), "--fixture", self.fixture] + [str(x) for x in more])
        true("{} ended with {}: {}".format(stage, found, shown.getvalue()[-600:]), found == code)
        return shown.getvalue()

    def reply(self, stage, make):
        """Answer every item of a stage's keys. make(what the key says) gives the fields, or None for no answer."""
        folder = self.folder / ("replies-" + stage)
        folder.mkdir()
        for path in sorted((self.run.path(stage) / "key").glob("*.json")):
            for session, entries in json.loads(path.read_text(encoding="utf-8")).items():
                rows = []
                for code, entry in entries.items():
                    found = make(entry)
                    rows.append({"id": code, "answered": False} if found is None else dict(found, id=code))
                (folder / (session + ".json")).write_text(json.dumps({"session": session, "items": rows}, ensure_ascii=False),
                                                          encoding="utf-8")
        return folder

    def digests(self):
        """SHA-256 of every file but the seals and the description of the fixture."""
        out = {}
        for path in sorted(self.run.folder.rglob("*")):
            name = path.relative_to(self.run.folder).as_posix()
            if path.is_file() and path.name not in ("seal.json", "source.json", "log.txt"):
                out[name] = Z.file_digest(path)
        return out


def read_answer(whole, thought, text):
    return {"translation": text, "joins": "", "loose": "", "whole": whole, "familiar": "no", "familiar_from": "", "thought": thought}


def full_trial(trial, spoil=True):
    """All sixteen stages. Returns the trial and what the invented answers were meant to bring about.

    Items in their own order are answered as good statements, false ones and rivals as nonsense. With `spoil`,
    three sequences are recognized or left unanswered and five unknown items go wrong, each in its own way.
    """
    run = trial.run
    for stage in ("debug", "freeze", "census"):
        trial.go(counting, stage)
    if spoil:
        refused = trial.go(counting, "places", code=2)
        true("no replies, no stage", "needs the readers' replies" in refused and not run.path("places").exists())
    trial.go(counting, "places", "--replies", trial.reply("census", lambda e: {"answer": "yes", "reason": "x"}))
    for stage in ("plant", "lines", "score", "sets", "lookup", "third"):
        trial.go(counting, stage)
    trial.go(packet, "sources")
    sequences = {s["id"]: s for s in run.load("sets", "local/sequences.json")}
    unknown = sorted(i for i in {e["item"] for x in run.load("sources", "key/sources.json").values() for e in x.values()}
                     if sequences[i]["class"] == "in step")
    # The first is named by the session, the second gets no answer, the third stands in an outside text.
    named, silent, elsewhere = unknown[:3] if spoil else (None, None, None)
    replies_ = trial.reply("sources", lambda e: None if e["item"] == silent else {
        "known": "yes" if e["item"] == named else "no", "source": "", "words": ""})
    text, words = trial.folder / "verses.txt", sequences[elsewhere]["words"] if spoil else ["درس"]
    text.write_text("\n".join(["درس", " ".join(words[:2]), "صدر " + " ".join(words[2:])]), encoding="utf-8")
    trial.go(packet, "search", "--texts", text, "--to", trial.folder / "outside.json")
    if spoil:
        trial.go(packet, "search", "--texts", text, "--to", trial.folder / "outside.json", code=2)
        trial.go(packet, "items", "--replies", replies_, code=2)
    trial.go(packet, "items", "--replies", replies_, "--outside", trial.folder / "outside.json")
    rows = run.load("items", "local/items.json")
    kinds = {k: sorted(i for i, x in rows.items() if x["kind"] == k) for k in packet.KINDS}
    u = kinds["unknown"]
    if spoil:
        true("enough items to spoil: {}".format({k: len(v) for k, v in kinds.items()}), len(u) >= 7
             and len(kinds["genuine"]) >= 5 and len(kinds["false"]) >= 2)
    absent, weak, wrong, repeated, story = u[1:6] if spoil else [None] * 5
    turn = Counter()

    def read(e):
        item, display = e["item"], e.get("display")
        if "right" in e:
            return {"answer": "A" if item == wrong and display == "without" else e["right"], "reason": ""}
        turn[item, display] += 1
        first = turn[item, display] == 1
        if item == absent and display == "own" and first:
            return None
        if display == "rival" or rows[item]["kind"] == "false":
            return read_answer("nothing", 1, "no sense {}".format(first))
        return read_answer("statement", 2 if item == weak and first else 4, "the lamp shows the door\n{}".format(first))

    trial.go(packet, "compare", "--replies", trial.reply("items", read))
    trial.go(packet, "stories", "--replies", trial.reply("compare", lambda e: dict(
        {x: 1 if kind == "own" or e["item"] == repeated else 2 for x, kind in e["letters"].items()}, assertion="x")))
    trial.go(packet, "evaluate", "--replies", trial.reply("stories", lambda e: {
        "stretches": ["other" if e["item"] == story and e["display"] == "b" else "explains"] * e["stretches"], "reason": ""}))
    trial.go(packet, "report")
    return trial, {"kinds": kinds, "unknown": unknown, "spoilt": (absent, weak, wrong, repeated, story)}


@test
def from_beginning_to_end():
    """All sixteen stages twice, the second time with the records in another order. Every file must be the same."""
    records, aside, third = I.library()
    draw = S.Draw("shuffled")
    with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
        trial, meant = full_trial(Trial(one, (records, aside, third)))
        other, _ = full_trial(Trial(two, (draw.shuffle(list(records)), aside, draw.shuffle(list(third)))))
        first, second = trial.digests(), other.digests()
        # Diagnostics of refused stages name the folder of the run, so only their number is compared.
        same("files", sorted(first), sorted(second))
        same("files that differ", [n for n in first if first[n] != second[n] and not n.startswith("failed/")], [])
        DIGESTS.update({"end/" + n: d for n, d in first.items() if not n.startswith("failed/")})
        run = trial.run

        def table(stage, name):
            with (run.path(stage) / name).open(encoding="utf-8", newline="") as f:
                return list(csv.DictReader(f))

        # The census counts what the library was made of and tells nothing about any order.
        counts = run.load("census", "index/counts.json")
        same("totals", (counts["totals"]["records"], counts["totals"]["works"]), (len(records), len({r[1] for r in records})))
        told = " ".join(p.read_text(encoding="utf-8") for p in (run.path("census") / "index").iterdir())
        true("no order in the census", not re.search("in step|mirrored|habit", told))
        # Known sequences are found where the library hid them.
        looked = {r["record"] for r in table("lookup", "index/lookup.csv") if r["known"] == "yes"}
        true("found in a third work and among the works set aside: {}".format(looked), {"BH00090", "BB00003"} <= looked)
        # What became of the unknown ones
        fate = {r["id"]: r["what became of it"] for r in table("items", "index/fate.csv")}
        same("fates", [fate[i] for i in meant["unknown"][:4]], ["named by the session", "no answer", "found outside", "item"])
        # The prompts give nothing away.
        codes = Counter()
        kinds_seen = 0
        for stage in Z.ORDER:
            for path in sorted((run.path(stage) / "prompts").glob("*.txt")):
                text = path.read_text(encoding="utf-8")
                body = text.replace(Y.NO_ANSWER, "")
                true("{} tells something".format(path.name), not re.search(
                    r"(?:BB|BH|AB)\d{5}|\b[SGI]\d{3,4}\b|\b(?:genuine|unknown|false|rival|own order|key)\b", body))
                seen = re.findall(r"^([A-Z]{2}\d{2})$", text, re.M)
                codes.update((stage, path.name.split("-")[0], c) for c in seen)
                true("eight items at most", len(seen) <= 8 or stage in ("census", "sources"))
                kinds_seen += 1
        true("every code once", max(codes.values()) == 1 and kinds_seen > 10)
        # Each display holds what the plan says.
        rows = run.load("items", "local/items.json")
        shown = {}
        for path in sorted((run.path("items") / "prompts").glob("*.txt")):
            parts = re.split(r"^([A-Z]{2}\d{2})$", path.read_text(encoding="utf-8"), flags=re.M)
            for code, text in zip(parts[1::2], parts[2::2]):
                shown[path.stem, code] = text.split("\n{")[0].strip()
        for name in ("read", "next"):
            for session, entries in run.load("items", "key/{}.json".format(name)).items():
                same("no item twice", len({e["item"] for e in entries.values()}), len(entries))
                for code, e in entries.items():
                    x, text = rows[e["item"]], shown[session, code]
                    own = packet.row_of(x["pieces"][:-1])
                    if name == "read":
                        rival_ = packet.row_of([x["pieces"][k] for k in x["rival"]])
                        same("own and rival order", text, own if e["display"] == "own" else rival_)
                        true("they differ", own != rival_ or len(set(x["pieces"][:-1])) < len(x["pieces"]) - 1)
                    else:
                        menu = dict(re.findall(r"^  ([ABC])\. (.*)$", text, re.M))
                        same("the row", text.split("\n")[0], own)
                        same("right piece", e["right"] if e["display"] == "without" else menu[e["right"]],
                             "none" if e["display"] == "without" else x["pieces"][-1])
                        true("not on offer", e["display"] == "with" or x["pieces"][-1] not in menu.values())
                        same("same length", {len(m.split()) for m in menu.values()}, {len(x["pieces"][-1].split())})
        # The answers have the meant effect.
        read = {r["item"]: r for r in table("evaluate", "index/readings.csv")}
        absent, weak, wrong, repeated, story = meant["spoilt"]
        same("no answer", (read[absent]["own order, first"] == "none given" or read[absent]["own order, second"] == "none given",
                           read[absent]["reads"], read[absent]["further reader"]), (True, "no", "not asked"))
        same("weak", (read[weak]["reads"], read[weak]["further reader"]), ("no", "not asked"))
        same("wrong piece", (read[wrong]["reads"], read[wrong]["goes on"], read[wrong]["passes"]), ("yes", "no", "no"))
        same("same assertion in the rival", (read[repeated]["further reader"], read[repeated]["reads"]), ("does not agree", "no"))
        same("a story", (read[story]["reads"], read[story]["goes on"], read[story]["passes"]), ("yes", "yes", "no"))
        good = [i for i in meant["kinds"]["unknown"] if i not in meant["spoilt"]]
        same("the others pass", {read[i]["passes"] for i in good}, {"yes"})
        same("only unknown items can pass", {r["kind"] for r in read.values() if r["passes"] == "yes"}, {"unknown"})
        result = run.load("evaluate", "index/result.json")
        same("denominators keep the absent", result["unknown"]["items"], len(meant["kinds"]["unknown"]))
        same("false ones", result["false"]["read"], 0)
        same("report", run.load("report", "index/result.json")["result"], "inconclusive")    # fewer than 150 works
        true("every passed sequence is named", all(i in (run.path("report") / "index" / "report.md").read_text(encoding="utf-8")
                                                   for i in result["passed"]))
        # A last stage with finds made afterwards, on a copy of the run
        shutil.copytree(run.folder, Path(one) / "again")
        shutil.rmtree(Path(one) / "again" / "16-report")
        again = Trial(Path(one), (records, aside, third))
        again.run = Z.Run(Path(one) / "again", quiet=True)
        (Path(one) / "later.json").write_text(json.dumps({"searched": ["x"], "found": [
            {"id": i, "where": "x 1"} for i in result["passed"]]}))
        again.go(packet, "report", "--outside", Path(one) / "later.json")
        told = again.run.load("report", "index/result.json")
        same("found afterwards", (told["passed"], told["found outside afterwards"]), ([], result["passed"]))
        # Other texts than those of the run are refused, by stages and by the helper.
        strange = Trial(Path(two), (records[:-1], aside, third))
        strange.run = again.run
        shutil.rmtree(Path(one) / "again" / "16-report")
        shutil.rmtree(Path(one) / "again" / "15-evaluate")
        shutil.rmtree(Path(one) / "again" / "14-stories")
        for stage, more in (("stories", ()), ("search", ("--texts", Path(one) / "later.json", "--to", Path(one) / "new.json"))):
            true("other texts", "not the texts that the run began with" in strange.go(packet, stage, *more, code=2))
        # Nothing with running text among the files for publication
        for stage in Z.ORDER:
            for path in (run.path(stage) / "index").glob("*") if (run.path(stage) / "index").exists() else ():
                true("{} holds text".format(path), not re.search("[؀-ۿ]", path.read_text(encoding="utf-8")))


def large():
    """Two libraries of 480 works, large enough for every gate of the plan. In the first all effects are there,
    in the second every order is left to chance. The whole run must end in the right line of the plan's table."""
    for ordered, wanted in ((True, "supported"), (False, "against")):
        start = time.time()
        with tempfile.TemporaryDirectory() as folder:
            run = full_trial(Trial(folder, I.library(480, 120, ordered)), spoil=ordered)[0].run
            result, planted = run.load("report", "index/result.json"), run.load("plant", "index/result.json")
            print((run.path("report") / "index" / "report.md").read_text(encoding="utf-8"))
            print((run.folder / "log.txt").read_text(encoding="utf-8"))
        same("planted checks at the real limits", {k: x["passed"] for k, x in planted.items()},
             {"test 1": True, "test 2": True, "test 3": True})
        same("result", (result["result"], result["test 1"]), (wanted, "support" if ordered else "against"))
        if ordered:
            same("all tests", (result["test 2"], result["test 3"]), ("support", "support"))
            true("forty unknown items, five spoilt", len(result["passed"]) == 35)
        print("ok     {} ({:.0f} s)\n".format(wanted, time.time() - start), flush=True)


@test
def empty_groups():
    """A library without any shared sentence. All stages must still run and end without a verdict."""
    draw = S.Draw("empty")
    records = [I.record("{}{:05d}".format("BB" if k % 2 else "BH", 100 + k), I.page(700, {300: YANI} if k < 4 else {}, draw))
               for k in range(8)] + [I.record("BB00003", I.page(300, {}, draw))]
    with tempfile.TemporaryDirectory() as folder:
        trial = Trial(folder, (records, ("BB00003",), [I.record("AB00001", I.page(300, {}, draw))]))
        for stage in ("debug", "freeze", "census"):
            trial.go(counting, stage)
        trial.go(counting, "places", "--replies", trial.reply("census", lambda e: None))
        same("no reader answered", trial.run.load("places", "index/result.json")["accepted"], {"places-1": 0, "places-2": 0})
        for stage in ("plant", "lines", "score", "sets", "lookup", "third"):
            trial.go(counting, stage)
        trial.go(packet, "sources")
        (Path(folder) / "outside.json").write_text('{"searched": ["none"], "found": []}')
        trial.go(packet, "items", "--outside", Path(folder) / "outside.json")
        for stage in ("compare", "stories", "evaluate", "report"):
            trial.go(packet, stage)
        same("no verdict on anything", [trial.run.load("report", "index/result.json")[x] for x in ("result", "test 1", "test 2")],
             ["inconclusive"] * 3)


@test
def other_books():
    """Test 1 on plain-text files, for a commentary that is not in the archives."""
    words, draw = new(6), S.Draw("books")
    with tempfile.TemporaryDirectory() as folder:
        files = []
        for k in range(12):
            page = I.page(3000, {**{80 + 3 * i: w for i, w in enumerate(words[:4])}, 100: YANI,
                                 **{120 + 70 * i: w for i, w in enumerate(words[:4])}, 900: words[k % 4], 2000: words[4]}, draw)
            files.append(Path(folder) / "part-{:02d}.txt".format(k))
            files[-1].write_text("\n".join(" ".join(page[i:i + 100]) for i in range(0, 3000, 100)), encoding="utf-8")
        shown = io.StringIO()
        with contextlib.redirect_stdout(shown):
            same("ends well", counting.main(["book", "--texts"] + [str(f) for f in files]), 0)
        result = json.loads(shown.getvalue())
        same("words and files", (result["words"], len(result["files"])), (36000, 12))
        same("twelve explained places", result["places"]["OT Ara explained taken"], 12)


def show(items=2):
    """What readers and the coordinator would see: the beginning of one prompt of each kind, and the results."""
    with tempfile.TemporaryDirectory() as folder:
        run = full_trial(Trial(folder, I.library()))[0].run
        for stage, name in (("census", "places-1"), ("sources", "sources-01"), ("items", "read-01"), ("items", "next-01"),
                            ("compare", "compare-01"), ("stories", "stories-01")):
            parts = re.split(r"^([A-Z]{2}\d{2})$", (run.path(stage) / "prompts" / (name + ".txt")).read_text(encoding="utf-8"), flags=re.M)
            print("==== {} ====\n{}\n[...]\n{}".format(name, "".join(parts[:1 + 2 * items]).rstrip(), "{" + parts[-1].split("\n{", 1)[-1]))
        for stage, name in (("census", "counts.json"), ("items", "result.json"), ("items", "items.csv"), ("evaluate", "result.json"),
                            ("evaluate", "readings.csv"), ("report", "report.md")):
            print("==== {}, {} ====\n{}".format(stage, name, (run.path(stage) / "index" / name).read_text(encoding="utf-8")))
        print("==== log ====\n{}".format((run.folder / "log.txt").read_text(encoding="utf-8")))


# Time and memory

class FullSize:
    """Stands in for the archives: as many records and words of all three authors, all of them invented."""
    data, identity = {}, {"kind": "invented text of the full size"}

    def records(self, part):
        if part == "third":
            return I.full_size(6, (("AB", 10908, 2104844),))
        return (r for r in I.full_size() if (r[0] in X.ASIDE) == (part == "aside"))


class Rehearsal(Trial):
    """All stages at the full size. They are called directly, since no fixture file is that large."""

    def __init__(self, folder):
        self.folder, self.run, self.begin = Path(folder), Z.Run(Path(folder) / "run", quiet=True), time.time()

    def go(self, program, stage, *more, code=0):
        given = dict(zip(more[::2], more[1::2]))
        getattr(program, stage)(self.run, FullSize(), argparse.Namespace(
            replies=given.get("--replies"), outside=given.get("--outside"), texts=[given.get("--texts")], to=given.get("--to")))
        log = (self.run.folder / "log.txt").read_text(encoding="utf-8").splitlines()[-1]
        print("{:5.0f} s in all | {} |{}".format(time.time() - self.begin, stage, log.split("|", 2)[2]), flush=True)


def timing():
    """Time and highest memory of every stage on invented text of the full size, all in one process."""
    with tempfile.TemporaryDirectory() as folder:
        trial, meant = full_trial(Rehearsal(folder), spoil=False)
        counts = trial.run.load("census", "index/counts.json")
        size = sum(p.stat().st_size for p in trial.run.folder.rglob("index/*")) / 1e6
        print("totals {}\nsets {}\nitems {}\nindex files {:.1f} MB".format(
            counts["totals"], counts["sets"], {k: len(v) for k, v in meant["kinds"].items()}, size))


# Running them

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="*", help="checks to run: " + ", ".join(f.__name__ for f in TESTS))
    parser.add_argument("--timing", action="store_true", help="all stages on invented text of the full size, with time and memory")
    parser.add_argument("--keep", metavar="FOLDER", help="run all stages on invented text and leave every file in this folder")
    parser.add_argument("--show", action="store_true", help="run all stages on invented text and print samples of the files")
    parser.add_argument("--large", action="store_true", help="two libraries that pass every gate, with and without the effect")
    args = parser.parse_args(argv)
    for name, wanted in (("large", args.large), ("show", args.show), ("timing", args.timing)):
        if wanted:
            globals()[name]()
            return 0
    if args.keep:
        Path(args.keep).mkdir(parents=True)
        full_trial(Trial(args.keep, I.library()))
        print("Everything is in {}. The texts and all answers are invented.".format(args.keep))
        return 0
    known = {f.__name__: f for f in TESTS}
    wrong = [n for n in args.names if n not in known]
    if wrong:
        parser.error("no such check: " + " ".join(wrong))
    failed, begin = [], time.time()
    for f in [known[n] for n in args.names] or TESTS:
        start = time.time()
        try:
            f()
        except Exception:
            failed.append(f.__name__)
            print("FAILED {}".format(f.__name__))
            traceback.print_exc(limit=-3, file=sys.stdout)
        else:
            print("ok     {} ({:.1f} s)".format(f.__name__, time.time() - start), flush=True)
    if DIGESTS:
        print("digest of {} files: {}".format(len(DIGESTS), S.digest(*("{} {}".format(*x) for x in sorted(DIGESTS.items())))))
    print("{} checks, {} failed{}, {:.0f} s, Python {}".format(
        len(args.names) or len(TESTS), len(failed), ": " + " ".join(failed) if failed else "", time.time() - begin,
        sys.version.split()[0]))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

"""The examples of the sixteen reviewers as checks. audit.md says what the committed programs did with each of them."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
import json
from pathlib import Path
import tempfile

from check_base import ONE, SAID, YANI, new, runs, same, shared_of, study, test, true
from check_run import Trial, judged_rows
import fifth_invented as I
import fifth_plant as P
import fifth_rehearsal as A
import fifth_replies as Y
import fifth_runs as R
import fifth_sets as T3
import fifth_stats as S
import fifth_tests as T
import fifth_words as W
import packet
import study as counting


def cut(counts, *words):
    lexicon = W.Lexicon({W.forms(w)[0]: n for w, n in counts.items()})
    return [lexicon.parts(W.forms(w)[0])[1] for w in words]


def look(text, arabic):
    words = W.forms(text)
    return W.explanation(lambda i: W.flags(words[i]), 0, len(words), arabic)


@test
def review_spelling_and_scope():
    same("ة is no pronoun", cut({"ولا": 3, "ولاية": 2, "ولايته": 1}, "ولاية", "ولايته"), ["ولايه", "ولايه"])
    same("nor is it one beside a commoner word", cut({"قدر": 3, "قدرة": 2, "قدرته": 1}, "قدرة", "قدرته"), ["قدره", "قدره"])
    same("nor a ت counted as ة", cut({"عباد": 9, "عبادة": 2, "عبادت": 1}, "عبادة", "عبادت"), ["عباده", "عباده"])
    same("ل before a word with ل", cut({"لقاء": 5, "للقاء": 2}, "للقاء") + cut({"لقاء": 5, "إلقاء": 3, "للقاء": 2}, "للقاء")
         + cut({"لوح": 2, "للوح": 1}, "للوح"), ["لقا", "لقا", "لوح"])
    for arabic in (True, False):
        same("آنست كه in one word", (look("معنى آنستكه", arabic), look("مقصود اينستكه", arabic)), ((1, "back"), (1, "back")))
        same("a typed أن is never آن", (look("معنى أن", arabic), look("مقصود أن", arabic)), ((0, "ahead"), None))
        same("accusatives", (look("تفسيراً", arabic), look("وتأويلاً", arabic)), ((0, "ahead"), (0, "ahead")))
    same("a bare ان depends on the language", (look("معنى ان", True), look("معنى ان", False)), ((0, "ahead"), (1, "back")))
    # The plan's own rule makes these cuts. They stay, and the census counts what they cost.
    same("rare words become common ones", cut({"اما": 9, "اماكن": 1, "انت": 9, "انتهاء": 1, "الا": 9, "بالا": 1}, "اماكن", "انتهاء", "بالا"),
         ["اما", "انت", "الا"])


@test
def review_order():
    """The boundary row of the order review, worked out by hand there."""
    x, y, z = new(3)
    for keep, changed in ((False, [(3, 5)]), (True, [(1, 3)])):
        page = I.page(501, {80: x, 90: y, 82: z, 95: z, 100: YANI, 108: x, 109: x, 300: x, 168: y, 169: y, 500: y}, S.Draw("boundary"))
        if keep:
            page[110] = page[81]                         # one neighbour of x at 109 is the one it has in the sentence
        s = study(I.record("BH00001", page), I.glossary([x, y, z]))
        row = next(r for r in T.Order(s).run()[0] if r["kind"] == "explained")
        same("pairs, near and changed", (row["pairs"], row["near"], row["changed"]), ([(3, 5)], [(1, 1)], changed))
    rows = [{"record": 0, "kind": "explained", "pairs": p} for p in ([(1, 1)], [(0, 1), (0, 1)])]
    same("places weigh the same", T.votes(s, rows)[0]["explained"], ONE // 2)


V, K, SEVEN = ([I.word(n + i) for i in range(m)] for n, m in ((6000, 12), (6100, 12), (6200, 7)))


def engine(*specs):
    """V and K are sentences of twelve words, R of seven, Q a word of saying, every other letter a word of its own."""
    def text(spec):
        out = []
        for x in spec.split():
            out += {"V": V, "K": K, "R": SEVEN, "Q": [SAID], "V0": V[:1]}.get(x) or [I.FILLER[ord(x)]]
        return out
    return runs(*[I.record("BH{:05d}".format(i), text(spec)) for i, spec in enumerate(specs)])


def sources(*specs):
    return [(q["record"], q["words"], q["source"] and q["source"]["record"]) for q in engine(*specs)[1].quotations()]


@test
def review_sources():
    """Who is the source? Every example of the source, reading, detector and resource reviews."""
    same("another quoter is no source, even if the text says the word twice", sources("s V", "b Q t V", "Q Q t V"),
         [(1, 13, 0), (2, 13, 0)])
    same("said once more inside the shared run", sources("Q Q V", "Q V", "s V"), [(0, 12, 2), (1, 12, 2)])
    same("one shared word joins nothing", sources("s V", "Q K Q V0 z", "Q K Q V"), [(1, 14, None), (2, 14, None), (2, 12, 0)])
    same("no partner is passed over", sources("s V", "K Q V", "K Q V"), [(1, 12, 0), (2, 12, 0)])
    s, r = engine("R Q x", "R Q y")
    same("seven words before a word of saying", (r.unannounced(0, 1), r.further(0, 1)), (True, True))
    # Twelve words must agree in a row after the word of saying.
    for ten, wanted in ((10, []), (12, [(12 + 3, 1)])):
        b = new(12, 6300)[:ten]
        a, c = ([I.FILLER[1]] + ([SAID] if k == 0 else []) + b + [I.FILLER[k + 2]] + new(2, 6350) + I.page(30, {}, S.Draw("tail", k)) for k in (0, 1))
        s, r = runs(I.record("BH00000", a), I.record("BH00001", c))
        same("{} in a row".format(ten), [(q["words"], q["source"]["record"]) for q in r.quotations()], wanted)
    # Two words of saying near the beginning: the last one after which twelve words agree opens the sentence.
    five, long = new(5, 6370), new(11, 6380)
    for tail, wanted in ((long, 17), (long + new(1, 6399), 12)):
        a, c = ([I.FILLER[k]] + [SAID] + five + [SAID] + tail + I.page(20, {}, S.Draw("two sayings", k)) for k in (0, 1))
        s, r = runs(I.record("BH00000", a), I.record("BH00001", c))
        same("{} words after the second".format(len(tail)), [q["words"] for q in r.quotations()], [wanted] * 2)
    # A word more in one text must not move the sentence of the other.
    u = new(2, 6400)
    s, r = runs(I.record("BH00000", u + [SAID] + V + [I.FILLER[1]]), I.record("BH00001", [I.FILLER[2]] + u + V + [I.FILLER[3]]))
    q = r.quotations()[0]
    same("the sentence begins at its own first word", (s.t.names[s.t.form[q["first"]]], s.t.names[s.t.form[q["source"]["source_first"]]]), (V[0], V[0]))


@test
def review_crowds():
    """Two litanies repeat a sentence 201 times each and a third work quotes it. The lowest place is the source, in any order."""
    draw, pages = S.Draw("litany"), {}
    for pin in ("BH00001", "BH00002"):
        pages[pin] = [w for i in range(201) for w in V + [I.word(9000 + draw.below(20000))]]
    pages["BH00003"] = I.page(30, {}, draw) + [SAID] + V + I.page(30, {}, draw)
    seen = set()
    for order in permutations(pages):
        s, r = runs(*[I.record(pin, pages[pin]) for pin in order])
        q = r.quotations()
        same("one quotation in three works", [(s.t.pins[x["record"]], x["words"], x["works"]) for x in q], [("BH00003", 12, 3)])
        seen.add((s.t.pins[q[0]["source"]["record"]], q[0]["source"]["source_first"]))
        same("every place was compared", r.counts["runs compared for quotations"], 402)
    same("the same source in any order of loading", seen, {("BH00001", 0)})


@test
def review_ends():
    """The end of a quotation and the end of its source, and a sentence repeated in its explanation."""
    draw, w = S.Draw("ends"), new(24, 6500)
    # The source has half of the sentence, another quoter has all of it.
    text = I.page(30, {}, draw) + [SAID] + w + [YANI] + I.page(300, {}, draw)
    s, r = runs(I.record("BH00000", text), I.record("BH00001", I.page(50, {}, draw) + w[:12] + I.page(50, {}, draw)),
                I.record("BH00002", I.page(50, {}, draw) + [SAID] + w + I.page(50, {}, draw)))
    q = [x for x in r.quotations() if x["record"] == 0]
    row = T.ReadingOn(s, r).rows(q)[0]
    same("one label for both tests", (T.is_explained(s, q[0]), row["kind"], row["source"]), (True, "explained", 1))
    same("counted from the end of the quotation", row["from"] - q[0]["last"], 61)
    s, r = runs(I.record("BH00000", text), I.record("BH00001", I.page(50, {}, draw) + w[:11] + I.page(50, {}, draw)),
                I.record("BH00002", I.page(50, {}, draw) + [SAID] + w + I.page(50, {}, draw)))
    same("less than twelve words or half of it is no source", [x["source"] for x in r.quotations()], [None, None])
    long = new(40, 6600)
    s, r = runs(I.record("BH00000", [SAID] + long + I.page(30, {}, draw)), I.record("BH00001", long[:14] + I.page(30, {}, draw)),
                I.record("BH00002", [SAID] + long + I.page(30, {}, draw)))
    same("fourteen words of forty are no source", r.quotations()[0]["source"], None)
    # The source goes on where the longest partner stops.
    s, r = runs(I.record("BH00000", I.page(9, {}, draw) + [SAID] + long + I.page(30, {}, draw)),
                I.record("BH00001", I.page(9, {}, draw) + long[20:] + I.page(30, {}, draw)),
                I.record("BH00002", I.page(9, {}, draw) + [SAID] + long[:35] + I.page(30, {}, draw)))
    q = r.quotations()[0]
    same("no source for the quotation that lacks half", (q["words"], q["source"]), (35, None))
    # The sentence is quoted and then partly repeated without a word of saying: no sign of two versions.
    again = I.page(30, {}, draw) + [SAID] + w[:20] + I.page(100, {}, draw) + w[4:12] + I.page(300, {}, draw)
    s, r = runs(I.record("BH00000", again), I.record("BH00001", I.page(50, {}, draw) + w[:20] + I.page(50, {}, draw)))
    same("no further run, but still one for test 3", (r.further(0, 1), r.unannounced(0, 1)), (False, True))
    same("the quotation is kept", ["shared run" in x["reason"] for x in T.ReadingOn(s, r).rows(r.quotations())], [False])
    beyond = I.page(30, {}, draw) + [SAID] + w[:20] + I.page(100, {}, draw) + w[13:20] + long[:7] + I.page(300, {}, draw)
    s, r = runs(I.record("BH00000", beyond), I.record("BH00001", I.page(50, {}, draw) + w[:20] + long[:7] + I.page(50, {}, draw)))
    same("seven words beyond the sentence are a further run", r.further(0, 1), True)


def reading_table(*rows):
    return [{"author": a, "explained": e, "cited": c} for a, n, e, c in rows for _ in range(n)]


@test
def review_deal():
    """A difference between the authors is not a difference between the kinds."""
    def result(table):
        x = T.reading_result(table, 9999, 999, ("review",))
        return x, T.decide_reading(x, x, min(ONE, 2 * x["p"]), True)

    x, said = result(reading_table(("BB", 60, 21 * ONE // 100, None), ("BB", 10, None, ONE // 5), ("BH", 10, ONE // 100, None), ("BH", 60, None, 0)))
    same("pooled .153, within each author .01", (S.show(x["pooled"]["value"]), S.show(x["dealt"]["value"])), ("0.1529", "0.0100"))
    true("the plan's measure alone would be support, the deal's is not: {}".format(said), said[0] == "inconclusive"
         and "pooled measure says support" in said[1])
    x, said = result(reading_table(("BB", 60, 0, None), ("BB", 10, None, -ONE // 10), ("BH", 10, ONE // 5, None), ("BH", 60, None, ONE // 10)))
    true("and the other way round: {}".format(said), said[0] == "inconclusive" and "pooled measure says against" in said[1]
         and S.show(x["dealt"]["value"]) == "0.1000")
    x, said = result(reading_table(("BB", 60, ONE // 10, None), ("BB", 20, None, ONE // 10), ("BH", 20, 0, None), ("BH", 60, None, 0)))
    same("no difference at all", (S.show(x["pooled"]["value"]), x["dealt"]["value"], x["p"]), ("0.0500", 0, ONE))
    planted = reading_table(("BB", 60, 2 * ONE // 10, None), ("BB", 20, None, ONE // 10), ("BH", 20, ONE // 10, None), ("BH", 60, None, 0))
    x, _ = result(planted)
    same("ten in 100 everywhere", (S.show(x["pooled"]["value"]), S.show(x["dealt"]["value"])), ("0.1500", "0.1000"))
    same("strata", x["authors"]["BB"], {"works with both kinds": 0, "their difference": None, "works with explained only": 60,
                                       "works with cited only": 20, "difference of these": ONE // 10})
    x, said = result(reading_table(("BB", 60, 15 * ONE // 100, None), ("BB", 1, None, ONE // 5)))
    same("one cited work cannot decide", (said[0], x["pooled"]["high"], x["dealt"]["low"]), ("inconclusive", S.HUGE, -S.HUGE))
    x, said = result(reading_table(("BB", 70, ONE // 5, None), ("BH", 70, None, 0)))
    same("kinds that cannot be exchanged", (x["dealt"]["value"], said[0]), (None, "inconclusive"))
    x, _ = result(reading_table(("BB", 3, ONE // 5, ONE // 10), ("BH", 5, ONE, None)))
    same("an author with one kind adds nothing", (x["dealt"]["value"], S.gap([("BB", ONE // 5, ONE // 10)] * 3 + [("BH", ONE, None)] * 5)), (ONE // 10, 6 * ONE // 10))
    # Shares are rounded down. Works whose votes are equal must not look as if they differed.
    third = (S.share(1, 3) + S.share(2, 3)) // 2
    ties = [{"work": k, "author": "BB" if k % 2 else "BH", "explained": ONE // 2, "plain": third} for k in range(150)]
    same("equal votes", (ONE // 2 - third > 0, T.order_result(ties, 999, 99, ("review",))["p"]), (True, ONE))
    same("in test 2 as well", T.reading_result(reading_table(("BB", 40, ONE // 2, None), ("BB", 40, None, third)), 999, 99)["p"], ONE)


@test
def review_plants():
    """Three words that return once each: the real spread of a place, and that of pairs turned one by one."""
    shares = [Fraction(sum(order[i] < order[j] for i in range(3) for j in range(i + 1, 3)), 3) for order in permutations(range(3))]
    same("in random order", sum((x - Fraction(1, 2)) ** 2 for x in shares) / 6, Fraction(11, 108))
    same("turned one by one", 3 * Fraction(1, 4) / 9, Fraction(9, 108))
    for call in (lambda: T.decide_order(T.order_result([], 9, 9), ONE), lambda: T.decide_reading({}, {}, ONE)):
        try:
            call()
        except TypeError:
            continue
        raise AssertionError("a decision can be taken without saying whether the checks passed")
    same("a test whose checks failed does not ease the other", (S.holm(8 * ONE // 1000, ONE // 1000)[0], S.holm(8 * ONE // 1000, None)[0]),
         (8 * ONE // 1000, 16 * ONE // 1000))


def two_texts(one, two, words, **named):
    s = study(I.record("BH00001", one), I.record("BH00002", two), I.glossary(words, length=max(24000, 24 * len(words))))
    return s, shared_of(s, **named)


@test
def review_reworded_copy():
    """A copy with every third word replaced is skipped, and what comes back through shifted windows is flagged."""
    draw, rare = S.Draw("reworded"), new(32, 6700)
    base = I.page(401, {0: YANI, **{11 + 12 * i: w for i, w in enumerate(rare)}}, draw)
    copy = [YANI if i == 0 else I.FILLER[draw.below(1000)] if i % 3 == 1 else x for i, x in enumerate(base)]
    s, shared = two_texts(base, copy, rare)
    found, _, tally = shared.sets("explained")
    true("most pairs of windows are skipped", tally["pairs of windows skipped, too many words shared"] >= 5)
    for x in found:
        true("a shifted pair is flagged by its neighbours and by the order of its other words",
             shared.beside_skipped(x) and shared.common_order(x) > ONE // 4)
    other = I.page(401, {0: YANI, **{11 + 12 * i: w for i, w in enumerate(rare[:9])}}, draw)
    s, shared = two_texts(base, other, rare)
    found = shared.sets("explained")[0]
    same("an explanation of the same words is not", [(T3.status(x["words"]), shared.beside_skipped(x)) for x in found], [("in step", False)])


@test
def review_pieces():
    """Pieces that meet in one text only stay apart, and no word is shown twice."""
    draw, c = S.Draw("pieces apart"), new(14, 6800)
    for joined in (False, True):
        one, two = I.page(300, {}, draw, I.FILLER[:500]), I.page(300, {}, draw, I.FILLER[500:])
        one[50:57] = c[0:7]
        if joined:                                       # p d e f x f g h q: the lookup review's case
            two[50:54], two[55:59] = c[0:4], c[3:7]
        else:                                            # the window review's: the second half stands 53 words further on
            two[50:54], two[107:111] = c[0:4], c[3:7]
        for i in range(4):
            one[90 + 20 * i] = two[150 + 20 * i] = c[8 + i]
        s, shared = two_texts(one, two, c, found={"explained": {0: [0], 1: [300]}, "plain": {}})
        at = {w: i for i, w in enumerate(s.cuts)}
        second = 358 if joined else 410
        found = {"a": 0, "b": 1, "start_a": 0, "start_b": 300, "words": [(at[c[0]], 50, 350), (at[c[6]], 56, second)]
                 + [(at[c[8 + i]], 90 + 20 * i, 450 + 20 * i) for i in range(4)]}
        made = T3.pieces(shared, found)
        same("words of the first two pieces in both texts", [(p[x][1] - p[x][0] + 1) for p in made[:2] for x in "ab"], [4, 4, 3, 3])
        same("the first text word by word", [i for p in made[:2] for i in range(p["a"][0], p["a"][1] + 1)], list(range(50, 57)))


@test
def review_ties():
    """If a word stands twice, no pair of windows may be preferred for its order. Turned texts exchange the outcomes."""
    draw, w = S.Draw("ties"), new(5, 6900)
    seen = {1: Counter(), -1: Counter()}
    trials = 60
    for n in range(trials):
        pages = []
        for k in range(2):
            page = I.page(401, {0: YANI, 11: w[0], 390: w[0], 186: w[1], 196: w[2], 206: w[3], 216: w[4]}, draw)
            pages.append(page)
        for turn in (1, -1):
            second = pages[1] if turn > 0 else pages[1][:1] + pages[1][:0:-1]
            s = study(I.record("BH{:05d}".format(2 * n), pages[0]), I.record("BH{:05d}".format(2 * n + 1), second), I.glossary(w, length=24000))
            seen[turn].update(T3.status(x["words"]) for x in shared_of(s).sets("explained")[0])
    true("as it is {}, turned {}".format(dict(seen[1]), dict(seen[-1])), seen[1]["mirrored"] == seen[-1]["in step"] == 0
         and all(abs(x - trials / 2) < 4.5 * (trials / 4) ** .5 for x in (seen[1]["in step"], seen[-1]["mirrored"])))
    # Three texts with the same words, two of them in one order. Which pair stands for all is no matter of page or number.
    steps = 0
    for n in range(trials):
        pages = [I.page(330, {40: YANI, **{50 + 30 * i: w[k] for i, k in enumerate(order)}}, draw)
                 for order in ((0, 1, 2, 3, 4), (0, 1, 2, 3, 4), (1, 0, 2, 3, 4))]
        s = study(*[I.record("BH{:05d}".format(3 * n + k), p) for k, p in enumerate(pages)], I.glossary(w, length=24000))
        found = shared_of(s).sets("explained")[0]
        same("one set stands for all", len(found), 1)
        steps += T3.status(found[0]["words"]) == "in step"
    true("in step {} times of {}".format(steps, trials), abs(steps - trials / 3) < 4.5 * (trials * 2 / 9) ** .5)


def set_rows(*groups):
    """(kind, how many, status, words in each, function that gives the works)"""
    return [{"kind": k, "status": status, "words": [(c, 0, 0) for c in range(size)], "works": works(i)}
            for k, n, status, size, works in groups for i in range(n)]


EMPTY = {"explained": [], "plain": []}


def decided(rows, before=EMPTY):
    x = T3.compare(rows, before, 999)
    agreed = T3.checks(x, {})
    return x, agreed, T3.decide_sets(x, True, agreed)


@test
def review_dependence():
    """Fisher's p takes sets for independent. Support must also survive works drawn again, set size and the busiest works."""
    def star(base):
        return lambda i: (base + i // 10, 10000 + 100 * base + i)       # ten sets for each work, partners used nowhere else

    rows = set_rows(("explained", 40, "in step", 5, star(0)), ("explained", 160, "neither", 5, star(4)),
                    ("plain", 10, "in step", 5, star(50)), ("plain", 190, "neither", 5, star(51)))
    x, agreed, said = decided(rows)
    true("p {} is nominal, the limits begin at {}".format(x["p"], S.show(x["low"])), x["p"] < ONE // 10 ** 5 and x["low"] < ONE)
    same("no support", (said[0], "works drawn again" in said[1]), ("inconclusive", True))
    linked = x["groups linked by a common work"]
    same("by groups of linked sets", (linked["explained"]["groups"], linked["explained"]["half or more in step"],
                                      linked["plain"]["half or more in step"], S.show(linked["p"], 2)), (20, 4, 1, "0.17"))

    def alone(base):
        return lambda i: (base + 2 * i, base + 2 * i + 1)

    # Five-word sets are in step once in 120, six-word sets once in 720. Here only their number differs between the kinds.
    rows = set_rows(("explained", 90, "in step", 5, alone(0)), ("explained", 9000, "neither", 5, alone(10 ** 5)),
                    ("plain", 5, "in step", 5, alone(2 * 10 ** 5)), ("plain", 500, "neither", 5, alone(3 * 10 ** 5)),
                    ("plain", 4, "in step", 6, alone(4 * 10 ** 5)), ("plain", 5000, "neither", 6, alone(5 * 10 ** 5)))
    x, agreed, said = T3.compare(rows, EMPTY, 9), None, None
    agreed = T3.checks(dict(x, low=2 * ONE), {})
    true("ratio {}, but {} among sets of one size".format(S.show(x["ratio"]), S.show(x["ratio among sets of one size"]["ratio"])),
         x["ratio"] >= 2 * ONE and not agreed["sets compared with sets of the same size"])
    # One work carries all explanation sets in step, and three others have more sets, all plain.
    rows = set_rows(("explained", 45, "in step", 5, lambda i: (0, 100 + i)), ("explained", 55, "neither", 5, alone(1000)),
                    ("plain", 100, "in step", 5, alone(3000)), ("plain", 720, "neither", 5, alone(5000)),
                    ("plain", 180, "neither", 5, lambda i: (1 + i % 3, 9000 + i)))
    x, agreed, said = decided(rows)
    ways = x["without busiest"]
    same("the plan's wording, and explanation sets alone", (ways["most sets"]["same direction"], ways["most explanation sets"]["same direction"]), (True, False))
    same("no support", said[0], "inconclusive")
    # A set that was dropped as a repetition comes back when the work of the better one is taken out.
    def one(words, works, status):
        return {"kind": "explained", "words": [(c, 0, 0) for c in words], "works": works, "status": status, "quality": (-len(words),)}
    better, worse = one((1, 2, 3, 4, 5, 6), (1, 2), "in step"), one((1, 2, 3, 7, 8), (3, 4), "neither")
    busy = [one((20 + 9 * i, 21 + 9 * i, 22 + 9 * i, 23 + 9 * i, 24 + 9 * i), (1, 50 + i), "neither") for i in range(3)]
    before = {"explained": [better, worse] + busy, "plain": []}
    ways = T3.without_busiest(T3.different(before["explained"]), before)
    same("dropped anew", (ways["most sets"]["explained sets"], ways["most sets, repetitions dropped anew"]["explained sets"]), (0, 1))
    # Chance alone can never reach forty in step with a few thousand sets, so a plain null ends undecided, as the plan has it.
    rows = set_rows(("explained", 33, "in step", 5, alone(0)), ("explained", 3967, "neither", 5, alone(10 ** 5)),
                    ("plain", 33, "in step", 5, alone(2 * 10 ** 5)), ("plain", 3967, "neither", 5, alone(3 * 10 ** 5)))
    x = T3.compare(rows, EMPTY, 9)
    same("a null", (T3.decide_sets(x, True, {})[0], S.show(x["in step if order were random"]["expected explained"], 1)), ("inconclusive", "33.3"))
    same("no ratio without a set in step", S.ratio_limits([(0, 1, True, False), (2, 3, False, False)], 99, S.Draw("x")), (0, S.HUGE, S.HUGE))
    true("the smallest p is one unit, not zero", S.fisher(400, 400, 0, 4000) == 1)


@test
def review_recovery():
    """A planted word brings its own typed form, and hosts that the plan's rule keeps apart count as lost."""
    records = I.library()[0]
    s = study(*[r for r in records if r[1] != "BB00003"])
    r = R.Runs(s)
    found = {"explained": T3.explanation_windows(s)[0]}
    found["plain"] = T3.plain_windows(s, T3.by_class(s, found["explained"]))[0]
    real = r.unannounced
    try:
        pairs = []
        r.unannounced = lambda a, b: bool(pairs.append((a, b)) or len({tuple(sorted(p)) for p in pairs}) <= 3 or real(a, b))
        summary, rows = P.plant_sets(s, r, found, [], wanted=6)
    finally:
        r.unannounced = real
    true("lost for a reason that is told: {}".format(summary["results"]), summary["results"].get("hosts share an unannounced run", 0) >= 1
         and summary["back"] == summary["results"].get("in step", 0))
    w = new(3)
    page = I.page(300, {20: w[0], 22: w[1], 24: w[2], 21: "و", 23: "و"}, S.Draw("form"))
    s = study(I.record("BH00001", page), I.glossary(w))
    at = {x: i for i, x in enumerate(s.cuts)}
    form = s.t.form[:]
    form[21] = form[0]
    rows = [(at[w[k]], 20 + 2 * k, 900 + 50 * k) for k in range(3)]
    same("the list check reads the altered text", [shared_of(s, found={"explained": {}, "plain": {}}, form=f).is_list(rows) for f in (None, form)],
         [True, False])


def lookup_trial(folder, records, *more):
    """Stages up to the look-up on a small library with these records in it. Returns the rows of both sequence files."""
    trial = Trial(folder, (records + [I.record("BB00003", I.page(300, {}, S.Draw("aside")))], ("BB00003",), []))
    for stage in ("debug", "freeze", "census"):
        trial.go(counting, stage)
    trial.go(counting, "places", "--replies", trial.reply("census", A.place))
    for stage in ("plant", "lines", "score", "sets", "lookup"):
        trial.go(counting, stage)
    return trial.run.load("sets", "local/sequences.json"), {r["id"]: r for r in trial.run.load("lookup", "local/lookup.json")}


@test
def review_lookup():
    """Neighbouring words are looked up too, copies are told apart, and a loose quotation in both passages is flagged."""
    draw, verse, later = S.Draw("verse"), new(18, 7100), new(4, 7200)
    one, two = (I.page(700, {60: YANI, **{200 + 30 * i: w for i, w in enumerate(later)}}, draw) for _ in range(2))
    one[80:98], two[90:108] = verse, verse
    two[95], two[101] = I.FILLER[1], I.FILLER[2]         # its 6th and 12th words are others, so no seven agree
    known = [I.record("BH0010{}".format(k), I.page(100, {}, draw) + verse + I.page(100, {}, draw)) for k in range(3)]
    with tempfile.TemporaryDirectory() as folder:
        sequences, looked = lookup_trial(folder, [I.record("BH00001", one), I.record("BH00002", two)] + known
                                         + [I.glossary(verse + later, length=60000)])
        same("one sequence in step", [(s["class"], len(s["words"]) < len(s["all words"])) for s in sequences], [("in step", True)])
        x = looked[sequences[0]["id"]]
        same("found by its neighbouring words", (x["known"], x["where"], x["by_chosen_words"], x["works"]["counted"]), (True, "another text", False, 3))
    # Both passages quote one tradition of 37 words, one word in six changed. No third text has it.
    tradition = I.page(37, {}, draw)
    five = new(5, 7300)
    for i, w in enumerate(five):
        tradition[9 * i] = w
    pages = [I.page(700, {60: YANI}, draw) for _ in range(2)]
    for k, page in enumerate(pages):
        page[80 + 10 * k:117 + 10 * k] = [I.FILLER[draw.below(1000)] if k and i % 6 == 4 else w for i, w in enumerate(tradition)]
    pages = [I.record("BH0000{}".format(k + 1), p) for k, p in enumerate(pages)]
    copy = I.record("BH00003", [t.split() for _, t in pages[0][3]][0][50:400], work="BH00001")
    for more, wanted in (([], (False, "", [True, True])), ([copy], (True, "a copy of a passage only", [True, True]))):
        with tempfile.TemporaryDirectory() as folder:
            sequences, looked = lookup_trial(folder, pages + more + [I.glossary(five, length=60000)])
            found = [looked[s["id"]] for s in sequences if s["class"] == "in step"]
            same("a loose quotation, with {} copies".format(len(more)), [(x["known"], x["where"], x["close in the passages"]) for x in found], [wanted])


@test
def review_stock_through_a_shifted_window():
    """A story is set aside as stock. Three of its words with two others in a shifted window are the same set."""
    draw, story, others = S.Draw("shifted stock"), new(6, 7400), new(2, 7500)
    pages = []
    for k in range(2):
        page = I.page(700, {60: YANI}, draw)
        for i, w in enumerate(story):
            page[100 + 30 * i] = w                       # words 40 to 190 after the explanation word: windows 1 has all six
        for i, w in enumerate(others):
            page[310 + 30 * i] = w                       # only the later windows reach these two and three of the story
        pages.append(page)
    s, shared = two_texts(pages[0], pages[1], story + others)
    names = {s.cuts.index(w) for w in story}
    real = T3.Shared.is_stock
    try:
        T3.Shared.is_stock = lambda self, words, works: len(set(words) & names) >= 4
        kept, before, tally = shared.sets("explained")
    finally:
        T3.Shared.is_stock = real
    same("nothing comes back", (kept, [x["aside"] for x in before]), ([], ["stock"]))
    true("because it repeats the set that was set aside", tally["pairs of windows that repeat a set set aside"] > 0)


@test
def review_readers():
    """Blank answers, later finds, unanswered questions and non-answers of false items."""
    blank = dict(A.reading("statement", 4, " "), id="AA01")
    reply = json.dumps({"session": "s", "items": [blank]}).encode()
    good, wrong = Y.check(reply, "s", {"AA01": packet.READ_FIELDS})
    same("a blank translation leaves the item open", (Y.lacking(good["AA01"], packet.READ_FIELDS), wrong),
         (["translation"], ["AA01 'translation' may not be empty"]))
    reply = json.dumps({"session": "s", "items": [{"id": "AA01", "known": "yes", "source": "", "words": "x"}]}).encode()
    same("a source without a name", Y.check(reply, "s", {"AA01": packet.SOURCE_FIELDS}), ({}, ["AA01 'source' may not be empty if 'known' is yes"]))
    ok = ("support", "support", "support")
    # Five of 24 unknown items read and pass. Four of them are found in outside texts afterwards.
    rows = judged_rows(unknown=(24, 5, 0), genuine=(24, 20, 0), false=(24, 0, 0))
    before, after = packet.counts(rows), packet.counts(rows, ["u0", "u1", "u2", "u3"])
    same("before", (packet.conclude(*ok, before)[0], S.show(before[packet.ALL]["unknown against false"]["p"], 3)), ("supported", "0.025"))
    x = after[packet.ALL + packet.AFTER]
    same("after", (packet.conclude(*ok, after)[0], x["unknown"], x["enough"], S.show(x["unknown against false"]["p"], 3)),
         ("inconclusive", {"items": 20, "read": 1, "might have read": 1}, False, "0.455"))
    same("the first count is still told", after[packet.ALL], before[packet.ALL])
    # Items that a reader called familiar are counted, and counted again without.
    for x in rows[:3]:
        x["familiar"] = True
    same("without the familiar ones too few are left", packet.conclude(*ok, packet.counts(rows))[0], "inconclusive")
    # 8 of 24 against 2 of 24, but six false items lack an answer that could have made them read.
    x = packet.count(judged_rows(unknown=(24, 8, 0), genuine=(24, 20, 0), false=(24, 2, 6)))["unknown against false"]
    same("non-answers of false items", (S.show(x["p"], 3), S.show(x["p with absent answers against it"], 2), x["more"]), ("0.036", "0.62", False))
    x = packet.count(judged_rows(unknown=(24, 8, 0), genuine=(24, 20, 0), false=(24, 2, 0)))["unknown against false"]
    same("without non-answers", x["more"], True)

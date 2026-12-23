"""Checks on invented material. No collection text is used.

    python3 -B research/opus-second/check.py               every check
    python3 -B research/opus-second/check.py --only solver  checks whose name contains a word
    python3 -B research/opus-second/check.py --timing 400000  a timing trial on that many invented words
    python3 -B research/opus-second/check.py --clean        remove the invented material again

Everything is written below --out, .work/check by default.
"""
import argparse
from collections import Counter
import contextlib
from hashlib import sha256
import io
from itertools import product
import json
from math import log
from pathlib import Path
import random
import shutil
import sys
import time
import traceback

from rule import (ALPHABET, INNER, KNOWN, LAST, NEED, REAL, UNIT, Coder, Reference, Shapes, bounds,
                  extend, forms, holm, options, profile, rng, shuffles, side_by_side, spans, stem,
                  twin_table)

ROOT = Path(__file__).resolve().parents[2]
CHECKS = []


def check(function):
    CHECKS.append(function)
    return function


def same(got, wanted, what=""):
    if got != wanted:
        raise AssertionError(f"{what}\n  got    {got!r}\n  wanted {wanted!r}")


# ---------------------------------------------------------------- shapes, stems, pairings

@check
def shapes_match_the_plan():
    real = Shapes()
    for a, b in [p.split() for p in ("عند عبد", "خير خبر", "يحسبون يحسنون", "يسقين يشفين", "زينت زينب",
                                     "حيتان جنتان", "زمرا رمزا", "الغرس العرش", "قبل فيل", "پند تند",
                                     "چاه جاه", "ژرف زرف")]:
        same(real.key(a) == real.key(b), True, f"{a} and {b} have one shape")
    for a, b in [p.split() for p in ("عين عيب", "حقيق حقيف", "عيني عينب", "كل گل", "سان ساي", "دين رين",
                                     "قال قالا", "بهاء بهار")]:
        same(real.key(a) == real.key(b), False, f"{a} and {b} differ")
    # The groups of research/letter-points/plan.md, with the Persian letters added.
    plan = "جحخ دذ رز سش صض طظ عغ".split()
    persian = str.maketrans("", "", "پچژ")
    same(sorted("".join(sorted(g.translate(persian))) for g in LAST),
         sorted("".join(sorted(g)) for g in plan + ["بتث"]))
    same(sorted("".join(sorted(g.translate(persian))) for g in INNER),
         sorted("".join(sorted(g)) for g in plan + ["بتثني", "فق"]))


def kind(a, b):
    stems, tails, _ = forms([a, b])
    return "grammatical" if stems[0] == stems[1] or tails[0] == tails[1] else "lexical"


@check
def stems_and_kinds_of_twins():
    for a, b in [p.split() for p in ("يقول نقول", "تقول بقول", "يعلمون تعلمون", "يوم نوم", "تجد يجد",
                                     "بعلمهم يعلمهم")]:
        same(kind(a, b), "grammatical", f"{a} {b}")
    # A weakness of the plan's list, kept as it is: these share a root and still count as lexical,
    # because ني is removed whole from the second and only ي from the first.
    same((stem("رحمتي"), stem("رحمني"), kind("رحمتي", "رحمني")), ("رحمت", "رحم", "lexical"))
    for a, b in [p.split() for p in ("رحمه زحمه", "محبه محنه", "خير خبر", "عند عبد", "حيات جنات",
                                     "يحسبون يحسنون", "يسقين يشفين", "زينت زينب", "حيتان جنتان",
                                     "الذين الدين", "بيت بنت", "نور ثور")]:
        same(kind(a, b), "lexical", f"{a} {b}")
    # The list is followed to the letter, even where it cuts into a root: كتاب loses its ك, and in
    # والكتابهما the front steps leave ابهما, from which هما cannot go and only the final ا does.
    for word, wanted in (("قال", "قال"), ("لله", "لله"), ("والكتاب", "تاب"), ("والكتابهما", "ابهم"),
                         ("يحسبون", "حسب"), ("حيتان", "حيت"), ("المقدس", "مقدس"), ("بالقلم", "قلم")):
        same(stem(word), wanted, word)
    # ال would leave two letters, so it stays, and ا goes in a later step because three remain.
    same(stem("الحق"), "لحق")
    # The three forks are left out of test D by their stems, with or without the article.
    from study import FORKS
    left_out = {frozenset(map(stem, pair)) for pair in FORKS}
    for a, b in (("الغرس", "العرش"), ("غرس", "عرش"), ("رمزا", "زمرا"), ("جنتان", "حيتان"), ("والرمز", "والزمر")):
        same(frozenset((stem(a), stem(b))) in left_out, True, f"{a} {b}")
    same(frozenset((stem("عند"), stem("عبد"))) in left_out, False)


@check
def pairings_are_allowed_distinct_and_repeatable():
    order = "االيمنوهربدتعكقسفحجشصذخزضطغظثپگچژ"[1:]
    same(sorted(order), sorted(ALPHABET))
    first, _ = shuffles(order, 300, rng("test"), set())
    again, _ = shuffles(order, 300, rng("test"), set())
    same([s.image for s in first], [s.image for s in again], "the same seed gives the same pairings")
    same(len({repr(s.groups()) for s in first}), 300)
    for s in first:
        for band in (order[i:i + 8] for i in range(0, 32, 8)):
            same(sorted(s.image[x] for x in band), sorted(band), "letters stay inside their band")
        for side in s.groups():
            for g in side:
                for i, x in enumerate(g):
                    for y in g[i + 1:]:
                        same(frozenset((x, y)) in REAL, False, f"{x}{y} share a real shape")
                        same({x, y} <= set("اوي"), False)
        same(sorted(map(len, s.groups()[0])), sorted(map(len, INNER)), "group sizes inside a word")
        same(sorted(map(len, s.groups()[1])), sorted(map(len, LAST)), "group sizes at the end")
    free, _ = shuffles(order, 50, rng("test", "free"), set(), bands=False)
    same(any(any(s.image[x] not in order[:8] for x in order[:8]) for s in free), True)


@check
def coded_shapes_equal_spelled_shapes():
    r = random.Random(1)
    words = sorted({"".join(r.choice(ALPHABET + "ءئؤ") for _ in range(r.randint(1, 5))) for _ in range(4000)})
    coder = Coder(words[:2500], words[2500:])
    for shapes in [Shapes()] + shuffles(ALPHABET, 5, rng("coder"), set())[0]:
        keys, spelled = coder.keys(shapes), [shapes.key(w) for w in words]
        same(len(keys), len(words))
        same(len(set(keys)), len(set(spelled)))
        same(len(set(zip(keys, spelled))), len(set(keys)), "one code for one spelling")


# ---------------------------------------------------------------- scores

def small_world(seed, families=9, words=14):
    """A few families of invented paragraphs over an invented vocabulary."""
    r = random.Random(seed)
    names = []
    while len(names) < words:
        w = "".join(r.choice("بتنيحجخدذرزاسشمل") for _ in range(r.choice((1, 2, 3, 3, 3, 4))))
        if w not in names:
            names.append(w)
    likes = [[r.randrange(words) for _ in range(3)] for _ in names]
    texts = []
    for _ in range(families):
        paragraphs = []
        for _ in range(r.randint(1, 3)):
            row = [r.randrange(words)]
            while len(row) < r.randint(5, 14):
                row.append(r.choice(likes[row[-1]]) if r.random() < 0.7 else r.randrange(words))
            paragraphs.append(row)
        texts.append(paragraphs)
    return names, texts


def reference(names, texts):
    inside = [sorted({w for p in t for w in p}) for t in texts]
    joined = [sorted({x << 20 | y for p in t for x, y in zip(p, p[1:])}) for t in texts]
    pairs = Counter(k for keys in joined for k in keys)
    ref = Reference(len(names), dict(pairs), joined.__getitem__, inside.__getitem__)
    return ref.count_words(range(len(texts)))


def by_definition(names, texts, x, y):
    """Step 6 of the plan, written out from the texts."""
    joined = [{(a, b) for p in t for a, b in zip(p, p[1:])} for t in texts]
    n = sum((x, y) in j for j in joined)
    out = sum(sum(a == x for a, _ in j) for j in joined)
    inn = sum(sum(b == y for _, b in j) for j in joined)
    total = sum(map(len, joined))
    kinds = len({w for t in texts for p in t for w in p})
    p = (inn + 0.5) / (total + 0.5 * kinds)
    s = log((n + 5 * p) / ((out + 5) * p))
    return max(-3.0, min(3.0, s))


@check
def scores_follow_step_six_and_leave_the_family_out():
    for seed in range(12):
        names, texts = small_world(seed)
        ref = reference(names, texts)
        whole = [[ref.s(x, y) for y in range(len(names))] for x in range(len(names))]
        for f in [None] + list(range(len(texts))):
            if f is not None:
                ref.enter(f)
            others = [t for i, t in enumerate(texts) if i != f]
            for x in range(len(names)):
                for y in range(len(names)):
                    wanted = by_definition(names, others, x, y)
                    if abs(ref.s(x, y) / UNIT - wanted) > 1e-6:
                        raise AssertionError(f"world {seed}, family {f}, pair {x} {y}: {ref.s(x, y)} {wanted}")
            if f is not None:
                ref.leave()
        same([[ref.s(x, y) for y in range(len(names))] for x in range(len(names))], whole,
             "every family is put back exactly")
    names, texts = small_world(99)
    ref = reference(names, texts)
    ref.widen(len(names) + 2)
    same(ref.s(len(names), 0), 0.0, "a word that no family has says nothing about the next word")


# ---------------------------------------------------------------- the solver against brute force

def every_text(choices, score, need):
    """All second texts, by enumeration. Independent of the solver."""
    found = []
    for a in range(len(choices)):
        for b in range(a, len(choices)):
            each = []
            for word, small, stays, lexical, grammatical in choices[a:b + 1]:
                each.append(([(word, 0, 0)] if stays else []) + [(v, 1, 1) for v in lexical]
                            + [(v, 1, 0) for v in grammatical])
            for text in product(*each):
                if not (text[0][2] and text[-1][2]):
                    continue
                longer = "".join(str(t[1]) for t, c in zip(text, choices[a:b + 1]) if not c[1])
                if "000" in longer or len({t[0] for t in text if t[2]}) < need:
                    continue
                total = sum(score(x[0], y[0]) for x, y in zip(text, text[1:]) if x[1] or y[1])
                found.append((total, sum(t[1] for t in text), a, b, [t[0] for t in text], [t[1] for t in text]))
    return found


def order(names):
    return lambda t: (-t[0], -t[1], t[2], [names[w] for w in t[4]])


def show(t):
    return dict(score=int(t[0]), start=t[2], end=t[3], words=t[4], changed=t[5])


def puzzle(r, length, words=9, values=(-2, -1, 0, 1, 2), twins_each=(0, 1, 1, 2)):
    """Random choices with few score values, so that ties and repeated twins are common."""
    names = ["".join(p) for p in product("ابجد", repeat=3)][:40]
    r.shuffle(names)
    table = {(x, y): float(r.choice(values)) for x in range(40) for y in range(40)}
    choices = []
    for i in range(length):
        w = 20 + r.randrange(words)
        small = r.random() < 0.15
        twins = [] if small else r.sample(range(words), r.choice(twins_each))
        cut = r.randint(0, len(twins)) if r.random() < 0.4 else len(twins)
        choices.append((w, small, True, tuple(twins[:cut]), tuple(twins[cut:])))
    return names, (lambda x, y: table[x, y]), choices


@check
def solver_equals_enumeration():
    r, seen = random.Random(3), Counter()
    for trial in range(3000):
        need = r.choice((1, 2, 3, 4))
        names, score, choices = puzzle(r, r.randint(3, 7), words=r.choice((3, 5, 9)))
        texts = every_text(choices, score, need)
        steps, best = profile(choices, score, names, need)
        wanted, top = [], 0
        for end in range(len(choices)):
            here = sorted((t for t in texts if t[3] == end), key=order(names))
            if here and here[0][0] > top:
                top = here[0][0]
                wanted.append(show(here[0]))
        same(steps, wanted, f"record steps, trial {trial}")
        good = sorted((t for t in texts if t[0] > 0), key=order(names))
        same(best, show(good[0]) if good else None, f"best text, trial {trial}")
        whole = sorted((t for t in texts if t[2] == 0 and t[3] == len(choices) - 1), key=order(names))
        same(spans(choices, score, names, need), [show(t) for t in whole[:2]], f"whole span, trial {trial}")
        seen["ties"] += len(good) > 1 and good[0][0] == good[1][0]
        seen["repeated twins"] += any(len(set(t[4])) < len(t[4]) for t in good)
        seen["texts"] += len(texts)
        seen["found"] += bool(good)
    for name, least in (("ties", 200), ("repeated twins", 200), ("found", 500)):
        same(seen[name] >= least, True, f"the puzzles must cover {name}: {seen[name]}")
    return dict(seen)


@check
def solver_equals_enumeration_with_four_twins_and_eight_words():
    r = random.Random(4)
    found = 0
    for trial in range(60):
        names, score, choices = puzzle(r, 8, words=6, values=(-3, -1, 0, 1, 2, 3))
        texts = [t for t in every_text(choices, score, NEED) if t[0] > 0]
        best = profile(choices, score, names)[1]
        same(best, show(min(texts, key=order(names))) if texts else None, f"trial {trial}")
        found += bool(texts)
    same(found >= 15, True, f"enough puzzles with an answer: {found}")


@check
def ties_follow_the_plan():
    names = ["zz", "aa", "mm", "bb", "w0", "w1", "w2", "w3", "w4"]
    def flat(x, y):
        return 1.0
    # Two twins that score alike: alphabetical order decides.
    choices = [(4, False, True, (0, 1), ()), (5, False, True, (2,), ())]
    same(profile(choices, flat, names, 2)[1]["words"], [1, 2])
    # The same score with one word more replaced.
    def lone(x, y):
        return {(0, 5): 1.0, (5, 1): 1.0, (0, 2): 1.0, (2, 1): 1.0}.get((x, y), -3.0)
    choices = [(4, False, True, (0,), ()), (5, False, True, (2,), ()), (6, False, True, (1,), ())]
    same(profile(choices, lone, names, 2)[1]["words"], [0, 2, 1], "more replacements win")
    # The same score and the same number of replacements: the earlier start wins.
    def twice(x, y):
        return {(0, 1): 2.0, (2, 3): 2.0}.get((x, y), -3.0)
    choices = [(4, False, True, (0,), ()), (5, False, True, (1,), ()), (6, False, True, (), ()),
               (7, False, True, (2,), ()), (8, False, True, (3,), ())]
    got = profile(choices, twice, names, 2)
    same((got[1]["start"], got[1]["words"]), (0, [0, 1]))
    same(len(got[0]), 1, "an equal score later is not a new record")


@check
def repeated_twins_count_once():
    names = [chr(97 + i) for i in range(12)]
    refrain = [(8, False, True, (0,), ()), (9, False, True, (1,), ()), (10, False, True, (2,), ())] * 3
    def good(x, y):
        return 3.0
    steps, best = profile(refrain, good, names)
    same((steps, best), ([], None), "three twins repeated three times are not four different ones")
    # The fourth different twin makes the text eligible there and not before.
    steps, best = profile(refrain + [(11, False, True, (3,), ())], good, names)
    same([s["end"] for s in steps], [9])
    same(best["start"], 0)
    # An ineligible refrain with a higher score does not hide an eligible text beside it.
    beside = [(8, False, True, (i,), ()) for i in range(4, 8)] + [(9, False, True, (), ())] * 3 + refrain
    def scores(x, y):
        return 3.0 if max(x, y) < 3 else 1.0 if 4 <= min(x, y) and max(x, y) < 8 else -3.0
    steps, best = profile(beside, scores, names)
    same((best["start"], best["end"], best["score"]), (0, 3, 3))
    same(profile(beside, scores, names, need=3)[1]["score"], 24, "the refrain itself scores 24")


@check
def the_last_sentence_of_step_six_is_reported_apart():
    """A refrain of three twins with a higher sum would remove the text beside it. Here it does not."""
    from types import SimpleNamespace as Thing
    import study
    names = [chr(97 + i) for i in range(20)]
    twins = [None] * 20
    for w, v in ((10, 0), (11, 1), (12, 2), (13, 4), (14, 5), (15, 6), (16, 7)):
        twins[w] = (v,), ()
    def score(x, y):
        return 3.0 if max(x, y) < 3 else 1.0 if 4 <= min(x, y) and max(x, y) < 8 else -3.0
    lab = Thing(names=names, small=[False] * 20, ref=Thing(s=score))
    text, refrain = [13, 14, 15, 16], [10, 11, 12] * 3
    for words, wanted in ((text, False), (text + [17] * 3 + refrain, True), (refrain + [17] * 3 + text, True)):
        same(study.shortcut_drops(lab, Thing(twins=twins), Thing(text=lambda p: words), 0), wanted, str(words))
        same(profile(options(words, twins, lab.small), score, names)[1]["score"], 3, "the text is found all the same")


@check
def later_words_cannot_change_a_passage():
    r = random.Random(5)
    moved = 0
    for trial in range(400):
        names, score, choices = puzzle(r, 12, words=9)
        steps, best = profile(choices, score, names, 3)
        for level in (1, 2, 3, 4, 5):
            first = next((s for s in steps if s["score"] >= level), None)
            if first is None:
                same(best is None or best["score"] < level, True, "no passage means no text at that level")
                continue
            same(best["score"] >= level, True, "a passage means the paragraph reaches the level")
            cut = first["end"] + 1
            for tail in ([], choices[cut:][::-1], [(39, False, True, (), ())] * 4):
                again = next(s for s in profile(choices[:cut] + tail, score, names, 3)[0] if s["score"] >= level)
                same(again, first, "whatever follows, the passage is the same")
            moved += (first["start"], first["words"]) != (best["start"], best["words"][:len(first["words"])])
    same(moved > 50, True, "often the passage is not a part of the best text, so the two are kept apart")


@check
def upper_limit_is_never_too_low():
    tight = total = short = 0
    for seed in range(40):
        names, texts = small_world(100 + seed, families=12, words=16)
        ref = reference(names, texts)
        stems, tails, _ = forms(names)
        # Any two words may be twins here. That gives far more texts than real shapes would.
        r = random.Random(seed)
        marks = [r.randrange(4) if len(w) > 2 else -1 - i for i, w in enumerate(names)]
        small = [len(w) < 3 for w in names]
        table = twin_table(marks, [i for i in range(len(names)) if not small[i]], stems, tails,
                           [i for i in range(len(names)) if not small[i]])
        twins = [table.get(i) for i in range(len(names))]
        for f, paragraphs in enumerate(texts):
            ref.enter(f)
            limits = bounds(paragraphs, twins, small, ref)
            for words, limit in zip(paragraphs, limits):
                choices = options(words, twins, small)
                best = profile(choices, ref.s, names)[1]
                exact, limit = best["score"] if best else 0, max(0, limit)
                same(limit >= exact, True, f"limit {limit}, exact {exact}")
                if len(words) <= 6:
                    loose = [t[0] for t in every_text(choices, ref.s, 1)
                             if sum(c and w in o[3] for w, c, o in zip(t[4], t[5], choices[t[2]:])) >= 4]
                    same(limit, max([0] + loose),
                         "the limit is the best sum with four replacements, different or not")
                    short += bool(loose)
                total += 1
                tight += limit == exact
            ref.leave()
    same(short > 30, True, f"short paragraphs compared with enumeration: {short}")
    return dict(paragraphs=total, limit_equals_exact=tight, enumerated=short)


# ---------------------------------------------------------------- continuation

@check
def continuation_keeps_the_rule():
    r = random.Random(6)
    stopped = 0
    for trial in range(500):
        names, score, choices = puzzle(r, r.randint(1, 6), words=6, twins_each=(0, 0, 0, 1, 2))
        last = 39
        got, where = extend(choices, last, score, names)
        texts = []
        each = [([(c[0], 0)] if c[2] else []) + [(v, 1) for v in c[3] + c[4]] for c in choices]
        for text in product(*each):
            longer = "".join(str(t[1]) for t, c in zip(text, choices) if not c[1])
            if "000" in longer:
                continue
            chain = [(last, 1)] + list(text)
            total = sum(score(x[0], y[0]) for x, y in zip(chain, chain[1:]) if x[1] or y[1])
            texts.append((total, sum(t[1] for t in text), 0, len(choices) - 1, [t[0] for t in text],
                          [t[1] for t in text]))
        if texts:
            same((got["score"], got["words"]), (min(texts, key=order(names))[0], min(texts, key=order(names))[4]))
        else:
            same(got, None)
            stopped += 1
            longer = [i for i, c in enumerate(choices) if not c[1]]
            same(any(all(not choices[j][3] + choices[j][4] for j in longer[k:k + 3]) and longer[k + 2] == where
                     for k in range(len(longer) - 2)), True, "it stops at the third longer word without a twin")
    same(stopped > 20, True, f"cases without a continuation: {stopped}")


# ---------------------------------------------------------------- look-alike words

@check
def near_and_far_pairs():
    # Shapes: 0 and 1 are twins, 2 and 3 are twins, the rest stand alone.
    shape = [0, 0, 1, 1] + list(range(2, 402))
    opened = [True] * 4 + [False] * 400
    def related(u, w):
        return True
    def run(words, cuts=None):
        return side_by_side(words, cuts or [(0, len(words))], shape, opened, related)
    fill = list(range(4, 404))
    same(run([0] + fill[:11] + [1] + fill[11:20]), ({(0, 1)}, set()), "twelve words apart is near")
    same(run([0] + fill[:12] + [1] + fill[12:20]), (set(), set()), "thirteen words apart is not")
    same(run([0] + fill[:5] + [1] + fill[5:9], [(0, 3), (3, 11)]), (set(), set()), "near needs one paragraph")
    same(run([0] + fill[:99] + [1] + fill[99:110], [(0, 50), (50, 112)]), (set(), {(0, 1)}), "far does not")
    same(run([0] + fill[:98] + [1] + fill[98:110]), (set(), set()), "99 words apart is not far")
    same(run([0] + fill[:299] + [1] + fill[299:310]), (set(), {(0, 1)}), "300 is far")
    same(run([0] + fill[:300] + [1] + fill[300:310]), (set(), set()), "301 is not")
    same(run([9, 0, 10, 11, 9, 1, 12, 13]), (set(), set()), "the same word before both: a repeated phrase")
    same(run([9, 0, 10, 11, 12, 1, 10, 13]), (set(), set()), "the same word after both")
    same(run([9, 0, 10, 0, 1, 12, 13]), ({(0, 1)}, set()), "neighbours")
    both = [0, 9, 1, 8] + fill[20:130] + [0, 7]
    same(run(both), ({(0, 1)}, {(0, 1)}), "one pair can be near in one place and far in another")
    # Against a direct double loop.
    r = random.Random(7)
    for _ in range(30):
        words = [r.choice((0, 1, 2, 3)) if r.random() < 0.05 else r.randrange(4, 60) for _ in range(420)]
        cuts = [(0, 200), (200, 230), (230, 420)]
        inside = {i: c for c in cuts for i in range(*c)}
        close, apart = set(), set()
        for i in range(420):
            for j in range(i + 1, 420):
                u, w = sorted((words[i], words[j]))
                if u == w or shape[u] != shape[w] or w > 3:
                    continue
                def mark(k, i):
                    return shape[words[k]] if inside[i][0] <= k < inside[i][1] else None
                left = mark(i - 1, i) is not None and mark(i - 1, i) == mark(j - 1, j)
                right = mark(i + 1, i) is not None and mark(i + 1, i) == mark(j + 1, j)
                if left or right:
                    continue
                if j - i <= 12 and inside[i] == inside[j]:
                    close.add((u, w))
                if 100 <= j - i <= 300:
                    apart.add((u, w))
        same(run(words, cuts), (close, apart))


@check
def holm_correction_and_binomial_tail():
    from fractions import Fraction
    from math import comb
    from study import tail
    same({k: round(v, 6) for k, v in holm(dict(A=0.01, B=0.04, C=0.03, D=0.5)).items()},
         dict(A=0.04, C=0.09, B=0.09, D=0.5))
    for n in (1, 5, 20, 60):
        for p in (Fraction(1, 2), Fraction(3, 5), Fraction(1, 10)):
            for k in range(n + 1):
                exact = sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
                same(abs(tail(k, n, float(p)) - float(exact)) < 1e-9, True, f"{k} of {n} at {p}")
    same(0 < tail(2600, 5000, 0.5) < 0.01, True, "large counts stay in range")


# ---------------------------------------------------------------- reading and splitting text

@check
def typed_words_keep_their_places():
    from corpus import normalize, pieces, without_waw
    for token, wanted in (
        ("«كِتابٌ»", [("كتاب", "كِتابٌ")]),
        ("كتـــاب،باب", [("كتاب", "كتاب"), ("باب", "باب")]),
        ("می‌شود", [("ميشود", "می‌شود")]),
        ("ﷲ", [("الله", "ﷲ")]),
        ("(۱۲)", []), ("و", [("و", "و")]), ("رحمة", [("رحمة", "رحمة")]),
        ("سؤٔال", None), ("آن", None), ("ﻻ", [("لا", "ﻻ")]),
    ):
        got = pieces(token)
        same([w for w, _ in got], normalize(token).split(), token)
        if wanted is not None:
            same(got, wanted, token)
    same(without_waw("وَكتاب"), "كتاب")
    same(without_waw("وكتاب"), "كتاب")


@check
def a_joined_waw_goes_only_before_an_established_word():
    from corpus import Record, Words, detach
    words = Words()
    waw = words.word("و")
    def record(pin, text):
        r = Record(pin, pin, "BB", "Ara")
        r.add(1, [(words.word(w), 0) for w in text.split()], waw)
        return r
    filler = "الف جيم دال هاء زاء حاء طاء ياء"
    # كتاب stands by itself in five families, باب too few, نور in five of which one is read here.
    records = [record(f"f{i}", filler + " كتاب") for i in range(5)]
    records += [record("g", filler + " وكتاب و وباب وكتابي")]
    records += [record(f"h{i}", filler + " نورا") for i in range(4)] + [record("j", filler + " نورا ونورا")]
    records += [record("k", filler + " ونورا")]
    records.sort(key=lambda r: r.label)
    early = [0] * len(words.names)
    for r in records:
        for w in set(r.words):
            early[w] += 1
    detach(records, words, early, own=True)
    text = {r.pin: [words.names[w] for w in r.words][8:] for r in records}
    same(text["g"], ["كتاب", "وباب", "وكتابي"])
    same([b & 1 for r in records if r.pin == "g" for b in r.flag][8:], [1, 0, 0])
    same([b >> 1 for r in records if r.pin == "g" for b in r.flag][8:], [0, 1, 0], "the separate و is remembered")
    same([o for r in records if r.pin == "g" for o in r.old][8:], [9, 11, 12], "old word numbers count it")
    same(text["j"], ["نورا", "ونورا"], "a family does not establish its own words")
    same(text["k"], ["نورا"], "five other families do")


# ---------------------------------------------------------------- the whole study on an invented collection

SMALL = dict(pool=200, controls=19, lengths=[8, 12, 16, 24], stretches=60, others=60, others_least=20,
             others_per_family=20, near_pairs=20, near_families=5, beat=18, orders=300)


def fresh(folder):
    """An empty folder below --out. Only a folder made here is ever cleared."""
    if folder.exists():
        if not (folder / "made-by-check.txt").exists():
            raise SystemExit(f"{folder} was not made by check.py")
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    (folder / "made-by-check.txt").write_text("Invented material. It can be deleted.\n")
    return folder


def world(folder, plan=SMALL, **about):
    import synthetic
    fresh(folder)
    hidden = synthetic.collection(folder / "collection", **about)
    paths = dict(manifest="manifest.json", families="families.csv", languages="languages.csv")
    settings = dict(plan, **{k: str(folder / "collection" / v) for k, v in paths.items()})
    (folder / "settings.json").write_text(json.dumps(settings))
    return hidden


def quiet():
    return contextlib.redirect_stdout(io.StringIO())


def drive(folder, out, command="run", *more):
    """Run study.py on an invented collection. Returns what it printed."""
    import study
    with quiet() as said:
        study.main([command, "--collection", str(folder / "collection"), "--out", str(folder / out),
                    "--settings", str(folder / "settings.json"), *more])
    return said.getvalue()


def results(folder):
    return {str(p.relative_to(folder)): p.read_bytes() for p in sorted(folder.rglob("*"))
            if p.is_file() and p.name != "log.txt"}


def refuses(function, words):
    try:
        function()
    except SystemExit as e:
        same(words in str(e), True, f"refused with: {e}")
        return
    raise AssertionError(f"should have refused: {words}")


@check
def the_whole_study_on_an_invented_collection(out):
    """Also proves that no text of the reserve is decoded: every reserve record holds invalid bytes."""
    folder = out / "small"
    world(folder)
    said = drive(folder, "once")
    same("finished run" in said and "INVENTED DATA" in said, True)

    # A run that stops after every piece of work gives the same files, byte for byte.
    calls = 0
    while True:
        calls += 1
        said = drive(folder, "pieces", "run", "--minutes", "0.00001")
        if "PAUSED" not in said:
            break
        same(calls < 2000, True)
    one, many = results(folder / "once"), results(folder / "pieces")
    same(sorted(one), sorted(many), "the same files")
    same([n for n in one if one[n] != many[n]], [], "the same contents")
    refuses(lambda: drive(folder, "once", "reserve"), "The reserve stays closed")

    # Sets of words are ordered differently in every Python process. An earlier call left its digest.
    paths = {name for name in one if name != "frozen.json"}
    now = sha256(b"".join(name.encode() + one[name] for name in sorted(paths))).hexdigest()
    version = json.loads(one["frozen.json"])["sha256"]
    last = out / "last-digest.json"
    before = json.loads(last.read_text()) if last.exists() else None
    same_code = bool(before) and before["version"] == version
    if same_code:
        same(now, before["digest"], "another process gave other results")
    last.write_text(json.dumps(dict(version=version, digest=now)))
    return dict(files=len(one), calls_when_interrupted=calls, equals_an_earlier_process=same_code)


def loaded(folder, other=None):
    """The laboratory of a finished run, for a second look at its results."""
    import study
    run = study.Run(folder / "once", folder / "collection", 0, folder / "settings.json")
    return study, run, study.Lab(run, other)


@check
def hidden_texts_are_found_and_doubtful_ones_are_not_counted(out):
    from corpus import read_json
    folder = out / "small"
    hidden = {name: {tuple(p): v["second"] for p in v["places"]} for name, v in read_hidden(folder).items()}
    study, run, lab = loaded(folder)
    found = read_json(folder / "once/real/passages.json")
    level = read_json(folder / "once/threshold.json")["T"]
    at = {}
    for f in found:
        at.setdefault((f["pin"], f["text"]["first"]["paragraph"]), []).append(f)
    def look(name):
        """The passage in each hiding place touches the hidden text. Returns why it is not counted."""
        rows = [at.get(place, []) for place in hidden[name]]
        same(all(len(r) == 1 for r in rows), True, f"{name}: one passage in each place at T = {level}")
        for (place, second), row in zip(hidden[name].items(), rows):
            words = row[0]["text"]["second"].split()
            same(len(set(words) & set(second)) >= 2, True, f"{name}: {words} {second}")
        return [r[0]["doubt"] for r in rows]
    same(look("alone"), [""])
    same(look("set phrase"), ["set phrase"] * 4)
    same(sorted(look("repeated")), ["", "repeated"], "the same text in two families counts once")
    # The other dots of "copy" stand typed in another record.
    pairing, look_again = study.Pairing(lab, Shapes()), look("copy")
    second = [lab.names.index(w) for w in next(iter(hidden["copy"].values()))]
    same(pairing.doubt(second), "copying variant")
    changed = second[:6] + phrase_word(lab, pairing, second) + second[7:]
    same((pairing.doubt(changed), pairing.longest_part(changed, pairing.is_typed)), ("", [7, 14]),
         "one other twin hides a copy from the plan's check, but the longer part of it is reported")
    here = at[next(iter(hidden["copy"]))][0]["run"]["words"]
    exact = any(here == second[i:i + len(here)] for i in range(len(second)))
    same(look_again, ["copying variant" if exact else ""])

    # Read to its full length, the longest plant is the best text and comes back almost word for word.
    best, (place, second) = read_json(folder / "once/real/best.json"), next(iter(hidden["alone"].items()))
    same((best["pin"], best["text"]["first"]["paragraph"]), place)
    words = best["text"]["second"].split()
    kept = max(sum(a == b for a, b in zip(words[i:], second)) for i in range(len(words)))
    same(kept >= 20, True, f"{kept} of {len(second)} planted words")
    tests = read_json(folder / "once/tests.json")
    same(tests["comparison"]["words_for_best"] < tests["comparison"]["words_requested"], True)
    same("comparison author has fewer words than required" in tests["B"]["open_because"], True)
    same(tests["B"]["p"], 1 / 20, "no invented pairing comes near it")

    # The plan's check for set phrases looks at the whole text. One more word hides the phrase from it.
    phrase = [lab.names.index(w) for w in next(iter(hidden["set phrase"].values()))]
    same((pairing.doubt(phrase), pairing.longest_part(phrase, pairing.is_common)), ("set phrase", [0, 14]))
    longer = [lab.names.index(second[0])] + phrase
    same((pairing.doubt(longer), pairing.longest_part(longer, pairing.is_common)), ("", [1, 15]))
    return dict(planted_words_in_best=f"{kept} of {len(second)}",
                tests={k: (tests[k]["verdict"], round(tests[k]["p"], 3)) for k in "ABCD"})


def phrase_word(lab, pairing, words):
    """Some other word to put at the seventh place of a text."""
    return [next(w for w in lab.known if w not in words and not pairing.is_typed(words[3:6] + [w]))]


def read_hidden(folder):
    """What the invented collection hides, made again from the same seed."""
    import synthetic
    return synthetic.collection(fresh(folder.parent / "again") / "collection")


@check
def saved_places_lead_back_to_the_typed_text(out):
    from corpus import Source, normalize, read_json
    folder = out / "small"
    settings = read_json(folder / "settings.json")
    source = Source(folder / "collection", settings["manifest"], settings["families"], settings["languages"])
    texts = {pin: paragraphs for pin, _, paragraphs in source.records("searched")}
    checked = 0
    items = read_json(folder / "once/real/passages.json") + read_json(folder / "once/controls/01/passages.json")
    for f in items:
        first, last = f["text"]["first"], f["text"]["last"]
        paragraphs = [normalize(p).split() for p in texts[first["pin"]]]
        words = paragraphs[first["paragraph"] - 1][first["word"] - 1:last["word"]]
        words = [w.replace("ة", "ه") for w in words if w != "و"]
        whole = [w for p in paragraphs for w in p]
        same(whole[first["record_word"] - 1], paragraphs[first["paragraph"] - 1][first["word"] - 1])
        for typed, raw in zip(f["text"]["typed"].split(), words):
            same(raw in (typed, "و" + typed), True, f"{raw} {typed}")
        same(len(words), len(f["text"]["typed"].split()))
        checked += 1
    prepared = read_json(folder / "once/prepared.json")["prayer"]
    same((prepared["agrees"], prepared["body"], prepared["separate_conjunctions"]), (True, 320, 1))
    return dict(passages=checked)


@check
def counts_do_not_depend_on_the_upper_limits(out):
    """T, the counts and the best texts again, from the exact solution of every paragraph."""
    from corpus import read_json
    folder = out / "small"
    study, run, lab = loaded(folder)
    panel, base = lab.panels["searched"], folder / "once"
    T, shapes = read_json(base / "threshold.json"), study.pairings(run)
    level, counts, lower = int(T["T"] * 2), [], []
    for i in range(len(shapes)):
        pairing = study.Pairing(lab, shapes[i])
        every = study.settle(lab, pairing, panel, range(len(panel.start)))
        counts.append(study.counted(study.passages(pairing, panel, every, level * study.HALF)))
        lower.append(study.counted(study.passages(pairing, panel, every, (level - 1) * study.HALF)))
        same(study.counted(read_json(base / f"controls/{i + 1:02d}/passages.json")), counts[-1])
        best = max((v["best"]["score"] for p, v in every.items()
                    if v["best"] and not pairing.doubt(v["best"]["words"])), default=0)
        mine = read_json(base / f"controls/{i + 1:02d}/best.json")
        same(mine["run"]["score"] if mine else 0, best, f"best text of pairing {i + 1}")
        parts = read_json(base / f"controls/{i + 1:02d}/best-parts.json")
        for name in study.PARTS:
            top = max((v["best"]["score"] for p, v in every.items() if v["best"]
                       and name in panel.records[panel.record[int(p)]][2:4]
                       and not pairing.doubt(v["best"]["words"])), default=0)
            same(parts[name], top, f"best text of {name} under pairing {i + 1}")
        reaching = sum(1 for v in every.values() if v["best"] and v["best"]["score"] >= level * study.HALF)
        same(reaching, sum(1 for v in every.values() if study.reach(v["steps"], level * study.HALF)),
             "a paragraph reaches T exactly when it has a passage")
    same(sum(counts) / len(counts), T["average_at_T"])
    same(sum(counts) / len(counts) <= 5, True)
    if level > 1:
        same(sum(lower) / len(lower) > 5, True, "half a point lower the average is above five")
    return dict(T=T["T"], average=round(T["average_at_T"], 2), lower=round(sum(lower) / len(lower), 2))


@check
def reading_a_family_is_as_if_it_had_never_been_counted(out):
    """The counts and the established words, rebuilt from the other families alone."""
    study, run, lab = loaded(out / "small")
    panel, names, real = lab.panels["searched"], lab.names, Shapes()
    texts = [[panel.text(p) for p in panel.paragraphs(f)] for f in range(len(panel.labels))]
    keys = [real.key(w) for w in names]
    pairing, compared, edge = study.Pairing(lab, real), 0, 0
    for f in range(0, len(texts), 6):
        others = [t for i, t in enumerate(texts) if i != f]
        ref = reference(names, others)
        known = [i for i, n in enumerate(ref.families) if n >= KNOWN and len(names[i]) > 2]
        table = twin_table(keys, known, lab.stems, lab.tails, sorted({w for t in texts[f] for w in t if len(names[w]) > 2}))
        twins = [table.get(i) for i in range(len(names))]
        ps = list(panel.paragraphs(f))
        got = study.settle(lab, pairing, panel, ps)
        with pairing.reading(panel, f):
            limits = bounds(texts[f], pairing.twins, lab.small, lab.ref)
        same(limits, bounds(texts[f], twins, lab.small, ref), f"limits of family {f}")
        for p, words in zip(ps, texts[f]):
            steps, best = profile(options(words, twins, lab.small), ref.s, names)
            same(got[str(p)], dict(steps=steps, best=best), f"family {f}, paragraph {p}")
            compared += 1
        edge += any(lab.ref.families[v] == KNOWN and v in set(w for t in texts[f] for w in t)
                    for w in {w for t in texts[f] for w in t} & pairing.edge for some in pairing.twins[w] for v in some)
    same(edge > 0, True, "some family holds one of the five families that establish a twin")
    return dict(paragraphs=compared, families_with_a_twin_on_the_edge=edge)


@check
def side_by_side_counts_by_hand(out):
    """Test D for the real shapes, from the spelled words and a plain double loop."""
    from corpus import read_json
    study, run, lab = loaded(out / "small")
    panel, names, real, wanted = lab.panels["searched"], lab.names, Shapes(), {}
    keys, families = [real.key(w) for w in names], lab.ref.families
    lexical = {}
    for f, label in enumerate(panel.labels):
        near, far = set(), set()
        for n in panel.of_family[f]:
            rows = [panel.text(p) for p in range(panel.records[n][4], panel.records[n][5])]
            words = [(w, (k, i), row) for k, row in enumerate(rows) for i, w in enumerate(row)]
            if len(words) < 400:
                continue
            by = {}
            for i, (w, _, _) in enumerate(words):
                if len(names[w]) > 2 and families[w] >= 6:
                    by.setdefault(keys[w], []).append(i)
            def beside(i, step):
                w, (k, j), row = words[i]
                return keys[row[j + step]] if 0 <= j + step < len(row) else None
            for some in by.values():
                for x, i in enumerate(some):
                    for j in some[x + 1:]:
                        u, w = sorted((words[i][0], words[j][0]))
                        if u == w or j - i > 300:
                            continue
                        if (u, w) not in lexical:
                            lexical[u, w] = kind(names[u], names[w]) == "lexical"
                        if not lexical[u, w]:
                            continue
                        if any(beside(i, s) is not None and beside(i, s) == beside(j, s) for s in (-1, 1)):
                            continue
                        if j - i <= 12 and words[i][1][0] == words[j][1][0]:
                            near.add((u, w))
                        if j - i >= 100:
                            far.add((u, w))
        if any(sum(len(panel.text(p)) for p in range(panel.records[n][4], panel.records[n][5])) >= 400
               for n in panel.of_family[f]):
            wanted[label] = [len(near), len(far)]
    got = {label: found["all"] for label, found in read_json(out / "small/once/real/beside.json")}
    same(got, wanted)
    return dict(near=sum(n for n, _ in wanted.values()), far=sum(n for _, n in wanted.values()))


@check
def stretches_of_the_prayer_test_by_hand(out):
    from corpus import Source, normalize, read_json
    folder = out / "small"
    study, run, lab = loaded(folder)
    settings = read_json(folder / "settings.json")
    source = Source(folder / "collection", settings["manifest"], settings["families"], settings["languages"])
    texts = {pin: [normalize(p).split() for p in paragraphs] for pin, _, paragraphs in source.records("searched")}
    got, panel = read_json(folder / "once/real/prayer.json"), lab.panels["searched"]
    index = {r[0]: n for n, r in enumerate(panel.records)}
    for item in got["others"] + [dict(pin="BB00432", first=5)]:
        pin, first, seen, wanted = item["pin"], item["first"], 0, []
        for p in texts[pin]:
            kept = [(seen + i, w.replace("ة", "ه")) for i, w in enumerate(p, 1) if w != "و"]
            seen += len(p)
            if len(kept) >= 8:
                part = [w for i, w in kept if first <= i <= first + 319]
                wanted += [part] if part else []
        same(first + 319 <= seen, True, "complete stretches only")
        mine = [[lab.names[w] for w in panel.words[a:b]]
                for a, b in study.pieces_of(panel, index[pin], first, first + 319)]
        same([len(x) for x in mine], [len(x) for x in wanted])
        same(all(w in (m, "و" + m) for x, y in zip(mine, wanted) for m, w in zip(x, y)), True)
    counts = Counter(source.label[o["pin"]] for o in got["others"])
    same(max(counts.values()) <= 20 and "BB00432" not in counts, True)
    same(got["words_read"], 319, "320 words less the one separate conjunction")
    scores = [o["score"] for o in got["others"]]
    same(got["p"], (1 + sum(s >= got["score"] for s in scores)) / (1 + len(scores)))
    same(sum(s >= got["level"] for s in scores) <= 0.01 * len(scores), True, "at most 1% reach the level")
    # The text hidden in the prayer stands at its words 201 to 216, that is words 205 to 220 of the record.
    second = read_hidden(folder)["prayer"]["second"]
    same(got["score"] > max(scores), True, "it is better than every other stretch")
    same(205 <= panel.old[got["best"]["at"] + got["best"]["start"]] <= 220, True)
    words = [lab.names[w] for w in got["best"]["words"]]
    same(len(set(words) & set(second)) >= 8, True, f"{words} {second}")
    passage = got["passage"]
    same(passage["text"]["first"]["record_word"] >= 180 and passage["text"]["last"]["record_word"] <= 230, True)
    same("words" in passage["next"] or "missing" in passage["next"], True)
    return dict(stretches=len(scores), score=got["score"] / UNIT, best_elsewhere=max(scores) / UNIT, p=round(got["p"], 3))


@check
def planted_passages_are_second_texts(out):
    """Each planted pair of texts, checked against the plan and the counts."""
    from corpus import read_json
    study, run, lab = loaded(out / "small")
    real, number = Shapes(), {w: i for i, w in enumerate(lab.names)}
    sown = [p for p in read_json(out / "small/once/calibration/planted.json") if p["built"]]
    for p in sown:
        first, second = p["first"].split(), p["second"].split()
        same((len(first), len(second)), (16, 16))
        same([real.key(w) for w in first], [real.key(w) for w in second], "the same shapes")
        for text in (first, second):
            for a, b in zip(text, text[1:]):
                same(lab.ref.pairs.get(number[a] << 20 | number[b], 0) >= 2, True, f"{a} {b} in two families")
        changed = [a != b for a, b in zip(first, second)]
        lexical = {b for a, b in zip(first, second) if a != b and kind(a, b) == "lexical"}
        same(len(lexical) >= NEED and kind(first[0], second[0]) == kind(first[-1], second[-1]) == "lexical", True)
        same("000" in "".join("01"[c] for c, w in zip(changed, first) if len(w) > 2), False, "no three stay")
        same(p["best"] >= p["score"], True, "the program finds at least the planted sum")
    return dict(built=len(sown), found=sum(p["found"] for p in sown),
                replaced=round(sum(p["replaced"] for p in sown) / max(1, len(sown)), 1))


@check
def tests_pass_with_planted_texts_and_miss_without(out):
    """Two invented collections: twenty hidden texts in one, none in the other. 99 pairings each."""
    from corpus import read_json
    plan = dict(SMALL, controls=99, pool=1000, beat=95, planted=2, planted_found=2)
    about = dict(families=300, vocabulary=2500, variants=(0,), comparison=500)
    hidden = tuple((f"text {i}", 20, 1, 12) for i in range(20))
    shown = {}
    for name, plants in (("planted", hidden), ("nothing", ())):
        folder = out / name
        world(folder, plan, seed=3, plants=plants, **about)
        drive(folder, "once")
        tests = read_json(folder / "once/tests.json")
        shown[name] = {k: f"{tests[k]['verdict']} {tests[k]['p']:.2f}" for k in "ABCD"}
        shown[name]["count"] = f"{tests['C']['count']} against {sum(tests['C']['controls']) / 99:.1f}"
        if name == "planted":
            same([tests[k]["verdict"] for k in "BC"], ["passes", "passes"], str(shown))
            same(all(all(tests[k]["conditions"].values()) for k in "BC"), True)
        else:
            same([k for k in "ABC" if tests[k]["verdict"] == "passes"], [], str(shown))
            same([k for k in "BC" if tests[k]["open_because"]], [], "both tests are decided")
    return shown


@check
def chosen_pairings_are_the_nearest(out):
    from corpus import read_json
    import math
    base = out / "small/once/maps"
    got = read_json(base / "selected.json")
    share, mean = got["real"]
    gaps = []
    for path in sorted(base.glob("figures-*.json")):
        for having, average in read_json(path):
            gaps.append(math.log(having / share) ** 2 + math.log(average / mean) ** 2)
    same([round(s["gap"], 12) for s in got["selected"]], [round(g, 12) for g in sorted(gaps)[:19]])
    # The two figures of the real shapes, counted word by word.
    study, run, lab = loaded(out / "small")
    real, names, panel = Shapes(), lab.names, lab.panels["searched"]
    keys = [real.key(w) for w in names]
    groups = {}
    for i, n in enumerate(lab.ref.families):
        if n >= 6 and len(names[i]) > 2:
            groups.setdefault(keys[i], []).append(i)
    having = total = 0
    for w in panel.words:
        if len(names[w]) > 2:
            n = sum(kind(names[w], names[v]) == "lexical" for v in groups.get(keys[w], ()) if v != w)
            having += n > 0
            total += n
    same((having, round(total / having, 9)), (share, round(mean, 9)))
    return dict(share=round(share / len(panel.words), 3), average=round(mean, 2), inside=got["inside"])


@check
def the_packet_hides_its_sources_and_can_be_judged(out):
    from corpus import read_json
    import packet
    base = out / "small/once"
    sets = read_json(base / "packet/key/sets.json")
    items = read_json(base / "packet/key/items.json")
    kinds = Counter(s["kind"] for s in sets)
    same(kinds["genuine"], 8)
    same(kinds["invented"], 8)
    same(set(items["1"]) & set(items["2"]), set(), "the readers have different IDs")
    same([items["1"][i] for i in items["1"]] != [items["2"][i] for i in items["2"]], True, "and different orders")
    by = {s["name"]: s for s in sets}
    for s in sets:
        own = s["orders"][0]["text"]
        for o in s["orders"][1:]:
            same(sorted(o["text"].split()), sorted(own.split()), "the same words, conjunctions included")
            same(o["places"][0], 0)
            same(o["places"][-1], len(s["words"]) - 1)
            same(o["text"] != own, True)
        same(s["readable"], len(s["orders"]) == 3)
        same(s["readable"] or len(s["words"]) < 7 or len(set(s["words"])) < 5, True, "seven words suffice")
        if s["whole_run"]:
            same(s["next"], {}, "a run chosen on its full length has no continuation to test")
        if s.get("next_best"):
            same(s["next_best"]["gap"] >= 0, True)
    rows = {r: packet.read_sheet(base / f"packet/reader-{r}.tsv", packet.FIRST) for r in "12"}
    for reader in "12":
        for name, r in rows[reader].items():
            s, k = items[reader][name]
            same(r["text"], by[s]["orders"][k]["text"])
        text = (base / f"packet/reader-{reader}.tsv").read_text(encoding="utf-8")
        same(any(w in text for w in ("BB0", "BH0", "real", "genuine", "invented")), False)

    # Invented readers. They like the own order of genuine prose and of the first real passage.
    folder = fresh(out / "sheets")
    liked = {s["name"] for s in sets if s["kind"] == "genuine"} | {next(s["name"] for s in sets if s["kind"] == "real")}
    def fill(path, columns, rows):
        path.write_text(packet.sheet(columns, rows), encoding="utf-8")
        return path
    def first(reader):
        out = []
        for name, r in rows[reader].items():
            s, k = items[reader][name]
            out.append([name, r["text"], f"meaning of {s}", "", "no", (4 if not k else 1) if s in liked else 2])
        return fill(folder / f"first-{reader}.tsv", packet.FIRST, out)
    if (base / "packet/judged").exists():
        shutil.rmtree(base / "packet/judged")
        shutil.rmtree(base / "packet/next", ignore_errors=True)
    one, two = first("1"), first("2")
    asked = packet.judge(base, one, two)
    same(asked["third"], len(sets), "the third reader sees every set")
    same((base / "packet/next").exists(), False, "no continuation is written before the ratings are in")
    third = packet.read_sheet(base / "packet/judged/third.tsv", packet.THIRD)
    other = packet.read_sheet(base / "packet/judged/next-best.tsv", packet.OTHER)
    third = fill(folder / "third.tsv", packet.THIRD, [[i, r["translation 1"], r["translation 2"], "yes"] for i, r in third.items()])
    other = fill(folder / "other.tsv", packet.OTHER, [
        [i, r["text"], r["translation 1"], r["translation 2"], "no"] for i, r in other.items()])
    got = packet.judge(base, one, two, third, other)
    for name, r in got.items():
        same(r["reads"], name in liked and by[name]["readable"], name)
    key = read_json(base / "packet/next/key.json")
    asked = {k["set"] for k in key["items"]["1"].values()}
    wanted = {n for n in liked if by[n]["readable"]}
    same(asked | set(key["missing"]), wanted)
    changed = folder / "first-1-changed.tsv"
    changed.write_text(one.read_text(encoding="utf-8").replace("\t4\n", "\t3\n", 1), encoding="utf-8")
    refuses(lambda: packet.judge(base, changed, two, third, other), "another version")

    def last(reader, wrong):
        sheet = packet.read_sheet(base / f"packet/next/reader-{reader}.tsv", packet.NEXT)
        out = []
        for name, r in sheet.items():
            k = key["items"][reader][name]
            same(r["ABC"[k["options"].index(k["set"])]], by[k["set"]]["next"]["text"])
            out.append([name, r["text"], r["A"], r["B"], r["C"], "none" if k["set"] == wrong else k["right"], "yes", "joined"])
        return fill(folder / f"next-{reader}.tsv", packet.NEXT, out)
    wrong = min(s for s in asked if by[s]["kind"] == "genuine")
    end = packet.verdict(base, last("1", None), last("2", wrong), 6)
    same(end["sets"][wrong]["goes_on"], False, "both readers must choose it")
    same(end["readers_recognize_genuine_prose"], sum(by[n]["kind"] == "genuine" for n in wanted) >= 6)
    same(set(end["candidates"]) <= {n for n in liked if by[n]["kind"] == "real"}, True)
    return dict(sets=dict(kinds), missing=len(key["missing"]), too_short=sum(not s["readable"] for s in sets))


@check
def a_folder_belongs_to_one_version(out):
    folder = out / "small"
    settings = json.loads((folder / "settings.json").read_text())
    (folder / "settings.json").write_text(json.dumps(dict(settings, orders=301)))
    try:
        refuses(lambda: drive(folder, "once", "run"), "another version")
    finally:
        (folder / "settings.json").write_text(json.dumps(settings))
    same("finished run" in drive(folder, "once", "run"), True)


@check
def settings_cannot_touch_the_pinned_collection(out):
    import study
    from corpus import ROOT as research
    folder = fresh(out / "wrong")
    (folder / "settings.json").write_text(json.dumps(dict(
        pool=10, manifest=str(research / "partial-inventory/snapshot.json"),
        families=str(research / "text-families/components.csv"),
        languages=str(research / "partial-inventory/coverage.csv"))))
    with quiet():
        refuses(lambda: study.main(["prepare", "--collection", str(folder), "--out", str(folder / "run"),
                                    "--settings", str(folder / "settings.json")]), "Settings are for invented")


@check
def very_long_second_texts_do_not_break_the_run(out):
    """With few words almost every join is familiar, and a text can run through a whole paragraph."""
    from corpus import read_json
    folder = out / "long"
    world(folder, dict(SMALL, controls=19, pool=100), seed=4, families=150, vocabulary=130, plants=(),
          variants=(2, 3, 4), average=900)
    drive(folder, "once")
    base = folder / "once"
    T, best = read_json(base / "threshold.json")["T"], read_json(base / "real/best.json")
    genuine_ = read_json(base / "calibration.json")["genuine"]["24"]
    tests = read_json(base / "tests.json")
    same(best["run"]["score"] / UNIT > 20, True, "long texts are found")
    if genuine_["share"] < 0.8:
        same({tests[k]["verdict"] for k in "ABC"}, {"inconclusive"}, "a limit out of reach leaves the tests open")
    return dict(T=T, words_in_best=len(best["run"]["words"]), genuine_24=round(genuine_["share"], 2),
                verdicts="".join(tests[k]["verdict"][0] for k in "ABCD"))


@check
def records_are_read_as_in_the_shared_loader(out):
    """The same records, labels and paragraphs as inclusion.readings, the reserve apart."""
    from corpus import Source, read_json
    folder = out / "readable"
    world(folder, seed=2, families=200, broken=False)
    settings = read_json(folder / "settings.json")
    source = Source(folder / "collection", settings["manifest"], settings["families"], settings["languages"])
    import inclusion
    kept, inclusion.GROUPS = inclusion.GROUPS, {pin: dict(main=label) for pin, label in source.label.items()}
    try:
        shared = [(pin, label, [t for _, t in rows]) for pin, label, rows in inclusion.readings(folder / "collection")]
    finally:
        inclusion.GROUPS = kept
    mine = list(source.records("searched"))
    same(mine, [r for r in shared if source.part(r[1]) == "searched"])
    same(len(list(source.records("reserve"))) + len(mine), len(shared))
    # The parts by their definition.
    for pin, label, _ in shared:
        third = int(sha256(("opus-second/" + label).encode("utf-8")).hexdigest(), 16) % 3
        same(source.part(label), "searched" if third in (0, 1) or label == "BB00432" else "reserve")
    return dict(records=len(shared), searched=len(mine))


@check
def the_reserve_opens_only_on_request(out):
    """An invented collection whose reserve can be read. Its words must appear nowhere before."""
    from corpus import read_json, read_lines
    import study
    import synthetic
    folder = out / "readable"
    drive(folder, "once")
    base = folder / "once"
    same(synthetic.FORBIDDEN in read_lines(base / "text/names.txt"), False, "the reserve is not in the vocabulary")
    same((base / "reserve").exists() or (base / "panels/reserve").exists(), False)
    before = results(base)
    refuses(lambda: drive(folder, "once", "reserve", "--open-reserve", "yes"), "The reserve stays closed")
    said = drive(folder, "once", "reserve", "--open-reserve", study.OPEN, "--tests", "D")
    same(sorted(p.name for p in (base / "reserve").rglob("*") if p.is_file() and p.parent.name != "controls"
                and p.name != "beside.json"), ["opened.json", "result.json"], "test D saves no words")
    same(set(read_json(base / "reserve/result.json")["D"]), {"ratio", "p"})
    refuses(lambda: drive(folder, "once", "reserve", "--open-reserve", study.OPEN, "--tests", "BC"), "scored once")
    after = results(base)
    same({n for n in before if before[n] != after.get(n)}, set(), "opening the reserve changes nothing else")

    # A candidate opens it for tests B and C instead, in another folder.
    drive(folder, "candidate")
    said = drive(folder, "candidate", "reserve", "--open-reserve", study.OPEN, "--tests", "BC", "--level", "0.05")
    got = read_json(folder / "candidate/reserve/result.json")
    same(sorted(got), ["B", "C"])
    same((folder / "candidate/reserve/packet/reader-1.tsv").exists(), True)
    same((folder / "candidate/reserve/real/beside.json").exists(), False, "D is not looked at")
    same("THE RESERVE IS OPENED" in said, True)
    return {k: round(v["p"], 3) for k, v in got.items()}


# ---------------------------------------------------------------- run

def timing(out, words, minutes):
    """The real pipeline on about `words` invented words of the searched part, in resumable slices.

    Four invented pairings and 200 shuffles stand for the 99 and 5,000 of the plan. Call it again to
    go on. The log of the run shows the time of every piece of work.
    """
    import study
    folder = out / f"timing-{words}"
    if not (folder / "settings.json").exists():
        begun = time.perf_counter()
        world(folder, dict(pool=200, controls=4), seed=5, families=int(words / 510 * 1.5), average=430,
              vocabulary=min(200_000, max(2000, words // 20)), comparison=int(words / 700), plants=(), short=0.0)
        print(f"invented collection written in {time.perf_counter() - begun:.0f} s", flush=True)
    version = sha256(b"".join((study.HERE / f"{n}.py").read_bytes() for n in ("rule", "corpus", "study", "packet")))
    current = folder / f"run-{version.hexdigest()[:8]}"
    study.main(["run", "--collection", str(folder / "collection"), "--out", str(current),
                "--settings", str(folder / "settings.json"), "--minutes", str(minutes)])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", default="", help="run only checks whose name contains this")
    parser.add_argument("--out", type=Path, default=ROOT / ".work/check")
    parser.add_argument("--timing", type=int, help="a timing trial on this many invented words")
    parser.add_argument("--minutes", type=float, default=8, help="with --timing: the length of one slice")
    parser.add_argument("--clean", action="store_true", help="remove every folder that this program made")
    args = parser.parse_args()
    print(f"Python {sys.version.split()[0]}")
    if args.clean:
        for folder in sorted(args.out.iterdir()) if args.out.exists() else []:
            if (folder / "made-by-check.txt").exists():
                shutil.rmtree(folder)
                print(f"removed {folder}")
        return 0
    if args.timing:
        timing(args.out, args.timing, args.minutes)
        return 0
    failed = 0
    for function in CHECKS:
        name = function.__name__.replace("_", " ")
        if args.only.replace("_", " ") not in name:
            continue
        begun = time.perf_counter()
        try:
            note = function(args.out) if function.__code__.co_argcount else function()
            print(f"ok      {name}  ({time.perf_counter() - begun:.1f} s)" + (f"  {note}" if note else ""), flush=True)
        except (Exception, SystemExit):
            failed += 1
            print(f"FAILED  {name}", flush=True)
            traceback.print_exc()
    print("all checks passed" if not failed else f"{failed} checks failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

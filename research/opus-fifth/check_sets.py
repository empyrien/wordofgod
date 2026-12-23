"""Checks of test 3 and of the planted checks, on invented text."""
from collections import Counter
from fractions import Fraction
from itertools import combinations

from check_base import ONE, SAID, YANI, near, new, runs, same, shared_of, study, test, true
import fifth_invented as I
import fifth_plant as P
import fifth_runs as R
import fifth_sets as T3
import fifth_stats as S
import fifth_tests as T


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

    def plain(length, mark, wanted=99, triplets=False):
        s = study(I.record("BH00001", I.page(length, {mark: YANI} if mark is not None else {}, draw)))
        return T3.plain_windows(s, {("BH", "Ara"): wanted}, triplets)

    same("raster", plain(1000, None)[0][0], list(range(0, 761, 80)))
    same("mark inside or up to 400 words before", plain(1040, 400)[0][0], [0, 80, 160])
    same("mark 401 words before", plain(1040, 399)[0][0], [0, 80, 800])
    found, missing, offered = plain(1000, None, 4)
    same("as many as asked for", (len(found[0]), missing, offered), (4, {("BH", "Ara"): 0}, {("BH", "Ara"): 10}))
    by_hash = sorted(range(0, 761, 80), key=lambda x: S.digest("plain", "BH00001", x + 1))
    same("chosen by hash", found[0], sorted(by_hash[:4]))
    same("a shortage is reported", plain(500, None, 9)[1], {("BH", "Ara"): 5})
    # The other control: three at a time, 80 words apart, like the windows of one explanation word
    long = plain(4000, None, 3, True)[0][0]
    first = min(range(0, 3761, 80), key=lambda x: S.digest("plain", "BH00001", x + 1))
    same("three together", long, [first, first + 80, first + 160])
    same("never beside an explanation word", plain(1040, 400, 9, True)[0][0], [0, 80, 160])
    same("as many as asked for, three at a time", len(plain(4000, None, 11, True)[0][0]), 11)
    # Quotas are kept apart by author and language
    s = study(*[I.record(pin, I.page(600, {}, draw), language=lang)
                for pin, lang in (("BH00001", "Ara"), ("BH00002", "Per"), ("BB00001", "Ara"), ("BH00003", "Ara"))])
    found, missing, _ = T3.plain_windows(s, {("BH", "Per"): 3, ("BB", "Ara"): 7})
    same("author and language", (sorted(found), missing), ([0, 2], {("BH", "Per"): 0, ("BB", "Ara"): 2}))


NONE = {"explained": {}, "plain": {}}


@test
def choosing():
    """Rarest first, six words apart in both windows, words that stand once, five to eight of them."""
    s = study(I.record("BH00001", new(12) + I.FILLER))
    shared, w = shared_of(s, found=NONE), {x: i for i, x in enumerate(s.cuts)}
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
        page = I.page(300, {}, S.Draw("list"))
        for k in range(3):
            page[20 + 2 * k * step] = new(12)[k]
            page[21 + 2 * k * step] = "و"
        page[21 + 4 * step] = I.FILLER[1]
        t = study(I.record("BH00001", page))
        x = shared_of(t, found=NONE)
        at = {v: i for i, v in enumerate(t.cuts)}
        rows = [(at[new(12)[k]], 20 + 2 * k * step, 900 + 50 * k) for k in range(3)]
        same("list with steps of {}".format(step), x.is_list(rows), wanted)
        same("in the other window", x.is_list([(c_, j, i) for c_, i, j in rows]), wanted)
        same("two are no list", x.is_list(rows[:2]), False)
    joined = [new(12)[0], "و" + new(12)[1], "و" + new(12)[2]]
    t = study(I.record("BH00001", I.page(9, {}, S.Draw("a")) + joined + new(12) * 2))
    at = {v: i for i, v in enumerate(t.cuts)}
    same("a joined و", shared_of(t, found=NONE).is_list([(at[new(12)[k]], 9 + k, 900 + 50 * k) for k in range(3)]), True)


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
            shared = shared_of(s, found=NONE)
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
    rows = []                                            # (quality, lot, record, record, words, a list?)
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
        is_list = any(all(s.cut[side[c] + 2 * k] in names and side.get(s.cut[side[c] + 2 * k]) == side[c] + 2 * k
                          for k in range(3) if side[c] + 2 * k < len(s.cut))
                      and all(t.names[t.form[side[c] + 2 * k + 1]] == "و" for k in range(2)) for side in sides for c in names)
        numbers_ = sorted(len(works[c]) for c in kept)
        pins = sorted(((t.pins[a], sa - t.start[a] + 1), (t.pins[b], sb - t.start[b] + 1)))
        rows.append(((-len(kept), sum(numbers_), numbers_, sorted(s.cuts[c] for c in kept)),
                     S.digest("windows", *(x for y in pins for x in y)), a, b, [(c, sides[0][c], sides[1][c]) for c in kept], is_list))
    # For each pair of records from the best down: what is a list is set aside with all that shares three words with it.
    best, aside = {}, []
    for a, b in sorted({row[2:4] for row in rows}):
        out = []
        for quality, lot, _, _, words, is_list in sorted(row for row in rows if row[2:4] == (a, b)):
            names = {c for c, _, _ in words}
            if any(len(names & other) > 2 for other in out):
                continue
            if is_list:
                out.append(names)
                aside.append((quality, "", None, None, words))
                continue
            name = tuple(sorted((t.work[a], t.work[b])))
            if name not in best or (quality, lot) < best[name][:2]:
                best[name] = (quality, lot, a, b, words)
            break
    kept, seen = [], []
    for quality, lot, a, b, words in sorted(list(best.values()) + aside, key=lambda x: x[:2]):
        names = {c for c, _, _ in words}
        if all(len(names & other) < 3 for other in seen):
            seen.append(names)
            if a is not None:
                kept.append((a, b, sorted(words)))
    return kept, len(aside)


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
        batch = T3.BATCH
        for kind in T3.KINDS:
            fast, before, tally = shared.sets(kind)
            slow, aside = slow_sets(s, r, shared.windows, kind)
            same("slow and fast, {}".format(kind), [(x["a"], x["b"], sorted(x["words"])) for x in fast], slow)
            same("sets set aside", sum(bool(x.get("aside")) for x in before), aside)
            try:                                         # partners one at a time give the same as all at once
                T3.BATCH = 1
                same("in small batches", [x["words"] for x in shared.sets(kind)[0]], [x["words"] for x in fast])
            finally:
                T3.BATCH = batch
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
    found = shared_of(s).sets("explained")[0]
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
    s = study(I.record("BH00001", pages[0]), I.record("BH00002", pages[1]), I.glossary(w + near_))
    shared = shared_of(s)
    # The neighbours are rare too, so some of them may be chosen. The set is given here, to know its words.
    at = {x: i for i, x in enumerate(s.cuts)}
    set_ = {"a": 0, "b": 1, "start_a": 61, "start_b": 761, "words": [
        (at[w[k]], 80 + 35 * k, 780 + 35 * [2, 0, 1, 3, 4, 5].index(k)) for k in order]}
    one, two = (T3.pieces(shared, set_, side) for side in (1, 2))
    same("lengths", [p["a"][1] - p["a"][0] + 1 for p in one], [3, 6, 1, 1, 1, 1])
    same("the same pieces in the order of the other window", [p["words"] for p in two],
         [one[k]["words"] for k in (2, 0, 1, 3, 4, 5)])
    same("the same words in both texts", [[s.key[i] for i in range(p["a"][0], p["a"][1] + 1)] for p in one],
         [[s.key[i] for i in range(p["b"][0], p["b"][1] + 1)] for p in one])
    same("all telling words, neighbours included", [s.cuts[c] for c in T3.telling_words(shared, set_, one)],
         [near_[0], w[0], near_[1]] + near_[2:4] + [w[1]] + near_[4:7] + w[2:])
    # Two chosen words in one shared run of six, with a و between them that is not counted
    for page in pages:
        page[300:307] = [w[0], near_[8], near_[9], "و", near_[10], near_[11], w[1]]
        for k in range(2, 6):
            page[320 + 20 * k] = w[k]
    s = study(I.record("BH00001", pages[0]), I.record("BH00002", pages[1]), I.glossary(w + near_))
    at = {x: i for i, x in enumerate(s.cuts)}
    set_ = {"a": 0, "b": 1, "start_a": 250, "start_b": 950, "words": [(at[w[0]], 300, 1000), (at[w[1]], 306, 1006)]
            + [(at[w[k]], 320 + 20 * k, 1020 + 20 * k) for k in range(2, 6)]}
    same("one piece", [(p["a"], len(p["words"])) for p in T3.pieces(shared_of(s, found={"explained": {0: [250], 1: [950]}, "plain": {}}),
                                                                  set_)][0], ([300, 306], 2))


@test
def order_of_the_rest():
    """The longest common row of words, against a slow count, and what it says about a reworded copy."""
    draw = S.Draw("common order")
    for _ in range(60):
        a, b = ([draw.below(9) for _ in range(draw.below(30))] for _ in range(2))
        table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                table[i + 1][j + 1] = table[i][j] + 1 if x == y else max(table[i][j + 1], table[i + 1][j])
        same("longest common row", T3.longest_common(a, b), table[-1][-1])
    w = new(6)
    page = I.page(700, {60: YANI, **{80 + 30 * i: x for i, x in enumerate(w)}}, draw)
    copy = [x if x in w or x == YANI or i % 3 else I.FILLER[draw.below(1000)] for i, x in enumerate(page)]
    other = I.page(700, {60: YANI, **{80 + 30 * i: x for i, x in enumerate(w)}}, draw)
    s = study(I.record("BH00001", page), I.record("BH00002", copy), I.record("BH00003", other), I.glossary(w))
    at = {x: i for i, x in enumerate(s.cuts)}
    shared = shared_of(s)
    share = [shared.common_order({"a": 0, "b": k, "words": [(at[x], 80 + 30 * i, 700 * k + 80 + 30 * i) for i, x in enumerate(w)]})
             for k in (1, 2)]
    true("two thirds of a reworded copy, hardly anything of another text: {}".format([S.show(x) for x in share]),
         share[0] > 6 * ONE // 10 and share[1] < ONE // 5)


@test
def verdict_on_sets():
    good = {"explained": {"in step": 40, "mirrored": 39, "sets": 100}, "plain": {"sets": 200}, "ratio": 2 * ONE,
            "p": ONE // 100, "high": 2 * ONE, "without busiest": {"most sets": {"same direction": True}}}
    for change, enough, agreed, wanted in (
            ({}, True, {}, "support"), ({}, True, {"a check": True}, "support"), ({}, True, {"a check": False}, "inconclusive"),
            ({}, False, {}, "inconclusive"), ({"p": ONE // 100 + 1}, True, {}, "inconclusive"),
            ({"p": 1}, True, {}, "support"),             # the smallest p there is
            ({"ratio": 2 * ONE - 1}, True, {}, "inconclusive"), ({"high": 2 * ONE - 1}, True, {}, "against"),
            ({"ratio": None, "high": None}, True, {}, "inconclusive"),
            ({"explained": {"in step": 39, "mirrored": 0, "sets": 100}}, True, {}, "inconclusive"),
            ({"explained": {"in step": 40, "mirrored": 40, "sets": 100}}, True, {}, "inconclusive"),
            ({"plain": {"sets": 199}}, True, {}, "inconclusive"),
            ({"without busiest": {"most sets": {"same direction": False}}}, True, {}, "inconclusive")):
        same(change or agreed, T3.decide_sets({**good, **change}, enough, agreed)[0], wanted)
    five = [(c, 0, 0) for c in range(5)]
    # Work 0 has most sets in step. Without it and the next two the direction changes.
    rows = [{"kind": "explained", "status": "in step", "works": (0, 10 + k), "words": five} for k in range(9)] + \
           [{"kind": "explained", "status": "neither", "works": (30 + k, 50 + k), "words": five} for k in range(9)] + \
           [{"kind": "plain", "status": "in step" if k < 3 else "neither", "works": (70 + k, 90 + k), "words": five} for k in range(20)]
    result = T3.compare(rows, {"explained": [], "plain": []}, 99)
    same("shares", (result["ratio"], result["without busiest"]["most sets"]["works"],
                    result["without busiest"]["most sets"]["same direction"]), (S.ratio(9, 18, 3, 20), [0, 10, 11], False))
    same("nothing found", T3.decide_sets(T3.compare([], {"explained": [], "plain": []}, 9), True, {})[0], "inconclusive")
    rows = [{"kind": k, "status": "neither", "works": (i, 10 + i), "words": five} for i, k in enumerate(T3.KINDS)]
    result = T3.compare(rows, {"explained": [], "plain": []}, 99)
    same("no set in step gives no ratio", (result["ratio"], result["low"], result["high"]), (None, 0, S.HUGE))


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
        result = P.plant_order(None, None, shares=(0, 15, 100), trials=40)
        found = result["found"]
        true("0 in 100: {}".format(found), found["0"] <= 2)
        same("100 in 100", found["100"], 40)
        true("the habit that arrives is the one planted", abs(result["mean habit"]["15"] - 15 * ONE // 100) < ONE // 50)
        P.order_material = lambda study_, rows: material[:149]
        same("fewer than 150 works can never be support", P.plant_order(None, None, (100,), 3)["found"], {"100": 0})
        for n, wanted in ((79, False), (80, True)):
            real_decision, left = T.decide_order, [n]

            def decide(result, p, enough):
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
def whole_works():
    """Pairs of one place share words, so their real spread is larger than that of pairs turned one by one."""
    draw = S.Draw("whole works")
    material = []
    for k in range(200):
        sides = []
        for _ in range(2):                               # three words return once each, in any order: three pairs
            places_ = []
            for _ in range(2):
                spots = [draw.random() for _ in range(3)]
                places_.append([ONE * (spots[i] < spots[j]) for i in range(3) for j in range(i + 1, 3)])
            sides.append(places_)
        material.append((k, "BB" if k % 2 else "BH", sides[0], sides[1]))

    def spread(whole):
        values = [(v["explained"] - v["plain"]) / ONE for t in range(40) for v in P.order_trial(material, 0, t, whole)]
        return sum(x * x for x in values) / len(values)

    one, two = spread(False), spread(True)
    true("whole works {:.4f}, pairs {:.4f}".format(two, one), two > 1.1 * one)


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
    changed = 0
    for n in range(20):
        dealt = lines.deal(S.Draw("dealt", n))
        same("the numbers of each author stay", Counter((lines.authors[w], k) for (w, _), k in dealt.items()), before)
        same("a work never has one kind twice", len({(w, k) for (w, _), k in dealt.items()}), len(dealt))
        changed += dealt != {u: u[1] for u in lines.units}
    true("and the kinds do change", changed == 20)
    usable = [x for x in rows if not x["reason"]]
    for row, x in zip(lines.rows, usable):
        same("nothing planted", lines.planted(row, 0, S.Draw("x")), row["scores"])
        full = lines.planted(row, 1, S.Draw("x"))
        true("words of the next line raise the score", full[0] > row["scores"][0] and full[1] > row["scores"][1])
        before_ = range(x["source_first"] - T.LINE, x["source_first"])
        back = dict(row, line=sorted(row["previous"]), typed={s.cut[i]: s.key[i] for i in before_})
        true("words of the previous line lower it", lines.planted(back, 1, S.Draw("x"))[0] < row["scores"][0])
        # A planted word that lands beside its neighbour of the source line is quoted, and is blanked like one.
        c = row["line"][0]
        i = next(i for i in range(x["source_last"] + 1, x["source_last"] + T.LINE) if s.cut[i] == c)
        cuts, keys = list(row["cuts"]), list(row["keys"])
        spot = row["inner"][0] + 70
        cuts[spot], keys[spot], cuts[spot + 1], keys[spot + 1] = s.cut[i], s.key[i], s.cut[i + 1], s.key[i + 1]
        stands = [T.standing(cuts, keys, row["inner"], pairs, {c})[0] for pairs in (row["pairs"], (set(), set(), set()))]
        same("blanked when quoted", stands, [row["found"] & {c}, {c}])
        # Two ways of planting ten in 100, if half of the line already stands there: ten more, or a tenth of the rest.
        half = dict(row, found=set(row["line"][:2]) | row["found"], cuts=list(row["cuts"]), keys=list(row["keys"]))
        for i, c in zip((40, 90), row["line"][:2]):
            half["cuts"][row["inner"][0] + i], half["keys"][row["inner"][0] + i] = c, row["typed"][c]
        half["scores"] = lines.scores(half, half["found"])
        share = ONE * len([c for c in half["line"] if c not in half["found"]]) // len(half["line"]) // 10
        for way, wanted in (("added", ONE // 10), ("tried", share)):
            tally = Counter()
            gain = sum(lines.planted(half, .1, S.Draw("gain", n), way, tally)[0] - half["scores"][0] for n in range(400)) // 400
            true("{}: {} for {}".format(way, S.show(gain), S.show(wanted)), abs(gain - wanted) < ONE // 25)
            true("what was set and what stands is counted", tally["set"] >= tally["stand afterwards"] > 0)
    row = lines.rows[0]
    # A later word can take the spot of an earlier one. The loss is counted.
    small, tally = dict(row, inner=(row["inner"][0], row["inner"][0])), Counter()
    lines.planted(small, 1, S.Draw("crowded"), "added", tally)
    n = len([c for c in row["line"] if c not in row["found"]])
    same("{} words on one spot".format(n), (tally["set"], tally["stand afterwards"], tally["overwritten"], tally["blanked as quoted"]), (n, 1, n - 1, 0))
    # A word that lands beside its neighbour of the line is blanked. That loss is counted apart.
    x, c = usable[0], row["line"][0]
    i = next(i for i in range(x["source_last"] + 1, x["source_last"] + T.LINE) if s.cut[i] == c)
    beside, tally = dict(row, cuts=list(row["cuts"]), keys=list(row["keys"]), line=[c], inner=(row["inner"][0], row["inner"][0])), Counter()
    beside["cuts"][row["inner"][0] + 1], beside["keys"][row["inner"][0] + 1] = s.cut[i + 1], s.key[i + 1]
    lines.planted(beside, 1, S.Draw("beside"), "added", tally)
    same("blanked", (tally["set"], tally["stand afterwards"], tally["blanked as quoted"]), (1, 0, 1))
    trial = {v["work"]: v for v in lines.trial(100, 1)[0]}
    dealt = lines.deal(S.Draw("plant", "lines", "added", 100, 1))
    for (w, old), kind in dealt.items():
        true("cited texts are not touched", kind == "explained"
             or trial[w]["cited"] == T.mean([lines.rows[i]["scores"][0] for i in lines.units[w, old]]))
    none = P.plant_lines(s, reading, rows, words, (100,), 3)
    same("fewer than 60 works can never be support", [none[way]["found"] for way in P.READ_WAYS], [{"100": 0}] * 2)
    least = T.LEAST_EXPLAINED
    try:
        T.LEAST_EXPLAINED = 10
        result = P.plant_lines(s, reading, rows, words, (0, 100), 20)
        for way in P.READ_WAYS:
            found = result[way]["found"]
            true("sees all of it and nothing in nothing: {}".format(found), found["100"] >= 18 and found["0"] <= 1)
            true("the words arrive: {}".format(result[way]["of every line word"]["100"]),
                 result[way]["of every line word"]["100"]["stand afterwards"] > ONE // 2)
        same("both ways are needed", result["passed"], False)   # nothing was planted at 10 in 100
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
    same("every sentence has a result", sum(summary["results"].values()), 20)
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
        words = {s.cut[i] for i in row["places"]}
        true("its words still stand elsewhere", [i for i, c in enumerate(s.cut) if c in words and not row["start"] <= i < row["start"] + P.WORDS])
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


@test
def random_sets():
    """Sets in random order meet the plan's conditions only by set size, and the check shows it."""
    def rows(n, size, kind):
        return [{"kind": kind, "words": [(c, 0, 0) for c in range(size)]} for _ in range(n)]
    same("few sets never reach forty in step", P.chance_sets(rows(500, 5, "explained") + rows(500, 5, "plain"), 50)["conditions met"], 0)
    met = P.chance_sets(rows(6000, 5, "explained") + rows(6000, 6, "plain"), 50)
    true("five words against six: {}".format(met), met["conditions met"] > 10)      # which is why sizes are compared apart


# Look-up

@test
def looking_up():
    """Four of the words within 40 words of one record, the longest and tightest stretch first."""
    w = new(6)

    def best(s, spots, order):
        out = None
        for x in T3.stretches(s.t, spots, order):
            out = T3.better(out, x)
        return out

    for step, wanted in ((13, 40), (14, None)):          # four words over 40 words, or over 43
        s = study(I.record("BH00001", I.page(100, {5 + step * i: w[i] for i in range(4)}, S.Draw("look", step))))
        at = [s.cuts.index(x) for x in w[:4]]
        found = best(s, {c: [i for i, x in enumerate(s.cut) if x == c] for c in at}, at)
        same("steps of {}".format(step), found and found["last"] - found["first"] + 1, wanted)
    draw = S.Draw("look")
    s = study(I.record("BH00001", I.page(98, {}, draw) + w[:2]), I.record("BH00002", w[2:4] + I.page(98, {}, draw)),
              I.record("BH00003", I.page(200, {10: w[3], 20: w[1], 30: w[2], 40: w[0], 100: w[0], 105: w[1], 110: w[1],
                                               115: w[2], 120: w[3], 125: w[4]}, draw)))
    at = [s.cuts.index(x) for x in w[:5]]
    spots = {c: [i for i, x in enumerate(s.cut) if x == c] for c in at}
    found = best(s, spots, at)
    same("not across two records, most words first", (found["first"], found["last"], found["words"], found["agrees"]), (300, 325, 5, True))
    same("each word once, at its first place", found["places"], [300, 305, 315, 320, 325])
    same("every stretch is offered", [x["agrees"] for x in T3.stretches(s.t, spots, at)][0], False)
    spots = {c: [i for i in places if i < 250] for c, places in spots.items()}
    found = best(s, spots, at)
    same("another order is told", (found["words"], found["agrees"]), (4, False))
    same("three words are not enough", best(s, {c: spots[c] for c in at[:3]}, at), None)
    # Against a slow count on random places
    for _ in range(40):
        spots = {c: sorted({draw.below(400) for _ in range(draw.below(9))}) for c in at}
        slow = None
        for first in range(400):
            r = s.t.record(first)
            for last in range(first, min(first + 40, s.t.start[r + 1])):
                held = [c for c in at if any(first <= i <= last for i in spots[c])]
                if len(held) >= 4 and any(first in x for x in spots.values()) and any(last in x for x in spots.values()):
                    name = (-len(held), last - first, first)
                    slow = min(slow, name) if slow else name
        found = best(s, spots, at)
        same("slow and fast", found and (-found["words"], found["last"] - found["first"], found["first"]), slow)

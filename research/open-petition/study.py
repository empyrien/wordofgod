#!/usr/bin/env python3
"""Is a petition still waiting for its request when a second by-phrase is added?

The reasons and the fixed choices are in plan.md.

    python3 -B study.py RAW OUT              open part, splits 0-2
    python3 -B study.py RAW OUT --reserved   later test, splits 3-4
"""

import csv
import hashlib
import json
import os
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict, namedtuple

PANELS = ("BB", "BH", "AB")
OPEN, RESERVED = frozenset("012"), frozenset("34")
SET_ASIDE = frozenset("BB00005 BB00032 BB00038 BB00063 BH00018 BH00132".split())

GROUND = 8        # the verb's own by-phrase starts within this many words
FAR = 64          # the join comes within this many words of the verb
AHEAD = 64        # the request clause starts within this many words of the join
STRETCH = 200     # words kept after a paragraph's last asking verb
SAME_WORDS = 30   # passages opening with the same words count once
BINS = ((1, 8), (9, 16), (17, 32), (33, 64))
MIDDLES = (5, 12, 24, 48)   # one sampling point per band for "no join yet"
MARGIN, MIN_JOINS, MIN_WORKS = 0.15, 30, 10
RESAMPLES, SHUFFLES = 1000, 200
CASES_PER_CELL, SHOWN, REQUEST_SHOWN, APART = 4, 10, 8, 8
SEED = "second by-phrase"

FORMS = ("carried", "repeated", "repeated without by-phrase", "no join yet", "parallel only")
COMPARISONS = (("carried", "repeated"), ("carried", "parallel only"),
               ("carried", "no join yet"), ("repeated", "no join yet"))
KINDS = (("V", "asking verbs"), ("B", "added by-phrases"), ("Q", "request clauses"))

# kind: V asking verb, B added by-phrase, Q request clause. at: word position in the paragraph.
Seg = namedtuple("Seg", "kind length shape loose at")
Unit = namedtuple("Unit", "form gap before after opening join room alike contested")


# ---------------------------------------------------------------- written forms

ALEF, BEH, TEH, KAF, LAM = "ا", "ب", "ت", "ك", "ل"
WAW, HEH, YEH, HAMZA = "و", "ه", "ي", "ء"

LOOKALIKES = str.maketrans({
    "ک": KAF, "ڪ": KAF, "ی": YEH, "ٱ": ALEF, "ٴ": HAMZA,
    "ة": HEH, "ھ": HEH, "ۀ": HEH, "ہ": HEH, "ۂ": HEH, "ە": HEH,
})
SEATS = str.maketrans({
    "آ": ALEF, "أ": ALEF, "إ": ALEF,
    "ؤ": WAW, "ئ": YEH, "ى": YEH,
})
MEMO = {}


def fold(token):
    """The word without marks: first with its hamza seats kept, then without them."""
    text = unicodedata.normalize("NFKC", token.translate(LOOKALIKES)).translate(LOOKALIKES)
    letters = []
    for ch in text:
        if ch == "ٔ":      # hamza written over a letter that is not a seat
            letters.append(HAMZA)
        elif ch.isalnum() and ch not in "ـۥۦ":
            letters.append(ch)
    seated = "".join(letters)
    return seated, seated.translate(SEATS)


def folded(token):
    pair = MEMO.get(token)
    if pair is None:
        if len(MEMO) >= 400000:
            MEMO.clear()
        pair = MEMO[token] = fold(token)
    return pair


def words(text):
    return frozenset(fold(word)[1] for word in text.split())


def seated_words(text):
    return frozenset(fold(word)[0] for word in text.split())


# as'aluka / nas'aluka, whatever carries the hamza, with waw, fa or lam before it
ASK = re.compile("[وف]?ل?[ان]س[ايء]{1,2}لك")
NOT_ASKING = words("لا ولا فلا ما وما لم ولم لن ولن لست ولست حين حينما إذا كلما بما مما كما الذي التي")

ADDRESS = words("اللهم سبحانك سبحنك وسبحانك فسبحانك")
CALL = words("يا ويا فيا أي")
CALLED = words("إلهي رب ربي ربنا إلهنا سيدي مولاي محبوبي مقصودي")

THAT = seated_words("أن ان وأن وان بأن بان وبأن وبان")
THAT_NOT = seated_words("ألا وألا بألا")
BEFORE_THAT = words("""
    قبل بعد إلى إلا من عن حتى لولا دون أردت تريد يريد أراد أريد أحب تحب يحب أحببت
    أمرت أمرتني أمرتنا وعدت وعدتني قدرت تقدر يقدر ينبغي يمكن يجب يليق""")
NOT_SECOND_PERSON = words("تلك تحت تلقاء")
ON = fold("على")[0]

WHO, NOT, THEN = fold("من")[1], fold("لا")[1], fold("ثم")[1]
LINKS = (WAW, THEN)
THIS = words("هذا هذه هذين هاتين هؤلاء تلك")
BY_RIGHT = words("حق اسم حرمة جاه")
RELATIVE = words("الذي التي الذين اللذين اللتين اللاتي اللواتي من ما")
NOT_THY = words("""
    ذلك تلك هناك هنالك كذلك إنك وإنك فإنك لأنك سبحانك إليك عليك لديك منك عنك فيك""")
ALWAYS_FIRST = words("بك بما")
NOT_GROUND = words("""
    به بها بهم بهما بهن بك بكم بنا بي بما بلا بأن بأنه بأنها بأنهم بأني بأننا
    بذلك بيدك بيديك بيده بحمدك بغير بغيرك""")
ROOT_B = words("""
    بعد بعدك بعده بعدها بعدهم بعدي بعدنا بعدت بعيد بعض بعضك بعضه بعضها بعضهم بعضنا
    بعث بعثت بعثك بعثه بعثته بغض بغضك بغي بقي بقيت بقية بقاء بقاءك بقائك بقاؤك بقائه
    بين بينك بينه بينها بينهم بينهما بيني بيننا بينكم بينات بيناتك بينة بينتك بيان بيانك
    بيت بيتك بيوت بيوتك باب بابك بلى بلغ بلغت بلغك بلغني بلغه بلغوا
    بالغ بالغة بالغا بالغون بالغين بالي بالك باله بالهم
    بلاء بلاءك بلائك بلاؤك بلايا بلاياك بلاد بلادك بلد بلدك بدل بدلت بدلك
    بدا بدأت بدت بدء بدءك بدن بدنك بدر بديع بديعك بدائع بدائعك بذل بذلت
    برا برد برق برز برزت بريء برئت برية بريتك برايا براياك برهان برهانك براهين براهينك
    بركة بركات بركاتك بركتك بارك باركت بارئ باسط باطن باطنك بطن بطنك بطش بطشك
    بأس بأسك بئس بسط بسطت بساط بساطك بستان بشر بشرت بشرك بشارة بشارات بشاراتك بشارتك
    بصر بصرك بصير بصيرة بصيرتك بصائر بصائرك بكى بكت بكيت بكاء بكائي
    بنى بني بنيت بنيان بنيانك بناء بناءك بنت بنات بنو بحر بحرك بحار بحور بحورك
    بهاء بهاءك بهائك بهاؤك بهائه بهي بهية بهجة بهجتك باق باقي باقية بادي باهر باهي
    بات بان بانت بايع بوارق بوارقك""")


# ---------------------------------------------------------------- reading a paragraph

def by_shape(bare, i):
    """The kind of by-phrase that starts at word i, or an empty string."""
    word = bare[i][1:] if bare[i][:1] == WAW else bare[i]
    if word[:1] != BEH or len(word) < 3 or word in ROOT_B or word in NOT_GROUND:
        return ""
    rest = word[1:]
    if rest in THIS:
        return "this"
    if rest == WHO:
        return "who"
    if rest.startswith(ALEF + LAM) and len(rest) > 3:
        return "the"
    if rest.endswith(KAF) and len(rest) > 2:
        return "thy"
    after = bare[i + 1] if i + 1 < len(bare) else ""
    if rest in BY_RIGHT or after in RELATIVE:
        return "of"
    if after.endswith(KAF) and len(after) > 2 and after not in NOT_THY and not ASK.fullmatch(after):
        return "of"
    return ""


def inside_call(bare, i):
    """True after 'O Thou who', where a by-phrase belongs to the call and not to the asking."""
    return i > 1 and bare[i - 1] == WHO and bare[i - 2] in CALL


def request_at(seated, bare, i):
    """True where 'an or bi-'an is followed by a second-person verb and nothing nearer governs it."""
    if seated[i] in THAT:
        verb = i + 2 if i + 1 < len(bare) and bare[i + 1] == NOT else i + 1
    elif seated[i] in THAT_NOT:
        verb = i + 1
    else:
        return False
    if verb >= len(bare) or bare[verb][:1] != TEH or len(bare[verb]) < 3:
        return False
    if bare[verb] in NOT_SECOND_PERSON:
        return False
    before = i - 2 if i > 1 and bare[i - 1] == WAW else i - 1
    return before < 0 or (bare[before] not in BEFORE_THAT and seated[before] != ON)


def find_marks(seated, bare):
    """Asking verbs (V), added by-phrases (B), other by-phrases (U) and request clauses (Q)."""
    marks = []
    for i, word in enumerate(bare):
        if ASK.fullmatch(word):
            if i == 0 or bare[i - 1] not in NOT_ASKING:
                marks.append((i, "V", ""))
        elif request_at(seated, bare, i):
            marks.append((i, "Q", ""))
        elif BEH in word[:2]:
            shape = by_shape(bare, i)
            if not shape:
                continue
            if word[0] == WAW:
                marks.append((i, "B", shape))
            elif i and bare[i - 1] in LINKS:
                marks.append((i - 1, "B", shape))
            elif not inside_call(bare, i):
                marks.append((i, "U", shape))
    return marks


def first_ground(bare, verb, stop):
    """Position and kind of the by-phrase that belongs to the asking verb, if it comes soon."""
    for i in range(verb + 1, min(verb + GROUND + 1, stop)):
        word = bare[i]
        if word[:1] != BEH or bare[i - 1] in LINKS or inside_call(bare, i):
            continue
        shape = by_shape(bare, i)
        if shape:
            return i, shape
        if word in ALWAYS_FIRST or (len(word) > 2 and word not in ROOT_B and word not in NOT_GROUND):
            return i, "other"
    return None, ""


def segments(marks, bare):
    """Cut the stretch that begins at the first asking verb wherever a V, B or Q starts."""
    cuts = [mark for mark in marks if mark[1] != "U"]
    verbs = [at for at, kind, _ in cuts if kind == "V"]
    if not verbs:
        return []
    end = min(len(bare), verbs[-1] + STRETCH)
    cuts = [mark for mark in cuts if verbs[0] <= mark[0] < end]
    others = [at for at, kind, _ in marks if kind == "U"]
    segs = []
    for k, (at, kind, shape) in enumerate(cuts):
        stop = cuts[k + 1][0] if k + 1 < len(cuts) else end
        ground = None
        if kind == "V":
            ground, shape = first_ground(bare, at, stop)
        loose = any(at < u < stop and u != ground for u in others)
        segs.append(Seg(kind, stop - at, shape, loose, at))
    return segs


def offsets(segs):
    starts, total = [], 0
    for seg in segs:
        starts.append(total)
        total += seg.length
    return starts, total


def read_units(segs, ahead=AHEAD, same_verb=False, joins_only=False):
    """For each asking verb with a by-phrase: how the next is added, and the state of the request."""
    starts, total = offsets(segs)
    verbs = [s for s, seg in zip(starts, segs) if seg.kind == "V"]
    requests = [s for s, seg in zip(starts, segs) if seg.kind == "Q"]

    def next_request(point):
        request = next((q for q in requests if q > point), None)
        if request is None or request - point > ahead:
            return None
        if same_verb and any(point < v < request for v in verbs):
            return None
        return request

    units = []
    for a, opening in enumerate(segs):
        if opening.kind != "V" or not opening.shape:
            continue
        here = starts[a]
        first = next((q for q in requests if q > here), None)
        b = next((k for k in range(a + 1, len(segs)) if segs[k].kind != "Q"), None)
        gap = None if b is None else starts[b] - here
        if gap is not None and gap <= FAR:
            join, point = segs[b], starts[b]
            if join.kind == "B":
                form = "carried"
            else:
                form = "repeated" if join.shape else "repeated without by-phrase"
            units.append(Unit(
                form, gap, first is not None and first < point, next_request(point), here, point,
                total - point >= ahead, join.shape == opening.shape,
                any(seg.loose for seg in segs[a:b])))
        if joins_only:
            continue
        for middle in MIDDLES:
            point = here + middle
            if point < total and (gap is None or gap > middle):
                units.append(Unit(
                    "no join yet", middle, first is not None and first <= point,
                    next_request(point), here, point, total - point >= ahead, False, False))
    return units


def addressed(bare):
    """True for a paragraph with a call such as Allahumma or 'O my God'."""
    return any(word in ADDRESS for word in bare) or any(
        one in CALL and two in CALLED for one, two in zip(bare, bare[1:]))


def parallel_units(marks, size):
    """Pairs of by-phrases in a paragraph that has a call but no asking verb."""
    requests = [at for at, kind, _ in marks if kind == "Q"]
    units, opening = [], None
    for at, kind, shape in marks:
        if kind == "U" and (opening is None or at - opening[0] > FAR):
            opening = (at, shape)
        elif kind == "B" and opening is not None:
            start, first_shape = opening
            opening = None
            if at - start > FAR:
                continue
            later = next((q for q in requests if q > at), None)
            if later is not None and later - at > AHEAD:
                later = None
            units.append(Unit(
                "parallel only", at - start, any(start < q < at for q in requests), later,
                start, at, size - at >= AHEAD, shape == first_shape, False))
    return units


def read_paragraph(tokens):
    """Folded words, segments of the petition stretch, and units."""
    pairs = [folded(token) for token in tokens]
    seated, bare = [pair[0] for pair in pairs], [pair[1] for pair in pairs]
    if any(map(ASK.fullmatch, bare)):
        segs = segments(find_marks(seated, bare), bare)
        return bare, segs, read_units(segs)
    if addressed(bare):
        return bare, [], parallel_units(find_marks(seated, bare), len(bare))
    return bare, [], []


def held(unit):
    """Still open at the join, and completed within reach after it."""
    return unit.after is not None and not unit.before


# Constructed sentences, not quotations: (form, complete before the join, held open).
EXAMPLES = (
    ("carried, fully marked", "أَسْأَلُكَ بِرَحْمَتِكَ وَبِجُودِكَ أَنْ تَغْفِرَ لِي",
     [("carried", False, True)]),
    ("carried, Persian letters and separate waw", "اسئلک برحمتک و بجودک ان تغفر لی",
     [("carried", False, True)]),
    ("repeated after completion", "أسألك برحمتك أن تغفر لي وأسألك بجودك أن ترزقني",
     [("repeated", True, False)]),
    ("repeated while open", "أسألك برحمتك وأسألك بجودك أن تغفر لي",
     [("repeated", False, True)]),
    ("late by-phrase", "أسألك برحمتك أن تؤيدني بنصرك وبعنايتك",
     [("carried", True, False)]),
    ("inside a relative clause", "أسألك باسمك الذي به خلقت وبه رزقت أن تغفر لي", []),
    ("parallel form, no asking verb", "اللهم آمنت بآياتك وبرسلك",
     [("parallel only", False, False)]),
    ("request first", "أسألك أن تغفر لي برحمتك وبجودك", []),
    ("repeated without a request, words from six.md",
     "اسالك بفردانيتك كلها اسالك بربانيتك كلها اسالك بديموميتك كلها",
     [("repeated", False, False), ("repeated", False, False)]),
)


def self_test():
    """Read the constructed sentences and return any that come out wrong."""
    misread = []
    for name, text, expected in EXAMPLES:
        units = read_paragraph(text.split())[2]
        found = [(u.form, u.before, held(u)) for u in units if u.form != "no join yet"]
        if found != expected:
            misread.append({"example": name, "expected": expected, "read as": found})
    return misread


# ---------------------------------------------------------------- measuring

def tidy(value):
    return None if value is None else round(value, 3)


def mean(values):
    values = list(values)
    return tidy(sum(values) / len(values)) if values else None


def bin_of(gap):
    return next(b for b, (_, high) in enumerate(BINS) if gap <= high)


def add(cells, unit):
    cell = cells.setdefault((unit.form, bin_of(unit.gap)), [0, 0])
    cell[0] += 1
    cell[1] += held(unit)


def pooled(by_work, works):
    total = {}
    for work in works:
        for key, (n, hits) in by_work[work].items():
            cell = total.setdefault(key, [0, 0])
            cell[0] += n
            cell[1] += hits
    return total


def matched(cells, one, other):
    """Difference in the share held open, compared band by band at equal distance."""
    top = weight = 0.0
    for b in range(len(BINS)):
        n1, hits1 = cells.get((one, b), (0, 0))
        n2, hits2 = cells.get((other, b), (0, 0))
        if n1 and n2:
            w = n1 * n2 / (n1 + n2)
            top += w * (hits1 / n1 - hits2 / n2)
            weight += w
    return top / weight if weight else None


def resample(by_work, rng):
    """The differences again, after drawing whole works with replacement."""
    works = sorted(by_work)
    draws = {pair: [] for pair in COMPARISONS}
    for _ in range(RESAMPLES if works else 0):
        cells = pooled(by_work, rng.choices(works, k=len(works)))
        for pair in COMPARISONS:
            value = matched(cells, *pair)
            if value is not None:
                draws[pair].append(value)
    return draws


def spread(difference, draws):
    """A difference with the middle 95 per cent of its resampled values."""
    values, n = sorted(draws), len(draws)
    if difference is None or not n:
        return {"difference": None, "low": None, "high": None}
    return {"difference": tidy(difference), "low": tidy(values[int(0.025 * n)]),
            "high": tidy(values[min(n - 1, int(0.975 * n))])}


def shuffled(stretches, real, rng):
    """The main difference when the clauses of every passage stand in random order."""
    usable = [segs for _, segs in stretches if sum(seg.kind != "Q" for seg in segs) > 1]
    values = []
    for _ in range(SHUFFLES):
        cells = {}
        for segs in usable:
            order = list(segs)
            rng.shuffle(order)
            for unit in read_units(order, joins_only=True):
                add(cells, unit)
        value = matched(cells, "carried", "repeated")
        if value is not None:
            values.append(value)
    if real is None or not values:
        return None
    return {"mean difference": mean(values), "largest difference": tidy(max(values)),
            "share reaching the real order": mean(value >= real for value in values)}


VARIANTS = (
    ("request within 32 words", {"ahead": 32}, None),
    ("request within 128 words", {"ahead": 128}, None),
    ("request before another asking verb", {"same_verb": True}, None),
    ("still open at the join", {}, lambda unit: not unit.before),
    ("no nearer by-phrase", {}, lambda unit: unit.form != "carried" or not unit.contested),
    ("at least 64 words left", {}, lambda unit: unit.room),
)


def vary(stretches, how, keep):
    cells = {}
    for _, segs in stretches:
        for unit in read_units(segs, joins_only=True, **how):
            if keep is None or keep(unit):
                add(cells, unit)
    return tidy(matched(cells, "carried", "repeated"))


def by_distance(units, label, test):
    table = {}
    for b, span in enumerate(BINS):
        group = [unit for unit in units if bin_of(unit.gap) == b]
        table["%d-%d words" % span] = {"units": len(group), label: mean(test(u) for u in group)}
    return table


def describe(rows):
    """Counts and outcomes for one form."""
    works = Counter(pin for pin, _ in rows)
    units = [unit for _, unit in rows]
    return {
        "units": len(units),
        "works": len(works),
        "share from the largest work": tidy(max(works.values()) / len(units)) if units else None,
        "held open": mean(held(u) for u in units),
        "complete before the join": mean(u.before for u in units),
        "not completed in reach": mean(not u.before and u.after is None for u in units),
        "by distance": by_distance(units, "held open", held),
    }


def inside_works(rows):
    """The main difference taken separately in each work that has both forms."""
    works = defaultdict(lambda: {"carried": [], "repeated": []})
    for pin, unit in rows:
        if unit.form in ("carried", "repeated"):
            works[pin][unit.form].append(held(unit))
    gaps = [sum(w["carried"]) / len(w["carried"]) - sum(w["repeated"]) / len(w["repeated"])
            for w in works.values() if w["carried"] and w["repeated"]]
    return {"works with both forms": len(gaps), "mean difference": mean(gaps),
            "works above zero": sum(gap > 0 for gap in gaps)}


def likeness(units):
    """Outcomes by whether the two by-phrases have the same shape."""
    table = {}
    for form in ("carried", "repeated"):
        for alike, label in ((True, "same shape"), (False, "different shape")):
            group = [u for u in units if u.form == form and u.alike is alike]
            table[form + ", " + label] = {"units": len(group), "held open": mean(map(held, group))}
    return table


def series(stretches):
    """In runs of two or more asking verbs, which verbs receive a request clause."""
    found = Counter()
    for _, segs in stretches:
        starts, _ = offsets(segs)
        verbs = [s for s, seg in zip(starts, segs) if seg.kind == "V"]
        requests = [s for s, seg in zip(starts, segs) if seg.kind == "Q"]
        run = []
        for k, verb in enumerate(verbs):
            linked = k + 1 < len(verbs) and verbs[k + 1] - verb <= FAR
            limit = verbs[k + 1] if linked else verb + AHEAD + 1
            run.append(any(verb < q < limit for q in requests))
            if linked:
                continue
            if len(run) > 1:
                if all(run):
                    found["every verb"] += 1
                elif not any(run):
                    found["no verb"] += 1
                elif run[-1] and not any(run[:-1]):
                    found["last verb only"] += 1
                else:
                    found["some verbs"] += 1
            run = []
    return dict(found)


def orders(stretches):
    """What follows the asking verb first: its by-phrase or its request."""
    found = Counter()
    for _, segs in stretches:
        for seg, after in zip(segs, segs[1:] + [None]):
            if seg.kind != "V":
                continue
            if seg.shape:
                found["by-phrase first"] += 1
            elif after is not None and after.kind == "Q":
                found["request first"] += 1
            else:
                found["neither"] += 1
    return dict(found)


def decide(forms, differences, mixed):
    """The rule fixed in plan.md."""
    def enough(form):
        return forms[form]["units"] >= MIN_JOINS and forms[form]["works"] >= MIN_WORKS

    main = differences["carried minus repeated"]
    parallel = differences["carried minus parallel only"]
    if not enough("carried") or not enough("repeated") or main["difference"] is None:
        return "too few joins"
    if main["difference"] <= 0 or main["high"] < MARGIN:
        return "against the idea"
    if (main["difference"] >= MARGIN and main["low"] > 0
            and enough("parallel only") and parallel["difference"] is not None
            and parallel["difference"] >= MARGIN and parallel["low"] > 0
            and mixed is not None and mixed["share reaching the real order"] <= 0.05):
        return "for the idea"
    return "undecided"


def study_author(panel, rows, stretches):
    """All results for one author, with the main difference and its resampled values."""
    by_work = defaultdict(dict)
    for pin, unit in rows:
        add(by_work[pin], unit)
    whole = pooled(by_work, sorted(by_work))
    draws = resample(by_work, random.Random(SEED + panel + " resample"))
    main = matched(whole, "carried", "repeated")
    forms = {form: describe([row for row in rows if row[1].form == form]) for form in FORMS}
    differences = {"%s minus %s" % pair: spread(matched(whole, *pair), draws[pair])
                   for pair in COMPARISONS}
    mixed = shuffled(stretches, main, random.Random(SEED + panel + " shuffle"))
    joins = [unit for _, unit in rows if unit.form in ("carried", "repeated")]
    result = {
        "verdict": decide(forms, differences, mixed),
        "differences": differences,
        "clauses shuffled": mixed,
        "forms": forms,
        "inside single works": inside_works(rows),
        "main difference under other choices": {
            name: vary(stretches, how, keep) for name, how, keep in VARIANTS},
        "repeats while the request is open": by_distance(
            [u for u in joins if not u.before], "repeated", lambda u: u.form == "repeated"),
        "likeness of the two by-phrases": likeness(joins),
        "verbs completed in repeated series": series(stretches),
        "order after the asking verb": orders(stretches),
    }
    return result, (main, draws[COMPARISONS[0]])


def compare_authors(main_tests):
    """The main difference of one author minus that of another."""
    table = {}
    for one, other in (("BB", "BH"), ("BB", "AB"), ("BH", "AB")):
        (first, first_draws), (second, second_draws) = main_tests[one], main_tests[other]
        gap = None if first is None or second is None else first - second
        table["%s minus %s" % (one, other)] = spread(
            gap, [x - y for x, y in zip(first_draws, second_draws)])
    return table


# ---------------------------------------------------------------- reading cards

CARD_NOTE = """# Reading cards

Each card has three short sequences, A, B and C. Read every sequence one part at a time.
Words may or may not have been left out between the parts.

For each sequence, please write:

1. After which part, if any, can you say what is being asked?
2. What is being asked, in your own words? If it never becomes clear, what is missing?
3. Does part 3 belong with the parts before it: yes, no or cannot tell?
"""
KEY_FIELDS = ("case", "letter", "type", "author", "form", "opening_pin", "opening_paragraph",
              "opening_word", "join_word", "request_pin", "request_paragraph", "request_word")


def rank(*parts):
    return hashlib.sha256("|".join(map(str, (SEED,) + parts)).encode("utf-8")).hexdigest()


def excerpt(pin, panel, paragraph, tokens, base, unit):
    """The opening, join and request clause of one passage, cut short for a card."""
    verb, join, request = base + unit.opening, base + unit.join, base + unit.after
    parts = [tokens[verb:min(join, verb + SHOWN)], tokens[join:min(request, join + SHOWN)],
             tokens[request:request + REQUEST_SHOWN]]
    if len(parts[2]) < REQUEST_SHOWN:
        return None
    return {
        "pin": pin, "panel": panel, "form": unit.form, "paragraph": paragraph,
        "words": (verb + 1, join + 1, request + 1),
        "parts": [" ".join(part) for part in parts],
        "left out": request - verb - len(parts[0]) - len(parts[1]),
        "request": [folded(token)[1] for token in parts[2][:4]],
    }


def choose_cases(pieces):
    """Up to four cases for each author and form, taken in hash order from different works."""
    cases = []
    for panel in PANELS:
        used = set()
        for form in ("carried", "repeated"):
            pool = sorted((p for p in pieces if p["panel"] == panel and p["form"] == form),
                          key=lambda p: rank(p["pin"], p["paragraph"], p["words"][0]))
            apart = [p for p in pool if p["left out"] >= APART]
            unbroken = [p for p in pool if p["left out"] == 0]
            made = 0
            for item in apart:
                if made == CASES_PER_CELL:
                    break
                if item["pin"] in used:
                    continue
                taken = used | {item["pin"]}
                rival = next((p for p in apart if p["pin"] not in taken
                              and p["request"][0] == item["request"][0]
                              and p["request"] != item["request"]), None)
                if rival is None:
                    continue
                taken.add(rival["pin"])
                intact = next((p for p in unbroken if p["pin"] not in taken), None)
                if intact is None:
                    continue
                used = taken | {intact["pin"]}
                made += 1
                cases.append((panel, form, (("joined at a distance", item, item),
                                            ("competing", item, rival),
                                            ("intact", intact, intact))))
    return sorted(cases, key=lambda case: rank("case", case[2][0][1]["pin"], case[1]))


def make_cards(pieces):
    """The unlabelled cards as text, and their key as rows."""
    text, key = [CARD_NOTE], []
    for number, (panel, form, sequences) in enumerate(choose_cases(pieces), 1):
        text.append("## %02d\n" % number)
        mixed = sorted(sequences, key=lambda sequence: rank("letter", number, sequence[0]))
        for letter, (kind, start, end) in zip("ABC", mixed):
            parts = start["parts"][:2] + end["parts"][2:]
            text.append("**%s**\n" % letter)
            text.append("".join("%d. %s\n" % (n, part) for n, part in enumerate(parts, 1)))
            key.append((number, letter, kind, panel, form, start["pin"], start["paragraph"],
                        start["words"][0], start["words"][1],
                        end["pin"], end["paragraph"], end["words"][2]))
    return "\n".join(text), key


# ---------------------------------------------------------------- files

POSITION_FIELDS = ("pin", "author", "language", "paragraph", "form", "opening_word", "join_word",
                   "request_word", "words_between", "complete_before_join", "held_open",
                   "same_shape", "nearer_by_phrase")


def save_json(folder, name, data):
    with open(os.path.join(folder, name), "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=1)
        handle.write("\n")


def save_csv(folder, name, header, lines):
    with open(os.path.join(folder, name), "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(lines)


def load_records(raw, splits):
    """Author and language of each main record in this part, with counts of the rest."""
    chosen, counts = {}, {panel: Counter() for panel in PANELS}
    with open(os.path.join(raw, "records.csv"), encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            pin, panel = row["pin"], row["panel"]
            if pin != row["family"] or panel not in counts:
                continue
            if pin in SET_ASIDE:
                counts[panel]["works set aside as examples"] += 1
            elif row["split"].strip() not in splits:
                counts[panel]["works in the other part"] += 1
            else:
                chosen[pin] = (panel, row["lang"])
                counts[panel]["works in this part"] += 1
    return chosen, counts


def main(argv):
    if len(argv) not in (3, 4) or argv[3:] not in ([], ["--reserved"]):
        sys.exit("usage: python3 -B study.py RAW OUT [--reserved]")
    raw, out, reserved = argv[1], argv[2], len(argv) == 4
    if os.path.isdir(out) and os.listdir(out):
        sys.exit("OUT must be a new or empty folder: " + out)
    os.makedirs(out, exist_ok=True)

    misread = self_test()
    if misread:
        save_json(out, "summary.json", {"stopped": "constructed examples misread",
                                        "examples": misread})
        sys.exit("stopped before reading the collection: see summary.json")

    chosen, counts = load_records(raw, RESERVED if reserved else OPEN)
    rows = {panel: [] for panel in PANELS}
    stretches = {panel: [] for panel in PANELS}
    languages = {panel: Counter() for panel in PANELS}
    spellings = defaultdict(Counter)
    positions, pieces, seen, with_text = [], [], set(), set()

    with open(os.path.join(raw, "forms.tsv"), encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            pin, _, rest = line.partition("\t")
            if pin not in chosen:
                continue
            panel, language = chosen[pin]
            paragraph, _, body = rest.partition("\t")
            tokens = body.rstrip("\r\n").split("\t") if body.rstrip("\r\n") else []
            with_text.add(pin)
            counts[panel]["paragraphs"] += 1
            counts[panel]["words"] += len(tokens)
            bare, segs, units = read_paragraph(tokens)
            if not segs and not units:
                continue
            start = segs[0].at if segs else units[0].opening
            sign = panel + " " + " ".join(bare[start:start + SAME_WORDS])
            if sign in seen:
                counts[panel]["repeated passages left out"] += 1
                continue
            seen.add(sign)
            base = segs[0].at if segs else 0
            if segs:
                stretches[panel].append((pin, segs))
            for seg in segs:
                word = bare[seg.at]
                if seg.kind == "B" and word in LINKS:
                    word += " " + bare[seg.at + 1]
                spellings[panel, seg.kind][word] += 1
            for unit in units:
                rows[panel].append((pin, unit))
                if unit.form == "no join yet":
                    continue
                languages[panel][unit.form + ", " + language] += 1
                positions.append((
                    pin, panel, language, paragraph, unit.form,
                    base + unit.opening + 1, base + unit.join + 1,
                    "" if unit.after is None else base + unit.after + 1,
                    unit.gap, int(unit.before), int(held(unit)),
                    int(unit.alike), int(unit.contested)))
                if not reserved and held(unit) and unit.form in ("carried", "repeated"):
                    piece = excerpt(pin, panel, paragraph, tokens, base, unit)
                    if piece is not None:
                        pieces.append(piece)

    for pin, (panel, _) in chosen.items():
        if pin not in with_text:
            counts[panel]["works without text"] += 1

    authors, main_tests = {}, {}
    for panel in PANELS:
        authors[panel], main_tests[panel] = study_author(panel, rows[panel], stretches[panel])

    save_json(out, "summary.json", {
        "part": "reserved, splits 3-4" if reserved else "open, splits 0-2",
        "constructed examples read correctly": len(EXAMPLES),
        "settings": {
            "by-phrase within": GROUND, "join within": FAR, "request within": AHEAD,
            "margin": MARGIN, "fewest joins": MIN_JOINS, "fewest works": MIN_WORKS,
            "resamples": RESAMPLES, "shuffles": SHUFFLES, "seed": SEED},
        "text": counts,
        "authors": authors,
        "main difference between authors": compare_authors(main_tests),
        "forms by language code": languages,
        "words found": {
            panel: {label: dict(spellings[panel, kind].most_common(30)) for kind, label in KINDS}
            for panel in PANELS},
    })
    save_csv(out, "positions.csv", POSITION_FIELDS, positions)
    if not reserved:
        cards, key = make_cards(pieces)
        with open(os.path.join(out, "cards.md"), "w", encoding="utf-8") as handle:
            handle.write(cards)
        os.makedirs(os.path.join(out, "key"))
        save_csv(os.path.join(out, "key"), "cards_key.csv", KEY_FIELDS, key)
    print("finished: %d positions written to %s" % (len(positions), out))


if __name__ == "__main__":
    main(sys.argv)

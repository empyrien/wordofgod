#!/usr/bin/env python3
"""Does a later clause keep the number of a fronted "the one who" or "those who"?

Usage: python3 -B number.py RAW OUT
Reads RAW/records.csv and RAW/forms.tsv. OUT must be new or empty.
The rules and the meaning of every result are fixed in number.md.
"""
import csv
import hashlib
import json
import math
import sys
import unicodedata
from collections import Counter, namedtuple
from functools import lru_cache
from pathlib import Path
from statistics import median

SEED = "number-2026-12-24"
SETUP_SPLIT = 0                 # checks the reading rules. All others are tests
AUTHORS = ("BH", "BB")          # the tested panels. Any other is shown apart

GAP = 4                         # fewest steps between the two number words
REACH = 25                      # most steps searched for a verb or later word
EDGE = 3                        # words read on each side of a cut
SIZES = (2, 3, 4)               # lengths of the runs looked up elsewhere
CASES, TRIES = 12, 10           # passages per number and pairs tried per work
FEWEST, LEVEL = 10, 0.025       # decided works needed, and one-sided level
SHEET = 20                      # set-up pairs per language given to readers

SHEET_NOTE = """# Does the later word refer back to the opening?

Every passage comes from the set-up works. [ ] marks the word that opens the
topic. The slash is the cut. { } marks the later word whose number was read. A
passage may stop in the middle of a sentence. Answer yes, no or unclear.

1. Does the phrase with [ ] begin a clause as its topic?
2. Does { } have that topic as its subject, or refer back to it?
"""


# --- Spelling --------------------------------------------------------------

LETTERS = frozenset("ءابةتثجحخدذرزسشصضطظعغفقكلمنهويپچژگ")
PERSIAN_LETTERS = frozenset("پچژگ")
VARIANTS = {                    # code points, since these look alike in print
    0x0671: 0x0627,                                  # alif wasla
    0x0649: 0x064A, 0x06CC: 0x064A,                  # forms of yeh
    0x06A9: 0x0643,                                  # Persian kaf
    0x06D5: 0x0647, 0x06C1: 0x0647, 0x06BE: 0x0647,  # forms of heh
    0x06C3: 0x0629,                                  # teh marbuta
}


@lru_cache(maxsize=None)
def plain_letter(char):
    text = unicodedata.normalize("NFKD", char).translate(VARIANTS)
    return "".join(letter for letter in text if letter in LETTERS)


@lru_cache(maxsize=None)
def plain(word):
    """A word without vowels, hamza seats or variant letter shapes."""
    return "".join(map(plain_letter, word))


def listed(text):
    return [plain(word) for word in text.split()]


AND = plain("و")


# --- Arabic ----------------------------------------------------------------

RELATIVE = {plain("الذي"): "one", plain("الذين"): "many"}
LAUNCH = frozenset(listed("ان وان فان اما واما فاما"))
# Words that can resume a topic: number, and whether fa is attached.
RESUMING = {word: (number, joined)
            for number, joined, text in (
                ("one", True, "فهو فانه فذلك فله"),
                ("many", True, "فهم فانهم فاولئك فاولائك فلهم"),
                ("one", False, "هو انه"),
                ("many", False, "هم انهم اولئك اولائك"))
            for word in listed(text)}
NOT_AFTER = frozenset(listed("و الا"))
NO_GOD = listed("لا اله")
PERSIAN_WORDS = frozenset(listed("كه را از است در اين هر"))
NUMBER_ENDINGS = ("وا", "ون", "ين", "هم", "هما", "ه")


def arabic_mark(forms, i):
    """Number and fa of a resuming word at i, or None.

    "And he", "no God but He" and "that there is no God" do not count.
    """
    mark = RESUMING.get(forms[i])
    if (mark is None or (i and forms[i - 1] in NOT_AFTER)
            or forms[i + 1:i + 3] == NO_GOD):
        return None
    return mark


def is_persian(form):
    return form in PERSIAN_WORDS or not PERSIAN_LETTERS.isdisjoint(form)


def shows_number(form):
    """A written ending that may show number. Too many is safe, too few is not."""
    return (form in RELATIVE
            or (form.endswith(NUMBER_ENDINGS) and not form.endswith("لله")))


def arabic_topics(forms):
    """First word of the phrase, place of the relative, and its number."""
    for i, form in enumerate(forms):
        if form in RELATIVE and (i == 0 or forms[i - 1] in LAUNCH):
            yield max(i - 1, 0), i, RELATIVE[form]


def arabic_cases(forms):
    """The cut falls just before the resuming word."""
    topics = list(arabic_topics(forms))
    ends = [start for start, _, _ in topics[1:]] + [len(forms)]
    for (start, topic, number), end in zip(topics, ends):
        mark = next((i for i in range(topic + 1, min(end, topic + REACH + 1))
                     if arabic_mark(forms, i)), None)
        if mark is None or mark - topic < GAP or mark + EDGE > len(forms):
            continue
        if any(map(is_persian, forms[start:mark + EDGE])):
            continue
        quiet = not any(map(shows_number, forms[mark - EDGE:mark]))
        yield number, start, topic, mark, mark, mark + EDGE, quiet


# --- Persian ---------------------------------------------------------------

KE = plain("كه")
NOUNS = {**dict.fromkeys(listed("نفسي كسي شخصي"), "one"),
         **dict.fromkeys(listed("نفوسي كساني اشخاصي"), "many")}
BEFORE_NOUN = frozenset(listed("هر ان اين"))
CONNECTIVES = frozenset(listed(
    "پس زيرا چه لكن ولكن ليكن وليكن اما واما بلكه يعني كه"))
PREFIXES = ("", "ن", "ب", "مي", "نمي")
# Singular, then plural. The forms of farmudan are left out because their
# plural is often a mark of respect.
CONJUGATED = listed("""
    شد شدند شود شوند نمود نمودند نمايد نمايند كرد كردند كند كنند
    بود بودند باشد باشند گشت گشتند گردد گردند گرديد گرديدند
    داشت داشتند دارد دارند گفت گفتند گويد گويند رسيد رسيدند رسد رسند
    خواهد خواهند امد امدند يافت يافتند يابد يابند داد دادند دهد دهند
    رفت رفتند شنيد شنيدند ديد ديدند گرفت گرفتند ماند ماندند
    تواند توانند توانست توانستند داند دانند دانست دانستند بيند بينند
    خواند خوانند خواند خواندند شناخت شناختند گذاشت گذاشتند
""")
FIXED = listed("است اند هست هستند نيست نيستند نيامد نيامدند")
DESCRIBED = listed(
    "محسوب مذكور فائز غافل محروم محتجب مشغول قادر عاجز ساكن متمسك معرض مقبل "
    "ثابت راسخ مستقيم قائم ناظر")
WILL = frozenset(prefix + word for prefix in PREFIXES
                 for word in listed("خواهد خواهند"))


def build_verbs():
    table = {}

    def add(word, number):
        if table.setdefault(word, number) != number:
            sys.exit(f"{word} is listed as both singular and plural")

    for one, many in zip(CONJUGATED[::2], CONJUGATED[1::2]):
        for prefix in PREFIXES:
            add(prefix + one, "one")
            add(prefix + many, "many")
    for one, many in zip(FIXED[::2], FIXED[1::2]):
        add(one, "one")
        add(many, "many")
    for word in DESCRIBED:
        add(word + "ست", "one")
        add(word + "ند", "many")
    return table


VERBS = build_verbs()


@lru_cache(maxsize=None)
def verb_number(form):
    """Number of a listed finite verb, or nothing."""
    if form in VERBS:
        return VERBS[form]
    if len(form) >= 6 and form.endswith("هاند"):
        return "many"           # a participle written together with "are"
    if len(form) >= 6 and form.endswith("هاست"):
        return "one"
    return ""


def persian_mark(forms, i):
    """Number of a finite verb at i, or None. Persian has no fa to record."""
    if i and forms[i - 1] in WILL:
        return None             # in "will become" only "will" shows number
    number = verb_number(forms[i])
    return (number, False) if number else None


def starts_clause(forms, i):
    """At a paragraph start, after a connective, or after a finite verb."""
    if i and forms[i - 1] == AND:
        i -= 1
    elif i and forms[i - 1] in CONNECTIVES:
        return True
    return i == 0 or bool(verb_number(forms[i - 1]))


def persian_topics(forms):
    for i, form in enumerate(forms):
        fused = form.endswith(KE) and form[:-len(KE)] in NOUNS
        noun = form[:-len(KE)] if fused else form
        if noun not in NOUNS or not (fused or forms[i + 1:i + 2] == [KE]):
            continue
        start = i - 1 if i and forms[i - 1] in BEFORE_NOUN else i
        if starts_clause(forms, start):
            yield start, i, NOUNS[noun]


def closes(forms, i):
    """A finite verb that is not followed by "and", "that" or another verb."""
    if not verb_number(forms[i]):
        return False
    following = forms[i + 1] if i + 1 < len(forms) else ""
    return following not in (AND, KE) and not verb_number(following)


def persian_cases(forms):
    """The cut falls just after the verb that closes the relative clause."""
    topics = list(persian_topics(forms))
    ends = [start for start, _, _ in topics[1:]] + [len(forms)]
    for (start, topic, number), end in zip(topics, ends):
        close = next((i for i in range(topic + 1, min(end, topic + REACH + 1))
                      if closes(forms, i)), None)
        if close is None:
            continue
        mark = next((i for i in range(close + 1, min(end, close + REACH + 1))
                     if persian_mark(forms, i)), None)
        if mark is None or mark - close < GAP:
            continue
        yield number, start, topic, close + 1, mark, mark + 1, True


# --- Passages --------------------------------------------------------------

FINDERS = {"ar": (arabic_cases, arabic_mark),
           "fa": (persian_cases, persian_mark)}

# topic, later and earlier are "one", "many" or empty. start and stop count
# kept words. places are word numbers in the source: topic, cut, later word.
Case = namedtuple("Case", "pin topic later earlier opens joined quiet "
                          "paragraph start stop places distance head tail text")


def earlier_number(read, forms, topic):
    """The nearest number word before the topic, at the same least distance."""
    for i in range(topic - GAP, max(-1, topic - REACH - 1), -1):
        mark = read(forms, i)
        if mark:
            return mark[0]
    return ""


def show(kept, start, topic, cut, mark, stop):
    shown = []
    for i in range(start, min(len(kept), stop + 5)):
        word = kept[i][1]
        if i == cut:
            shown.append("/")
        shown.append(f"[{word}]" if i == topic
                     else f"{{{word}}}" if i == mark else word)
    return " ".join(shown)


def find_cases(lang, pin, paragraphs):
    finder, read = FINDERS[lang]
    found = []
    for paragraph, written in paragraphs:
        kept = [(place, word) for place, word in enumerate(written, 1)
                if plain(word)]
        forms = [plain(word) for _, word in kept]
        for number, start, topic, cut, mark, stop, quiet in finder(forms):
            later, joined = read(forms, mark)
            found.append(Case(
                pin, number, later, earlier_number(read, forms, topic),
                start <= 1, joined, quiet, paragraph, start, stop,
                tuple(kept[i][0] for i in (topic, cut, mark)), mark - topic,
                tuple(forms[max(start, cut - EDGE):cut]),
                tuple(forms[cut:cut + EDGE]),
                show(kept, start, topic, cut, mark, stop)))
    return found


# --- Pairs -----------------------------------------------------------------

def draw(*parts):
    text = "|".join(map(str, (SEED,) + parts))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def where(case):
    return case.pin, case.paragraph, case.places[0]


def apart(a, b):
    return (a.paragraph != b.paragraph
            or a.stop <= b.start or b.stop <= a.start)


def pairs(cases):
    """Singular and plural topics in a fixed random order.

    The number of the later word is deliberately not consulted here.
    """
    ranked = sorted(cases, key=lambda case: draw("case", *where(case)))
    ones = [case for case in ranked if case.topic == "one"][:CASES]
    manys = [case for case in ranked if case.topic == "many"][:CASES]
    allowed = [(a, b) for a in ones for b in manys
               if a.opens == b.opens and a.joined == b.joined and apart(a, b)]
    allowed.sort(key=lambda pair: draw("pair", *where(pair[0]),
                                       *where(pair[1])))
    return allowed[:TRIES]


def joins(a, b):
    """The two written joins, then the two pasted ones."""
    return (((a.head, a.tail), (b.head, b.tail)),
            ((a.head, b.tail), (b.head, a.tail)))


def crossing(head, tail, size):
    """Every run of this many words with at least one word on each side."""
    words, cut = head + tail, len(head)
    return [words[i:i + size] for i in range(max(0, cut - size + 1),
                                             min(cut, len(words) - size + 1))]


def pair_runs(pair, sizes):
    return [run for arm in joins(*pair) for head, tail in arm
            for size in sizes for run in crossing(head, tail, size)]


def find_homes(homes, texts, records):
    """Note up to two families in which each listed run occurs."""
    for pin, paragraphs in texts.items():
        family = records[pin]["family"]
        for _, written in paragraphs:
            forms = [form for form in map(plain, written) if form]
            for size in SIZES:
                runs = zip(*(forms[i:] for i in range(size)))
                for run in filter(homes.__contains__, runs):
                    if len(homes[run]) < 2:
                        homes[run].add(family)


def select(jobs, texts, records):
    """Draw one pair per work for each job, a language with a list of works."""
    options, homes = {}, {}
    for (lang, pool), pins in jobs.items():
        kinds = ("all", "quiet") if lang == "ar" else ("all",)
        for kind in kinds:
            options[lang, pool, kind] = {}
        for pin in pins:
            cases = find_cases(lang, pin, texts[pin])
            for kind in kinds:
                tries = pairs([case for case in cases
                               if kind == "all" or case.quiet])
                if tries:
                    options[lang, pool, kind][pin] = tries
                for pair in tries:
                    for run in pair_runs(pair, SIZES):
                        homes.setdefault(run, set())
    find_homes(homes, texts, records)
    chosen = {}
    for key, works in options.items():
        chosen[key] = {}
        for pin, tries in works.items():
            # All four joins are held to the same condition.
            pair = next((pair for pair in tries
                         if not any(homes[run] - {pin}
                                    for run in pair_runs(pair, (4,)))), None)
            if pair:
                chosen[key][pin] = pair
    return options, chosen, homes


# --- Scores ----------------------------------------------------------------

def verdict(a, b, field="later"):
    """1 if number favors the written joins, -1 the pasted ones, 0 neither.

    a has the singular topic and b the plural one.
    """
    found = getattr(a, field), getattr(b, field)
    return (found == ("one", "many")) - (found == ("many", "one"))


def familiarity(pair, homes):
    """The same choice made by counting two- and three-word runs."""
    written, pasted = (
        sum(bool(homes[run] - {pair[0].pin}) for head, tail in arm
            for size in (2, 3) for run in crossing(head, tail, size))
        for arm in joins(*pair))
    return (written > pasted) - (written < pasted)


def upper_tail(right, decided):
    """Chance of this many right or more if either answer is equally likely."""
    return (sum(math.comb(decided, i) for i in range(right, decided + 1))
            / 2 ** decided)


def interval(right, decided):
    """Wilson 95% interval."""
    if not decided:
        return None
    z = 1.959964
    share, scale = right / decided, 1 + z * z / decided
    middle = (share + z * z / (2 * decided)) / scale
    half = z / scale * math.sqrt(share * (1 - share) / decided
                                 + z * z / (4 * decided * decided))
    return [round(max(0.0, middle - half), 3), round(min(1.0, middle + half), 3)]


def tally(scores):
    scores = list(scores)
    right = sum(score > 0 for score in scores)
    wrong = sum(score < 0 for score in scores)
    return {"works": len(scores), "right": right, "wrong": wrong,
            "tied": len(scores) - right - wrong,
            "right_share_95": interval(right, right + wrong)}


def report(key, options, chosen, homes, records):
    drawn = list(chosen[key].values())
    cases = [case for pair in drawn for case in pair]
    both = [pair for pair in drawn if all(case.earlier for case in pair)]
    distances = [case.distance for case in cases]
    return {
        "works_with_a_pair": len(options[key]),
        "works_with_an_unfamiliar_pair": len(drawn),
        "agreement": tally(verdict(*pair) for pair in drawn),
        "agreement_by_panel": {
            panel: tally(verdict(*pair) for pair in drawn
                         if records[pair[0].pin]["panel"] == panel)
            for panel in sorted({records[pin]["panel"] for pin in chosen[key]})},
        "agreement_by_position": {
            name: tally(verdict(*pair) for pair in drawn
                        if pair[0].opens == opens)
            for name, opens in (("paragraph_start", True), ("inside", False))},
        "topic_then_later_word": dict(sorted(Counter(
            f"{case.topic}, {case.later}" for case in cases).items())),
        "short_runs": tally(familiarity(pair, homes) for pair in drawn),
        "same_works_later_word": tally(verdict(*pair) for pair in both),
        "same_works_earlier_word": tally(verdict(*pair, "earlier")
                                         for pair in both),
        "later_minus_earlier": tally(verdict(*pair) - verdict(*pair, "earlier")
                                     for pair in both),
        "steps_from_topic_to_later_word": {
            "fewest": min(distances), "median": median(distances),
            "most": max(distances)} if distances else None,
    }


def decide(result):
    """The finding and its one-sided p."""
    right, wrong = (result["agreement"][name] for name in ("right", "wrong"))
    if right + wrong < FEWEST:
        return "too few works", None
    p = upper_tail(right, right + wrong)
    return ("found" if p <= LEVEL else "not found"), round(p, 6)


# --- Files -----------------------------------------------------------------

def read_inputs(raw):
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as handle:
        records = {row["pin"]: row for row in csv.DictReader(handle)}
    texts, unlisted = {}, set()
    with open(raw / "forms.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            pin, *rest = line.rstrip("\r\n").split("\t")
            if not any(rest[1:]):
                continue
            if pin not in records:
                unlisted.add(pin)
                continue
            texts.setdefault(pin, []).append(
                (int(rest[0]), tuple(map(sys.intern, rest[1:]))))
    return records, texts, sorted(unlisted)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_pairs(path, chosen, records):
    """Coordinates and numbers only, without words of the texts."""
    side = "paragraph topic_word cut_word later_word distance later earlier"
    header = ["lang", "pool", "kind", "pin", "panel", "split", "opens",
              "joined", "verdict"]
    header += [f"{number}_{name}" for number in ("one", "many")
               for name in side.split()]
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_ALL)
        writer.writerow(header)
        for key in sorted(chosen):
            for pin, pair in sorted(chosen[key].items()):
                row = [*key, pin, records[pin]["panel"], records[pin]["split"],
                       int(pair[0].opens), int(pair[0].joined), verdict(*pair)]
                for case in pair:
                    row += [case.paragraph, *case.places, case.distance,
                            case.later, case.earlier]
                writer.writerow(row)


def write_sheet(path, chosen):
    lines = [SHEET_NOTE]
    for lang, title in (("ar", "Arabic"), ("fa", "Persian")):
        drawn = chosen[lang, "setup", "all"]
        pins = sorted(drawn, key=lambda pin: draw("sheet", lang, pin))[:SHEET]
        cases = sorted((case for pin in pins for case in drawn[pin]),
                       key=lambda case: draw("passage", *where(case)))
        lines.append(f"## {title}\n")
        for n, case in enumerate(cases, 1):
            lines.append(f"{lang}{n:02d} {case.pin} ¶{case.paragraph} word "
                         f"{case.places[0]}\n\n{case.text}\n\n1.\n2.\n")
    path.write_text("\n".join(lines), encoding="utf-8")


# --- Examples that must come out right -------------------------------------

def self_check():
    """Invented sentences about a house and a town. Stop if a rule misfires."""
    def one_case(lang, text):
        found = find_cases(lang, "example", [(1, tuple(text.split()))])
        return found[0] if len(found) == 1 else None

    ar_one = one_case("ar", "ان الذي فتح باب البيت القديم فهو من اهل المدينة")
    ar_many = one_case("ar", "ان الذين دخلوا الى بيت صديقهم فهم من اهل القرية")
    near = one_case("ar", "ان الذي نام هنا فهو من اهل المدينة")
    creed = one_case("ar", "ان الذين شهدوا في المدينة انه لا اله الا هو "
                           "اولئك من اهل البيت")
    fa_one = one_case("fa", "هر نفسی که کتاب را خواند از اهل این شهر محسوب است")
    fa_many = one_case("fa", "نفوسی که کتاب را خواندند از اهل این شهر محسوبند")
    future = one_case("fa", "نفوسی که به شهر رسیدند در آن روز خانه را "
                            "خواهند دید")
    object_ = one_case("fa", "کتاب را به نفسی که در شهر بود در آن روز روشن داد")
    good = all((ar_one, ar_many, creed, fa_one, fa_many, future))
    if good:
        swapped = (ar_one._replace(later=ar_many.later),
                   ar_many._replace(later=ar_one.later))
        good = all((
            near is None, object_ is None,
            verdict(ar_one, ar_many) == 1, verdict(*swapped) == -1,
            verdict(ar_one, ar_many._replace(later="one")) == 0,
            verdict(fa_one, fa_many) == 1,
            (ar_one.places, ar_one.distance) == ((2, 7, 7), 5),
            (fa_one.places, fa_one.distance) == ((2, 7, 12), 10),
            ar_one.quiet, not ar_many.quiet,
            creed.later == "many", creed.places[2] == 11,
            future.later == "many", future.places[2] == 11,
            crossing(("a", "b", "c"), ("d", "e", "f"), 4)
            == [("a", "b", "c", "d"), ("b", "c", "d", "e"),
                ("c", "d", "e", "f")],
            crossing(("a", "b", "c"), ("d", "e", "f"), 2) == [("c", "d")],
            upper_tail(9, 10) == 11 / 1024,
        ))
    if not good:
        sys.exit("The built-in examples failed. Nothing was written.")


# --- The study -------------------------------------------------------------

def main(raw, out):
    if out.exists() and any(out.iterdir()):
        sys.exit("OUT must be new or empty")
    self_check()
    records, texts, unlisted = read_inputs(raw)
    works = sorted(pin for pin in texts if records[pin]["family"] == pin)
    different = [pin for pin in works
                 if sum(1 for _, written in texts[pin] for word in written
                        if word) != int(records[pin]["words"])]

    def pool(setup, tested):
        return [pin for pin in works
                if (int(records[pin]["split"]) == SETUP_SPLIT) == setup
                and (records[pin]["panel"] in AUTHORS) == tested]

    # Set-up works first. A language goes on only if they show agreement.
    setup = select({(lang, "setup"): pool(True, True) for lang in FINDERS},
                   texts, records)
    results, opened = {}, []
    for lang in FINDERS:
        first = report((lang, "setup", "all"), *setup, records)
        results[lang] = {"finding": "test works not opened", "p": None,
                         "setup": first}
        if first["agreement"]["right"] > first["agreement"]["wrong"]:
            opened.append(lang)

    chosen = dict(setup[1])
    if opened:
        jobs = {}
        for lang in opened:
            jobs[lang, "test"] = pool(False, True)
            jobs[lang, "other_panels"] = pool(False, False)
        test = select(jobs, texts, records)
        chosen.update(test[1])
        for lang in opened:
            result = results[lang]
            result["test"] = report((lang, "test", "all"), *test, records)
            result["finding"], result["p"] = decide(result["test"])
            result["other_panels"] = report((lang, "other_panels", "all"),
                                            *test, records)
            if lang == "ar":
                quiet = report((lang, "test", "quiet"), *test, records)
                finding, p = "not tested, the main test did not pass", None
                if result["finding"] == "found":
                    finding, p = decide(quiet)
                result["quiet"] = {"finding": finding, "p": p, **quiet}

    out.mkdir(parents=True, exist_ok=True)
    write_pairs(out / "pairs.tsv", chosen, records)
    write_sheet(out / "setup.md", setup[1])
    here = Path(__file__).resolve().parent
    summary = {
        "note": "Findings are provisional until setup.md has been read.",
        "results": results,
        "settings": {"seed": SEED, "setup_split": SETUP_SPLIT, "gap": GAP,
                     "reach": REACH, "cases": CASES, "tries": TRIES,
                     "fewest_decided": FEWEST, "one_sided_level": LEVEL},
        "input": {"works": len(works), "records_with_text": len(texts),
                  "records_missing_from_records_csv": unlisted,
                  "works_whose_word_total_differs": different},
        "input_sha256": {name: sha256(raw / name)
                         for name in ("records.csv", "forms.tsv")},
        "study_sha256": {name: sha256(here / name)
                         for name in ("number.py", "number.md")
                         if (here / name).exists()},
        "output_sha256": {name: sha256(out / name)
                          for name in ("pairs.tsv", "setup.md")},
    }
    (out / "number.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    for lang, result in results.items():
        print(lang, result["finding"], "p =", result["p"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))

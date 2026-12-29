#!/usr/bin/env python3
"""Which of the listed number words are numbers? See design.md.

    python3 -B validate.py RAW OUT

Finds the words as original.py does, by applying study.norm() to forms.tsv, and
uses the word lists of study.py and pilot.py unchanged. No earlier file is
altered. OUT must be absent or empty.

    OUT/public    counts only, no passages or paths; words appear as ASCII codes
    OUT/readers   the cards; these quote the source and are not for publication
    OUT/private   where each card came from; keep it from the readers
"""
import csv
import hashlib
import json
import sys
import unicodedata
from collections import Counter, defaultdict, namedtuple
from functools import lru_cache
from math import comb
from pathlib import Path

import pilot
import study

VERSION = "longcounts-v1"
WINDOW = 12                              # words shown on each side of a number
OPEN_SPLITS = frozenset("0123")          # split 4 is counted but never shown
PLAN = {"A": 2, "B": 4, "C": 9, "D": 5, "E": 10, "F": 4, "G": 6}      # 40 cards
SIDE = 120                               # six groups, two sides, 1/120 each: 90% jointly

GROUPS = {
    "A": "'to Thee', read as the article plus Persian one",
    "B": "value one, with a negative among the three words before it",
    "C": "value one, all others",
    "D": "Persian nine, spelled like 'no' or 'nor'",
    "E": "the other ten forms on the second design's exclusion list",
    "F": "kept by the second design, with a rival sense",
    "G": "kept by the second design, no common rival known",
}

# Cues that a listed form is not a quantity. "other" is a different word;
# "one" is the numeral's own word without a quantity.
FLAGS = {
    "to-thee": ("other", "group A"),
    "was-not": ("other", "one after lam: 'was not'"),
    "am-i-not": ("other", "six with the article: written hamza, or 'your Lord' next"),
    "no": ("other", "nine: a second one within ten words, or a listed follower"),
    "alif": ("other", "thousand: beside a letter name, or doubled lam"),
    "turned-away": ("other", "hundred with a doubled letter"),
    "his-love": ("other", "waw plus Persian ten in an Arabic work"),
    "the-dead": ("other", "two hundred written without hamza"),
    "we-wish": ("other", "Persian ninety in an Arabic work"),
    "has-room": ("other", "nine (feminine) straight after a negative"),
    "detached-is": ("other", "Arabic six in a Persian work, no number cue"),
    "pillar": ("other", "Arabic sixty in a Persian work, no number cue"),
    "day-name": ("one", "one or two with the article after 'day'"),
    "anyone": ("one", "group B: 'anyone', 'no one'"),
}

QUESTIONS = [
    "1. What is the marked word doing here? Answer number (it gives a quantity, alone or "
    "inside a longer number), one (it means one, single, the same, anyone, or names a "
    "division, and gives no quantity), other (it is a different word), or unclear.",
    "2. If number: write the whole number in digits, then the word for the thing counted, "
    "or none.",
    "3. Is someone told to do something, with this number measuring the act or its object? "
    "Answer yes, no or unclear. If yes, copy the verb.",
    "4. Do you recognize the passage? If so, say so. Do not look it up.",
]


# ------------------------------------------------------------------ words

normal = lru_cache(maxsize=None)(study.norm)


def words(text):
    return frozenset(study.norm(each) for each in text.split())


ONE, NO, SIX, TEN, ALIF, HUNDRED, PILLAR, NINETY, NINE, AND = (
    study.norm(each) for each in "یک نه ست ده الف صد ستون نود تسع و".split())
ARABIC_TEN = words("عشر عشرة")
TWELVE = words("اثنا اثنی اثنتا اثنتی")
DEAD = words("میتین میتان")
ANYONE = words("احد احدی")
WEEKDAY = words("احد اثنین")

RIVAL = words("خمس سبع تسع عشرة اثنین میتین میتان نود هشت شصت چار")
CLEAR = frozenset(pilot.INSTR) - RIVAL

LAM = words("لم ولم فلم الم اولم افلم")
NEGATIVE = LAM | words("لا ولا فلا ما وما فما لن ولن فلن لیس ولیس فلیس لیست نه ونه هیچ")
NOT_SO = words("تنها چنان چنین آنکه اینکه آنست بلکه")
YOUR_LORD = words("بربکم بربک")
BEFORE_LETTER = words("حرف الحرف بحرف")
LETTER_NAME = words("باء الباء لام اللام میم المیم هاء الهاء واو الواو یاء الیاء القائمة")
DAY = words("یوم الیوم لیلة")

MULTIPLE = words("یک دو سه چهار پنج شش هفت هشت ده بیست سی چهل پنجاه شصت هفتاد هشتاد نود صد")
GREAT = words("صد هزار")
COUNTED = words(
    "سال ماه روز شب ساعت نفر بار مرتبه دفعه سنة سنین سنوات شهر اشهر شهور یوم یوما ایام "
    "لیلة لیال لیالی ساعات مرة مرات حرف حرفا حروف احرف آیة آیات رکعة رکعات باب بابا "
    "ابواب بیت مثقال مثقالا")

# Spellings of numbers that neither program lists. Several are ambiguous too.
OVERLOOKED = words(
    "احدا اثنا اثنی اثنتا اثنتی ثلاثه ثلثة ثلثه ثلثون ثلثین اربعه خمسه خمسا سته سبعه "
    "ثمانیه تسعه عشره مأة مئه مایه الفا الفین الفان هیجده دویست چهارصد پانصد ششصد "
    "هفتصد هشتصد نهصد")

HAMZA_ALEF, HAMZA_YEH, HAMZA_MARK, SHADDA = "أ", "ئ", "ٔ", "ّ"

CODES = dict(zip(study.norm("ابتثجحخدرزسشصعفلمنهویکةءپچ"), "AbtvjHxdrzscSEflmnhwykp'PC"))


def code(form):
    """ASCII name of a listed form, one character per letter. Key in design.md."""
    return "".join(CODES[letter] for letter in form)


# ------------------------------------------------------------------ one paragraph

Hit = namedtuple("Hit", "at paragraph place token value key prefix group flag cue "
                        "before after more_before more_after")


def stripped(written):
    """The four forms study.py tries, in its order, with the prefix each removes."""
    bare = study.strip_wa(written)
    return (("", written), ("w", bare),
            ("Al", study.strip_al(written)), ("wAl", study.strip_al(bare)))


@lru_cache(maxsize=None)
def look_up(token):
    """(value, listed form, prefix removed) or None. study.py makes the match."""
    written = normal(token)
    value, key = study.card_value(written)
    if value is None:
        return None
    return value, key, next(name for name, form in stripped(written) if form == key)


@lru_cache(maxsize=None)
def overlooked(token):
    if look_up(token) is not None:
        return None
    for _, form in stripped(normal(token)):
        if form in OVERLOOKED:
            return form
    return None


def group_of(value, key, prefix, before):
    if key == ONE and prefix.endswith("Al"):
        return "A"
    if value == 1:
        return "B" if NEGATIVE.intersection(before[-3:]) else "C"
    if key == NO:
        return "D"
    if key in pilot.H_NORM:
        return "E"
    return "F" if key in RIVAL else "G"


def number_cue(value, key, group, before, after):
    """Part of a longer number, or directly before a listed thing counted."""
    if group == "A":
        return False
    near = ([w for w in before[-2:] if w != AND][-1:]
            + [w for w in after[:2] if w != AND][:1])
    if any(study.card_value(w)[1] in CLEAR for w in near):
        return True
    last, first = before[-1] if before else "", after[0] if after else ""
    if value < 10 and key != ONE and study.card_value(first)[1] in ARABIC_TEN:
        return True
    if key in ARABIC_TEN:
        unit, form = study.card_value(last)
        if last in TWELVE or (unit is not None and unit < 10 and form != ONE):
            return True
    if (key in MULTIPLE and first in GREAT) or (key in GREAT and last in MULTIPLE):
        return True
    return (value > 1 or key == ONE) and first in COUNTED


def rival_cue(token, lang, key, prefix, group, before, after, cue):
    """The first rule that applies, or None. None means only that no rule applied."""
    last, first = before[-1] if before else "", after[0] if after else ""
    article = prefix.endswith("Al")
    written = unicodedata.normalize("NFC", token)
    if group == "A":
        return "to-thee"
    if key == ONE and last in LAM:
        return "was-not"
    if key == SIX and article and (HAMZA_ALEF in written or first in YOUR_LORD):
        return "am-i-not"
    if key == NO and (NO in before[-10:] + after[:10] or first in NOT_SO):
        return "no"
    if key == ALIF and (SHADDA in written or last in BEFORE_LETTER
                        or last in LETTER_NAME or first in LETTER_NAME):
        return "alif"
    if key == HUNDRED and SHADDA in written:
        return "turned-away"
    if key == TEN and prefix == "w" and lang == "ar":
        return "his-love"
    if key in DEAD and HAMZA_YEH not in written and HAMZA_MARK not in written:
        return "the-dead"
    if key == NINETY and lang == "ar":
        return "we-wish"
    if key == NINE and last in NEGATIVE:
        return "has-room"
    if key == SIX and not prefix and lang == "fa" and not cue:
        return "detached-is"
    if key == PILLAR and not article and lang == "fa" and not cue:
        return "pillar"
    if key in WEEKDAY and article and last in DAY:
        return "day-name"
    if group == "B" and key in ANYONE:
        return "anyone"
    return None


def other_word(hit):
    return hit.flag is not None and FLAGS[hit.flag][0] == "other" and not hit.cue


def analyse(tokens, lang, start=0, paragraph=1):
    """Every listed form in one paragraph, with its neighbours."""
    found, flat = [], None
    for i, token in enumerate(tokens):
        got = look_up(token)
        if got is None:
            continue
        if flat is None:
            flat = [normal(each) for each in tokens]
        value, key, prefix = got
        low, high = max(0, i - WINDOW), i + 1 + WINDOW
        before, after = flat[low:i], flat[i + 1:high]
        group = group_of(value, key, prefix, before)
        if (group in "FG") != (pilot.classify(flat[i])[0] == "instr"):
            raise SystemExit("the two designs disagree about a listed form: " + code(key))
        cue = number_cue(value, key, group, before, after)
        flag = rival_cue(token, lang, key, prefix, group, before, after, cue)
        found.append(Hit(start + i, paragraph, i + 1, token, value, key, prefix, group,
                         flag, cue, tokens[low:i], tokens[i + 1:high],
                         low > 0, high < len(tokens)))
    return found


# ------------------------------------------------------------------ input

Work = namedtuple("Work", "panel lang split total ends")


def load_works(raw):
    """The works study.py reads: one record per family, tagged Arabic or Persian."""
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as handle:
        panels = {row["pin"]: row["panel"].strip() for row in csv.DictReader(handle)}
    works, skipped = {}, 0
    with open(raw / "records.tsv", encoding="utf-8") as handle:
        for line in handle:
            cells = line.split()
            if len(cells) < 6 or cells[0] != cells[1] or cells[2] not in study.LANGS:
                continue
            count = int(cells[4])
            total = int(cells[5 + count]) if len(cells) > 5 + count else -1
            if len(cells) - 6 - count < max(total, 0) or total < 0:
                skipped += 1                       # study.py passes over these too
                continue
            works[cells[0]] = Work(panels.get(cells[0], "-"), cells[2], cells[3], total,
                                   frozenset(map(int, cells[5:5 + count])))
    return works, skipped


def read_text(raw, works):
    """One pass over the written words, checked against records.tsv."""
    hits, missed = defaultdict(list), Counter()
    done, latest, uneven = Counter(), {}, 0
    with open(raw / "forms.tsv", encoding="utf-8") as handle:
        for line in handle:
            cells = line.rstrip("\n").split("\t")
            work = works.get(cells[0])
            if work is None:
                continue
            tokens = [cell for cell in cells[2:] if cell]
            if not tokens:
                continue
            pin, paragraph = cells[0], int(cells[1])
            if paragraph <= latest.get(pin, 0):
                raise SystemExit("forms.tsv: paragraphs out of order in " + pin)
            latest[pin] = paragraph
            found = analyse(tokens, work.lang, done[pin], paragraph)
            if found:
                hits[pin].extend(found)
            missed.update(form for form in map(overlooked, tokens) if form)
            done[pin] += len(tokens)
            uneven += done[pin] not in work.ends
    for pin, work in works.items():
        if done[pin] != work.total:
            raise SystemExit("forms.tsv and records.tsv differ in length for " + pin)
    return dict(hits), missed, uneven


# ------------------------------------------------------------------ the two designs

def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def lay_out(pins, works):
    offset, length = {}, 0
    for pin in pins:
        offset[pin] = length
        length += works[pin].total
    return offset, length


def total_of(found):
    return sum(hit.value for hit in found)


def first_design(kept, offset, length):
    """study.py's choice of works. Returns words needed, pool sizes, ranked pool."""
    sizes, fielded, need, pool = {}, None, 0, []
    for opening, later in study.THRESHOLDS:
        need = opening + later
        pool = [pin for pin, found in kept.items() if len(found) >= need
                and offset[pin] + total_of(found[:need]) <= length]
        sizes["%d+%d" % (opening, later)] = len(pool)
        if fielded is None and len(pool) >= study.MIN_CANDIDATES:
            fielded = need, pool
    need, pool = fielded or (need, pool)
    ranked = sorted(pool, key=lambda pin: (-len(kept[pin]), -total_of(kept[pin]), digest(pin)))
    return need, sizes, ranked


def second_design(kept, works, offset, length):
    """pilot.py's choice of works, by author quota."""
    need, sizes, chosen = pilot.NEED, {}, []
    for panel in pilot.PANELS:
        pool = [pin for pin, found in kept.items()
                if works[pin].panel == panel and len(found) >= need
                and offset[pin] + found[0].at + total_of(found[:need]) < length]
        pool.sort(key=lambda pin: (-len(kept[pin]), -total_of(kept[pin][:need]), digest(pin)))
        sizes[panel] = len(pool)
        chosen += pool[:pilot.QUOTA[panel]]
    return need, sizes, chosen


def scenarios():
    yield "as run", lambda hit: True
    for name in GROUPS:
        yield "without " + name, lambda hit, name=name: hit.group != name
    yield "without flagged other words", lambda hit: not other_word(hit)
    yield "without anything flagged", lambda hit: hit.flag is None or hit.cue
    yield "F and G only", lambda hit: hit.group in "FG"
    yield "G only", lambda hit: hit.group == "G"


def steps(found, need):
    return [(hit.at, hit.value) for hit in found[:need]]


def sensitivity(hits, works):
    """Repeat both choices with some forms left out. Returns report and ranked pools."""
    report = {"first design": {}, "second design": {}}
    pins = sorted(works)
    quota_pins = [pin for pin in pins if works[pin].panel in pilot.PANELS]
    tape, quota_tape = lay_out(pins, works), lay_out(quota_pins, works)
    base, base_two, pools = None, None, {}

    def row(kept, need, sizes, chosen, first):
        first_need, first_kept, first_chosen = first
        return {
            "numbers": sum(map(len, kept.values())),
            "works with a number": sum(map(bool, kept.values())),
            "candidates": sizes, "numbers needed": need, "works chosen": chosen,
            "as-run works still chosen": len(set(first_chosen) & set(chosen)),
            "as-run works with the same first steps": sum(
                steps(first_kept[pin], first_need) == steps(kept[pin], first_need)
                for pin in first_chosen)}

    for name, keep in scenarios():
        kept = {pin: [hit for hit in hits.get(pin, ()) if keep(hit)] for pin in pins}
        need, sizes, ranked = first_design(kept, *tape)
        chosen = ranked[:study.MAX_CANDIDATES]
        base = base or (need, kept, chosen)
        pools[name] = ranked
        report["first design"][name] = row(kept, need, sizes, chosen, base)
        if name in ("as run", "without F", "without flagged other words"):
            kept = {pin: [hit for hit in kept[pin] if hit.group in "FG"] for pin in quota_pins}
            need, sizes, chosen = second_design(kept, works, *quota_tape)
            base_two = base_two or (need, kept, chosen)
            report["second design"][name] = row(kept, need, sizes, chosen, base_two)
    return report, pools, base


def cases(hits, works, pools, base):
    """The works the first design chose, and those that stop qualifying."""
    need, _, chosen = base
    cleaned = "without flagged other words"
    chosen_rows = []
    for place, pin in enumerate(chosen, 1):
        found = hits[pin]
        chosen_rows.append({
            "work": pin, "author": works[pin].panel, "rank as run": place,
            "numbers": len(found), "by group": dict(sorted(Counter(h.group for h in found).items())),
            "first steps by group": dict(sorted(Counter(h.group for h in found[:need]).items())),
            "first steps of one": sum(h.value == 1 for h in found[:need]),
            "first steps flagged as other words": sum(map(other_word, found[:need])),
            "rank " + cleaned: pools[cleaned].index(pin) + 1 if pin in pools[cleaned] else None,
            "rank with G only": pools["G only"].index(pin) + 1 if pin in pools["G only"] else None})
    kept = set(pools[cleaned])
    lost = [pin for pin in pools["as run"] if pin not in kept]
    return {
        "works chosen as run": chosen_rows,
        "candidates that stop qualifying " + cleaned: {
            "count": len(lost),
            "largest": [{"work": pin, "numbers": len(hits[pin]),
                         "flagged as other words": sum(map(other_word, hits[pin]))}
                        for pin in lost[:15]]}}


# ------------------------------------------------------------------ census

COLUMNS = ("group", "form", "prefix", "value", "tokens", "ar", "fa", "BB", "BH", "AB", "works",
           "other", "one", "cue", "conflict", "decisive", "first_steps")


def census(hits, works, pool, base):
    """One row per listed form, prefix and group; one tally per flag."""
    need, _, chosen = base
    rows, flags, values = defaultdict(Counter), defaultdict(Counter), {}
    per_work = {}
    for pin, found in hits.items():
        here, raised = Counter(), set()
        for hit in found:
            name = (hit.group, code(hit.key), hit.prefix or "-")
            values[name] = hit.value
            here[name] += 1
            rows[name].update(("tokens", works[pin].lang, works[pin].panel))
            rows[name]["cue"] += hit.cue
            if hit.flag:
                rows[name][FLAGS[hit.flag][0]] += 1
                rows[name]["conflict"] += hit.cue
                flags[hit.flag]["tokens"] += 1
                flags[hit.flag]["with a number cue"] += hit.cue
                raised.add(hit.flag)
        for name in here:
            rows[name]["works"] += 1
        for flag in raised:
            flags[flag]["works"] += 1
        per_work[pin] = here
    for pin in pool:
        for name, count in per_work[pin].items():
            rows[name]["decisive"] += len(hits[pin]) - count < need
    for pin in chosen:
        for hit in hits[pin][:need]:
            rows[hit.group, code(hit.key), hit.prefix or "-"]["first_steps"] += 1
            if hit.flag:
                flags[hit.flag]["first steps in chosen works"] += 1
    order = sorted(rows, key=lambda name: (-rows[name]["decisive"], -rows[name]["tokens"], name))
    table = [name + (values[name],) + tuple(rows[name][column] for column in COLUMNS[4:])
             for name in order]
    tally = {flag: dict(kind=kind, rule=rule, **{key: flags[flag][key] for key in (
        "tokens", "with a number cue", "works", "first steps in chosen works")})
             for flag, (kind, rule) in FLAGS.items()}
    return table, tally


# ------------------------------------------------------------------ sample

def seed(*parts):
    return digest("/".join(map(str, (VERSION,) + parts)))


def draw(hits, works):
    """A random sample of occurrences in each group, then one shuffled deck."""
    cards, sizes = [], {}
    for group, wanted in PLAN.items():
        frame = [(pin, hit) for pin, found in hits.items() if works[pin].split in OPEN_SPLITS
                 for hit in found if hit.group == group]
        frame.sort(key=lambda pair: seed(group, pair[0], pair[1].at))
        cards += frame[:wanted]
        sizes[group] = len(frame), min(wanted, len(frame))
    cards.sort(key=lambda pair: seed("order", pair[0], pair[1].at))
    return cards, sizes


def limits(total, size, yes):
    """Fewest and most of `total` that could be yes, given `yes` of `size` sampled.

    Exact, for sampling without replacement. Each side errs at most 1 time in SIDE.
    """
    whole = comb(total, size)

    def ways(real, counts):
        return sum(comb(real, i) * comb(total - real, size - i) for i in counts)

    low, high = 0, total
    while low < high:
        middle = (low + high) // 2
        if ways(middle, range(yes, size + 1)) * SIDE > whole:
            high = middle
        else:
            low = middle + 1
    fewest = low
    low, high = 0, total
    while low < high:
        middle = (low + high + 1) // 2
        if ways(middle, range(yes + 1)) * SIDE > whole:
            low = middle
        else:
            high = middle - 1
    return fewest, low


def group_report(hits, works, sizes):
    everywhere, reserved = Counter(), Counter()
    for pin, found in hits.items():
        for hit in found:
            everywhere[hit.group] += 1
            reserved[hit.group] += works[pin].split not in OPEN_SPLITS
    report = {}
    for group, meaning in GROUPS.items():
        total, size = sizes[group]
        report[group] = {
            "meaning": meaning, "occurrences": everywhere[group],
            "in the reserved split": reserved[group], "open to sampling": total,
            "cards": size, "cards short": PLAN[group] - size}
        if group == "A":
            report[group]["note"] = "settled by spelling; its cards are a check, not an estimate"
        elif size:
            report[group]["yes cards: [estimate, fewest, most]"] = {
                str(yes): [round(total * yes / size), *limits(total, size, yes)]
                for yes in range(size + 1)}
    return report


def packets(cards, sizes, works):
    deck, key = [], []
    for number, (pin, hit) in enumerate(cards, 1):
        work, (total, size) = works[pin], sizes[hit.group]
        deck.append({
            "card": number, "before": " ".join(hit.before), "marked word": hit.token,
            "after": " ".join(hit.after), "paragraph continues before": hit.more_before,
            "paragraph continues after": hit.more_after})
        key.append({
            "card": number, "work": pin, "author": work.panel, "language tag": work.lang,
            "split": work.split, "paragraph": hit.paragraph, "word in paragraph": hit.place,
            "word in work": hit.at + 1, "group": hit.group, "form": code(hit.key),
            "prefix removed": hit.prefix or "-", "step value": hit.value,
            "in second design": hit.group in "FG", "flag": hit.flag, "number cue": hit.cue,
            "occurrences this card stands for": round(total / size, 3)})
    return deck, key


# ------------------------------------------------------------------ constructed examples

def self_check():
    """Invented phrases, read before RAW is opened."""
    failed = []

    def expect(name, got, wanted):
        if got != wanted:
            failed.append("%s: %r, expected %r" % (name, got, wanted))

    def read(text, lang):
        return [(h.value, h.group, h.flag, h.cue) for h in analyse(text.split(), lang)]

    expect("to Thee", read("أتوب إليك", "ar"), [(1, "A", "to-thee", False)])
    expect("and to Thee", read("وإليك المصير", "ar"), [(1, "A", "to-thee", False)])
    expect("was not", read("ولم يك شيئا", "ar"), [(1, "B", "was-not", False)])
    expect("no one", read("لا يعرفه احد", "ar"), [(1, "B", "anyone", False)])
    expect("am I not", read("ألست بربكم", "ar"), [(6, "E", "am-i-not", False)])
    expect("nineteen", read("تسعة عشر", "ar"), [(9, "G", None, True), (10, "E", None, True)])
    expect("forty days", read("اربعين يوما", "ar"), [(40, "G", None, True)])
    expect("neither, nor", read("نه این و نه آن", "fa"), [(9, "D", "no", False)] * 2)
    expect("twenty-nine", read("بیست و نه روز", "fa"),
           [(20, "G", None, False), (9, "D", None, True)])
    expect("group sizes", sum(PLAN.values()), 40)
    expect("codes", len(CODES), 26)
    expect("distinct names", len({code(form) for form in study.CARDINALS}), len(study.CARDINALS))
    expect("rivals are kept forms", RIVAL - set(pilot.INSTR), frozenset())
    expect("full count", limits(10, 10, 3), (3, 3))
    expect("one of two", limits(2, 1, 1), (1, 2))
    expect("none seen", limits(100, 4, 0)[0], 0)
    if failed:
        raise SystemExit("constructed examples misread:\n" + "\n".join(map(ascii, failed)))


# ------------------------------------------------------------------ output

def file_digest(path):
    value = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def write_public(path, text, hidden):
    """Refuse anything but ASCII, and any absolute path of the run."""
    if not text.isascii() or any(each in text for each in hidden):
        raise SystemExit("refusing to write text or a path to " + path.name)
    path.write_text(text, encoding="ascii")


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B validate.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    if out.exists() and any(out.iterdir()):
        raise SystemExit("OUT must be absent or empty")
    self_check()

    works, skipped = load_works(raw)
    hits, missed, uneven = read_text(raw, works)
    report, pools, base = sensitivity(hits, works)
    table, flags = census(hits, works, pools["as run"], base)
    cards, sizes = draw(hits, works)
    deck, key = packets(cards, sizes, works)

    known = json.loads((Path(__file__).resolve().parent.parent / "spelling-check" / "summary.json").read_text(encoding="utf-8"))
    earlier = known["written-numbers"]["stages"]["letters"]
    as_run = report["first design"]["as run"]
    summary = {
        "version": VERSION,
        "note": "Cues are rules of thumb. Only the readers' answers can say how many are numbers.",
        "inputs": {
            "same files as probe.py read": {
                name: file_digest(raw / name) == known["sha256"][name]
                for name in ("records.csv", "records.tsv", "forms-index.tsv", "forms.tsv")},
            "works": len(works), "words": sum(work.total for work in works.values()),
            "malformed records passed over": skipped,
            "rows whose end is not in records.tsv": uneven},
        "compare with probe.py, stage 'letters'": {
            "numbers": [as_run["numbers"], earlier["numbers found"]],
            "works with a number": [as_run["works with a number"], earlier["works with a number"]],
            "candidates": [as_run["candidates"], earlier["candidates"]],
            "works chosen": [as_run["works chosen"], earlier["works"]]},
        "groups": group_report(hits, works, sizes),
        "flags": flags,
        "number spellings neither design lists": {
            code(form): count for form, count in missed.most_common()},
        "leaving forms out": report,
        "most affected works": cases(hits, works, pools, base),
        "cards": len(deck)}

    for name in ("public", "readers", "private"):
        (out / name).mkdir(parents=True)
    hidden = {str(raw.resolve()), str(out.resolve()), str(Path(__file__).resolve().parent)}
    write_public(out / "public" / "summary.json",
                 json.dumps(summary, ensure_ascii=False, indent=1) + "\n", hidden)
    write_public(out / "public" / "census.tsv",
                 "".join("\t".join(map(str, row)) + "\n" for row in [COLUMNS] + table), hidden)
    write_json(out / "readers" / "cards.json", {"questions": QUESTIONS, "cards": deck})
    write_json(out / "private" / "key.json", {
        "note": "Flags and cues are rules, not answers. Open after both readers finish.",
        "cards": key})
    print("cards:", len(deck))


if __name__ == "__main__":
    main()

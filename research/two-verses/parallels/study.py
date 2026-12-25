#!/usr/bin/env python3
"""BB00461 paragraph 8: look for a quotation of whatever its verses refer to.

Usage: python3 -B study.py RAW OUT

Reads   RAW/records.csv, RAW/forms.tsv, RAW/records.tsv
Writes  OUT/counts.json            counts only
        OUT/coordinates.tsv        positions and labels, no source text
        OUT/private_contexts.tsv   exact written words, for reading by hand

The word lists, windows and grades below are the ones fixed in proposal.md.
Python 3.9 standard library only. RAW/forms-index.tsv is not needed, because
no letter values are used.
"""

import csv
import json
import sys
import unicodedata
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import groupby
from operator import itemgetter
from pathlib import Path

REF_PIN = "BB00461"
REF_PARAGRAPH = 8
REF_TEXT = (
    "ثم خذ القلم من حکم القدم و اظهر تلک مائة و عدلها و ثلثها "
    "فی کتاب مرقوم علی حکم سید الاوام و اصل الجود و الکرم "
    "حجة الله علی العرب و العجم "
    "اکتب شعر الاول یوم الخمیس علی حریر الخضرآء مع عشر عینات "
    "و اجعله عندک "
    "ثم اکتب شعر الثانی فی یوم الثلثآء و اغسله بالمآء و اشربه علی حبک "
    "فان الله لو شآء یؤتی بذلک سؤلک انه علیم قدیر"
)

WINDOW = 150    # words either side of an anchor, within one record
ELLIPSIS = 40   # words after "first verse" in which a bare "second" counts
CONTEXT = 30    # words either side in the ordinary private contexts
GRAM = 4        # words in a verbatim-reuse sequence

# ---------------------------------------------------------------- spelling

FOLD = {
    "أ": "ا",  # alef with hamza above
    "إ": "ا",  # alef with hamza below
    "آ": "ا",  # alef with madda
    "ٱ": "ا",  # alef wasla
    "ى": "ی",  # alef maqsura
    "ي": "ی",  # Arabic yeh
    "ئ": "ی",  # yeh with hamza
    "ك": "ک",  # Arabic kaf
    "ؤ": "و",  # waw with hamza
    "ة": "ه",  # teh marbuta
    "ۃ": "ه",  # teh marbuta goal
    "ۀ": "ه",  # heh with yeh above
    "ہ": "ه",  # heh goal
    "ھ": "ه",  # heh doachashmee
    "ە": "ه",  # ae
    "ء": "",        # free-standing hamza
}


def normalise(token):
    """Fold spelling variants; drop marks, tatweel, digits, punctuation."""
    out = []
    for char in unicodedata.normalize("NFKC", token):
        char = FOLD.get(char, char)
        if char and unicodedata.category(char) in ("Lo", "Ll", "Lu"):
            out.append(char)
    return "".join(out)


REPEATED = set()  # normalised words made of one letter written 3+ times


class Normaliser(dict):
    def __missing__(self, token):
        value = normalise(token)
        if len(value) >= 3 and len(set(value)) == 1:
            REPEATED.add(value)
        self[token] = value
        return value


# ---------------------------------------------------------------- word lists


def forms(table):
    """{label: [words]} to {normalised form: label}, with common prefixes."""
    out = {}
    for label, words in table.items():
        for word in words:
            for joiner in ("", "و", "ف"):
                for prefix in ("", "ال", "ب", "بال", "ل", "لل", "ک", "کال"):
                    out.setdefault(normalise(joiner + prefix + word), label)
    return out


VERSE = forms({
    "shir": ["شعر"],
    "bayt": ["بیت"],
    "shatr": ["شطر"],
    "misra": ["مصرع", "مصراع"],
})
DUAL = forms({
    "bayt": ["بیتین", "بیتان"],
    "shir": ["شعرین"],
    "shatr": ["شطرین"],
    "misra": ["مصرعین", "مصراعین"],
})
FIRST = forms({"first": ["اول", "الاولی", "نخست"]})
SECOND = forms({"second": ["ثانی", "ثانیة", "دوم", "دویم"]})

COLOUR = forms({
    "green": ["خضراء", "اخضر", "سبز"],
    "other": [
        "بیضاء", "ابیض", "سفید",
        "صفراء", "اصفر", "زرد",
        "حمراء", "احمر", "سرخ",
        "سوداء", "اسود", "سیاه",
        "زرقاء", "ازرق",
    ],
})
SILK = forms({"silk": ["حریر", "دیباج", "سندس", "ابریشم"]})

LETTERS = forms({
    "alif": ["الفات"], "ba": ["باءات"], "ta": ["تاءات"], "tha": ["ثاءات"],
    "jim": ["جیمات"], "hha": ["حاءات"], "kha": ["خاءات"], "dal": ["دالات"],
    "dhal": ["ذالات"], "ra": ["راءات"], "zay": ["زایات"], "sin": ["سینات"],
    "shin": ["شینات"], "sad": ["صادات"], "dad": ["ضادات"], "tta": ["طاءات"],
    "zza": ["ظاءات"], "ain": ["عینات"], "ghayn": ["غینات"], "fa": ["فاءات"],
    "qaf": ["قافات"], "kaf": ["کافات"], "lam": ["لامات"], "mim": ["میمات"],
    "nun": ["نونات"], "ha": ["هاءات"], "waw": ["واوات"], "ya": ["یاءات"],
})
AIN_ONE = forms({"ain": ["عین"]})
AIN_ONE["ع"] = "ain"
SPRINGS = forms({"ain": ["عینا"]})
TWELVE = forms({"twelve": ["اثنتا", "اثنتی", "اثنا", "اثنی"]})

UNITS = ["ثلاث", "ثلث", "اربع", "خمس", "ست", "سبع", "ثمان", "ثمانی", "تسع",
         "عشر"]
NUMBER = forms({"number": UNITS + [unit + "ة" for unit in UNITS] + ["ده"]})
TEN = forms({"ten": ["عشر", "عشرة", "ده"]})

CUE = forms({"cue": ["هکذا", "صورته", "مثاله"]})

DAYHEAD = forms({"day": ["یوم", "لیلة"]})
THURSDAY = {normalise("الخمیس"), normalise("خمیس")}
TUESDAY = {normalise("الثلاثاء"), normalise("الثلثاء")}
SHANBIH = normalise("شنبه")
PERSIAN_DAY = {normalise("پنجشنبه"): "thu", normalise("سهشنبه"): "tue"}
PERSIAN_HEAD = {normalise("پنج"): "thu", normalise("سه"): "tue"}

FOUNDED = normalise("وضع")  # Quran 3:96, "the first House founded"

INTEREST = set()
for _table in (VERSE, DUAL, FIRST, SECOND, COLOUR, SILK, LETTERS, AIN_ONE,
               SPRINGS, CUE, DAYHEAD, PERSIAN_DAY, PERSIAN_HEAD):
    INTEREST.update(_table)

# These are counted, and shown as distances beside anchors, but are too
# general to list one by one.
UNLISTED = {"bare_second", "cue", "colour", "silk"}
# These are listed by position but need no reading.
POSITION_ONLY = {"day", "twelve_ain", "q3_96"}


# ---------------------------------------------------------------- detection


def find_events(tokens):
    """Return sorted (position, slot, label); position is 0-based."""
    events = []
    size = len(tokens)

    def at(index):
        return tokens[index] if 0 <= index < size else ""

    for i, token in enumerate(tokens):
        if not (token in INTEREST or len(token) == 1 or token in REPEATED):
            continue
        before, after = at(i - 1), at(i + 1)

        if token in VERSE:
            if after in FIRST:
                events.append((i, "first", VERSE[token]))
            elif after in SECOND:
                events.append((i, "second", VERSE[token]))
        if token in FIRST and after in VERSE and before not in VERSE:
            if VERSE[after] == "bayt" and at(i + 2) == FOUNDED:
                events.append((i, "q3_96", "bayt"))
            else:
                events.append((i, "first", VERSE[after]))
        if token in SECOND and before not in VERSE:
            if after in VERSE:
                events.append((i, "second", VERSE[after]))
            else:
                events.append((i, "bare_second", "second"))
        if token in DUAL:
            events.append((i, "dual", DUAL[token]))

        if token in COLOUR:
            events.append((i, "colour", COLOUR[token]))
        if token in SILK:
            events.append((i, "silk", "silk"))
        if token in CUE:
            events.append((i, "cue", "cue"))

        # A number word directly before a letter name. "Twelve springs"
        # (Quran 2:60, 7:160) uses the same words and is kept apart.
        ten = before in TEN
        twelve = ten and at(i - 2) in TWELVE
        if token in SPRINGS and twelve:
            events.append((i - 2, "twelve_ain", "ain"))
        elif token in LETTERS or token in AIN_ONE:
            label = LETTERS.get(token) or AIN_ONE[token]
            if label == "ain" and twelve:
                events.append((i - 2, "twelve_ain", "ain"))
            elif label == "ain" and ten:
                events.append((i - 1, "letters10", "ain"))
            elif token in LETTERS and before in NUMBER:
                events.append((i - 1, "lettersN", label))
            elif token in LETTERS:
                events.append((i, "letters_only", label))

        # A written-out row: one letter three or more times.
        if token in REPEATED:
            events.append((i, "run", token[0]))
        elif (len(token) == 1 and before != token
              and after == token and at(i + 2) == token):
            events.append((i, "run", token))

        if token in DAYHEAD:
            if after in THURSDAY:
                events.append((i, "day", "thu"))
            elif after in TUESDAY:
                events.append((i, "day", "tue"))
        elif token in PERSIAN_DAY:
            events.append((i, "day", PERSIAN_DAY[token]))
        elif token in PERSIAN_HEAD and after == SHANBIH:
            events.append((i, "day", PERSIAN_HEAD[token]))

    return sorted(events)


def nearest(near, position, slots, label=None):
    """Signed distance in words to the nearest matching event, or None."""
    gaps = [event[0] - position for event in near
            if event[1] in slots and (label is None or event[2] == label)]
    return min(gaps, key=lambda gap: (abs(gap), gap)) if gaps else None


def grade_anchors(events):
    """Grade each "first verse" and each "two verses" by what is near it."""
    graded = {}
    for position, slot, label in events:
        if slot not in ("first", "dual"):
            continue
        near = [e for e in events if abs(e[0] - position) <= WINDOW]
        second = nearest(near, position, ("second",), label)
        bare = [e[0] - position for e in near
                if e[1] == "bare_second" and 0 < e[0] - position <= ELLIPSIS]
        info = {
            "second": second if second is not None else (
                min(bare) if bare else None),
            "green": nearest(near, position, ("colour",), "green"),
            "other_colour": nearest(near, position, ("colour",), "other"),
            "silk": nearest(near, position, ("silk",)),
            "letters": nearest(near, position, ("letters10", "lettersN")),
            "example": nearest(near, position, ("run", "cue")),
            "thursday": nearest(near, position, ("day",), "thu"),
            "tuesday": nearest(near, position, ("day",), "tue"),
        }
        colour = (info["green"] is not None
                  or info["other_colour"] is not None)
        letters = info["letters"] is not None
        example = info["example"] is not None
        if slot == "dual":
            info["pair"] = "dual"
            info["grade"] = ("dual_partial" if colour or letters
                             else "dual_only")
        elif info["second"] is None:
            info["pair"] = "none"
            info["grade"] = "no_pair"
        else:
            info["pair"] = "strict" if second is not None else "elliptic"
            if colour and letters and example:
                info["grade"] = "complete"
            elif colour or letters:
                info["grade"] = "partial"
            else:
                info["grade"] = "pair_only"
        graded[(position, slot, label)] = info
    return graded


# ---------------------------------------------------------------- reuse


def reuse_stream(tokens):
    """(position, word) with "and" removed, whether written apart or joined."""
    out = []
    for i, token in enumerate(tokens):
        if not token or token == "و":
            continue
        if len(token) >= 3 and token[0] == "و":
            token = token[1:]
        out.append((i, token))
    return out


ANCHOR_WORDS = {normalise(word) for word in (
    "عدلها", "ثلثها", "شعر", "الخمیس", "حریر", "الخضراء", "عینات",
    "الثلثاء")}


def build_grams():
    """{four words: (serial, first word's number in paragraph 8, anchored)}"""
    stream = reuse_stream([normalise(t) for t in REF_TEXT.split()])
    printed = [word for _, word in stream]
    # The transcription has al-awam; al-anam is the expected word.
    expected = [normalise("الانام") if word == normalise("الاوام") else word
                for word in printed]
    grams = {}
    for words in (printed, expected):
        for k in range(len(words) - GRAM + 1):
            gram = tuple(words[k:k + GRAM])
            grams.setdefault(gram, (k + 1, stream[k][0] + 1,
                                    bool(ANCHOR_WORDS.intersection(gram))))
    return grams


def find_reuse(tokens, grams, starts):
    stream = reuse_stream(tokens)
    words = [word for _, word in stream]
    hits = []
    for k in range(len(words) - GRAM + 1):
        if words[k] in starts:
            found = grams.get(tuple(words[k:k + GRAM]))
            if found:
                hits.append((stream[k][0], found))
    return hits


# ---------------------------------------------------------------- controls

EXPECTED = [
    (33, "first", "shir"), (35, "day", "thu"), (38, "silk", "silk"),
    (39, "colour", "green"), (41, "letters10", "ain"),
    (48, "second", "shir"), (51, "day", "tue"),
]


def check(condition, message):
    if not condition:
        raise SystemExit("built-in check failed: " + message)


def built_in_checks():
    """Small checks on quoted or invented word strings, before any corpus."""
    norm = Normaliser()

    def events_in(text):
        return find_events([norm[t] for t in text.split()])

    events = events_in(REF_TEXT)
    check(events == EXPECTED, "paragraph 8 gives %r" % (events,))
    grades = [i["grade"] for i in grade_anchors(events).values()]
    check(grades == ["partial"], "paragraph 8 grades as %r" % (grades,))

    # Invented strings, not quotations: a full match and three non-matches.
    full = events_in("البیت الاول اخضر عشر عینات هکذا ع ع ع و البیت الثانی")
    grades = [i["grade"] for i in grade_anchors(full).values()]
    check(grades == ["complete"], "full example grades as %r" % (grades,))
    slots = [e[1] for e in events_in("اثنتا عشرة عینا")]
    check(slots == ["twelve_ain"], "twelve springs gives %r" % (slots,))
    slots = [e[1] for e in events_in("اول بیت وضع للناس")]
    check(slots == ["q3_96"], "first House gives %r" % (slots,))
    check(events_in("ع ع") == [], "a double letter must not be a row")


# ---------------------------------------------------------------- input


def read_forms(path, notes):
    """Yield (pin, paragraph number, written words)."""
    with path.open(encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            line = line.rstrip("\r\n")
            if not line.strip():
                notes["blank_rows"] += 1
                continue
            pin, paragraph, *words = line.split("\t")
            while words and not words[-1]:
                words.pop()
            yield pin, int(paragraph), words


def compare_records_tsv(path, endings):
    """Compare paragraph endings here with those in records.tsv."""
    result = Counter()
    with path.open(encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            head = line.rstrip("\r\n").split(" ", 5)
            try:
                count = int(head[4])
                tail = head[5].split(" ", count + 1)
                theirs = [int(value) for value in tail[:count]]
            except (IndexError, ValueError):
                result["unparsed"] += 1
                continue
            same = theirs == endings.get(head[0])
            result["same" if same else "different"] += 1
    return dict(result)


def new_table():
    return defaultdict(lambda: defaultdict(
        lambda: {"events": 0, "records": set(), "families": set()}))


def tally(table, key, group, pin, family):
    cell = table[key][group]
    cell["events"] += 1
    cell["records"].add(pin)
    cell["families"].add(family)


def as_counts(table):
    return {key: {group: {"events": cell["events"],
                          "records": len(cell["records"]),
                          "families": len(cell["families"])}
                  for group, cell in sorted(table[key].items())}
            for key in sorted(table)}


def show(value):
    return "" if value is None else str(value)


# ---------------------------------------------------------------- main

DISTANCES = ["second", "green", "other_colour", "silk", "letters", "example",
             "thursday", "tuesday"]
PLACE = ["pin", "family", "panel", "lang", "split", "paragraph", "word"]


def main(argv):
    if len(argv) != 3:
        print("usage: python3 -B study.py RAW OUT", file=sys.stderr)
        return 2
    raw_dir, out_dir = Path(argv[1]), Path(argv[2])
    if raw_dir.resolve() == out_dir.resolve():
        print("OUT must differ from RAW", file=sys.stderr)
        return 2
    built_in_checks()

    with (raw_dir / "records.csv").open(encoding="utf-8-sig",
                                        newline="") as handle:
        meta = {row["pin"]: row for row in csv.DictReader(handle)}
    ref_family = meta.get(REF_PIN, {}).get("family") or REF_PIN

    grams = build_grams()
    starts = {gram[0] for gram in grams}
    gram_info = {serial: (word, anchored)
                 for serial, word, anchored in grams.values()}
    gram_families = defaultdict(set)

    norm = Normaliser()
    notes = Counter()
    slots, grades, reuse, size = (new_table() for _ in range(4))
    words_by_group = Counter()
    endings = {}
    coordinates, contexts = [], []
    control = {"reference_record_found": False}

    rows = read_forms(raw_dir / "forms.tsv", notes)
    for pin, paragraphs in groupby(rows, key=itemgetter(0)):
        written, begins, numbers, ends = [], [], [], []
        for _, number, words in paragraphs:
            begins.append(len(written))
            numbers.append(number)
            written.extend(words)
            ends.append(len(written))
        if pin in endings:
            notes["records_in_more_than_one_block"] += 1
        endings[pin] = ends

        row = meta.get(pin)
        if row is None:
            notes["records_missing_from_records_csv"] += 1
            row = {}
        elif (row.get("words") or "").isdigit() \
                and int(row["words"]) != len(written):
            notes["records_with_other_word_total_in_records_csv"] += 1
        family = row.get("family") or pin
        panel = row.get("panel") or "?"
        group = "reference_family" if family == ref_family else panel
        tally(size, "all", group, pin, family)
        words_by_group[group] += len(written)

        tokens = [norm[word] for word in written]

        def place(position):
            k = bisect_right(begins, position) - 1
            return [pin, family, panel, row.get("lang") or "-",
                    row.get("split") or "-", numbers[k],
                    position - begins[k] + 1]

        def quote(position, reach):
            out = []
            low = max(0, position - reach)
            for i in range(low, min(len(written), position + reach + 1)):
                k = bisect_right(begins, i) - 1
                if i == low or i == begins[k]:
                    out.append("[%d]" % numbers[k])
                out.append(written[i])
            return " ".join(out)

        events = find_events(tokens)
        graded = grade_anchors(events)
        for event in events:
            position, slot, label = event
            tally(slots, slot, group, pin, family)
            tally(slots, slot + ":" + label, group, pin, family)
            if slot in UNLISTED:
                continue
            info = graded.get(event, {})
            grade = info.get("grade", "")
            if grade:
                tally(grades, grade, group, pin, family)
            where = place(position)
            coordinates.append(
                where + [slot, label, grade, info.get("pair", "")]
                + [show(info.get(name)) for name in DISTANCES])
            if slot in POSITION_ONLY:
                continue
            wide = grade in ("complete", "partial", "dual_partial")
            contexts.append(
                where + [slot, label, grade,
                         quote(position, WINDOW if wide else CONTEXT),
                         "", "", ""])

        for position, (serial, _, anchored) in find_reuse(tokens, grams,
                                                          starts):
            if pin == REF_PIN:
                continue
            kind = "anchored" if anchored else "formulaic"
            tally(reuse, kind, group, pin, family)
            if family != ref_family:
                gram_families[serial].add(family)
            if anchored:
                where = place(position)
                coordinates.append(where + ["reuse", str(serial), "", ""]
                                   + [""] * len(DISTANCES))
                contexts.append(where + ["reuse", str(serial), "",
                                         quote(position, CONTEXT),
                                         "", "", ""])

        if pin == REF_PIN and REF_PARAGRAPH in numbers:
            k = numbers.index(REF_PARAGRAPH)
            low, high = begins[k], ends[k]
            here = [(p - low, s, l) for p, s, l in events if low <= p < high]
            wanted = {(s, l) for _, s, l in EXPECTED}
            control = {
                "reference_record_found": True,
                "same_words_as_supplied_text": tokens[low:high] == [
                    norm[t] for t in REF_TEXT.split()],
                "same_positions": here == EXPECTED,
                "all_expected_terms_found": wanted <= {
                    (s, l) for _, s, l in here},
                "grades_in_paragraph_8": sorted(
                    info["grade"] for (p, _, _), info in graded.items()
                    if low <= p < high),
            }

    control["passed"] = bool(
        control.get("all_expected_terms_found")
        and control.get("grades_in_paragraph_8") == ["partial"])

    def outside(table, key):
        found = set()
        if key in table:
            for group, cell in table[key].items():
                if group != "reference_family":
                    found |= cell["families"]
        return len(found)

    to_read = {
        "complete": outside(grades, "complete"),
        "partial": outside(grades, "partial"),
        "dual_partial": outside(grades, "dual_partial"),
        "ten_ayns": outside(slots, "letters10"),
        "anchored_reuse": outside(reuse, "anchored"),
    }
    if not control["passed"]:
        outcome = "not_assessed_control_failed"
    elif to_read["complete"]:
        outcome = "complete_candidates_to_read"
    elif any(to_read.values()):
        outcome = "partial_candidates_to_read"
    else:
        outcome = "failed_trace_in_this_corpus"

    summary = {
        "outcome_before_reading": outcome,
        "families_to_read_outside_reference_family": to_read,
        "control": control,
        "settings": {"window": WINDOW, "ellipsis": ELLIPSIS,
                     "context": CONTEXT, "gram": GRAM},
        "input": {
            "size": as_counts(size).get("all", {}),
            "words": dict(sorted(words_by_group.items())),
            "notes": dict(sorted(notes.items())),
            "paragraph_endings_against_records_tsv": compare_records_tsv(
                raw_dir / "records.tsv", endings),
        },
        "terms": as_counts(slots),
        "anchor_grades": as_counts(grades),
        "reuse": as_counts(reuse),
        "reuse_by_sequence": [
            {"serial": serial, "first_word_in_paragraph_8": word,
             "anchored": anchored,
             "families_outside": len(gram_families[serial])}
            for serial, (word, anchored) in sorted(gram_info.items())],
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "counts.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=1)
        handle.write("\n")

    def write_table(path, header, table):
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow(header)
            writer.writerows(table)

    write_table(out_dir / "coordinates.tsv",
                PLACE + ["slot", "label", "grade", "pair"] + DISTANCES,
                coordinates)
    private = out_dir / "private_contexts.tsv"
    write_table(private,
                PLACE + ["slot", "label", "grade", "context",
                         "verse_given_in_record", "source_named", "decision"],
                contexts)
    private.chmod(0o600)

    print("outcome before reading:", outcome)
    print("control passed:", control["passed"])
    for name, count in to_read.items():
        print("families to read, %s: %d" % (name, count))
    print("positions listed:", len(coordinates))
    print("private contexts:", len(contexts))
    return 0 if control["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

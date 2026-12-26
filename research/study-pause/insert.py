#!/usr/bin/env python3
"""Find prayers that a text presents as already composed, and other copies of them.

    python3 -B insert.py RAW OUT
    python3 -B insert.py RAW OUT --show BH00085:42-58

The second form prints written words to the terminal and saves nothing.
The rules and their reasons are in insert.md. Standard library only, offline.
Output files hold coordinates, counts, hashes and shelfmarks, never source text.
"""

import csv
import hashlib
import html
import json
import random
import re
import sys
import unicodedata
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path

VERSION = "insert-1"
SEED = "insert-1:"

# ---- Rules fixed before any run -------------------------------------------

K = 6                 # words in a shared sequence
MAX_FAMILIES = 4      # a sequence found in more families is a formula
MAX_REPEAT = 3        # a sequence repeated more often in one text is a refrain
MAX_GAP = 60          # largest gap between shared runs in one alignment
MAX_RUNS = 1500       # longest runs kept for one alignment

MIN_SPAN = 40         # shortest prayer, and fewest shared words, considered
MAX_SPAN = 4000       # longer stretches are not treated as one prayer
MARK_GAP = 25         # words allowed between signs of address to God
CALL_GAP = 60         # words allowed since the last explicit call to God
TAIL = 12             # words kept after the last sign, for a closing formula

MIN_RUN = 12          # longest unbroken shared run
LONG_RUN = 30         # a run this long can stand in for rare sequences
MIN_RARE = 4          # separate rare six-word sequences
MIN_DENSITY = 0.6     # shared words / length of the shared stretch
MIN_OF_PRAYER = 0.5   # shared words / words in the prayer
MIN_OF_OTHER = 0.8    # shared words / words in the other text

FLANK = 60            # words before the prayer that should NOT be shared
SAME_PASSAGE = 0.5    # share of those words that marks a copy of the passage
RECORD_EDGE = 6       # tolerance at the edge of a whole text
PARAGRAPH_EDGE = 2    # tolerance at the edge of a paragraph
START_EDGE = 12       # tolerance at the start of the prayer in the host

CUE_PARAGRAPHS = 5    # an announcement may stand this far before the prayer
CUE_WORDS = 600

CONTRASTS = 100       # unrelated prayers compared with each candidate
MIN_CONTRASTS = 20
CONTROLS = 3          # unannounced prayers matched to each announced one
LENGTH_RATIO = 1.5
MIN_SETS = 20
PLANTS = 100
PLANT_RATES = (0.05, 0.10, 0.15)
MIN_SENSITIVITY = 0.8
WIDE_SHARE = 0.4

RULES = (
    "K", "MAX_FAMILIES", "MAX_REPEAT", "MAX_GAP", "MAX_RUNS", "MIN_SPAN",
    "MAX_SPAN", "MARK_GAP", "CALL_GAP", "TAIL", "MIN_RUN", "LONG_RUN",
    "MIN_RARE", "MIN_DENSITY", "MIN_OF_PRAYER", "MIN_OF_OTHER", "FLANK",
    "SAME_PASSAGE", "RECORD_EDGE", "PARAGRAPH_EDGE", "START_EDGE",
    "CUE_PARAGRAPHS", "CUE_WORDS", "CONTRASTS", "MIN_CONTRASTS", "CONTROLS",
    "LENGTH_RATIO", "MIN_SETS", "PLANTS", "PLANT_RATES", "MIN_SENSITIVITY",
    "WIDE_SHARE")

# Coordinates supplied with the request. They were not chosen by this script.
DECLARED = (
    ("D1", "BH00085", 38, 38, "notice"),
    ("D2", "BH00085", 42, 58, "prayer"),
    ("D3", "BH00018", 73, 76, "instruction"),
)

INVENTORY = {"rows": 11907, "Recipient": 9210, "Manuscripts": 10318,
             "Date": 8788, "Title": 379}

# ---- Spelling and word classes --------------------------------------------

LETTERS = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ی": "ي", "ئ": "ي",
    "ؤ": "و", "ة": "ه", "ۀ": "ه", "ہ": "ه", "ک": "ك", "گ": "ك",
    "پ": "ب", "چ": "ج", "ژ": "ز", "ـ": None,
})


def bare(word):
    """Remove vowel marks, joiners and the lengthening stroke. Keep letters."""
    word = unicodedata.normalize("NFKC", word)
    return "".join(c for c in word
                   if unicodedata.category(c) not in ("Mn", "Cf") and c != "ـ")


def fold(word):
    """Search spelling used for the cue words and the vocabulary alike."""
    return bare(word).translate(LETTERS)


def wordset(text):
    return frozenset(fold(word) for word in text.split())


CALL, LORD, ILAHI, VOCATIVE, SAY, WEAK = 1, 2, 4, 8, 16, 32
PRAYER, SEND, REVEAL, RECITE = 64, 128, 256, 512
PRIOR, BEFORE, FROM, AFTER, OPENER = 1024, 2048, 4096, 8192, 16384
ADDRESS = CALL | LORD | ILAHI | WEAK

BIT_NAMES = {
    CALL: "call", LORD: "lord", ILAHI: "my_god", VOCATIVE: "vocative",
    SAY: "say", WEAK: "second_person", PRAYER: "prayer_noun", SEND: "send",
    REVEAL: "reveal", RECITE: "recite", PRIOR: "earlier", BEFORE: "before",
    FROM: "from", AFTER: "after", OPENER: "opener",
}

# (class, words, prefixes that may be written together with the word)
CLASSES = (
    (CALL, wordset("اللهم سبحانک خدایا پروردگارا الها"), ("و", "ف")),
    (LORD, wordset("الهی اله رب ربی ربنا الهنا محبوبی مقصودی سیدی مولائی "
                   "مولای مالک پروردگار"), ()),
    (ILAHI, wordset("الهی"), ("و",)),
    (VOCATIVE, wordset("یا ای فیا ویا ایا"), ()),
    (SAY, wordset("قل فقل وقل بگو"), ()),
    (WEAK, wordset("لک بک منک الیک علیک عنک انک فیک عندک انت اسئلک اسالک "
                   "تو ترا توئی توست"), ("و",)),
    (WEAK, wordset("فضلک رحمتک امرک اسمک حبک عبدک عبادک جودک کرمک عنایتک "
                   "الطافک قدرتک سلطانک وجهک بابک ایامک ذکرک ثنائک اولیائک "
                   "احبائک رضائک ارادتک مشیتک"), ("و", "ف", "ب", "ل")),
    (PRAYER, wordset("مناجات مناجاتی مناجاتها مناجاة دعا دعاء دعائی ادعیه "
                     "زیارتی زیارتنامه"), ("و", "ب", "ال", "بال", "لل")),
    (SEND, wordset("ارسال ارسلنا ارسلناه ارسلناها ارسل ارسلت فرستادیم "
                   "فرستادم فرستاده فرستاد"), ("و", "ف")),
    (REVEAL, wordset("نازل نازله نزل نزلت نزلنا نزلناه نزلناها انزلنا "
                     "انزلناه انزلناها انزل انزله مرقوم مسطور جاری صادر "
                     "ظاهر کتبنا"), ("و", "ف")),
    (RECITE, wordset("بخوان بخوانید بخوانند بخواند قرائت تلاوت اقرء اقرأ "
                     "اقراء اقرؤا اقرئوا"), ("و", "ف")),
    (PRIOR, wordset("قبلا سابقا سابق پیشتر"), ("و",)),
    (BEFORE, wordset("قبل پیش"), ()),
    (FROM, wordset("از من سنین ایام چندی"), ("و",)),
    (AFTER, wordset("بعد"), ("و",)),
    (OPENER, wordset("قل فقل یا ای لک الحمد سبحانک"), ()),
)


def flag_word(key):
    flags = 0
    for bit, words, prefixes in CLASSES:
        if key in words or any(key.startswith(p) and key[len(p):] in words
                               for p in prefixes):
            flags |= bit
    return flags


# ---- Announcements and prayers --------------------------------------------

def any_near(marks, at, reach, bits):
    low, high = max(0, at - reach), min(len(marks), at + reach + 1)
    return any(marks[i] & bits for i in range(low, high))


def speaks_of_before(marks, at):
    """True for 'earlier', false for 'on behalf of' and 'before and after'."""
    mark = marks[at]
    if mark & PRIOR:
        return any_near(marks, at, 8, REVEAL | SEND)
    if not mark & BEFORE:
        return False
    joined = (at > 0 and marks[at - 1] & FROM) or (
        at + 1 < len(marks) and marks[at + 1] & FROM)
    if not joined:
        return False
    if any(marks[i] & AFTER for i in range(at + 1, min(len(marks), at + 4))):
        return False
    return any_near(marks, at, 3, REVEAL | SEND)


RANK = {"prior": 1, "sent": 2, "recite": 3}


def find_cues(marks):
    """Return (word position, label) for each announcement of a prayer."""
    found = []
    for at, mark in enumerate(marks):
        if not mark & PRAYER:
            continue
        window = range(max(0, at - 16), min(len(marks), at + 17))
        if any(speaks_of_before(marks, i) for i in window):
            label = "prior"
        elif any_near(marks, at, 10, SEND):
            label = "sent"
        elif any_near(marks, at, 8, RECITE):
            label = "recite"
        else:
            continue
        if found and found[-1][1] == label and at - found[-1][0] <= 16:
            continue
        found.append((at, label))
    return found


def calls_on_god(marks, at):
    """An explicit call. 'Divine' as a Persian adjective does not qualify."""
    mark = marks[at]
    before = marks[at - 1] if at else 0
    after = marks[at + 1] if at + 1 < len(marks) else 0
    if mark & CALL:
        return True
    if mark & LORD and before & VOCATIVE:
        return True
    return bool(mark & ILAHI and (after & ILAHI or before & (ILAHI | SAY | CALL)))


def prayer_spans(marks, ends):
    """Return (begin, end) stretches that address God, by nearness of signs."""
    found = []

    def close(cluster):
        first, _, last, calls, signs = cluster
        floor = found[-1][1] if found else 0
        begin, steps = max(first, floor), 0
        while begin > floor and steps < 3 and marks[begin - 1] & OPENER:
            begin -= 1
            steps += 1
        end = min(ends[bisect_right(ends, last)], last + 1 + TAIL)
        if calls >= 2 and signs >= 4 and end - begin >= MIN_SPAN:
            found.append((begin, end))

    cluster = None        # first call, last call, last sign, calls, signs
    for at, mark in enumerate(marks):
        if not mark & ADDRESS:
            continue
        call = calls_on_god(marks, at)
        if not call and not mark & WEAK:
            continue
        if cluster and (at - cluster[2] > MARK_GAP
                        or (not call and at - cluster[1] > CALL_GAP)):
            close(cluster)
            cluster = None
        if cluster is None:
            if call:
                cluster = [at, at, at, 1, 1]
            continue
        if call:
            cluster[1] = at
            cluster[3] += 1
        cluster[2] = at
        cluster[4] += 1
    if cluster:
        close(cluster)
    return found


def link_cue(cues, begin, floor, ends):
    """The strongest, then nearest, announcement before a prayer."""
    paragraph, best = bisect_right(ends, begin), ("", None)
    for at, label in cues:
        if not floor - TAIL <= at < begin or begin - at > CUE_WORDS:
            continue
        if paragraph - bisect_right(ends, at) > CUE_PARAGRAPHS:
            continue
        if best[1] is None or RANK[label] <= RANK[best[0]]:
            best = (label, at)
    return best


# ---- Shared wording -------------------------------------------------------

def grams(words, begin, end, bits):
    """Yield (position, exact key) for each six-word sequence in the range."""
    mask = (1 << (bits * K)) - 1
    key = run = 0
    for i in range(begin, end):
        word = words[i]
        if not word:
            key = run = 0
            continue
        key = ((key << bits) | word) & mask
        run += 1
        if run >= K:
            yield i - K + 1, key


def positions_of(words, begin, end, bits):
    places = defaultdict(list)
    for at, key in grams(words, begin, end, bits):
        places[key].append(at)
    return places


def shared_seeds(positions, words, bits):
    """Pairs of positions with the same six words, refrains left out."""
    here = defaultdict(list)
    for w, key in grams(words, 0, len(words), bits):
        if key in positions:
            here[key].append(w)
    seeds = []
    for key, ws in here.items():
        qs = positions[key]
        if len(qs) <= MAX_REPEAT and len(ws) <= MAX_REPEAT:
            seeds.extend((q, w) for q in qs for w in ws)
    return seeds


def align(q_words, w_words, seeds):
    """Best ordered chain of exact runs, as (position, position, length)."""
    runs, reached = [], {}
    for q, w in sorted(set(seeds), key=lambda s: (s[0] - s[1], s[0])):
        if q < reached.get(q - w, -1):
            continue
        a, b = q, w
        while a and b and q_words[a - 1] and q_words[a - 1] == w_words[b - 1]:
            a, b = a - 1, b - 1
        e, f = q, w
        while (e < len(q_words) and f < len(w_words)
               and q_words[e] and q_words[e] == w_words[f]):
            e, f = e + 1, f + 1
        reached[q - w] = e
        runs.append((a, b, e - a))
    if not runs:
        return []
    runs.sort(key=lambda r: (-r[2], r[0], r[1]))
    runs = sorted(runs[:MAX_RUNS])
    best, back = [], []
    for i, (a, b, n) in enumerate(runs):
        score, previous = n, -1
        for j in range(i):
            c, d, m = runs[j]
            over = max(c + m - a, d + m - b, 0)
            if b <= d or over >= n:
                continue
            if a - (c + m) > MAX_GAP or b - (d + m) > MAX_GAP:
                continue
            if best[j] + n - over > score:
                score, previous = best[j] + n - over, j
        best.append(score)
        back.append(previous)
    i = best.index(max(best))
    chain = []
    while i >= 0:
        chain.append(runs[i])
        i = back[i]
    kept = []
    for q, w, n in reversed(chain):
        if kept:
            pq, pw, pn = kept[-1]
            over = max(pq + pn - q, pw + pn - w, 0)
            q, w, n = q + over, w + over, n - over
        kept.append((q, w, n))
    return kept


def disjoint(seeds, runs):
    """Non-overlapping shared sequences that lie inside the aligned runs."""
    picked, free = [], 0
    for q, w in sorted(set(seeds)):
        if q < free:
            continue
        if any(q - w == a - b and a <= q and q + K <= a + n for a, b, n in runs):
            picked.append((q, w))
            free = q + K
    return picked


def text_rule(inside, matched, longest, rare, span_words, other_words, stretch):
    return (inside >= MIN_SPAN and longest >= MIN_RUN
            and (rare >= MIN_RARE or longest >= LONG_RUN)
            and matched >= MIN_DENSITY * stretch
            and (inside >= MIN_OF_PRAYER * span_words
                 or matched >= MIN_OF_OTHER * other_words))


def sizes(runs, begin, end):
    """Shared words in the prayer, all shared words, longest run, stretch."""
    inside = sum(max(0, min(q + n, end) - max(q, begin)) for q, _, n in runs)
    matched = sum(n for _, _, n in runs)
    longest = max(n for _, _, n in runs)
    last = runs[-1]
    stretch = max(last[0] + last[2] - runs[0][0], last[1] + last[2] - runs[0][1])
    return inside, matched, longest, stretch


# ---- Catalogue ------------------------------------------------------------

def visible(value):
    return html.unescape(re.sub(r"<[^>]+>", " ", value or ""))


def plain(value):
    value = unicodedata.normalize("NFD", visible(value))
    return " ".join("".join(c for c in value if not unicodedata.combining(c)
                            and c not in "‘’ʿʾ'`").lower().split())


LOCATION = re.compile(r"^(\d+)[a-z]?(?:\.\d+)?(?:(-)(\d*)[a-z]?(?:\.\d+)?)?$")


def parse_copy(entry):
    """Return (codex, kind, first, last). last is None for an open range."""
    item = re.match(r"^(.+)#(\d+)[a-z]*$", entry)
    if item:
        return item.group(1), "item", int(item.group(2)), int(item.group(2))
    if ":" in entry:
        codex, location = entry.split(":", 1)
    elif "." in entry:
        codex, location = entry.rsplit(".", 1)
    else:
        return None
    match = LOCATION.match(location.lower())
    if not match or not codex:
        return None
    first, last = int(match.group(1)), None
    if match.group(2):
        last = int(match.group(3) or first)
        if last < first:
            last = None
    return codex, "page", first, last


def copies_of(value):
    """Return ([(entry, parsed)], entries with digits that were not parsed)."""
    parsed, unread = [], 0
    for entry in re.split(r"[\s,;|]+", visible(value)):
        entry = entry.strip(".")
        if not any(c.isdigit() for c in entry):
            continue
        result = parse_copy(entry)
        if result:
            parsed.append((entry, result))
        else:
            unread += 1
    return parsed, unread


def compare_copies(host, other):
    """Compare by whole page, so a shared page counts against separateness."""
    if not host or not other:
        return "not_listed"
    order = {"separate": 0, "unclear": 1, "nested": 2}
    states = []
    for _, (codex, kind, first, _) in other:
        state = "separate"
        for _, (h_codex, h_kind, h_first, h_last) in host:
            if h_codex != codex:
                continue
            if h_kind != kind:
                now = "unclear"
            elif h_last is None:
                now = "nested" if first == h_first else "unclear"
            else:
                now = "nested" if h_first <= first <= h_last else "separate"
            if order[now] > order[state]:
                state = now
        states.append(state)
    return min(states, key=order.get)


def years(value):
    """Gregorian years only. '1863-68' is a range, '1882-03' is a month."""
    found = []
    for year, tail in re.findall(r"\b(1[89]\d\d)(?:\s*[-–/]\s*(\d\d))?\b",
                                 visible(value)):
        found.append(int(year))
        if tail and int(tail) > 12 and int(tail) > int(year) % 100:
            found.append(int(year) // 100 * 100 + int(tail))
    return (min(found), max(found)) if found else None


def compare_dates(host, other):
    if not host or not other:
        return "unknown"
    if other[1] < host[0]:
        return "earlier"
    return "later" if other[0] > host[1] else "overlap"


def flagged(value):
    return visible(value).strip().lower() not in ("", "0", "no", "n", "false", "-")


def mentions(row, *codes):
    return any(code in value for value in row.values()
               if isinstance(value, str) for code in codes)


# ---- Loading --------------------------------------------------------------

class Text:
    __slots__ = ("pin", "family", "panel", "lang", "ends", "words", "marks",
                 "number", "group")


def load_vocabulary(path):
    match_of, marks_of, names, numbers = {}, {}, [""], {}
    seen = Counter()
    with open(path, encoding="utf-8-sig") as handle:
        for line in handle:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) < 3:
                continue
            key = fold(parts[2])
            name = key.replace("ء", "")
            number = 0
            if any("ء" <= c <= "ۓ" for c in name):
                if name not in numbers:
                    numbers[name] = len(names)
                    names.append(name)
                number = numbers[name]
            flags = flag_word(key)
            match_of[parts[0]], marks_of[parts[0]] = number, flags
            for bit, label in BIT_NAMES.items():
                if flags & bit:
                    seen[label] += 1
    return match_of, marks_of, names, seen


def load_texts(path, match_of, marks_of, listing, notes):
    texts = []
    with open(path, encoding="utf-8-sig") as handle:
        for line in handle:
            parts = line.split()
            if not parts:
                continue
            try:
                count = int(parts[4])
                ends = [int(x) for x in parts[5:5 + count]]
                total = int(parts[5 + count])
            except (IndexError, ValueError):
                notes["malformed_records"] += 1
                continue
            ids = parts[6 + count:]
            ordered = all(a <= b for a, b in zip(ends, ends[1:]))
            if (not total or not ends or not ordered or ends[-1] != total
                    or len(ids) != total):
                notes["malformed_records"] += 1
                continue
            text = Text()
            text.pin, text.family, text.lang = parts[0], parts[1], parts[2]
            listed = listing.get(text.pin, {})
            text.panel = listed.get("panel") or text.pin[:2]
            text.ends = ends
            text.words = array("I", [match_of.get(x, 0) for x in ids])
            text.marks = array("H", [marks_of.get(x, 0) for x in ids])
            notes["records"] += 1
            notes["tokens"] += total
            notes["tokens_that_cannot_match"] += text.words.count(0)
            if not listed:
                notes["records_not_in_records_csv"] += 1
            else:
                notes["word_counts_that_differ"] += listed.get("words") != str(total)
                notes["paragraph_counts_that_differ"] += (
                    listed.get("paragraphs") != str(len(ends)))
            texts.append(text)
    texts.sort(key=lambda t: (t.family, t.pin))
    groups = {}
    for number, text in enumerate(texts):
        text.number = number
        text.group = groups.setdefault(text.family, len(groups))
    return texts


def load_csv(path, key):
    csv.field_size_limit(10 ** 9)
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            name = (row.get(key) or "").strip()
            if name:
                rows[name] = row
    return rows


def read_forms(path, by_pin, wanted):
    """Check paragraph lengths and keep the written words that are needed."""
    kept, checks = {}, Counter()
    with open(path, encoding="utf-8-sig") as handle:
        for line in handle:
            parts = line.rstrip("\r\n").split("\t")
            tokens = [part for part in parts[2:] if part]
            if not tokens:
                continue
            text = by_pin.get(parts[0])
            if text is None or not parts[1].isdigit() or not (
                    1 <= int(parts[1]) <= len(text.ends)):
                checks["rows_without_a_place"] += 1
                continue
            number = int(parts[1])
            begin = text.ends[number - 2] if number > 1 else 0
            checks["rows"] += 1
            if text.ends[number - 1] - begin != len(tokens):
                checks["rows_with_another_length"] += 1
            elif (parts[0], number) in wanted:
                kept[parts[0], number] = tokens
    return kept, checks


def place(text, at):
    """Paragraph and word, both counted from 1."""
    paragraph = bisect_right(text.ends, at)
    begin = text.ends[paragraph - 1] if paragraph else 0
    return paragraph + 1, at - begin + 1


def spot(text, at):
    return "%d.%d" % place(text, at)


def edge(text, at, opening):
    size = len(text.words)
    if (at if opening else size - at) <= RECORD_EDGE:
        return "record"
    i = bisect_left(text.ends, at)
    if any(abs(e - at) <= PARAGRAPH_EDGE for e in text.ends[max(0, i - 1):i + 1]):
        return "paragraph"
    return "inside"


# ---- Census ---------------------------------------------------------------

def collect(texts, targets):
    """Prayers inside longer works, texts that are mostly prayer, and cues."""
    spans, alone, cue_rows, notes = [], [], [], Counter()
    for text in texts:
        if text.panel not in ("BH", "BB"):
            continue
        found, cues = prayer_spans(text.marks, text.ends), find_cues(text.marks)
        size, linked, floor = len(text.words), {}, 0
        if (MIN_SPAN <= size <= MAX_SPAN
                and sum(e - b for b, e in found) >= 0.7 * size):
            alone.append(text)
        for begin, end in found:
            label, at = link_cue(cues, begin, floor, text.ends)
            floor = end
            if end - begin > MAX_SPAN:
                notes["stretches_too_long"] += 1
                continue
            if size - (end - begin) < MIN_SPAN:
                notes["whole_text_is_the_prayer"] += 1
                continue
            span = {"id": "S%05d" % (len(spans) + 1), "text": text,
                    "begin": begin, "end": end, "cue": label, "cue_at": at,
                    "target": ""}
            for target in targets:
                if (target["text"] is text and target["kind"] != "notice"
                        and begin < target["end"] and end > target["begin"]):
                    span["target"] = target["id"]
            spans.append(span)
            if at is not None:
                linked[at] = span["id"]
        for at, label in cues:
            cue_rows.append({"panel": text.panel, "pin": text.pin,
                             "family": text.family, "at": spot(text, at),
                             "label": label, "prayer": linked.get(at, "")})
    return spans, alone, cue_rows, notes


def declared_targets(by_pin, texts):
    targets, missing = [], []
    for name, code, first, last, kind in DECLARED:
        text = by_pin.get(code) or next((t for t in texts if t.family == code), None)
        if text is None or len(text.ends) < last:
            missing.append(name)
            continue
        begin = text.ends[first - 2] if first > 1 else 0
        if text.ends[last - 1] <= begin:
            missing.append(name)
            continue
        targets.append({"id": name, "text": text, "begin": begin,
                        "end": text.ends[last - 1], "cue": "declared",
                        "cue_at": None, "target": name, "kind": kind})
    return targets, missing


def build_index(regions, texts, bits):
    """Index the queried sequences, count their families, keep rare places."""
    index = {}
    for text, begin, end in regions:
        for _, key in grams(text.words, begin, end, bits):
            if key not in index:
                index[key] = len(index)
    families = bytearray(len(index))
    last = array("l", [-1]) * len(index)
    for text in texts:                       # texts are in family order
        for _, key in grams(text.words, 0, len(text.words), bits):
            k = index.get(key)
            if k is not None and last[k] != text.group:
                last[k] = text.group
                if families[k] < 255:
                    families[k] += 1
    places = defaultdict(list)
    for text in texts:
        for w, key in grams(text.words, 0, len(text.words), bits):
            k = index.get(key)
            if k is not None and 2 <= families[k] <= MAX_FAMILIES:
                places[k].append((text.number, w))
    return index, families, places


def measure(span, other, seeds, before, rare_at=None):
    """Align one prayer with one other text. Returns None without a match."""
    host, begin, end = span["text"], span["begin"], span["end"]
    runs = align(host.words, other.words, seeds)
    if not runs:
        return None
    inside, matched, longest, stretch = sizes(runs, begin, end)
    rare = disjoint([s for s in seeds if rare_at is None or s[0] in rare_at], runs)
    q0, w0 = runs[0][0], runs[0][1]
    q1, w1 = runs[-1][0] + runs[-1][2], runs[-1][1] + runs[-1][2]
    region = max(0, begin - FLANK)
    shared = set(range(max(region, q0), begin))
    for q, w in before:
        if w0 - 2 * FLANK <= w < w1:
            shared.update(range(q, q + K))
    return {
        "span": span, "other": other, "runs": runs, "rare_seeds": rare,
        "q0": q0, "q1": q1, "w0": w0, "w1": w1, "inside": inside,
        "matched": matched, "longest": longest, "rare": len(rare),
        "before_share": (len(shared) / (begin - region)
                         if begin - region >= K else None),
        "text_ok": text_rule(inside, matched, longest, len(rare), end - begin,
                             len(other.words), stretch),
    }


def census_rows(span, texts, index, families, places, bits):
    """Other families sharing rare wording with one automatically found prayer."""
    host, begin, end = span["text"], span["begin"], span["end"]
    local, total, wide = defaultdict(list), 0, 0
    for q, key in grams(host.words, max(0, begin - FLANK), end, bits):
        k = index[key]
        if q >= begin:
            total += 1
            wide += families[k] > MAX_FAMILIES
        if k in places:
            local[k].append(q)
    span["wide_share"] = wide / total if total else 0.0
    seeds, before = defaultdict(list), defaultdict(list)
    for k, qs in local.items():
        if len(qs) > MAX_REPEAT:
            continue
        spots = defaultdict(list)
        for number, w in places[k]:
            if texts[number].family != host.family:
                spots[number].append(w)
        for number, ws in spots.items():
            if len(ws) > MAX_REPEAT:
                continue
            for q in qs:
                if q >= begin:
                    seeds[number].extend((q, w) for w in ws)
                elif q + K <= begin:
                    before[number].extend((q, w) for w in ws)
    rows = []
    for number in sorted(seeds):
        found = [q for q, _ in seeds[number]]
        if max(found) - min(found) < K:
            continue
        row = measure(span, texts[number], seeds[number], before.get(number, ()))
        if row and (row["text_ok"] or (row["longest"] >= MIN_RUN and row["rare"] >= 2)):
            rows.append(row)
    return rows


def target_rows(target, texts, index, families, bits):
    """Every other text, formulas included, for one supplied coordinate."""
    host, begin, end = target["text"], target["begin"], target["end"]
    region = max(0, begin - FLANK)
    positions = positions_of(host.words, region, end, bits)
    rare_at, total, wide = set(), 0, 0
    for key, qs in positions.items():
        count = families[index[key]]
        inner = [q for q in qs if q >= begin]
        total += len(inner)
        wide += len(inner) * (count > MAX_FAMILIES)
        if count <= MAX_FAMILIES:
            rare_at.update(inner)
    target["wide_share"] = wide / total if total else 0.0
    rows = []
    for other in texts:
        if other.family == host.family:
            continue
        seeds = shared_seeds(positions, other.words, bits)
        inner = [s for s in seeds if s[0] >= begin]
        if inner:
            row = measure(target, other, inner,
                          [s for s in seeds if s[0] + K <= begin], rare_at)
            if row:
                rows.append(row)
    rows.sort(key=lambda r: (not r["text_ok"], -r["inside"], -r["longest"],
                             r["other"].pin))
    strong = sum(r["text_ok"] for r in rows)
    return rows[:max(20, strong)]


def contrast(span, rows, alone, two, bits):
    """Best score of unrelated prayers, with formulas counted in their favor.

    If too few have a similar length, unrelated prayers are joined until they
    are as long as the candidate, so the contrast has as much text to match.
    """
    host, begin, end = span["text"], span["begin"], span["end"]
    size, basis = end - begin, "single"
    skip = set(two) | {host.family}
    skip.update(r["other"].family for r in rows if r["text_ok"])
    ready = [t.words for t in alone if t.family not in skip and t.lang == host.lang]
    pool = [w for w in ready if size <= 2 * len(w) and len(w) <= 2 * size]
    rng = random.Random(SEED + span["id"])
    if len(pool) > CONTRASTS:
        pool = rng.sample(pool, CONTRASTS)
    elif len(pool) < MIN_CONTRASTS <= len(ready):
        basis, pool = "joined", []
        for _ in range(CONTRASTS):
            joined = array("I")
            for words in rng.sample(ready, len(ready)):
                joined.extend(words)
                joined.append(0)
                if len(joined) >= size:
                    break
            pool.append(joined)
    positions = positions_of(host.words, begin, end, bits)
    best_inside = best_longest = passes = 0
    for words in pool:
        runs = align(host.words, words, shared_seeds(positions, words, bits))
        if not runs:
            continue
        inside, matched, longest, stretch = sizes(runs, begin, end)
        best_inside = max(best_inside, inside)
        best_longest = max(best_longest, longest)
        passes += text_rule(inside, matched, longest, MIN_RARE, size,
                            len(words), stretch)
    return {"n": len(pool), "inside": best_inside, "longest": best_longest,
            "passes": passes, "basis": basis}


def plant(sample, donors, index, families, bits):
    """Hide known prayers, with changed words, in unrelated text."""
    report = {}
    for rate in PLANT_RATES:
        rng = random.Random(SEED + "plant:%.2f" % rate)
        found = placed = 0
        for text in sample:
            others = [d for d in donors if d.family != text.family]
            if not others:
                continue
            donor = others[rng.randrange(len(others))]
            pad, changed = list(donor.words[:FLANK]), []
            for word in text.words:
                roll = rng.random()
                if roll >= rate:
                    changed.append(word)
                elif roll < rate / 3:
                    continue
                elif roll < 2 * rate / 3:
                    changed.append(rng.choice(donor.words))
                else:
                    changed.extend((word, rng.choice(donor.words)))
            host, begin = pad + changed + pad, len(pad)
            end = begin + len(changed)
            positions = {}
            for key, qs in positions_of(host, begin, end, bits).items():
                k = index.get(key)
                if k is not None and 1 <= families[k] < MAX_FAMILIES:
                    positions[key] = qs
            seeds = shared_seeds(positions, text.words, bits)
            runs = align(host, text.words, seeds)
            if not runs:
                continue
            inside, matched, longest, stretch = sizes(runs, begin, end)
            if text_rule(inside, matched, longest, len(disjoint(seeds, runs)),
                         len(changed), len(text.words), stretch):
                found += 1
                placed += abs(runs[0][0] - begin) <= START_EDGE
        report["%.2f" % rate] = {"planted": len(sample), "found": found,
                                 "found_with_the_right_start": placed}
    return report


# ---- Judgement ------------------------------------------------------------

def add_catalogue(row, catalogue, copies, usable, two):
    host, other = row["span"]["text"], row["other"]
    h = catalogue.get(host.pin) or catalogue.get(host.family) or {}
    o = catalogue.get(other.pin) or catalogue.get(other.family) or {}
    h_copies, o_copies = copies(host), copies(other)
    row["copies"] = compare_copies(h_copies, o_copies)
    h_codices = {parsed[0] for _, parsed in h_copies}
    row["other_codices"] = len({p[0] for _, p in o_copies} - h_codices)
    row["host_shelfmarks"] = " ".join(entry for entry, _ in h_copies[:5])
    row["other_shelfmarks"] = " ".join(entry for entry, _ in o_copies[:5])
    row["date"] = compare_dates(years(h.get("Date")), years(o.get("Date")))
    a, b = plain(h.get("Recipient")), plain(o.get("Recipient"))
    row["same_recipient"] = ("yes" if a == b else "no") if a and b else "unknown"
    row["isfahan"] = "yes" if any("isfahan" in plain(o.get(field)) for field in
                                  ("Recipient", "Place", "Title", "Notes")) else ""
    links = []
    if usable and (flagged(o.get("Extract")) or flagged(h.get("Extract"))):
        links.append("extract")
    if mentions(o, host.pin, host.family) or mentions(h, other.pin, other.family):
        links.append("cross_reference")
    row["link"] = ";".join(links)
    row["catalogued"] = bool(h and o)
    row["inside_two"] = host.family in two and other.family in two


def judge(row, scores, usable):
    """Return a grade and the conditions for a recovery that are not met."""
    if row["inside_two"]:
        return "inside_the_two_works", []
    if not row["text_ok"]:
        return "partial", []
    tested = scores["n"] >= MIN_CONTRASTS
    if tested and not (row["inside"] >= 2 * scores["inside"]
                       and row["longest"] > scores["longest"]):
        return "not_distinct", []
    share = row["before_share"]
    if share is not None and share >= SAME_PASSAGE:
        return "same_passage", []
    if row["link"]:
        return "linked_copy", []
    span, host, other = row["span"], row["span"]["text"], row["other"]
    starts = (abs(row["q0"] - span["begin"]) <= START_EDGE
              or edge(host, row["q0"], True) != "inside")
    conditions = (
        ("contrast", tested),
        ("context", share is not None),
        ("boundary", starts and edge(other, row["w0"], True) != "inside"),
        ("announcement", bool(span["target"]) or span["cue"] in ("prior", "sent")),
        ("separate_copy", row["copies"] == "separate"),
        ("earlier_date", row["date"] == "earlier"),
        ("author", other.panel in ("BH", "BB")),
        ("extract_field", usable and row["catalogued"]),
    )
    missing = [name for name, met in conditions if not met]
    return ("text_elsewhere" if missing else "recovery"), missing


def group_rows(rows):
    """Give overlapping passages one number: one prayer, however many copies."""
    parent = list(range(len(rows)))

    def find(n):
        while parent[n] != n:
            parent[n] = parent[parent[n]]
            n = parent[n]
        return n

    stretches = defaultdict(list)
    for n, row in enumerate(rows):
        stretches[row["span"]["text"].pin].append((row["q0"], row["q1"], n))
        stretches[row["other"].pin].append((row["w0"], row["w1"], n))
    for items in stretches.values():
        items.sort()
        reach, holder = -1, None
        for begin, end, n in items:
            if holder is not None and begin < reach:
                parent[find(n)] = find(holder)
            if end > reach:
                reach, holder = end, n
    names = {}
    for n, row in enumerate(rows):
        row["group"] = names.setdefault(find(n), len(names) + 1)


def matched_sets(spans, reused, group_of, two):
    """One announced prayer per family with up to three unannounced ones."""
    def order(span):
        return hashlib.sha256((SEED + span["id"]).encode()).hexdigest()

    families, groups = set(two), set()

    def take(span):
        group = group_of.get(span["id"])
        if span["text"].family in families or group in groups:
            return False
        families.add(span["text"].family)
        if group is not None:
            groups.add(group)
        return True

    cases = [s for s in sorted(spans, key=order)
             if s["cue"] in ("prior", "sent") and take(s)]
    pools = defaultdict(list)
    for span in sorted(spans, key=order):
        if not span["cue"]:
            pools[span["text"].panel, span["text"].lang].append(span)
    sets, unmatched = [], 0
    for case in cases:
        size, members = case["end"] - case["begin"], [int(case["id"] in reused)]
        for span in pools[case["text"].panel, case["text"].lang]:
            other = span["end"] - span["begin"]
            if max(size, other) <= LENGTH_RATIO * min(size, other) and take(span):
                members.append(int(span["id"] in reused))
                if len(members) == CONTROLS + 1:
                    break
        if len(members) > 1:
            sets.append(members)
        else:
            unmatched += 1
    return sets, unmatched


def compare_rates(sets):
    if not sets:
        return {"sets": 0, "status": "too_few"}

    def gap(members, pick):
        value = members[pick]
        return value - (sum(members) - value) / (len(members) - 1)

    count = len(sets)
    observed = sum(gap(m, 0) for m in sets) / count
    options = [[gap(m, i) for i in range(len(m))] for m in sets]
    rng, extreme = random.Random(SEED + "rates"), 0
    for _ in range(9999):
        value = sum(o[rng.randrange(len(o))] for o in options) / count
        extreme += abs(value) >= abs(observed) - 1e-12
    return {
        "sets": count,
        "status": "tested" if count >= MIN_SETS else "too_few",
        "announced_found_elsewhere": sum(m[0] for m in sets),
        "unannounced": sum(len(m) - 1 for m in sets),
        "unannounced_found_elsewhere": sum(sum(m[1:]) for m in sets),
        "difference": round(observed, 4),
        "p_two_sided": round((extreme + 1) / 10000, 4),
    }


def compare_written(rows, kept):
    """Count aligned words whose letters differ, ignoring vowel marks."""
    def written(text, at):
        paragraph, word = place(text, at)
        tokens = kept.get((text.pin, paragraph))
        return bare(tokens[word - 1]) if tokens else None

    for row in rows:
        compared = differ = 0
        for q, w, n in row["runs"]:
            for step in range(n):
                a = written(row["span"]["text"], q + step)
                b = written(row["other"], w + step)
                if a is not None and b is not None:
                    compared += 1
                    differ += a != b
        row["letters_compared"], row["letters_differ"] = compared, differ


# ---- Checks on invented material ------------------------------------------

def self_check():
    """Invented sentences and numbers. None is a quotation."""
    def marks(sentence):
        return array("H", [flag_word(fold(word)) for word in sentence.split()])

    def label(sentence):
        return [name for _, name in find_cues(marks(sentence))]

    prose = " ".join(["کلمه"] * 50)
    prayer = " ".join(["سبحانک اللهم یا الهی اسئلک باسمک ان تغفر لی"] * 5)
    left = list(range(1, 41))
    right = [99, 98] + list(range(1, 21)) + [77] + list(range(22, 41))
    linked = '<a href="x">INBA98:174.06-176.13</a>, BLIB_Or11097#065'
    tests = {
        "earlier": label("مناجاتی از قبل نازل و ارسال شد") == ["prior"],
        "on_behalf_of": label("تکبیر از قبل مظلوم برسان و مناجات کن") == [],
        "before_and_after": label("مناجات نزل من قبل و من بعد") == [],
        "sent": label("مناجاتی بارض صاد ارسال شد") == ["sent"],
        "recite": label("این مناجات را بخوان") == ["recite"],
        "adjective": not calls_on_god(marks("حکمت الهی ظاهر"), 1),
        "span": prayer_spans(marks(" ".join((prose, prayer, prose))),
                             [50, 95, 145]) == [(50, 95)],
        "align": align(left, right, [(0, 2), (21, 23)]) == [(0, 2, 20), (21, 23, 19)],
        "item": parse_copy("BLIB_Or11097#065") == ("BLIB_Or11097", "item", 65, 65),
        "pages": parse_copy("INBA98:174.06-176.13") == ("INBA98", "page", 174, 176),
        "folios": parse_copy("Berlin3655.116r-117v") == ("Berlin3655", "page", 116, 117),
        "open": parse_copy("NLAI_BH1.171x") == ("NLAI_BH1", "page", 171, None),
        "html": len(copies_of(linked)[0]) == 2,
        "nested": compare_copies(copies_of("INBA98:170-180")[0],
                                 copies_of("INBA98:174-176")[0]) == "nested",
        "month": years("1882-03") == (1882, 1882),
        "range": years("1863-68") == (1863, 1868),
    }
    return {name: bool(value) for name, value in tests.items()}


# ---- Output ---------------------------------------------------------------

def write_table(path, columns, rows):
    def cell(value):
        if value is None:
            return ""
        return "%.3f" % value if isinstance(value, float) else str(value)

    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(columns)
        for row in rows:
            writer.writerow([cell(row.get(column)) for column in columns])


def write_json(path, value):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


WITNESS_COLUMNS = (
    "grade", "missing", "group", "prayer", "target", "cue", "host", "host_from",
    "host_to", "other", "other_family", "other_panel", "other_from", "other_to",
    "shared_words", "longest_run", "rare_sequences", "share_of_prayer",
    "share_of_other", "start_offset", "other_start", "other_end",
    "words_before_shared", "contrasts", "contrast_basis", "best_contrast_words",
    "best_contrast_run", "date", "copies", "other_codices", "link",
    "same_recipient", "isfahan", "letters_compared", "letters_differ",
    "host_shelfmarks", "other_shelfmarks")


def witness_line(row, scores):
    span, host, other = row["span"], row["span"]["text"], row["other"]
    line = {key: row.get(key) for key in (
        "grade", "group", "date", "copies", "other_codices", "link",
        "same_recipient", "isfahan", "letters_compared", "letters_differ",
        "host_shelfmarks", "other_shelfmarks")}
    line.update({
        "missing": ";".join(row["missing"]), "prayer": span["id"],
        "target": span["target"], "cue": span["cue"], "host": host.pin,
        "host_from": spot(host, row["q0"]), "host_to": spot(host, row["q1"] - 1),
        "other": other.pin, "other_family": other.family,
        "other_panel": other.panel, "other_from": spot(other, row["w0"]),
        "other_to": spot(other, row["w1"] - 1), "shared_words": row["inside"],
        "longest_run": row["longest"], "rare_sequences": row["rare"],
        "share_of_prayer": row["inside"] / (span["end"] - span["begin"]),
        "share_of_other": row["matched"] / len(other.words),
        "start_offset": row["q0"] - span["begin"],
        "other_start": edge(other, row["w0"], True),
        "other_end": edge(other, row["w1"], False),
        "words_before_shared": row["before_share"], "contrasts": scores["n"],
        "contrast_basis": scores["basis"], "best_contrast_words": scores["inside"],
        "best_contrast_run": scores["longest"]})
    return line


def fingerprint_lines(rows, names):
    for row in rows:
        host, other = row["span"]["text"], row["other"]
        for q, w in row["rare_seeds"][:5]:
            words = " ".join(names[n] for n in host.words[q:q + K])
            yield {"prayer": row["span"]["id"], "host": host.pin,
                   "host_at": spot(host, q), "other": other.pin,
                   "other_at": spot(other, w), "words": K,
                   "sha256_16": hashlib.sha256(words.encode()).hexdigest()[:16]}


def inventory_check(catalogue):
    rows = [row for pin, row in catalogue.items() if pin.startswith("BH")]
    counts = {"rows": len(rows)}
    for field in ("Recipient", "Manuscripts", "Date", "Title"):
        counts[field] = sum(bool((row.get(field) or "").strip()) for row in rows)
    return {"expected": INVENTORY, "found": counts, "agrees": counts == INVENTORY}


ANSWERS = (("recovery", "earlier_separate_copy_to_be_read"),
           ("text_elsewhere", "same_text_elsewhere_conditions_missing"),
           ("linked_copy", "only_copies_the_catalogue_links"),
           ("same_passage", "only_copies_of_the_whole_passage"))


def target_report(target, rows, spans, cue_rows):
    text = target["text"]
    first, last = place(text, target["begin"])[0], place(text, target["end"] - 1)[0]
    rows = [r for r in rows if r["span"]["target"] == target["id"]]
    grades = Counter(r["grade"] for r in rows)
    answer = next((a for g, a in ANSWERS if grades[g]), "no_copy_under_these_rules")
    paragraphs = []
    for number in range(first, last + 1):
        begin = text.ends[number - 2] if number > 1 else 0
        end = text.ends[number - 1]
        paragraphs.append({
            "paragraph": number, "words": end - begin,
            "calls_to_God": sum(calls_on_god(text.marks, i) for i in range(begin, end)),
            "second_person": sum(bool(text.marks[i] & WEAK) for i in range(begin, end))})
    near = [c for c in cue_rows if c["pin"] == text.pin
            and first - CUE_PARAGRAPHS <= int(c["at"].split(".")[0]) <= last]
    return {
        "pin": text.pin, "paragraphs": "%d-%d" % (first, last),
        "kind": target["kind"], "words": target["end"] - target["begin"],
        "answer": answer, "grades": dict(grades),
        "share_of_formulas": round(target["wide_share"], 3),
        "best_shared_words": max((r["inside"] for r in rows), default=0),
        "announcements_found_nearby": [(c["at"], c["label"]) for c in near],
        "prayers_found_by_rule": [
            "%s-%s" % (spot(text, s["begin"]), spot(text, s["end"] - 1))
            for s in spans if s["target"] == target["id"]],
        "paragraph_profile": paragraphs}


def show(raw, request):
    match = re.match(r"^(\w+):(\d+)(?:-(\d+))?$", request)
    if not match:
        print("Use --show PIN:FIRST-LAST", file=sys.stderr)
        return 2
    first = int(match.group(2))
    last = int(match.group(3) or first)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    with open(raw / "forms.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            parts = line.rstrip("\r\n").split("\t")
            if (parts[0] == match.group(1) and len(parts) > 2
                    and parts[1].isdigit() and first <= int(parts[1]) <= last):
                print("[%s]" % parts[1], " ".join(p for p in parts[2:] if p))
    return 0


def run(raw, out):
    out.mkdir(parents=True, exist_ok=True)
    checks = self_check()
    results = {"version": VERSION, "outcome": "", "self_check": checks}
    if not all(checks.values()):
        results["outcome"] = "self_check_failed"
        write_json(out / "results.json", results)
        return 1

    notes = Counter()
    listing = load_csv(raw / "records.csv", "pin")
    catalogue = load_csv(raw / "catalog.csv", "PIN")
    match_of, marks_of, names, seen = load_vocabulary(raw / "forms-index.tsv")
    texts = load_texts(raw / "records.tsv", match_of, marks_of, listing, notes)
    by_pin = {text.pin: text for text in texts}
    bits = max(1, len(names).bit_length())

    flags = sum(flagged(row.get("Extract")) for row in catalogue.values())
    usable = 0 < flags <= 0.5 * max(1, len(catalogue))
    cache, unread = {}, Counter()

    def copies(text):
        if text.pin not in cache:
            row = catalogue.get(text.pin) or catalogue.get(text.family) or {}
            cache[text.pin], missed = copies_of(row.get("Manuscripts"))
            unread["entries"] += missed
        return cache[text.pin]

    # Prayers, announcements and the supplied coordinates
    targets, absent = declared_targets(by_pin, texts)
    two = {by_pin[code].family if code in by_pin else code
           for _, code, _, _, _ in DECLARED}
    spans, alone, cue_rows, span_notes = collect(texts, targets)
    ready = [t for t in alone if 60 <= len(t.words) <= 600 and t.family not in two]
    sample = (random.Random(SEED + "sample").sample(ready, PLANTS)
              if len(ready) > PLANTS else ready)

    # Shared wording
    regions = [(s["text"], max(0, s["begin"] - FLANK), s["end"])
               for s in targets + spans]
    regions += [(text, 0, len(text.words)) for text in sample]
    index, families, places = build_index(regions, texts, bits)
    rows = []
    for target in targets:
        rows += target_rows(target, texts, index, families, bits)
    for span in spans:
        rows += census_rows(span, texts, index, families, places, bits)

    # Unrelated prayers, catalogue evidence and grades
    by_span = defaultdict(list)
    for row in rows:
        by_span[row["span"]["id"]].append(row)
    scores, compared, passes = {}, 0, 0
    for name, group in by_span.items():
        span = group[0]["span"]
        if span["target"] or any(r["text_ok"] for r in group):
            scores[name] = contrast(span, group, alone, two, bits)
            compared += scores[name]["n"]
            passes += scores[name]["passes"]
        else:
            scores[name] = {"n": 0, "inside": None, "longest": None,
                            "passes": 0, "basis": ""}
    for row in rows:
        add_catalogue(row, catalogue, copies, usable, two)
        row["grade"], row["missing"] = judge(row, scores[row["span"]["id"]], usable)

    matched = [row for row in rows if row["text_ok"]]
    group_rows(matched)
    wanted = set()
    for row in matched:
        for text, a, b in ((row["span"]["text"], row["q0"], row["q1"]),
                           (row["other"], row["w0"], row["w1"])):
            for number in range(place(text, a)[0], place(text, b - 1)[0] + 1):
                wanted.add((text.pin, number))
    kept, form_checks = read_forms(raw / "forms.tsv", by_pin, wanted)
    compare_written(matched, kept)

    # Announced against unannounced prayers
    elsewhere = ("recovery", "text_elsewhere", "linked_copy")
    reused = {r["span"]["id"] for r in matched if r["grade"] in elsewhere}
    group_of = {}
    for row in matched:
        group_of.setdefault(row["span"]["id"], row["group"])
    sets, unmatched = matched_sets(spans, reused, group_of, two)
    rates = compare_rates(sets)
    rates["announced_without_a_match"] = unmatched

    # Hidden known prayers
    planted = plant(sample, alone, index, families, bits)
    middle = planted["0.10"]
    if middle["planted"] < MIN_CONTRASTS:
        sensitivity = "untested"
    elif middle["found"] >= MIN_SENSITIVITY * middle["planted"]:
        sensitivity = "adequate"
    else:
        sensitivity = "too_low_for_a_null_to_mean_much"

    order = {name: n for n, name in enumerate(
        ("recovery", "text_elsewhere", "linked_copy", "same_passage",
         "not_distinct", "inside_the_two_works", "partial"))}
    rows.sort(key=lambda r: (not r["span"]["target"], order[r["grade"]],
                             -r["inside"], r["span"]["id"], r["other"].pin))
    new = [r for r in rows if not r["span"]["target"]]
    grades = Counter(r["grade"] for r in new)
    reports = {t["id"]: target_report(t, rows, spans, cue_rows) for t in targets}

    if absent:
        outcome = "supplied_coordinates_not_found"
    elif any(r["grade"] == "recovery" for r in rows):
        outcome = "candidates_need_reading"
    elif any(r["grade"] == "text_elsewhere" for r in rows):
        outcome = "same_text_found_but_no_recovery"
    else:
        outcome = "no_recovery_under_these_rules"
    results.update({
        "outcome": outcome,
        "targets": reports,
        "targets_not_found": absent,
        "census": {
            "announcements": dict(Counter(c["label"] for c in cue_rows)),
            "announcements_with_a_prayer_after": sum(bool(c["prayer"]) for c in cue_rows),
            "prayers_inside_longer_works": len(spans),
            "announced": dict(Counter(s["cue"] or "none" for s in spans)),
            "texts_mostly_prayer": len(alone),
            "set_aside": dict(span_notes),
            "mostly_formulas": sum(s["wide_share"] >= WIDE_SHARE for s in spans),
            "pairs_by_grade": dict(grades),
            "separate_prayers_by_grade": {
                grade: len({r["group"] for r in new
                            if r["grade"] == grade and "group" in r})
                for grade in elsewhere},
        },
        "contrasts": {
            "unrelated_prayers": {
                "comparisons": compared,
                "passing_the_text_rule_on_formulas_alone": passes},
            "announced_against_unannounced": rates,
            "hidden_known_prayers": planted,
            "sensitivity": sensitivity,
        },
        "inputs": {
            "records": dict(notes), "forms": dict(form_checks),
            "inventory": inventory_check(catalogue),
            "extract_field": {"flagged_rows": flags, "usable": usable},
            "shelfmarks_not_parsed": unread["entries"],
            "vocabulary_entries_by_cue_class": {
                name: seen[name] for name in BIT_NAMES.values()},
        },
        "rules": {name: globals()[name] for name in RULES},
    })
    write_json(out / "results.json", results)
    write_table(out / "witnesses.tsv", WITNESS_COLUMNS,
                [witness_line(r, scores[r["span"]["id"]]) for r in rows])
    write_table(out / "prayers.tsv",
                ("prayer", "target", "panel", "pin", "family", "from", "to",
                 "words", "cue", "cue_at", "formula_share", "found_elsewhere"),
                [{"prayer": s["id"], "target": s["target"],
                  "panel": s["text"].panel, "pin": s["text"].pin,
                  "family": s["text"].family, "from": spot(s["text"], s["begin"]),
                  "to": spot(s["text"], s["end"] - 1),
                  "words": s["end"] - s["begin"], "cue": s["cue"],
                  "cue_at": ("" if s["cue_at"] is None
                             else spot(s["text"], s["cue_at"])),
                  "formula_share": s["wide_share"],
                  "found_elsewhere": "yes" if s["id"] in reused else ""}
                 for s in targets + spans])
    write_table(out / "announcements.tsv",
                ("panel", "pin", "family", "at", "label", "prayer"), cue_rows)
    write_table(out / "fingerprints.tsv",
                ("prayer", "host", "host_at", "other", "other_at", "words",
                 "sha256_16"),
                fingerprint_lines([r for r in rows
                                   if r["text_ok"] or r["span"]["target"]], names))
    print("%s: %s" % (VERSION, outcome))
    for name, report in reports.items():
        print("%s %s para. %s: %s" % (name, report["pin"], report["paragraphs"],
                                      report["answer"]))
    return 0


def main(argv):
    if len(argv) not in (3, 5) or (len(argv) == 5 and argv[3] != "--show"):
        print(__doc__, file=sys.stderr)
        return 2
    raw, out = Path(argv[1]).resolve(), Path(argv[2]).resolve()
    needed = ("records.csv", "records.tsv", "forms.tsv", "forms-index.tsv",
              "catalog.csv")
    lacking = [name for name in needed if not (raw / name).is_file()]
    if lacking:
        print("Missing from RAW: " + ", ".join(lacking), file=sys.stderr)
        return 2
    if len(argv) == 5:
        return show(raw, argv[4])
    if out == raw or raw in out.parents:
        print("OUT must be outside RAW", file=sys.stderr)
        return 2
    return run(raw, out)


if __name__ == "__main__":
    sys.exit(main(sys.argv))

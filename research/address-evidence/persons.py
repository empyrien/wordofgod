#!/usr/bin/env python3
"""Can the addressees of BH00085 and BH00018 be linked, and are these the two epistles of BH00383?

Usage: python3 -B persons.py RAW OUT

Offline, Python 3.9 standard library only. Reads RAW/records.csv, RAW/forms.tsv and RAW/catalog.csv.
Writes counts, codes, coordinates and short catalogue fields to OUT. No source wording is written.
All rules and limits below were set before any run. The reasons are in context.md.
"""

import csv
import hashlib
import html
import json
import math
import re
import sys
import unicodedata
from collections import Counter, defaultdict, namedtuple
from pathlib import Path
from types import SimpleNamespace

TARGETS = {"A": "BH00085", "B": "BH00018"}
NOTICE = "BH00383"
OPENING_WORDS = {
    "A": "یک تجلی از تجلیات اسم کریم",
    "B": "الحمد لله الذی اظهر بسلطانه ما اراد",
}
NOTICE_WORDS = "این دو صحیفه یکی"

NEAR = 40        # words allowed between two persons in one passage
DOC_NEAR = 12    # words allowed between a person and a word for a document
EARLY = 120      # a call this early counts as an opening call
OPENING = 40     # words of each text treated as its opening
RUN = 6          # words in an opening run
COPY = 8         # shared run that makes two passages copies
RARE = 3         # a run in more other families than this is treated as a formula
TAIL = 0.01      # limit for the decoy comparison

Hit = namedtuple("Hit", "kind start end role")
Entry = namedtuple("Entry", "codex kind start end pin family")
Para = namedtuple("Para", "panel family pin number words hits")

# ---------------------------------------------------------------- written forms

# Numeric code points are used here because look-alike letters, vowel marks and joiners are easy to mistype.
ALIF, YA, KAF, HA, WAW = map(chr, (0x0627, 0x06CC, 0x06A9, 0x0647, 0x0648))
FATHA, KASRA, SHADDA, SMALL_ALIF = map(chr, (0x064E, 0x0650, 0x0651, 0x0670))
TANWIN = set(map(chr, (0x064B, 0x064C, 0x064D)))
HALF_SPACE = chr(0x200C)
FOLD = {
    0x0623: ALIF, 0x0625: ALIF, 0x0622: ALIF, 0x0671: ALIF,          # alif with hamza, madda or wasla
    0x0649: YA, 0x064A: YA, 0x0626: YA, 0x0643: KAF, 0x0624: WAW,    # Arabic ya, kaf, and hamza carriers
    0x0629: HA, 0x06C0: HA, 0x06C1: HA, 0x06C2: HA, 0x06C3: HA, 0x06D5: HA,
    0x0621: None,                                                    # free-standing hamza
}
SKIP = "".join(map(chr, (0x0640, 0x06E5, 0x06E6)))                   # tatweel, small waw, small ya
JOINERS = re.compile("[%s%s%s-%s-]+" % (HALF_SPACE, chr(0x00AC), chr(0x2010), chr(0x2015)))


def clean(text):
    """Bare letters in one spelling. Used for matching only."""
    text = unicodedata.normalize("NFKC", text).translate(FOLD)
    return "".join(ch for ch in text if 0x0600 <= ord(ch) <= 0x06FF and ch.isalpha() and ch not in SKIP)


def lex(text):
    return {clean(word) for word in text.split()}


def table(text):
    cells = text.split()
    return {clean(a): b for a, b in zip(cells[::2], cells[1::2])}


NAMES = table("""
محمد Muhammad علی Ali حسین Husayn حسن Hasan تقی Taqi نقی Naqi رضا Rida مهدی Mihdi
باقر Baqir جعفر Jafar صادق Sadiq کاظم Kazim ابراهیم Ibrahim اسمعیل Ismail اسماعیل Ismail
اکبر Akbar اصغر Asghar جواد Javad رحیم Rahim کریم Karim قاسم Qasim عباس Abbas
یوسف Yusuf احمد Ahmad محمود Mahmud هاشم Hashim طاهر Tahir حیدر Haydar نبیل Nabil النبیل Nabil
""")
# These are also ordinary words, so they count only when called, titled or blessed.
SINGLES = table("ورقا Varqa سمندر Samandar عندلیب Andalib افنان Afnan امین Amin جلیل Jalil خلیل Khalil")
# Names written as separate letters.
SPELLED = tuple((tuple(clean(word)), code) for word, code in (("محمد", "Muhammad"), ("علی", "Ali"), ("نبیل", "Nabil")))
NISBAS = table("""
خراسانی Khurasani قاینی Qaini یزدی Yazdi اصفهانی Isfahani شیرازی Shirazi کاشانی Kashani
قزوینی Qazvini تبریزی Tabrizi طهرانی Tihrani تهرانی Tihrani همدانی Hamadani نراقی Naraqi
زنجانی Zanjani اردستانی Ardistani سبزواری Sabzivari نیشابوری Nishapuri کرمانی Kirmani
بغدادی Baghdadi خویی Khui میلانی Milani مازندرانی Mazandarani بارفروشی Barfurushi
""")

ALI, MUHAMMAD, QABL, AY = clean("علی"), clean("محمد"), clean("قبل"), clean("ای")
ARTICLE, BAHA = clean("ال"), (clean("بها"), clean("البها"))
GLUED = lex("محمدعلی")
QAINI, QAINI_LEADS = lex("قاینی القاینی قاین"), lex("محمد فاضل الفاضل نبیل")
AKBAR, AZAM, SON = lex("اکبر الاکبر"), lex("اعظم الاعظم"), lex("ابن بن")
CALLS = lex("یا ای ایا")
TITLES = lex("جناب حضرت ملا حاجی حاج میرزا سید شیخ اقا استاد کربلایی مشهدی اخوند")
NAME_LEADS = lex("اسم باسم اسمی باسمی نام بنام")
UPON = lex("علیه علیک علیکم علیهم علیهما علینا علیها")
PEACE = lex("سلام السلام سلامی رحمه")
SUFFIXES = lex("ای ی ها های ام ات اش")
DOCS = lex("""لوح لوحی اللوح الواح الالواح لوحین لوحان صحیفه الصحیفه صحیفتین صحیفتان صحایف
نامه مکتوب رساله دستخط""")
DUALS = lex("لوحین لوحان صحیفتین صحیفتان")
TWO, THIS, OTHER = clean("دو"), clean("این"), lex("دیگر دیگری اخری الاخری اخر")
LAND = lex("ارض بارض وارض لارض")


def letter_names():
    """Letters after ارض. را, با, تا, ها and یا are ordinary Persian words and need the article."""
    plain_names = table("""الف alif جیم jim حا hha خا kha دال dal ذال dhal سین sin شین shin صاد sad
    ضاد dad طا tta ظا zza عین ayn غین ghayn فا fa قاف qaf کاف kaf لام lam میم mim نون nun""")
    article_only = table("با ba تا ta ثا tha را ra زا zay ها ha یا ya واو waw")
    single = table("""ب ba ت ta ث tha ج jim ح hha خ kha د dal ذ dhal ر ra ز zay س sin ش shin ص sad
    ض dad ط tta ظ zza ع ayn غ ghayn ف fa ق qaf ک kaf ل lam م mim ن nun ه ha ی ya""")
    result = dict(plain_names)
    result.update({ARTICLE + word: code for word, code in plain_names.items()})
    result.update({ARTICLE + word: code for word, code in article_only.items()})
    result.update(single)
    return result


LETTERS = letter_names()
STARTS = (set(NAMES) | {WAW + word for word in NAMES} | {letters[0] for letters, _ in SPELLED}
          | GLUED | QAINI | set(SINGLES))

# The two persons named in the notice: forms that name them, and forms that only might.
PEOPLE = {
    "N": (frozenset({"Nabil-Akbar", "Qaini"}), frozenset({"Nabil"})),
    "M": (frozenset({"Muhammad-Ali"}), frozenset({"Muhammad-Ali?"})),
}
WATCHED = ("Nabil-Akbar", "Qaini", "Nabil", "Nabil-Ali", "Nabil-Azam", "Nabil-ibn",
           "Muhammad-Ali", "Muhammad-Ali?", "Ali-Muhammad", "Muhammad+upon")


def ali_kind(text):
    """Read written marks on علی: 'upon' (the preposition), 'name', or 'open' if unmarked."""
    letters = []
    for ch in unicodedata.normalize("NFKC", text):
        if unicodedata.combining(ch):
            if letters:
                letters[-1].add(ch)
        elif ch.isalpha() and ch not in SKIP:
            letters.append(set())
    if len(letters) != 3:
        return "open"
    lam, ya = letters[1], letters[2]
    if FATHA in lam or SMALL_ALIF in lam or SMALL_ALIF in ya:
        return "upon"
    if KASRA in lam or SHADDA in ya or ya & TANWIN:
        return "name"
    return "open"


MEMO = {}


def read_words(raw_words):
    """List of (letters, mark on علی, word number). Parts joined by a zero-width joiner keep one number."""
    words = []
    for number, raw in enumerate(raw_words, 1):
        pieces = MEMO.get(raw)
        if pieces is None:
            pieces = []
            for k, piece in enumerate(JOINERS.split(raw)):
                word = clean(piece)
                if word and not (k and word in SUFFIXES):
                    pieces.append((word, ali_kind(piece) if word == ALI else ""))
            MEMO[raw] = pieces
        for word, mark in pieces:
            words.append((word, mark, number))
    return words


# ---------------------------------------------------------------- persons

def name_at(words, i, first):
    """(name code, next position), or None. Only the first name of a run may carry an attached و."""
    if i >= len(words):
        return None
    word, mark, _ = words[i]
    if len(word) == 1:
        for letters, code in SPELLED:
            if tuple(w[0] for w in words[i:i + len(letters)]) == letters:
                return code, i + len(letters)
        return None
    code = NAMES.get(word)
    if code is None and first and word[0] == WAW:
        code = NAMES.get(word[1:])
    if code is None or (code == "Ali" and mark == "upon"):
        return None
    return code, i + 1


def role_at(words, start, end):
    """called, titled, blessed or mentioned."""
    i, titled = start - 1, False
    while i >= 0 and start - i <= 4 and words[i][0] in TITLES:
        titled, i = True, i - 1
    if i >= 0 and words[i][0] in CALLS:
        suffix = words[i][0] == AY and i > 0 and words[i - 1][0].endswith(HA)
        if not suffix:
            return "called"
    if titled:
        return "titled"
    after = [w[0] for w in words[end:end + 8]]
    for k, word in enumerate(after):
        if word in UPON and any(x.startswith(BAHA) or x in PEACE for x in after[k + 1:k + 5]):
            return "blessed"
    return "mentioned"


def name_run(words, i):
    """A person starting at i, as (kind, next position), or None."""
    first = name_at(words, i, True)
    if first is None:
        return None
    codes, end = [first[0]], first[1]
    previous = words[i - 1][0] if i else ""
    after = words[end][0] if end < len(words) else ""
    if codes[0] == "Nabil":
        if after in AKBAR:
            return "Nabil-Akbar", end + 1
        if after in AZAM:
            return "Nabil-Azam", end + 1
        if after in SON or previous in SON:
            return "Nabil-ibn", end
    joined, marked = False, words[i][1] == "name"
    while len(codes) < 3 and end < len(words):
        step = end + 1 if words[end][0] == QABL else end
        if (step > end and joined) or (step == end and codes[0] == "Nabil"):
            break
        found = name_at(words, step, False)
        if found is None or (joined and found[0] not in ("Akbar", "Asghar")):
            break
        joined = joined or step > end
        marked = marked or words[step][1] == "name"
        codes.append(found[0])
        end = found[1]
    if len(codes) == 1:
        if codes[0] == "Nabil":
            return "Nabil", end
        if codes[0] == "Muhammad" and (after in UPON or (after == ALI and words[end][1] == "upon")):
            return "Muhammad+upon", end
        return None
    kind = "-".join(codes)
    if joined or marked:
        return kind, end
    role = role_at(words, i, end)
    if codes[0] == "Ali":  # "upon Muhammad" is spelled the same as the name Ali-Muhammad
        return (kind, end) if role in ("called", "titled") else None
    if role != "mentioned" or previous in NAME_LEADS:
        return kind, end
    return ("Muhammad-Ali?", end) if kind == "Muhammad-Ali" else None


def find_names(words):
    hits, done = [], 0
    for i, (word, _, _) in enumerate(words):
        if i < done or word not in STARTS:
            continue
        start = i
        if word in GLUED:
            kind, end = "Muhammad-Ali", i + 1
        elif word in QAINI:
            lead = words[i - 1][0] if i else ""
            earlier = words[i - 2][0] if i > 1 else ""
            if lead not in QAINI_LEADS or (lead == MUHAMMAD and (earlier in NAMES or earlier == QABL)):
                continue
            start, kind, end = i - 1, "Qaini", i + 1
        elif word in SINGLES:
            kind, end = SINGLES[word], i + 1
            if role_at(words, i, end) == "mentioned":
                continue
        else:
            found = name_run(words, i)
            if found is None:
                continue
            kind, end = found
        hits.append(Hit(kind, start, end, role_at(words, start, end)))
        done = end
    return hits


def is_pair(kind):
    """A compound personal name that can serve as a decoy for another one."""
    return "-" in kind and not kind.startswith("Nabil") and not kind.endswith("?")


def lands(words):
    return [(i, LETTERS[words[i + 1][0]]) for i in range(len(words) - 1)
            if words[i][0] in LAND and words[i + 1][0] in LETTERS]


def company_marks(words, hits):
    """Other people and places in a paragraph. The names under test are left out."""
    marks = {"land:" + code for _, code in lands(words)}
    marks |= {"from:" + NISBAS[w[0]] for w in words if w[0] in NISBAS and w[0] not in QAINI}
    for hit in hits:
        kind = hit.kind
        if kind.startswith("Nabil") or kind in ("Qaini", "Muhammad-Ali") or kind[-1] == "?" or "+" in kind:
            continue
        marks.add("name:" + kind)
    return marks


def calls_in(words):
    """Every call in a paragraph, as (word number, code)."""
    found = []
    for i, (word, _, number) in enumerate(words):
        if word not in CALLS or (word == AY and i and words[i - 1][0].endswith(HA)):
            continue
        j = i + 1
        while j < len(words) and j - i <= 4 and words[j][0] in TITLES:
            j += 1
        if j >= len(words):
            continue
        run, single = name_run(words, j), name_at(words, j, False)
        if run:
            code = run[0]
        elif single:
            code = "single:" + single[0]
        else:
            code = SINGLES.get(words[j][0], "not_in_list")
        found.append((number, code))
    return found


# ---------------------------------------------------------------- catalogue

# Signs used for ayn and hamza in transliteration.
APOSTROPHES = re.compile("[%s-%s%s%s%s'`%s]" % tuple(map(chr, (0x02B0, 0x02FF, 0x2018, 0x2019, 0x201B, 0x00B4))))


def plain(text):
    text = re.sub(r"(?i)<br\s*/?>", ", ", text or "")
    return html.unescape(re.sub(r"<[^>]*>", "", text))


def short(text, limit=100):
    return " ".join(plain(text).split())[:limit]


def latin(text):
    text = unicodedata.normalize("NFKD", APOSTROPHES.sub("", plain(text)))
    text = "".join(ch for ch in text if not unicodedata.combining(ch)).casefold()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


LATIN = {code.casefold(): code for code in list(NAMES.values()) + list(SINGLES.values())}
LATIN.update({"mahdi": "Mihdi", "mehdi": "Mihdi", "husain": "Husayn", "hossein": "Husayn", "reza": "Rida",
              "mohammad": "Muhammad", "mohammed": "Muhammad", "jawad": "Javad"})
MUHAMMAD_ALI = re.compile(r"\b(?:muhammad|mohammad|mohammed) (?:i )?(?:qabl (?:i )?)?aliy?\b"
                          r"(?! (?:i )?(?:akbar|asghar)\b)")
NABIL_ALI = re.compile(r"\bnabil (?:i )?qabl (?:i )?aliy?\b")
NABIL_OTHER = re.compile(r"\b(?:azam|zarandi|ibn|bin|qabl)\b")


def recipient_class(text):
    """Match a catalogue recipient to the notice's two names. 2 = the name is given, 1 = possible."""
    text, found = latin(text), {}
    if MUHAMMAD_ALI.search(text):
        found["M"] = 2
    elif NABIL_ALI.search(text):
        found["M"] = 1
    if re.search(r"\bnabil (?:i )?akbar\b", text):
        found["N"] = 2
    elif re.search(r"\bqa[ie]?[iy]?ni?\b", text) and re.search(r"\b(?:fadil|muhammad)\b", text) and "M" not in found:
        found["N"] = 2
    elif re.search(r"\bnabil\b", text) and not NABIL_OTHER.search(text):
        found["N"] = 1
    return found


def latin_kinds(text):
    """The same codes as find_names, read from a transliterated recipient."""
    kinds, run = set(), []
    for word in latin(text).split() + ["."]:
        if word in ("i", "qabl"):
            continue
        code = LATIN.get(word) or (LATIN.get(word[:-1]) if word.endswith("y") else None)
        if code in SINGLES.values():
            kinds.add(code)
            code = None
        if code:
            run.append(code)
            continue
        if len(run) > 1:
            kinds.add("-".join(run[:3]))
        run = []
    if recipient_class(text).get("N") == 2:
        kinds |= PEOPLE["N"][0]
    return frozenset(kinds)


ITEM = re.compile(r"(?P<codex>.+?)#(?P<item>\d+)[a-z]?")
PAGE = re.compile(r"(?P<codex>.+?)[:.](?P<p1>\d+)(?:\.(?P<l1>\d+))?(?P<s1>[rvabx])?"
                  r"(?:-(?P<p2>\d+)(?:\.(?P<l2>\d+))?(?P<s2>[rvabx])?)?")
SIDE = {"r": 0, "a": 0, "v": 1, "b": 1}


def pieces_of(text):
    return [part.strip() for part in re.split(r"[,;|\n]", plain(text)) if part.strip()]


def parse_witness(text):
    """(codex, kind, start, end). A folio becomes two pages. An x marks a place we do not treat as complete."""
    match = ITEM.fullmatch(text)
    if match:
        item = (int(match["item"]), 0)
        return match["codex"], "item", item, item
    match = PAGE.fullmatch(text)
    if not match:
        return None
    folio = match["s1"] in SIDE

    def place(page, line, side):
        number = int(page)
        return (2 * number + SIDE.get(side, 0) if folio else number), int(line or 0)

    start, end = place(match["p1"], match["l1"], match["s1"]), None
    if match["p2"] and "x" not in (match["s1"], match["s2"]):
        end = place(match["p2"], match["l2"], match["s2"])
        if end[0] < start[0]:
            end = None
    return match["codex"], "folio" if folio else "page", start, end


def years(text):
    found = [int(y) for y in re.findall(r"(?<!\d)18[4-9]\d(?!\d)", text)]
    return found, bool(re.search(r"\bca?\b|circa|approx|about|before|after|\?|~", text.casefold()))


def date_relation(text, notice_text):
    (own, own_loose), (other, other_loose) = years(text), years(notice_text)
    if not own or not other:
        return "unknown"
    if min(own) > max(other):
        return "later_but_approximate" if own_loose or other_loose else "later"
    return "not_later" if max(own) <= min(other) else "overlap"


DATE_SCORE = {"later": -1, "later_but_approximate": 0, "unknown": 0, "overlap": 0, "not_later": 1}


def read_records(raw):
    info = {}
    with (raw / "records.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            pin = (row.get("pin") or "").strip()
            if pin:
                size = (row.get("words") or "").strip()
                info[pin] = ((row.get("family") or "").strip() or pin,
                             (row.get("panel") or "").strip() or pin[:2],
                             int(size) if size.isdigit() else 0)
    return info


def read_catalogue(raw, family_of):
    book = SimpleNamespace(rows={}, witnesses=defaultdict(list), codices=defaultdict(list), unread=0, read=0)
    path = raw / "catalog.csv"
    if not path.exists():
        return book
    csv.field_size_limit(10 ** 8)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            pin = plain(row.get("PIN")).strip()
            if not pin:
                continue
            volumes = set()
            for text in pieces_of(row.get("Publications")):
                parsed = parse_witness(text)
                volumes.add(parsed[0] if parsed else re.split(r"[.:#]", text)[0][:40])
            book.rows[pin] = {"recipient": plain(row.get("Recipient")).strip(),
                              "date": short(row.get("Date")), "volumes": volumes}
            for text in pieces_of(row.get("Manuscripts")):
                parsed = parse_witness(text)
                if parsed is None:
                    book.unread += 1
                    continue
                book.read += 1
                entry = Entry(*parsed, pin, family_of(pin))
                book.witnesses[entry.family].append(entry)
                book.codices[entry.codex].append(entry)
    return book


def witness_level(left, right, codices):
    """3 consecutive, 2 adjacent starts only, 1 same codex, 0 none. With the codex concerned."""
    best = (0, "")
    for a in left:
        for b in right:
            if a.codex != b.codex:
                continue
            level = 1
            if a.kind == b.kind:
                early, late = sorted((a, b), key=lambda entry: entry.start)
                if a.kind == "item":
                    if late.start[0] - early.start[0] == 1:
                        level = 3
                elif early.end is not None:
                    gap = late.start[0] - early.end[0]
                    overlap = gap == 0 and late.start[1] and early.end[1] and late.start[1] < early.end[1]
                    if gap in (0, 1) and not overlap:
                        between = any(e.kind == a.kind and e.family not in (a.family, b.family)
                                      and early.start < e.start < late.start for e in codices[a.codex])
                        level = 1 if between else 3
                elif late.start[0] - early.start[0] <= 1:
                    level = 2
            best = max(best, (level, a.codex))
    return best


# ---------------------------------------------------------------- the texts

def paragraphs(raw):
    with (raw / "forms.tsv").open(encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            cells = line.rstrip("\r\n").split("\t")
            if len(cells) > 2 and cells[1].strip().isdigit():
                yield cells[0].strip(), int(cells[1]), cells[2:]


def first_pass(raw, info, focus, anchors):
    s = SimpleNamespace(paragraphs=0, tokens=0, length=Counter(), kept=defaultdict(list),
                        openings=defaultdict(list), circle={}, census=defaultdict(lambda: [0, set()]),
                        units=defaultdict(set), called=defaultdict(dict), handles=defaultdict(set), stored=[])
    persons = PEOPLE["N"][0] | PEOPLE["M"][0]
    for pin, number, raw_words in paragraphs(raw):
        family, panel, _ = info.get(pin, (pin, pin[:2], 0))
        begun = s.length[pin]
        s.length[pin] += len(raw_words)
        s.paragraphs += 1
        s.tokens += len(raw_words)
        words = read_words(raw_words)
        if not words:
            continue
        if family in focus:
            s.kept[family].append((pin, number, words))
        if panel == "BH" and begun < OPENING:
            s.openings[pin].append([w[0] for w in words[:OPENING - begun]])
        hits = find_names(words)
        if panel == "BH":
            marks = company_marks(words, hits)
            if marks:
                s.circle.setdefault(family, set()).update(marks)
        if not hits:
            continue
        places = None
        for hit in hits:
            cell = s.census[(panel, hit.kind, hit.role)]
            cell[0] += 1
            cell[1].add(family)
            if panel == "BH":
                if is_pair(hit.kind):
                    s.units[hit.kind].add(family)
                if hit.role == "called":
                    at = begun + words[hit.start][2]
                    s.called[family][hit.kind] = min(at, s.called[family].get(hit.kind, at))
            if hit.kind in persons:
                if places is None:
                    places = lands(words)
                near = {"land:" + code for i, code in places if hit.start - 15 <= i <= hit.end + 15}
                near |= {"from:" + NISBAS[w[0]] for w in words[hit.end - 1:hit.end + 3] if w[0] in NISBAS}
                for handle in near:
                    s.handles[(panel, hit.kind, handle)].add(family)
        if len(hits) > 1 and any(hit.kind in anchors for hit in hits):
            s.stored.append(Para(panel, family, pin, number, words, hits))
    return s


def runs_of(norms, length):
    return {tuple(norms[i:i + length]) for i in range(len(norms) - length + 1)}


def second_pass(raw, info, wanted):
    """Where each wanted run occurs: run -> family -> (pin, paragraph, word, document word just before)."""
    lengths = defaultdict(set)
    for run in wanted:
        lengths[run[0]].add(len(run))
    places = defaultdict(dict)
    for pin, number, raw_words in paragraphs(raw):
        words = read_words(raw_words)
        norms = [w[0] for w in words]
        family = info.get(pin, (pin,))[0]
        for i, word in enumerate(norms):
            for length in lengths.get(word, ()):
                run = tuple(norms[i:i + length])
                if run in wanted and family not in places[run]:
                    before = any(x in DOCS for x in norms[max(0, i - DOC_NEAR):i])
                    places[run][family] = (pin, number, words[i][2], before)
    return places


# ---------------------------------------------------------------- comparisons

def distance(a, b):
    return max(b.start - a.end, a.start - b.end)


def meetings(stored, left, right, label_of, notice_runs):
    """Passages naming both persons. left and right are (sure kinds, possible kinds)."""
    rows = []
    for para in stored:
        best = None
        for a in para.hits:
            for b in para.hits:
                if a.kind not in left[0] | left[1] or b.kind not in right[0] | right[1]:
                    continue
                gap = distance(a, b)
                if 0 <= gap <= NEAR:
                    key = (not (a.kind in left[0] and b.kind in right[0]), gap)
                    if best is None or key < best[0]:
                        best = (key, a, b)
        if best is None:
            continue
        (unsure, _), a, b = best
        first, last = min(a.start, b.start), max(a.end, b.end)
        norms = [w[0] for w in para.words]
        docs = [i for i, word in enumerate(norms) if word in DOCS]
        low, high = max(0, first - 10), last + 10
        two = any(low <= i < high and (norms[i] in DUALS or (i and norms[i - 1] == TWO)) for i in docs)
        runs = runs_of(norms[low:high], COPY)
        rows.append({
            "text": label_of.get(para.family, "outside"), "panel": para.panel, "pin": para.pin,
            "family": para.family, "paragraph": para.number, "first": para.words[first][2],
            "last": para.words[last - 1][2], "sure": not unsure, "forms": a.kind + " & " + b.kind,
            "roles": a.role + " & " + b.role,
            "doc_near": [any(h.start - DOC_NEAR <= i < h.end + DOC_NEAR for i in docs) for h in (a, b)],
            "two": two, "copy_of_notice": bool(runs & notice_runs), "runs": runs,
        })
    group_copies(rows)
    return rows


def group_copies(rows):
    parent, owner = list(range(len(rows))), {}

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    for i, row in enumerate(rows):
        for run in row["runs"]:
            a, b = root(i), root(owner.setdefault(run, i))
            parent[max(a, b)] = min(a, b)
    for i, row in enumerate(rows):
        row["passage"] = root(i) + 1


def summarize(rows):
    outside = [r for r in rows if r["text"] == "outside" and not r["copy_of_notice"]]
    sure = [r for r in outside if r["sure"]]
    both = [r for r in sure if all(r["doc_near"])]
    return {
        "in_notice_or_targets": sum(r["text"] != "outside" for r in rows),
        "copies_of_notice_elsewhere": sum(r["text"] == "outside" and r["copy_of_notice"] for r in rows),
        "outside_passages_possible_names": len({r["passage"] for r in outside if not r["sure"]}),
        "outside_passages_sure_names": {p: len({r["passage"] for r in sure if r["panel"] == p})
                                        for p in ("BH", "BB", "AB")},
        "sure_names_with_a_document_by_each": len({r["passage"] for r in both}),
        "of_these_with_two_documents_mentioned": len({r["passage"] for r in both if r["two"]}),
    }


def decoy_test(s, anchor, wanted, banned):
    """Is the wanted name found near the anchor more often than other compound names are?"""
    near = defaultdict(set)
    for para in s.stored:
        if para.panel != "BH" or para.family in banned:
            continue
        anchors = [h for h in para.hits if h.kind in anchor]
        for hit in para.hits:
            if is_pair(hit.kind) and hit.kind not in anchor and any(0 <= distance(hit, a) <= NEAR for a in anchors):
                near[hit.kind].add(para.family)
    rows = {kind: (len(families - banned), len(near[kind]))
            for kind, families in s.units.items() if kind not in anchor and families - banned}
    total, marked = sum(n for n, _ in rows.values()), sum(k for _, k in rows.values())
    drawn = sum(rows[kind][0] for kind in rows if kind in wanted)
    seen = sum(rows[kind][1] for kind in rows if kind in wanted)
    tail = None
    if drawn and drawn < total:
        ways = sum(math.comb(marked, k) * math.comb(total - marked, drawn - k)
                   for k in range(seen, min(marked, drawn) + 1))
        tail = ways / math.comb(total, drawn)
    share = seen / drawn if drawn else 0
    better = [kind for kind, (n, k) in rows.items() if kind not in wanted and n >= 5 and k and k / n >= share]
    return {"families_with_name": drawn, "of_these_near_anchor": seen, "other_name_families": total - drawn,
            "of_these_near_anchor_other_names": marked - seen, "tail": tail,
            "other_names_with_an_equal_or_higher_share": len(better),
            "passes": tail is not None and tail <= TAIL and seen >= 2}, rows


def company_test(circle, words_of, keys, focus, targets):
    """Do a Tablet's other people and places resemble those in Tablets to a named recipient?

    Calibration first: for recipients unrelated to this question, can one Tablet find another to the
    same person among nineteen of similar length, with that person's own name removed?
    """
    spread = Counter(mark for marks in circle.values() for mark in marks)
    weight = {mark: math.log((len(circle) + 1) / n) ** 2 for mark, n in spread.items()}
    none = frozenset()

    def closeness(a, b, drop=none):
        one, two = circle.get(a, none) - drop, circle.get(b, none) - drop
        shared = one & two
        if not shared:
            return 0.0
        return math.fsum(weight[m] for m in shared) / math.sqrt(
            math.fsum(weight[m] for m in one) * math.fsum(weight[m] for m in two))

    def order(text):
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    known = sorted(f for f in circle if keys.get(f) and words_of.get(f) and f not in focus)
    groups = defaultdict(list)
    for family in known:
        groups[keys[family]].append(family)

    def peers(size, key, skip, count):
        pool = [f for f in known if keys[f] != key and f not in skip]
        pool.sort(key=lambda f: (abs(math.log(words_of[f] / size)), f))
        return pool[:count]

    trials = wins = 0
    for key in sorted(groups, key=order):
        if trials == 200:
            break
        if len(groups[key]) < 2 or recipient_class(key) or re.search(r"unknown|various|unidentified|general", key):
            continue
        probe, mate = sorted(groups[key], key=order)[:2]
        others = peers(words_of[mate], key, {probe, mate}, 19)
        if len(others) < 19:
            continue
        drop = frozenset("name:" + kind for kind in latin_kinds(key))
        score = closeness(probe, mate, drop)
        trials += 1
        wins += score > 0 and all(closeness(probe, other, drop) < score for other in others)
    calibrated = trials >= 50 and wins / trials >= 0.20

    rows = []
    for key in sorted(groups):
        sides = [side for side, level in recipient_class(key).items() if level == 2]
        if not sides:
            continue
        for label, target in targets.items():
            if not circle.get(target) or not words_of.get(target):
                continue

            def score_of(family):
                return math.fsum(closeness(family, member) for member in groups[key]) / len(groups[key])

            score = score_of(target)
            others = peers(words_of[target], key, none, 99)
            shared = sorted(circle[target] & set().union(*(circle[m] for m in groups[key])))
            rows.append({"target": label, "side": "+".join(sorted(sides)), "recipient": key[:100],
                         "tablets": len(groups[key]), "score": round(score, 4),
                         "rank": 1 + sum(score_of(o) >= score for o in others) if score > 0 else None,
                         "compared": len(others), "shared": shared[:10]})
    return {"trials": trials, "wins": wins, "chance": 0.05, "calibrated": calibrated,
            "recipient_groups_tried": len({r["recipient"] for r in rows}),
            "best": sorted((r for r in rows if r["rank"]), key=lambda r: (r["rank"], r["target"], r["recipient"]))[:12]}


def read_notice(kept):
    """Find the notice by its words, not its paragraph number, and list the names around it."""
    wanted = tuple(clean(word) for word in NOTICE_WORDS.split())
    found, runs = [], set()
    for pin, number, words in kept:
        norms = [w[0] for w in words]
        if wanted not in runs_of(norms, len(wanted)):
            continue
        runs |= runs_of(norms, COPY)
        spot = next(i for i in range(len(norms)) if tuple(norms[i:i + len(wanted)]) == wanted)
        around = [(n, w) for p, n, w in kept if p == pin and abs(n - number) <= 1]
        names = [{"paragraph": n, "word": w[h.start][2], "form": h.kind, "role": h.role}
                 for n, w in around for h in find_names(w)]
        docs = [i for i, word in enumerate(norms) if word in DOCS]
        found.append({
            "pin": pin, "paragraph": number, "word": words[spot][2], "names": names,
            "lands": sorted({code for _, w in around for _, code in lands(w)}),
            "this_document_at": [words[i][2] for i in docs if i and norms[i - 1] == THIS],
            "another_document_at": [words[i][2] for i in docs
                                    if (i and norms[i - 1] in OTHER) or (i + 1 < len(norms) and norms[i + 1] in OTHER)],
        })
    return found, runs


# ---------------------------------------------------------------- checks on invented phrases

def self_check():
    ali_upon = "".join(map(chr, (0x0639, 0x064E, 0x0644, 0x064E, 0x0649)))
    ali_name = "".join(map(chr, (0x0639, 0x064E, 0x0644, 0x0650, 0x064A, 0x0651)))
    cases = [
        ("یا محمد علیک بهائی", [("Muhammad+upon", "called")]),
        ("یا محمد قبل علی", [("Muhammad-Ali", "called")]),
        ("یا محمد قبل تقی", [("Muhammad-Taqi", "called")]),
        ("علی قبل محمد", [("Ali-Muhammad", "mentioned")]),
        ("نبیل قبل علی", [("Nabil-Ali", "mentioned")]),
        ("جناب نبیل اکبر علیه بهاء الله", [("Nabil-Akbar", "titled")]),
        ("نبیل اعظم", [("Nabil-Azam", "mentioned")]),
        ("کتاب محمد " + ali_upon + " الارض", [("Muhammad+upon", "mentioned")]),
        ("کتاب محمد " + ali_name, [("Muhammad-Ali", "mentioned")]),
        ("کتاب محمد علی الارض", [("Muhammad-Ali?", "mentioned")]),
        ("جناب حاجی محمد علی علیه بهائی", [("Muhammad-Ali", "titled")]),
        ("جناب محمد" + HALF_SPACE + "علی", [("Muhammad-Ali", "titled")]),
        ("جناب محمدعلی", [("Muhammad-Ali", "titled")]),
        ("جناب محمد علی اکبر", [("Muhammad-Ali-Akbar", "titled")]),
        ("م ح م د قبل علی", [("Muhammad-Ali", "mentioned")]),
        ("ملا محمد قائنی", [("Qaini", "titled")]),
        ("جناب محمد علی قائنی", [("Muhammad-Ali", "titled")]),
        ("صل علی محمد و آل محمد", []),
        ("صحیفه ای محمد قبل علی", [("Muhammad-Ali", "mentioned")]),
    ]
    failed = []
    for number, (text, expected) in enumerate(cases, 1):
        if [(h.kind, h.role) for h in find_names(read_words(text.split()))] != expected:
            failed.append("name case %d" % number)
    for number, (text, expected) in enumerate(
            [("ارض خا", ["kha"]), ("ارض الخاء", ["kha"]), ("ارض را", []), ("ارض و", [])], 1):
        if [code for _, code in lands(read_words(text.split()))] != expected:
            failed.append("land case %d" % number)
    witnesses = [
        ("BLIB_Or11097#065", ("BLIB_Or11097", "item", (65, 0), (65, 0))),
        ('<a href="x">INBA98:174.06-176.13</a>', ("INBA98", "page", (174, 6), (176, 13))),
        ('<a href="x">Berlin3655.116r-117v</a>', ("Berlin3655", "folio", (232, 0), (235, 0))),
        ('<a href="x">NLAI_BH1.171x</a>', ("NLAI_BH1", "page", (171, 0), None)),
    ]
    for number, (text, expected) in enumerate(witnesses, 1):
        if [parse_witness(part) for part in pieces_of(text)] != [expected]:
            failed.append("witness case %d" % number)
    recipients = [
        ("Nabíl-i-Akbar (Áqá Muḥammad-i-Qá’iní)", {"N": 2}), ("Mírzá Muḥammad-‘Alíy-i-Iṣfahání", {"M": 2}),
        ("Muḥammad-‘Alíy-i-Qá’iní", {"M": 2}), ("Nabíl-i-A‘ẓam", {}), ("‘Alí-Muḥammad", {}),
    ]
    for number, (text, expected) in enumerate(recipients, 1):
        if recipient_class(text) != expected:
            failed.append("recipient case %d" % number)
    return failed, len(cases) + 4 + len(witnesses) + len(recipients)


# ---------------------------------------------------------------- main

def write_tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python3 -B persons.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    if raw.resolve() == out.resolve():
        sys.exit("OUT must differ from RAW")
    out.mkdir(parents=True, exist_ok=True)
    failed, checked = self_check()
    if failed:
        write_json(out / "results.json", {"decision": "self_check_failed", "failed": failed, "checked": checked})
        sys.exit(1)

    info = read_records(raw)

    def family_of(pin):
        return info[pin][0] if pin in info else pin

    book = read_catalogue(raw, family_of)

    def row_of(family):
        return book.rows.get(family, {"recipient": "", "date": "", "volumes": set()})

    targets = {label: family_of(pin) for label, pin in TARGETS.items()}
    notice = family_of(NOTICE)
    label_of = {targets["A"]: "A", targets["B"]: "B", notice: "notice"}
    focus = set(label_of)
    recipient_kinds = {label: latin_kinds(row_of(family)["recipient"]) for label, family in targets.items()}
    anchors = PEOPLE["N"][0] | PEOPLE["N"][1] | recipient_kinds["A"]
    s = first_pass(raw, info, focus, anchors)

    # The notice, and passages that name both of its persons.
    notice_places, notice_runs = read_notice(s.kept[notice])
    noted = {name["form"] for place in notice_places for name in place["names"]}
    notice_ok = bool(noted & PEOPLE["N"][0]) and bool(noted & PEOPLE["M"][0])
    pairs = {"notice_names": (PEOPLE["N"], PEOPLE["M"])}
    a_kinds, b_kinds = recipient_kinds["A"], recipient_kinds["B"]
    if not a_kinds or not b_kinds:
        catalogue_pair = "not_searchable"
    elif a_kinds & b_kinds:
        catalogue_pair = "same_name_for_both"
    else:
        catalogue_pair = "searched"
        pairs["catalogue_recipients"] = ((a_kinds, frozenset()), (b_kinds, frozenset()))
    met, decoys, decoy_rows = {}, {}, {}
    for title, (left, right) in pairs.items():
        met[title] = meetings(s.stored, left, right, label_of, notice_runs)
        banned = focus | {r["family"] for r in met[title] if r["copy_of_notice"]}
        decoys[title], decoy_rows[title] = decoy_test(s, left[0], right[0], banned)

    # Candidate texts for each person, by catalogue recipient or by a call in the text.
    families = {family for family, panel, _ in info.values() if panel == "BH"}
    families |= {family_of(pin) for pin in book.rows if pin.startswith("BH")}
    levels = {"N": {}, "M": {}}
    for family in sorted(families | focus):
        classes = recipient_class(row_of(family)["recipient"])
        for side, (sure, possible) in PEOPLE.items():
            level = classes.get(side, 0)
            for kind, place in s.called.get(family, {}).items():
                if kind in sure:
                    level = max(level, 2 if place <= EARLY else 1)
                elif kind in possible and place <= EARLY:
                    level = max(level, 1)
            if level or family in focus:
                levels[side][family] = level

    # Openings of all candidates, the two supplied openings, and wording shared by the three focus texts.
    pins_of = defaultdict(list)
    for pin in s.openings:
        pins_of[family_of(pin)].append(pin)
    candidates = sorted(set(levels["N"]) | set(levels["M"]))
    opening_runs = {}
    for family in candidates:
        pin = family if family in s.openings else min(pins_of.get(family, [""]))
        opening_runs[family] = set().union(*(runs_of(part, RUN) for part in s.openings.get(pin, [])))
    supplied = {label: tuple(clean(word) for word in text.split()) for label, text in OPENING_WORDS.items()}
    located = {}
    for family in focus:
        located[family] = {}
        for pin, number, words in s.kept[family]:
            norms = [w[0] for w in words]
            for i in range(len(norms) - COPY + 1):
                located[family].setdefault(tuple(norms[i:i + COPY]), (pin, number, words[i][2]))
    joins = {"A_and_B": (targets["A"], targets["B"]), "notice_and_A": (notice, targets["A"]),
             "notice_and_B": (notice, targets["B"])}
    shared = {title: set(located[x]) & set(located[y]) for title, (x, y) in joins.items()}
    wanted = set(supplied.values()).union(*opening_runs.values(), *shared.values())
    places = second_pass(raw, info, wanted)

    naming = {(r["pin"], r["paragraph"]) for r in met["notice_names"] if r["sure"]}
    citations = {}
    for family in candidates:
        found = {}
        for run in sorted(opening_runs[family]):
            others = {f: p for f, p in places.get(run, {}).items() if f != family}
            if not 1 <= len(others) <= RARE:
                continue
            for other, place in others.items():
                level = 2 if other == notice or place[:2] in naming else int(place[3])
                if other not in found or level > found[other][0]:
                    found[other] = (level, place)
        citations[family] = found
    cite_level = {family: max([level for level, _ in found.values()] or [0]) for family, found in citations.items()}

    # The proposed pair against every other pair, by the same seven marks.
    notice_date = row_of(notice)["date"]
    relation = {family: date_relation(row_of(family)["date"], notice_date) for family in candidates}

    def marks_of(x, y):
        level, _ = witness_level(book.witnesses.get(x, []), book.witnesses.get(y, []), book.codices)
        return (levels["N"].get(x, 0), levels["M"].get(y, 0), DATE_SCORE[relation[x]], DATE_SCORE[relation[y]],
                cite_level[x], cite_level[y], level)

    directions = {"A_to_N_and_B_to_M": (targets["A"], targets["B"]), "B_to_N_and_A_to_M": (targets["B"], targets["A"])}
    proposed = {title: marks_of(x, y) for title, (x, y) in directions.items()}
    chosen = max(sorted(proposed), key=lambda title: (min(proposed[title][:2]), sum(proposed[title])))
    score = proposed[chosen]
    rivals = []
    for x in sorted(levels["N"]):
        for y in sorted(levels["M"]):
            if x == y or {x, y} == set(targets.values()):
                continue
            if levels["N"][x] < score[0] or levels["M"][y] < score[1]:
                continue
            marks = marks_of(x, y)
            if all(mine >= theirs for mine, theirs in zip(marks, score)):
                rivals.append((x, y, marks))

    # Company kept by each Tablet.
    words_of = {family: (info[family][2] if family in info else 0) or s.length.get(family, 0) for family in s.circle}
    keys = {family: latin(row_of(family)["recipient"]) for family in s.circle}
    company = company_test(s.circle, words_of, keys, focus, targets)

    # Reports on the two Tablets.
    passages, reports = [], {}
    for label, family in targets.items():
        row = row_of(family)
        at = {}
        for title, phrase in supplied.items():
            at[title] = next(((pin, number, words[i][2]) for pin, number, words in s.kept[family]
                              for i in range(len(words)) if tuple(w[0] for w in words[i:i + len(phrase)]) == phrase), None)
        calls, forms = Counter(), Counter()
        for pin, number, words in s.kept[family]:
            for word, code in calls_in(words):
                calls[code] += 1
                passages.append(("call_in_" + label, "BH", pin, family, number, word, word, code))
            for hit in find_names(words):
                forms[hit.kind + "/" + hit.role] += 1
        for other, (level, place) in sorted(citations[family].items()):
            passages.append(("opening_of_%s_repeated" % label, other[:2], place[0], other, place[1], place[2],
                             place[2], "level %d" % level))
        reports[label] = {
            "pin": TARGETS[label], "family": family, "records_read": len({p for p, _, _ in s.kept[family]}),
            "recipient": short(row["recipient"]), "recipient_matches": recipient_class(row["recipient"]),
            "date": row["date"], "date_against_notice": relation[family], "supplied_opening_at": at[label],
            "other_supplied_opening_at": at["B" if label == "A" else "A"],
            "families_with_supplied_opening": len(places.get(supplied[label], {})),
            "calls": dict(calls), "names": dict(forms), "other_texts_repeating_opening": len(citations[family]),
        }

    reuse = {}
    for title, (x, y) in joins.items():
        rare = [run for run in shared[title] if len(set(places.get(run, {})) - {x, y}) <= RARE]
        reuse[title] = {"shared_runs": len(shared[title]), "not_formulas": len(rare)}
        for run in sorted(rare, key=lambda r: located[x][r])[:40]:
            for family in (x, y):
                pin, number, word = located[family][run]
                passages.append(("shared_" + title, "BH", pin, family, number, word, word + COPY - 1, ""))

    for title, rows in met.items():
        for r in rows:
            detail = "%s; %s; %s; documents %d+%d; two %d; passage %d%s" % (
                r["forms"], r["roles"], "sure" if r["sure"] else "possible", *map(int, r["doc_near"]),
                r["two"], r["passage"], "; copy of notice" if r["copy_of_notice"] else "")
            passages.append(("both_%s:%s" % (title, r["text"]), r["panel"], r["pin"], r["family"],
                             r["paragraph"], r["first"], r["last"], detail))

    # What tells against the proposal.
    against = []
    for label, family in targets.items():
        recipient = row_of(family)["recipient"]
        if recipient and not recipient_class(recipient):
            against.append("the catalogue names a different recipient for " + label)
        if relation[family] == "later":
            against.append(label + " is dated later than the notice")
    outside = summarize(met["notice_names"])["sure_names_with_a_document_by_each"]
    if any(reports[label]["supplied_opening_at"] is None for label in targets):
        decision = "check_catalogue_ids"
    elif not notice_ok:
        decision = "notice_not_read_as_described"
    elif against:
        decision = "contradicted_by_catalogue"
    elif min(score[:2]) == 0:
        decision = "addressees_not_established"
    elif rivals:
        decision = "other_pairs_fit_as_well"
    elif not outside or not decoys["notice_names"]["passes"]:
        decision = "no_independent_link"
    else:
        decision = "lead_for_source_reading"

    census = {}
    for (panel, kind, role), (count, found) in s.census.items():
        if kind in WATCHED:
            census.setdefault(panel, {}).setdefault(kind, {})[role] = {"hits": count, "families": len(found)}
    everyone = {latin(row["recipient"]) for row in book.rows.values() if recipient_class(row["recipient"]).get("M") == 2}
    write_json(out / "results.json", {
        "decision": decision, "against": against, "self_check": {"checked": checked, "failed": []},
        "inputs": {"records": len(info), "paragraphs": s.paragraphs, "tokens": s.tokens,
                   "catalogue_rows": len(book.rows), "witnesses_read": book.read, "witnesses_not_read": book.unread},
        "notice": {"date": notice_date, "recipient": short(row_of(notice)["recipient"]),
                   "names_as_described": notice_ok, "places": notice_places},
        "targets": reports, "shared_wording": reuse,
        "volumes_shared_by_A_and_B": sorted(row_of(targets["A"])["volumes"] & row_of(targets["B"])["volumes"]),
        "census": census, "nabil_akbar_in_BB_should_be_zero": sum(
            r["families"] for r in census.get("BB", {}).get("Nabil-Akbar", {}).values()),
        "catalogue_recipient_pair": catalogue_pair,
        "passages_naming_both": {title: summarize(rows) for title, rows in met.items()},
        "decoys": decoys, "company": company,
        "rivals": {"order": ["name N", "name M", "date N", "date M", "opening cited N", "opening cited M", "witness"],
                   "proposed": proposed, "compared_as": chosen,
                   "texts_for_N": sum(v > 0 for v in levels["N"].values()),
                   "texts_for_M": sum(v > 0 for v in levels["M"].values()),
                   "different_M_recipients_in_catalogue": len(everyone),
                   "pairs_as_good_or_better": len(rivals),
                   "of_these_with_A_or_B": sum(bool({x, y} & set(targets.values())) for x, y, _ in rivals),
                   "of_these_with_the_notice_itself": sum(notice in (x, y) for x, y, _ in rivals)},
    })
    write_tsv(out / "passages.tsv",
              ("what", "panel", "pin", "family", "paragraph", "first_word", "last_word", "detail"), passages)
    write_tsv(out / "texts.tsv",
              ("side", "family", "name_level", "recipient", "date", "against_notice", "opening_cited"),
              [(side, family, level, short(row_of(family)["recipient"]), row_of(family)["date"], relation[family],
                cite_level[family]) for side in "NM" for family, level in sorted(levels[side].items())])
    ranked = sorted(rivals, key=lambda r: (-sum(r[2]), r[0], r[1]))[:200]
    write_tsv(out / "pairs.tsv", ("text_for_N", "text_for_M", "marks", "codex"),
              [(x, y, " ".join(map(str, marks)),
                witness_level(book.witnesses.get(x, []), book.witnesses.get(y, []), book.codices)[1])
               for x, y, marks in ranked])
    names = [("form", panel, kind, role, count, len(found)) for (panel, kind, role), (count, found) in s.census.items()]
    names += [("handle", panel, kind, handle, "", len(found)) for (panel, kind, handle), found in s.handles.items()]
    names += [("decoy_" + title, "BH", kind, "near anchor: %d" % k, "", n)
              for title, rows in decoy_rows.items() for kind, (n, k) in rows.items()]
    write_tsv(out / "names.tsv", ("table", "panel", "form", "role_or_handle", "hits", "families"),
              sorted(names, key=lambda r: tuple(map(str, r))))
    print(decision)


if __name__ == "__main__":
    main()

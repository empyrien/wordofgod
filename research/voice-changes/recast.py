#!/usr/bin/env python3
"""recast.py RAW OUT

When wording used for one recipient is used again for another, what happens to
the calls, the second person and the names, compared with ordinary words?

The method, its limits and the order in which to read the output are in
speech.md. Python 3.9 or later, standard library only. Reads records.csv,
forms.tsv and catalog.csv from RAW. Writes only to OUT, and writes no source
wording: labels, counts and coordinates (paragraph:word) only.
"""
import csv
import hashlib
import html
import json
import math
import random
import re
import sys
import unicodedata
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------- settings
SEED = 20261224
K = 6                 # words in a seed
MAX_FAMILIES = 8      # a seed found in more families than this is a formula
MAX_OCCURRENCES = 16
MIN_SEEDS = 8         # seeds needed in one chain
MIN_MATCHED = 40      # identical words needed in one passage
MAX_STEP = 40         # largest step between seeds in a chain
MAX_SKEW = 15
LOCAL = 12            # a longer gap is set aside, not scored
EDGE = 8              # words inspected before a passage begins
FILLER_TYPES = 200
DRAWS = 1999
MIN_CLUSTERS = 20
ALPHA = 0.01
MIN_AUC = 0.60
RESERVED = (3, 4)
PLANTS, PLANT_WORDS = 60, 150
PARTS = 16

# Known before the design. Any cluster touching these families is kept out of
# every test. Add further known parallels here BEFORE the first run.
KNOWN = frozenset("BH00223 BH00653 BH00475 BB00461 BB00674 BB00675".split())
KNOWN_PAIR = ('BH00223', 'BH00653', 11, 14)
# units.md skips this family before its words are examined. So does this script.
SKIP = frozenset(['BB00373'])


def stop(message):
    raise SystemExit('recast.py: ' + message)


# ---------------------------------------------------------------- spelling
FOLD = str.maketrans({
    'ى': 'ي', 'ی': 'ي', 'ې': 'ي', 'ے': 'ي', 'ک': 'ك', 'ڪ': 'ك',
    'ة': 'ه', 'ہ': 'ه', 'ە': 'ه', 'ھ': 'ه', 'ٱ': 'ا', 'ء': None})


def norm(word):
    """Letters only. Vowel signs, hamza, joiners and punctuation are removed."""
    text = unicodedata.normalize('NFKD', word).translate(FOLD)
    return ''.join(c for c in text if unicodedata.category(c) in ('Lo', 'Nd'))


def L(text):
    return frozenset(norm(w) for w in text.split())


# ---------------------------------------------------------------- word lists
# From general grammar and common names. No source passage was consulted.
WAW, AY, ILAHI, ABD = norm('و'), norm('اي'), norm('الهي'), norm('عبد')
ABDAL, LAYTA, HADIR = norm('عبدال'), norm('ليت'), norm('الحاضر')
AL, UN, HE = norm('ال'), norm('ون'), norm('ه')
KAF, ANTA, MAN = norm('ك'), norm('انت'), norm('من')

YA = norm('يا')
# The rarer Arabic call spelled like Persian "whether" is left out.
HEADS = L("يا فيا ايها ايتها ياايها يايها ياايتها يايتها اي")
GOD_BARE = L("الهي اللهم سبحانك الها پروردگارا خداوندا")
GOD_TERMS = L("""الهي اله الهنا رب ربي ربنا الله محبوبي مقصودي معبودي سيدي
    مولاي محبوب مقصود معبود مالك خالق من موجد فاطر غافر غفار ستار پروردگار
    خداوند خدا خداي يزدان كردگار""")
CONSTRUCT = L("""اهل ملأ معشر معاشر حزب اصحاب اولياء احباء ابناء عباد اماء
    ذوي اولي اولو جمع جمهور ياران دوستان بندگان""")
GROUP = CONSTRUCT | L("""قوم قومي ناس الناس احبائي احباي اوليائي اولياي عبادي
    العباد امائي اماي علماء العلماء امراء الامراء ملوك الملوك ابنائي الذين
    المؤمنون المؤمنين المشركون المشركين الغافلون الغافلين الاحزاب احزاب
    اغصان اغصاني افنان افناني اوراق اوراقي ورقات مردم مردمان پسران فرزندان
    عاشقان مدعيان جاهلان غافلان دانايان اهالي قبايل""")
THINGS = L("""ارض الارض قلم القلم قلمي مدينه المدينه بحر البحر سماء السماء
    شمس قمر جبل جبال نسيم قلب القلب ليل يوم بيت عين كعبه لوح صحراء بر
    اشجار شجره هدهد بلبل""")
EPITHETS = L("""كريم رحيم رحمن الرحمن عظيم عزيز حكيم عليم قدير غفور جليل
    لطيف حي قيوم ورقاء عندليب سلطان حبيب حبيبي جمال""")
NOT_CALL = L("حسره حسرت حسرتا اسفا اسفي عجبا ويل ويلتي لها له للعجب")

NAMES_ALWAYS = L("""محمد حسين ابراهيم اسمعيل اسماعيل يعقوب يوسف موسي عيسي
    فاطمه زينب مريم جعفر سليمان داود اسحق اسحاق حيدر قاسم عباس هاشم عمران
    نوح خديجه يونس ايوب هارون رستم محمدعلي محمدحسين حسينعلي عليمحمد
    غلامعلي غلامحسين عليقلي حسينقلي ابوالقاسم ابوالحسن ابوالفضل نصرالله
    فتحالله لطفالله اسدالله حبيبالله عنايتالله هدايتالله روحالله""")
NAMES_CONTEXT = L("""علي حسن احمد محمود مهدي هادي رضا جواد صادق باقر كاظم
    نصير امين اكبر اصغر نبيل سلمان زين بديع سمندر يحيي زكريا صالح خليل
    ذبيح مجيد بهرام مهربان غلام تقي نقي عسكر اشرف كمال نظر طاهر طاهره""")
NAMES = NAMES_ALWAYS | NAMES_CONTEXT
HONOR = L("""جناب حضرت اقا اقاي ميرزا حاجي حاج ملا سيد شيخ استاد كربلايي
    مشهدي""")
LINKS = HONOR | L("قبل بعد ابن بن بنت اسم")
CUES = L("""قوله قال قلنا يقول نزل نزلت انزل انزلنا نزلنا اقرأ اقرؤا اتل
    اتلوا ميفرمايد فرموده""")

YOU_S = L("""انت لك بك اليك عليك منك عنك فيك معك انك لانك كانك لعلك لكنك
    اياك تو ترا تورا""")
YOU_P = L("""انتم لكم بكم اليكم عليكم منكم عنكم فيكم معكم انكم لانكم كانكم
    لعلكم لكنكم اياكم شما شمارا""")
YOU_D = L("انتما لكما بكما اليكما عليكما منكما")
FREE_YOU = L("انت انتم انتما")
PERSIAN_YOU = L("تو ترا تورا شما شمارا")
FREE_OTHER = L("هو هي هم هما انا نحن")
PERSIAN_OTHER = L("او اورا ايشان انها من ما مرا مارا")
SUFFIXES = ((norm('كما'), 'D'), (norm('كم'), 'P'), (KAF, 'S'))
ALTERNATES = tuple(sorted(L("ه ها هم نا ي كم ك")))
OTHER_PERSON = tuple(sorted(L("ه ها هم هما ي ني نا")))
WITH_AL = L("الهك الهكم")
# Words that end in kaf or kam without a pronoun.
K_STEMS = L("""ملك مالك ملوك ذلك تلك كذلك بذلك لذلك فذلك اولئك شك شرك مشرك
    يشرك اشرك فلك افلاك ملائك سلوك سالك مسلك مسالك ممالك ترك يترك تارك تمسك
    متمسك يمسك امسك مسك هنالك هناك درك ادرك ادراك يدرك مدرك مدارك تبارك
    مبارك بارك اشراك هلك مهلك هلاك سفك فك تحرك محرك متحرك يحرك تحريك شريك
    اشتراك املاك يملك تملك خاك پاك نزديك تاريك باريك كوچك يك اشك نمك بانك
    هولناك دردناك بابك مزدك مملوك متروك حكم محكم يحكم احكم حاكم محاكم تحاكم
    تراكم متراكم مستحكم كم""")

(WORD, FILL, HEAD, TERM, YOU, GODYOU, OPENYOU, NAME, OTHER) = range(9)
KIND_NAMES = ('other_words', 'filler', 'call_word', 'call_term',
              'second_person', 'address_to_god', 'second_person_unresolved',
              'name_outside_call', 'other_call')
READER_KINDS = frozenset((HEAD, TERM, YOU))
# Grades of a call: N named, D described or unlisted, P plural or collective,
# G God, T thing or place, U unresolved epithet.
READER = frozenset('NDP')
CHANGED = ('changed_same_grade', 'changed_other_grade')


# ---------------------------------------------------------------- labelling
class Lexicon:
    def __init__(self, counts, filler):
        self.counts, self.filler, self.memo = counts, filler, {}

    def you(self, word):
        """(number, stem) of a second-person form, or ('', '')."""
        got = self.memo.get(word)
        if got is None:
            got = self.memo[word] = self._you(word)
        return got

    def _you(self, word):
        none = ('', '')
        if not word or word in K_STEMS:
            return none
        if len(word) > 3 and word[0] in 'وفبلك' and word[1:] in K_STEMS:
            return none
        forms = [word]
        if len(word) >= 3 and word[0] in 'وف':
            forms.append(word[1:])
        for form in forms:
            for number, group in (('S', YOU_S), ('P', YOU_P), ('D', YOU_D)):
                if form in group:
                    return number, explicit_stem(form)
        if has_article(word):
            return none
        for suffix, number in SUFFIXES:
            if word.endswith(suffix):
                stem = word[:-len(suffix)]
                known = sum(stem + s in self.counts
                            for s in ALTERNATES if s != suffix)
                return (number, stem) if len(stem) >= 3 and known >= 2 else none
        return none


def explicit_stem(form):
    if form in FREE_YOU:
        return 'FREE'
    if form in PERSIAN_YOU:
        return 'PERSIAN'
    for suffix, _ in SUFFIXES:
        if form.endswith(suffix):
            return form[:-len(suffix)]
    return form


def has_article(word):
    if len(word) > 4 and word[0] in 'وف':
        word = word[1:]
    return word not in WITH_AL and word.startswith(('ال', 'بال', 'كال', 'لل'))


def is_head(words, i, lang):
    word = words[i]
    if word not in HEADS:
        return False
    if word not in (YA, AY) or (word == YA and (lang == 'ar' or i == 0)):
        return True
    following = words[i + 1] if i + 1 < len(words) else ''
    if following in GOD_TERMS and following != MAN:
        return True
    if word == YA:
        # In Persian this spelling is usually "or", so a listed term is needed.
        return (following in HEADS or following in NAMES or following in GROUP
                or following in HONOR or following.startswith(ABDAL))
    # In Arabic this spelling is usually "that is" or "which". In Persian it
    # may be a detached indefinite ending after a word in he.
    return lang != 'ar' and not (i > 0 and words[i - 1].endswith(HE))


def is_bare_god(words, i, lang):
    word = words[i]
    if word not in GOD_BARE:
        return False
    if word != ILAHI or lang == 'ar':
        return True
    # In Persian this spelling is usually the adjective "divine".
    return (i == 0 or words[i - 1] == ILAHI
            or (i + 1 < len(words) and words[i + 1] == ILAHI))


def grade_call(words, j):
    """Grade and end of the call whose term begins at j, or None."""
    n, first = len(words), words[j]
    if first.startswith(LAYTA) or first in NOT_CALL:
        return None
    if first in GOD_TERMS:
        return 'G', j + 1
    if (first == ABD and j + 1 < n and words[j + 1].startswith(AL)
            and words[j + 1] != HADIR):
        return 'N', j + 2
    last, t = None, j
    while t < min(n, j + 4):
        if words[t] in NAMES or words[t].startswith(ABDAL):
            last = t
        elif words[t] not in LINKS:
            break
        t += 1
    if last is not None:
        return 'N', last + 1
    if first in GROUP:
        return 'P', (min(n, j + 2) if first in CONSTRUCT else j + 1)
    if first.startswith(AL) and first.endswith(UN) and len(first) > 5:
        return 'P', j + 1
    if first in THINGS:
        return 'T', j + 1
    if first in EPITHETS:
        return 'U', j + 1
    return 'D', j + 1


def is_name(words, i):
    word = words[i]
    if word in NAMES_ALWAYS or word.startswith(ABDAL):
        return True
    return (word in NAMES_CONTEXT and i > 0
            and (words[i - 1] in HONOR or words[i - 1] in NAMES_ALWAYS))


def label(words, lang, lex):
    """Classes and calls (head, term, stop, grade) for one paragraph.

    A second-person form is assigned to the most recent call in its paragraph.
    """
    n = len(words)
    kinds, calls, state, i = bytearray(n), [], '', 0
    while i < n:
        word = words[i]
        if is_head(words, i, lang):
            j = i + 1
            while j < n and words[j] in HEADS:
                j += 1
            found = grade_call(words, j) if j < n else None
            if found:
                grade, end = found
                calls.append((i, j, end, grade))
                if grade in READER:
                    head, term = HEAD, TERM
                elif grade == 'G':
                    head = term = GODYOU
                else:
                    head = term = OTHER
                for t in range(i, j):
                    kinds[t] = head
                for t in range(j, end):
                    kinds[t] = term
                state, i = grade, end
                continue
        elif is_bare_god(words, i, lang):
            calls.append((i, i, i + 1, 'G'))
            kinds[i], state = GODYOU, 'G'
            i += 1
            continue
        if lex.you(word)[0]:
            kinds[i] = (YOU if state in READER else
                        GODYOU if state == 'G' else OPENYOU)
        elif is_name(words, i):
            kinds[i] = NAME
        elif word in lex.filler:
            kinds[i] = FILL
        i += 1
    return kinds, calls


def you_change(word, others, lex):
    """What replaced a second-person form, judged by spelling alone."""
    if not others:
        return 'absent'
    number, stem = lex.you(word)
    readings = [lex.you(w) for w in others]
    if any(m and m != number and s == stem for m, s in readings):
        return 'number'
    if stem == 'FREE':
        rivals = FREE_OTHER
    elif stem == 'PERSIAN':
        rivals = PERSIAN_OTHER
    else:
        rivals = {stem + s for s in OTHER_PERSON}
    if any(w in rivals for w in others):
        return 'person'
    if any(m == number for m, _ in readings):
        return 'same_number_other_words'
    return 'reworded'


# ---------------------------------------------------------------- input
def plain(text):
    return html.unescape(re.sub(r'<[^>]*>', ' ', text or ''))


UNKNOWN = frozenset('unknown unidentified unspecified various unnamed '
                    'anonymous uncertain'.split())
TITLES = frozenset(
    'aqa aqay mirza haji hajji haj siyyid sayyid mulla shaykh jinab jinabi khan '
    'big bey ustad karbilai mashhadi i y of in the and to a al wife daughter son '
    'brother sister mother father b ibn bint family'.split())
GIVEN = frozenset(
    'muhammad ali husayn hasan ahmad mahmud mahdi hadi rida javad sadiq baqir '
    'kazim ibrahim ismail jafar yusuf abbas karim rahim taqi naqi akbar asghar '
    'qasim abdu abdullah llah allah fatimih maryam zaynab khalil musa isa '
    'yahya jamal kamal amin'.split())


def name_tokens(text):
    flat = ''.join(c for c in unicodedata.normalize('NFKD', plain(text))
                   if unicodedata.category(c) != 'Mn').lower()
    flat = re.sub("[‘’ʻʼʾʿ'`]", '', flat)
    return tuple(re.findall('[a-z]+', flat))


def years(text):
    found = [int(y) for y in re.findall(
        r'(?<!\d)(18[3-9]\d|19[0-2]\d)(?!\d)', plain(text))]
    return (min(found), max(found)) if found else None


def relation(x, y):
    """Whether two catalogue recipients are the same, different or unclear."""
    if not x or not y or UNKNOWN & (set(x) | set(y)):
        return 'unclear'
    if x == y:
        return 'same'
    a, b = set(x) - TITLES, set(y) - TITLES
    if not a or not b:
        return 'unclear'
    common = a & b
    if not common:
        return 'different'
    if common <= GIVEN and a - common - GIVEN and b - common - GIVEN:
        return 'different'
    return 'unclear'


def read_catalogue(raw):
    out = {}
    with open(raw / 'catalog.csv', encoding='utf-8-sig', newline='') as fh:
        for row in csv.DictReader(fh):
            pin = plain(row.get('PIN')).strip()
            if pin and pin not in out:
                out[pin] = (name_tokens(row.get('Recipient')),
                            years(row.get('Date')))
    return out


def read_table(raw):
    out = {}
    with open(raw / 'records.csv', encoding='utf-8-sig', newline='') as fh:
        for row in csv.DictReader(fh):
            out[row['pin'].strip()] = {
                'family': row['family'].strip(), 'panel': row['panel'].strip(),
                'lang': row['lang'].strip(), 'split': int(row['split']),
                'words': int(row['words'] or 0)}
    return out


def final_vowel(written, word):
    """1 fatha, 2 kasra on a final kaf or on anta; 0 if unmarked."""
    if not word.endswith((KAF, ANTA)):
        return 0
    tail = ''
    for c in reversed(unicodedata.normalize('NFKD', written)):
        if unicodedata.category(c) == 'Lo':
            break
        tail += c
    return 2 if 'ِ' in tail else 1 if 'َ' in tail else 0


class Info:
    """Labels of one record or window. Call positions are absolute."""
    def __init__(self, lo, kinds, calls):
        self.lo, self.kinds, self.calls = lo, kinds, calls


class Corpus:
    def __init__(self, raw, table):
        vocab, words, cache = {}, [], {}
        tok, wno, marks = array('i'), array('i'), bytearray()
        pstart, pno, recs = array('i'), array('i'), []
        seen, current, rec = set(), None, None
        self.disagree = 0
        with open(raw / 'forms.tsv', encoding='utf-8-sig') as fh:
            for line in fh:
                parts = line.rstrip('\r\n').split('\t')
                if len(parts) < 3 or not any(p.strip() for p in parts[2:]):
                    continue
                pin = parts[0].strip()
                if pin != current:
                    if pin in seen:
                        stop('rows for %s are not together in forms.tsv' % pin)
                    if pin not in table:
                        stop('%s is in forms.tsv but not records.csv' % pin)
                    seen.add(pin)
                    current, row = pin, table[pin]
                    if row['family'] in SKIP or pin[:7] in SKIP:
                        rec = None
                    else:
                        rec = dict(row, pin=pin, lo=len(tok), hi=len(tok),
                                   plo=len(pstart), phi=len(pstart), count=0)
                        recs.append(rec)
                if rec is None:
                    continue
                pstart.append(len(tok))
                pno.append(int(parts[1]))
                for place, written in enumerate(parts[2:], 1):
                    got = cache.get(written)
                    if got is None:
                        word = norm(written)
                        if not word or word == WAW:
                            got = (-1, 0)
                        else:
                            wid = vocab.get(word)
                            if wid is None:
                                wid = vocab[word] = len(words)
                                words.append(word)
                            got = (wid, final_vowel(written, word))
                        cache[written] = got
                    if got[0] >= 0:
                        tok.append(got[0])
                        wno.append(place)
                        marks.append(got[1])
                rec['count'] += sum(1 for p in parts[2:] if p.strip())
                rec['hi'], rec['phi'] = len(tok), len(pstart)
        if not recs:
            stop('forms.tsv has no usable rows')
        pstart.append(len(tok))
        pno.append(0)
        self.disagree = sum(r['count'] != r['words'] for r in recs)

        # Attached "and" is removed when the rest is at least as common.
        counts = Counter(tok)
        core = array('i', range(len(words)))
        for word, wid in vocab.items():
            if len(word) >= 3 and word[0] == WAW:
                rest = vocab.get(word[1:])
                if rest is not None and counts[rest] >= max(3, counts[wid]):
                    core[wid] = rest
        tok = array('i', map(core.__getitem__, tok))

        families = defaultdict(list)
        for r, rec in enumerate(recs):
            families[rec['family']].append(r)
        spread = [0] * len(words)
        for members in families.values():
            types = set()
            for r in members:
                types.update(tok[recs[r]['lo']:recs[r]['hi']])
            for c in types:
                spread[c] += 1
        order = sorted((c for c in range(len(words)) if spread[c]),
                       key=lambda c: (-spread[c], words[c]))
        filler = frozenset(words[c] for c in order[:FILLER_TYPES])
        self.bins = bytearray(
            int(math.log2(s)) // 2 if s else 0 for s in spread)
        self.lex = Lexicon(vocab, filler)
        self.tok, self.wno, self.marks = tok, wno, marks
        self.pstart, self.pno = pstart, pno
        self.recs, self.words, self.families = recs, words, families
        self._info = {}

    def info(self, r):
        got = self._info.get(r)
        if got is None:
            rec = self.recs[r]
            lo = rec['lo']
            kinds, calls = bytearray(rec['hi'] - lo), []
            for p in range(rec['plo'], rec['phi']):
                a, b = self.pstart[p], self.pstart[p + 1]
                if a == b:
                    continue
                part, found = label([self.words[t] for t in self.tok[a:b]],
                                    rec['lang'], self.lex)
                kinds[a - lo:b - lo] = part
                calls.extend((h + a, t + a, s + a, g) for h, t, s, g in found)
            got = self._info[r] = Info(lo, kinds, calls)
        return got

    def paragraph(self, t):
        return self.pno[bisect_right(self.pstart, t) - 1]

    def place(self, t):
        return '%d:%d' % (self.paragraph(t), self.wno[t])


def is_known(rec):
    return rec['family'] in KNOWN or rec['pin'][:7] in KNOWN


# ---------------------------------------------------------------- passages
def find_pairs(cx):
    """Seeds shared by records of one author in different families."""
    tok, recs = cx.tok, cx.recs
    prime, base = (1 << 61) - 1, 1234567890123456789
    top = pow(base, K - 1, prime)
    hashes = [array('Q') for _ in range(PARTS)]
    places = [array('i') for _ in range(PARTS)]
    for rec in recs:
        lo, hi = rec['lo'], rec['hi']
        if hi - lo < K:
            continue
        h = 0
        for t in range(lo, lo + K):
            h = (h * base + tok[t] + 1) % prime
        hashes[h % PARTS].append(h)
        places[h % PARTS].append(lo)
        for t in range(lo + K, hi):
            h = ((h - (tok[t - K] + 1) * top) * base + tok[t] + 1) % prime
            hashes[h % PARTS].append(h)
            places[h % PARTS].append(t - K + 1)

    starts = [rec['lo'] for rec in recs]
    family = [rec['family'] for rec in recs]
    panel = [rec['panel'] for rec in recs]
    group_at, group_end, outside = array('i'), array('i'), bytearray()
    for part in range(PARTS):
        first, more, where = {}, {}, places[part]
        for x, h in enumerate(hashes[part]):
            if h not in first:
                first[h] = where[x]
            elif h in more:
                more[h].append(where[x])
            else:
                more[h] = [first[h], where[x]]
        hashes[part] = places[part] = None
        for spots in more.values():
            if len(spots) > MAX_OCCURRENCES:
                continue
            owners = [bisect_right(starts, p) - 1 for p in spots]
            if not 2 <= len({family[o] for o in owners}) <= MAX_FAMILIES:
                continue
            times = Counter(owners)
            keep = [p for p, o in zip(spots, owners) if times[o] == 1]
            if len(keep) < 2:
                continue
            group_at.extend(keep)
            group_end.append(len(group_at))
            outside.append(len({panel[o] for o in owners}) > 1)

    # The first sweep can only overcount, so no qualifying pair is lost.
    size, n = 1 << 24, len(recs)
    tally, pairs = array('H', bytes(2 * size)), {}
    for sweep in (0, 1):
        begin = 0
        for g, end in enumerate(group_end):
            items = [(bisect_right(starts, p) - 1, p)
                     for p in group_at[begin:end]]
            begin = end
            for x, (r1, p1) in enumerate(items):
                if panel[r1] == 'AB':
                    continue
                for r2, p2 in items[x + 1:]:
                    if panel[r1] != panel[r2] or family[r1] == family[r2]:
                        continue
                    key = r1 * n + r2
                    slot = (key * 2654435761 >> 8) % size
                    if sweep == 0:
                        if tally[slot] < 65535:
                            tally[slot] += 1
                    elif tally[slot] >= MIN_SEEDS:
                        row = pairs.get(key)
                        if row is None:
                            row = pairs[key] = array('i')
                        row.extend((p1, p2, outside[g]))
    return {k: v for k, v in pairs.items() if len(v) >= 3 * MIN_SEEDS}


def chains(hits):
    """Group seeds that run in the same order in both texts."""
    reach, live, done = MAX_STEP + K, [], []
    for hit in hits:
        best, keep = None, []
        for chain in live:
            da, db = hit[0] - chain[-1][0], hit[1] - chain[-1][1]
            if da > reach:
                done.append(chain)
                continue
            keep.append(chain)
            skew = abs(da - db)
            if (da > 0 and 0 < db <= reach and skew <= MAX_SKEW
                    and (best is None or skew < best[0])):
                best = (skew, chain)
        live = keep
        if best:
            best[1].append(hit)
        else:
            live.append([hit])
    good = [c for c in done + live if len(c) >= MIN_SEEDS]
    good.sort(key=lambda c: (-len(c), c[0]))
    taken, out = [], []
    for c in good:
        a0, a1 = c[0][0], c[-1][0] + K
        b0, b1 = c[0][1], c[-1][1] + K
        if all((a1 <= w or x <= a0) and (b1 <= y or z <= b0)
               for w, x, y, z in taken):
            taken.append((a0, a1, b0, b1))
            out.append(c)
    return sorted(out)


def common(seq, a0, a1, b0, b1):
    """Longest common subsequence of two short stretches."""
    n, m = a1 - a0, b1 - b0
    if n <= 0 or m <= 0:
        return []
    best = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            if seq[a0 + i] == seq[b0 + j]:
                best[i][j] = best[i + 1][j + 1] + 1
            else:
                best[i][j] = max(best[i + 1][j], best[i][j + 1])
    out, i, j = [], 0, 0
    while i < n and j < m:
        if seq[a0 + i] == seq[b0 + j]:
            out.append((a0 + i, b0 + j))
            i, j = i + 1, j + 1
        elif best[i + 1][j] >= best[i][j + 1]:
            i += 1
        else:
            j += 1
    return out


def align(seq, chain, lo_a, hi_a, lo_b, hi_b):
    """Pairs of positions holding the same word, in order."""
    a, b = chain[0][0], chain[0][1]
    while a > lo_a and b > lo_b and seq[a - 1] == seq[b - 1]:
        a, b = a - 1, b - 1
    pairs = []
    for a, b in [(a, b)] + [(c[0], c[1]) for c in chain[1:]]:
        if pairs:
            la, lb = pairs[-1]
            shift = max(la + 1 - a, lb + 1 - b, 0)
            if shift >= K:
                continue
            a, b = a + shift, b + shift
            if max(a - la, b - lb) - 1 <= LOCAL:
                pairs.extend(common(seq, la + 1, a, lb + 1, b))
        while a < hi_a and b < hi_b and seq[a] == seq[b]:
            pairs.append((a, b))
            a, b = a + 1, b + 1
    return pairs


def rebuild(cx, pairs, p):
    flat = pairs[p['key']]
    hits = sorted(zip(flat[0::3], flat[1::3], flat[2::3]))
    A, B = cx.recs[p['a']], cx.recs[p['b']]
    return align(cx.tok, chains(hits)[p['number']],
                 A['lo'], A['hi'], B['lo'], B['hi'])


def find_passages(cx, pairs):
    out, n = [], len(cx.recs)
    for key in sorted(pairs):
        ra, rb = divmod(key, n)
        A, B, flat = cx.recs[ra], cx.recs[rb], pairs[key]
        hits = sorted(zip(flat[0::3], flat[1::3], flat[2::3]))
        for number, chain in enumerate(chains(hits)):
            matched = align(cx.tok, chain, A['lo'], A['hi'], B['lo'], B['hi'])
            if len(matched) < MIN_MATCHED:
                continue
            out.append({
                'key': key, 'number': number, 'a': ra, 'b': rb,
                'a0': matched[0][0], 'a1': matched[-1][0] + 1,
                'b0': matched[0][1], 'b1': matched[-1][1] + 1,
                'matched': len(matched), 'seeds': len(chain),
                'outside': 2 * sum(c[2] for c in chain) >= len(chain)})
    return out


def cluster(cx, found):
    """Join passages that overlap in a record or link the same two families."""
    parent = list(range(len(found)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(i, j):
        i, j = root(i), root(j)
        if i != j:
            parent[max(i, j)] = min(i, j)

    by_pair, by_record = {}, defaultdict(list)
    for i, p in enumerate(found):
        link = tuple(sorted((cx.recs[p['a']]['family'],
                             cx.recs[p['b']]['family'])))
        join(i, by_pair.setdefault(link, i))
        by_record[p['a']].append((p['a0'], p['a1'], i))
        by_record[p['b']].append((p['b0'], p['b1'], i))
    for spans in by_record.values():
        spans.sort()
        reach, owner = spans[0][1], spans[0][2]
        for start, end, i in spans[1:]:
            if start <= reach - 10:
                join(i, owner)
            if end > reach:
                reach, owner = end, i
    groups = defaultdict(list)
    for i in range(len(found)):
        groups[root(i)].append(i)
    return [groups[g] for g in sorted(groups)]


# ---------------------------------------------------------------- measuring
def status(pairs, seq, words):
    own_a, own_b, gaps = {}, {}, []
    for n, (a, b) in enumerate(pairs):
        if n:
            la, lb = pairs[n - 1]
            if a - la > 1 or b - lb > 1:
                ga, gb = range(la + 1, a), range(lb + 1, b)
                if max(len(ga), len(gb)) > LOCAL:
                    kind = 'long'
                elif (''.join(words[seq[t]] for t in ga)
                      == ''.join(words[seq[t]] for t in gb)):
                    kind = 'spacing'
                else:
                    kind = 'local'
                for t in ga:
                    own_a[t] = (kind, len(gaps))
                for t in gb:
                    own_b[t] = (kind, len(gaps))
                gaps.append((ga, gb))
        own_a[a], own_b[b] = ('kept', b), ('kept', a)
    return own_a, own_b, gaps


def skeleton(word):
    return ''.join(c for c in word if c not in 'اوي') or word


def match_calls(own_a, own_b, info_a, info_b, spans, seq, words):
    """Pair the calls of two aligned passages and say what happened to each."""
    def inside(info, own, span):
        return [c for c in info.calls if span[0] <= c[0] and c[2] <= span[1]
                and all(own[t][0] != 'long' for t in range(c[0], c[2]))]

    def moved(own, start, end):
        return any(own[t][0] == 'local' for t in range(start, end))

    def term(c):
        return {skeleton(words[seq[t]]) for t in range(c[1], c[2])}

    A, B = inside(info_a, own_a, spans[0]), inside(info_b, own_b, spans[1])
    holder = {t: j for j, c in enumerate(B) for t in range(c[0], c[2])}
    mate, taken = {}, set()
    for i, c in enumerate(A):
        for t in range(c[0], c[2]):
            what, link = own_a[t]
            j = holder.get(link) if what == 'kept' else None
            if j is not None and j not in taken:
                mate[i] = j
                taken.add(j)
                break
    waiting = defaultdict(list)
    for j, c in enumerate(B):
        if j not in taken:
            for g in sorted({own_b[t][1] for t in range(c[0], c[2])
                             if own_b[t][0] == 'local'}):
                waiting[g].append(j)
    for i, c in enumerate(A):
        if i in mate:
            continue
        for t in range(c[0], c[2]):
            what, link = own_a[t]
            free = [j for j in waiting.get(link, ()) if j not in taken] \
                if what == 'local' else []
            if free:
                mate[i] = free[0]
                taken.add(free[0])
                break

    rows = []
    for i, c in enumerate(A):
        if i not in mate:
            rows.append((c[0], None, c[3], '-', 'one_side_only'
                         if moved(own_a, c[0], c[2]) else 'kept'))
            continue
        d = B[mate[i]]
        if not (moved(own_a, c[0], c[2]) or moved(own_b, d[0], d[2])):
            result = 'kept'
        elif not (moved(own_a, c[1], c[2]) or moved(own_b, d[1], d[2])):
            result = 'call_word_only'
        elif not (c[3] in READER and d[3] in READER):
            result = 'changed_to_other_addressee'
        elif c[3] != d[3]:
            result = 'changed_other_grade'
        elif term(c) <= term(d) or term(d) <= term(c):
            result = 'same_term_respelled_or_extended'
        else:
            result = 'changed_same_grade'
        rows.append((c[0], d[0], c[3], d[3], result))
    for j, d in enumerate(B):
        if j not in taken:
            rows.append((None, d[0], '-', d[3], 'one_side_only'
                         if moved(own_b, d[0], d[2]) else 'kept'))
    return [r for r in rows if r[2] in READER or r[3] in READER]


def measure(pairs, seq, words, info_a, info_b, bins, lex, marks=None):
    own_a, own_b, gaps = status(pairs, seq, words)
    # The first and last K words match by construction, so they are not scored.
    spans = ((pairs[K - 1][0] + 1, pairs[-K][0]),
             (pairs[K - 1][1] + 1, pairs[-K][1]))
    out = {'sides': [], 'ops': Counter(), 'you': Counter(), 'sites': [],
           'gender': Counter(), 'risk': Counter(), 'moved': Counter(),
           'set_aside': 0}
    both = ((own_a, info_a, info_b), (own_b, info_b, info_a))
    for side, (own, info, other) in enumerate(both):
        kinds, levels, flags = bytearray(), bytearray(), bytearray()
        for t in range(*spans[side]):
            what, link = own[t]
            if what == 'long':
                out['set_aside'] += 1
                continue
            kind, changed = info.kinds[t - info.lo], what == 'local'
            kinds.append(kind)
            levels.append(bins[seq[t]])
            flags.append(changed)
            out['risk'][kind] += 1
            rival = ()
            if changed:
                rival = gaps[link][1 - side]
                if not len(rival):
                    op = 'absent'
                elif any(other.kinds[u - other.lo] == kind for u in rival):
                    op = 'same_kind'
                else:
                    op = 'other_kind'
                out['moved'][kind] += 1
                out['ops'][side, kind, op] += 1
            if kind != YOU:
                continue
            word = words[seq[t]]
            if changed:
                result = you_change(word, [words[seq[u]] for u in rival], lex)
                out['sites'].append((side, t, rival.start - 1, result))
            else:
                result = 'kept'
                if (marks and side == 0 and what == 'kept'
                        and lex.you(word)[0] == 'S'
                        and marks[t] and marks[link]):
                    out['gender']['same' if marks[t] == marks[link]
                                  else 'different'] += 1
            out['you'][result] += 1
        out['sides'].append((kinds, levels, flags))
    out['calls'] = match_calls(own_a, own_b, info_a, info_b, spans, seq, words)
    return out


def edge_grade(info, start):
    found = [c[3] for c in info.calls
             if c[3] in READER and c[0] >= start - EDGE and c[2] <= start]
    return found[-1] if found else '-'


def measure_passage(cx, pairs, p):
    A, B = cx.recs[p['a']], cx.recs[p['b']]
    info_a, info_b = cx.info(p['a']), cx.info(p['b'])
    m = measure(rebuild(cx, pairs, p), cx.tok, cx.words, info_a, info_b,
                cx.bins, cx.lex, cx.marks)
    m['lang'] = A['lang'] if A['lang'] == B['lang'] and A['lang'] in (
        'ar', 'fa') else 'other'
    m['edge'] = (edge_grade(info_a, p['a0']), edge_grade(info_b, p['b0']))
    m['hosts'] = tuple(
        Counter(c[3] for c in info.calls
                if c[3] in READER and (c[2] <= first or c[0] >= last))
        for info, first, last in ((info_a, p['a0'], p['a1']),
                                  (info_b, p['b0'], p['b1'])))
    m['cued'] = any(
        cx.words[cx.tok[t]] in CUES
        for rec, first in ((A, p['a0']), (B, p['b0']))
        for t in range(max(rec['lo'], first - 12), first))
    risk, moved = sum(m['risk'].values()), sum(m['moved'].values())
    m['near_copy'] = bool(
        risk and moved < 0.02 * risk
        and p['a1'] - p['a0'] >= 0.8 * (A['hi'] - A['lo'])
        and p['b1'] - p['b0'] >= 0.8 * (B['hi'] - B['lo']))
    m['later'], m['passage'] = p['later'], p
    return m


# ---------------------------------------------------------------- statistics
def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def r4(x):
    return round(x, 4)


def profile(side, wanted):
    """Overlap of the wanted words with the changes at every circular shift."""
    kinds, _, flags = side
    n = len(kinds)
    hits = [i for i in range(n) if kinds[i] in wanted]
    moved = [i for i in range(n) if flags[i]]
    if not hits:
        return None
    over = [0] * n
    for x in hits:
        for y in moved:
            over[(x - y) % n] += 1
    return over, len(hits)


def excess(m, wanted):
    """Change rate of the wanted words minus that of the whole passage."""
    parts = []
    for kinds, _, flags in m['sides']:
        got = [f for k, f in zip(kinds, flags) if k in wanted]
        if got:
            parts.append(mean(got) - mean(flags))
    return mean(parts) if parts else None


def matched_gap(m, wanted):
    """The same, against ordinary words of similar frequency nearby."""
    parts = []
    for kinds, levels, flags in m['sides']:
        cells, whole = defaultdict(lambda: [0, 0]), [0, 0]
        for k, b, f in zip(kinds, levels, flags):
            if k in (WORD, FILL):
                for cell in (cells[b], whole):
                    cell[0] += f
                    cell[1] += 1
        got = [(b, f) for k, b, f in zip(kinds, levels, flags) if k in wanted]
        if not got or not whole[1]:
            continue
        total = 0.0
        for b, f in got:
            cell = cells[b] if b in cells and cells[b][1] >= 3 else whole
            total += f - cell[0] / cell[1]
        parts.append(total / len(got))
    return mean(parts) if parts else None


def shift_test(ms, wanted, rng):
    data = []
    for m in ms:
        got = [p for p in (profile(s, wanted) for s in m['sides']) if p]
        if sum(p[1] for p in got) >= 2:
            data.append(got)
    if not data:
        return {'clusters': 0}
    observed = mean(mean(o[0] / h for o, h in got) for got in data)
    expected = mean(mean(sum(o) / len(o) / h for o, h in got) for got in data)
    reach = 0
    for _ in range(DRAWS):
        total = 0.0
        for got in data:
            u = rng.random()        # one shift, scaled to both sides
            total += sum(o[min(len(o) - 1, int(u * len(o)))] / h
                         for o, h in got) / len(got)
        reach += total / len(data) >= observed - 1e-12
    return {'clusters': len(data), 'change_rate': r4(observed),
            'rate_after_shifting': r4(expected),
            'excess': r4(observed - expected),
            'p': r4((1 + reach) / (1 + DRAWS))}


def contrast(different, same, rng):
    """Is the excess larger when the recipients differ?"""
    cells = defaultdict(list)
    for flag, ms in ((True, different), (False, same)):
        for m in ms:
            value = excess(m, READER_KINDS)
            if value is not None:
                cells[m['lang']].append((flag, value))
    flat = [x for cell in cells.values() for x in cell]
    n1 = sum(1 for f, _ in flat if f)
    n0 = len(flat) - n1
    out = {'different': n1, 'same': n0}

    def gap(rows):
        return (mean(v for f, v in rows if f)
                - mean(v for f, v in rows if not f))

    if n1 and n0:
        observed = gap(flat)
        out['difference'] = r4(observed)
        if min(n1, n0) >= MIN_CLUSTERS:
            reach = 0
            for _ in range(DRAWS):
                rows = []
                for cell in cells.values():
                    flags = [f for f, _ in cell]
                    rng.shuffle(flags)
                    rows.extend(zip(flags, [v for _, v in cell]))
                reach += gap(rows) >= observed - 1e-12
            out['p'] = r4((1 + reach) / (1 + DRAWS))
    return out


def grade_test(ms, rng):
    """When a call changes, is its grade kept? One changed call per cluster."""
    pool, rows = defaultdict(Counter), []
    for m in ms:
        for host in m['hosts']:
            pool[m['lang']].update(host)
        for _, _, ga, gb, result in m['calls']:
            if result in CHANGED:
                rows.append((m['lang'], ga, gb, m['hosts']))
                break
    if not rows:
        return {'clusters': 0}
    agree = sum(ga == gb for _, ga, gb, _ in rows)
    strata = defaultdict(list)
    for i, row in enumerate(rows):
        strata[row[0]].append(i)
    total = reach = 0
    for _ in range(DRAWS):
        count = 0
        for places in strata.values():
            drawn = [rows[i][2] for i in places]
            rng.shuffle(drawn)
            count += sum(rows[i][1] == g for i, g in zip(places, drawn))
        total += count
        reach += count >= agree
    chance = []
    for lang, ga, gb, (host_a, host_b) in rows:
        tally = pool[lang]
        whole = sum(tally.values()) + 3
        share = [(host[g] + (tally[g] + 1) / whole) / (sum(host.values()) + 1)
                 for host, g in ((host_b, ga), (host_a, gb))]
        chance.append(mean(share))
    host_reach = 0
    for _ in range(DRAWS):
        host_reach += sum(rng.random() < c for c in chance) >= agree
    return {'clusters': len(rows), 'same_grade': agree,
            'expected_if_exchanged': r4(total / DRAWS),
            'p_exchanged': r4((1 + reach) / (1 + DRAWS)),
            'expected_from_same_letters': r4(sum(chance)),
            'p_same_letters': r4((1 + host_reach) / (1 + DRAWS)),
            'grades': dict(sorted(Counter(
                '-'.join(sorted((ga, gb))) for _, ga, gb, _ in rows).items()))}


def number_agreement(ms):
    """Does a call that changes number bring the pronouns with it?"""
    cells = Counter()
    for m in ms:
        both = [(ga, gb) for _, _, ga, gb, _ in m['calls']
                if ga in READER and gb in READER]
        if both and sum(m['you'].values()):
            cells[any((x == 'P') != (y == 'P') for x, y in both),
                  m['you']['number'] > 0] += 1
    a, b = cells[True, True], cells[True, False]
    c, d = cells[False, True], cells[False, False]
    n, row, col = a + b + c + d, a + b, a + c
    out = {'call_and_pronoun_change': a, 'call_only': b,
           'pronoun_only': c, 'neither': d}
    if row >= 5 and col >= 5:
        out['p_one_sided'] = r4(sum(
            math.comb(row, x) * math.comb(n - row, col - x)
            for x in range(a, min(row, col) + 1)) / math.comb(n, col))
    else:
        out['p_one_sided'] = 'too_few'
    return out


def class_table(ms):
    out = {}
    for kind, name in enumerate(KIND_NAMES):
        rates = [m['moved'][kind] / m['risk'][kind] for m in ms
                 if m['risk'][kind]]
        ops, omitted, added = Counter(), 0, 0
        for m in ms:
            for (side, k, op), v in m['ops'].items():
                if k != kind:
                    continue
                ops[op] += v
                if op == 'absent' and m['later'] is not None:
                    if side == m['later']:
                        added += v
                    else:
                        omitted += v
        out[name] = {
            'words': sum(m['risk'][kind] for m in ms),
            'changed': sum(m['moved'][kind] for m in ms),
            'clusters': len(rates), 'mean_rate_per_cluster': r4(mean(rates)),
            'absent_from_other': ops['absent'],
            'replaced_same_kind': ops['same_kind'],
            'replaced_other_kind': ops['other_kind'],
            'dated_omitted_later': omitted, 'dated_added_later': added}
    return out


def call_table(ms):
    counts, holders = Counter(), defaultdict(set)
    for i, m in enumerate(ms):
        for _, _, ga, gb, result in m['calls']:
            key = '%s %s' % (result, '-'.join(sorted((ga, gb))))
            counts[key] += 1
            holders[key].add(i)
    return {k: {'calls': counts[k], 'clusters': len(holders[k])}
            for k in sorted(counts)}


def total(ms, field):
    out = Counter()
    for m in ms:
        out.update(m[field])
    return dict(sorted(out.items()))


def study(ms, rng):
    out = {}
    for name in ('all', 'ar', 'fa', 'other'):
        group = [m for m in ms if name in ('all', m['lang'])]
        gaps = [g for g in (matched_gap(m, READER_KINDS) for m in group)
                if g is not None]
        out[name] = {
            'clusters': len(group),
            'reader_address': shift_test(group, READER_KINDS, rng),
            'address_to_god': shift_test(group, frozenset([GODYOU]), rng),
            'names_outside_calls': shift_test(group, frozenset([NAME]), rng),
            'reader_address_against_similar_frequency': r4(mean(gaps)),
            'classes': class_table(group),
            'calls': call_table(group),
            'second_person': total(group, 'you'),
            'gender_mark_on_kept_forms': total(group, 'gender'),
            'grade_kept': grade_test(group, rng),
            'number_agreement': number_agreement(group),
            'calls_just_before_passage': dict(sorted(Counter(
                '-'.join(sorted(m['edge'])) for m in group).items())),
            'words_set_aside': sum(m['set_aside'] for m in group)}
    out['sensitivity'] = {
        'without_near_copies': shift_test(
            [m for m in ms if not m['near_copy']], READER_KINDS, rng),
        'without_recitation_cue': shift_test(
            [m for m in ms if not m['cued']], READER_KINDS, rng)}
    return out


# ---------------------------------------------------------------- the grammar
def fit(ms):
    """Relative risk of change by frequency, then by kind given frequency."""
    levels = defaultdict(lambda: [5.0, 5.0])
    kinds = defaultdict(lambda: [5.0, 5.0])
    sides = [(s, 100.0 / len(s[0]), mean(s[2]))
             for m in ms for s in m['sides'] if len(s[0]) and any(s[2])]
    for (_, bands, flags), weight, rate in sides:
        for b, f in zip(bands, flags):
            levels[b][0] += weight * f
            levels[b][1] += weight * rate
    by_level = {b: o / e for b, (o, e) in levels.items()}
    for (names, bands, flags), weight, rate in sides:
        for k, b, f in zip(names, bands, flags):
            kinds[k][0] += weight * f
            kinds[k][1] += weight * rate * by_level[b]
    return by_level, {k: o / e for k, (o, e) in kinds.items()}


def auc(side, score):
    """Chance that a changed word outranks an unchanged one (ties half)."""
    cells = defaultdict(lambda: [0, 0])
    for k, b, f in zip(*side):
        cells[score(k, b)][f] += 1
    still = sum(c[0] for c in cells.values())
    moved = sum(c[1] for c in cells.values())
    if not still or not moved:
        return None
    below = won = 0.0
    for value in sorted(cells):
        kept, changed = cells[value]
        won += changed * (below + kept / 2)
        below += kept
    return won / (still * moved)


def modal_op(ms, wanted):
    ops = Counter()
    for m in ms:
        for (_, k, op), v in m['ops'].items():
            if k in wanted:
                ops[op] += v
    return min(ops, key=lambda op: (-ops[op], op)) if ops else None


def grammar_test(train, test, rng):
    out = {'training_clusters': len(train)}
    if len(train) < MIN_CLUSTERS:
        return out
    levels, kinds = fit(train)
    out['relative_risk_by_kind'] = {
        KIND_NAMES[k]: r4(v) for k, v in sorted(kinds.items())}

    def by_frequency(_, b):
        return levels.get(b, 1.0)

    def by_both(k, b):
        return levels.get(b, 1.0) * kinds.get(k, 1.0)

    rows = []
    for m in test:
        scores = [(auc(s, by_both), auc(s, by_frequency)) for s in m['sides']]
        scores = [s for s in scores if s[0] is not None]
        if scores:
            full = mean(s[0] for s in scores)
            rows.append((m['lang'], m['split'], full,
                         full - mean(s[1] for s in scores)))
    out['test_clusters'] = len(rows)
    if rows:
        gains = [r[3] for r in rows]
        draws = sorted(mean(rng.choices(gains, k=len(gains)))
                       for _ in range(DRAWS))
        out['ranking'] = r4(mean(r[2] for r in rows))
        out['gain_over_frequency'] = r4(mean(gains))
        out['gain_interval_95'] = [r4(draws[int(0.025 * DRAWS)]),
                                   r4(draws[int(0.975 * DRAWS)])]
        for title, place in (('by_language', 0), ('by_split', 1)):
            out[title] = {}
            for key in sorted({r[place] for r in rows}):
                part = [r for r in rows if r[place] == key]
                out[title][str(key)] = {
                    'clusters': len(part), 'ranking': r4(mean(
                        r[2] for r in part)),
                    'gain_over_frequency': r4(mean(r[3] for r in part))}
    general = modal_op(train, (WORD, FILL))
    result = {}
    for kind in sorted(READER_KINDS):
        rule, right, plain_right, n = modal_op(train, (kind,)), 0, 0, 0
        for m in test:
            for (_, k, op), v in m['ops'].items():
                if k == kind:
                    n += v
                    right += v * (op == rule)
                    plain_right += v * (op == general)
        result[KIND_NAMES[kind]] = {
            'rule': rule, 'changed_words': n, 'rule_right': right,
            'ordinary_rule': general, 'ordinary_rule_right': plain_right}
    out['kind_of_change'] = result
    return out


# ---------------------------------------------------------------- controls
def shared(seq, cut):
    """Seeds found once on each side of the cut (planted copies only)."""
    def grams(lo, hi):
        out = defaultdict(list)
        for t in range(lo, hi - K + 1):
            out[tuple(seq[t:t + K])].append(t)
        return out
    left, right = grams(0, cut), grams(cut, len(seq))
    return sorted((left[g][0], right[g][0], 0) for g in left
                  if g in right and len(left[g]) == len(right[g]) == 1)


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def planted(cx, rng):
    """Edited copies of real windows: edits on the address, or anywhere."""
    order = sorted(
        (r for r, rec in enumerate(cx.recs)
         if rec['panel'] == 'BH' and rec['split'] not in RESERVED
         and not is_known(rec) and rec['hi'] - rec['lo'] >= PLANT_WORDS),
        key=lambda r: digest(cx.recs[r]['pin']))
    windows = []
    for r in order:
        if len(windows) == PLANTS:
            break
        info, rec = cx.info(r), cx.recs[r]
        size = rec['hi'] - rec['lo']
        reader = [t for t in range(size) if info.kinds[t] in READER_KINDS]
        if len(reader) < 5:
            continue
        start = min(max(0, reader[0] - 20), size - PLANT_WORDS)
        if sum(start + K <= t < start + PLANT_WORDS - K for t in reader) >= 4:
            windows.append((r, rec['lo'] + start))
    out = {'windows': len(windows)}
    for arm in ('address', 'anywhere'):
        ms = []
        for r, start in windows:
            rec = cx.recs[r]
            left = list(cx.tok[start:start + PLANT_WORDS])
            kinds, calls = label([cx.words[t] for t in left], rec['lang'],
                                 cx.lex)
            right = []
            for t, token in enumerate(left):
                hit = rng.random() < 0.08 or (
                    arm == 'address' and kinds[t] in (TERM, YOU)
                    and rng.random() < 0.5)
                if not hit:
                    right.append(token)
                elif rng.random() < 0.5:
                    right.append(cx.tok[rng.randrange(rec['lo'], rec['hi'])])
            seq = left + right
            found = chains(shared(seq, PLANT_WORDS))
            if not found:
                continue
            pairs = align(seq, max(found, key=len), 0, PLANT_WORDS,
                          PLANT_WORDS, len(seq))
            if len(pairs) < MIN_MATCHED:
                continue
            kinds_b, calls_b = label([cx.words[t] for t in right],
                                     rec['lang'], cx.lex)
            info_b = Info(PLANT_WORDS, kinds_b,
                          [(h + PLANT_WORDS, t + PLANT_WORDS, s + PLANT_WORDS,
                            g) for h, t, s, g in calls_b])
            ms.append(measure(pairs, seq, cx.words, Info(0, kinds, calls),
                              info_b, cx.bins, cx.lex))
        out[arm] = dict(shift_test(ms, READER_KINDS, rng), aligned=len(ms))
    good = out['address']
    out['sensitive'] = bool(
        len(windows) >= MIN_CLUSTERS and good['aligned'] >= 0.8 * len(windows)
        and good.get('p', 1) <= ALPHA)
    return out


def self_check():
    """Invented sentences and an invented alignment. Returns the failures."""
    lex = Lexicon(L("كتابه كتابها كتابك"), frozenset())
    cases = (
        ('ar', "يا احمد اسمع النهر في كتابك",
         [HEAD, TERM, 0, 0, 0, YOU], [(0, 1, 2, 'N')]),
        ('ar', "يا قوم اسمعوا", [HEAD, TERM, 0], [(0, 1, 2, 'P')]),
        ('ar', "يا الهي انت تعلم",
         [GODYOU, GODYOU, GODYOU, 0], [(0, 1, 2, 'G')]),
        ('ar', "في البيت ملك", [0, 0, 0], []),
        ('ar', "يا ليت النهر رجع", [0, 0, 0, 0], []),
        ('fa', "نامه اي رسيد", [0, 0, 0], []),
        ('fa', "اي دوست بيا", [HEAD, TERM, 0], [(0, 1, 2, 'D')]),
        ('fa', "نور الهي در باغ", [0, 0, 0, 0], []),
        ('fa', "روز يا شب رسيد", [0, 0, 0, 0], []),
        ('fa', "گفت يا محمد بيا", [0, HEAD, TERM, 0], [(1, 2, 3, 'N')]),
        ('ar', "يا ايها الجار اسمع",
         [HEAD, HEAD, TERM, 0], [(0, 2, 3, 'D')]),
        ('ar', "يا ملا علي", [HEAD, TERM, TERM], [(0, 1, 3, 'N')]),
        ('ar', "يا ملأ الارض", [HEAD, TERM, TERM], [(0, 1, 3, 'P')]),
        ('ar', "يا محمد قبل علي",
         [HEAD, TERM, TERM, TERM], [(0, 1, 4, 'N')]),
        ('ar', "انت في البيت", [OPENYOU, 0, 0], []))
    faults = []
    for number, (lang, text, kinds, calls) in enumerate(cases, 1):
        got = label([norm(w) for w in text.split()], lang, lex)
        if (list(got[0]), got[1]) != (kinds, calls):
            faults.append('sentence %d' % number)
    for word, others, wanted in (
            ('انت', ['انتم'], 'number'), ('كتابك', ['كتابه'], 'person'),
            ('كتابك', [], 'absent'), ('لك', ['لكم'], 'number'),
            ('لك', ['بك'], 'same_number_other_words'),
            ('لك', ['نهر'], 'reworded')):
        if you_change(norm(word), [norm(w) for w in others], lex) != wanted:
            faults.append('pronoun change %s' % wanted)
    left = list(range(100, 160))
    right = left[:]
    right[30] = 999
    del right[45]
    seq = left + right
    found = chains(shared(seq, 60))
    pairs = align(seq, found[0], 0, 60, 60, len(seq)) if found else []
    names = {t: str(t) for t in seq}
    own_a, own_b, _ = status(pairs, seq, names)
    if (len(pairs) != 58
            or [t for t in own_a if own_a[t][0] != 'kept'] != [30, 45]
            or [t for t in own_b if own_b[t][0] != 'kept'] != [90]):
        faults.append('alignment')
    if (relation(('ali', 'zarandi'), ('ali', 'shirazi')) != 'different'
            or relation(('ali',), ('ali', 'shirazi')) != 'unclear'
            or relation(('ali',), ('ali',)) != 'same'):
        faults.append('recipients')
    return faults


def calibrate(cx, pairs, found):
    """Does the search recover the one repetition known in advance?"""
    one, two, low, high = KNOWN_PAIR
    rows, covered = [], set()
    for p in found:
        A, B = cx.recs[p['a']], cx.recs[p['b']]
        if {A['family'], B['family']} != {one, two}:
            continue
        first, last = ((p['a0'], p['a1']) if A['family'] == two
                       else (p['b0'], p['b1']))
        reach = range(cx.paragraph(first), cx.paragraph(last - 1) + 1)
        covered |= {n for n in reach if low <= n <= high}
        m = measure_passage(cx, pairs, p)
        rows.append({
            'pin_a': A['pin'], 'from_a': cx.place(p['a0']),
            'to_a': cx.place(p['a1'] - 1), 'pin_b': B['pin'],
            'from_b': cx.place(p['b0']), 'to_b': cx.place(p['b1'] - 1),
            'matched_words': p['matched'], 'classes': class_table([m]),
            'calls': call_table([m]), 'second_person': total([m], 'you')})
    return {'recovered': bool(covered), 'expected_paragraphs': [low, high],
            'paragraphs_reached': sorted(covered), 'passages': rows,
            'note': 'Known in advance. Not part of any test.'}


# ---------------------------------------------------------------- decision
def verdict(results, link, grammar):
    every = results['all']
    reader, god = every['reader_address'], every['address_to_god']
    grade, out = every['grade_kept'], {}
    if reader['clusters'] < MIN_CLUSTERS:
        out['address_changes_more_than_other_words'] = 'could_not_test'
    else:
        out['address_changes_more_than_other_words'] = (
            'supported' if reader['p'] <= ALPHA and reader['excess'] > 0
            and reader['excess'] > god.get('excess', 0) else 'not_supported')
    if 'p' not in link:
        out['more_so_when_recipients_differ'] = 'could_not_test'
    else:
        out['more_so_when_recipients_differ'] = (
            'supported' if link['difference'] > 0 and link['p'] <= ALPHA
            else 'not_supported')
    if grade['clusters'] < MIN_CLUSTERS:
        out['specificity_kept_when_call_changes'] = 'could_not_test'
    else:
        out['specificity_kept_when_call_changes'] = (
            'supported' if max(grade['p_exchanged'],
                               grade['p_same_letters']) <= ALPHA
            else 'not_supported')
    splits = grammar.get('by_split', {})
    if (grammar.get('test_clusters', 0) < MIN_CLUSTERS
            or any(splits.get(str(s), {'clusters': 0})['clusters'] < 5
                   for s in RESERVED)):
        out['grammar_predicts_new_passages'] = 'could_not_test'
    else:
        out['grammar_predicts_new_passages'] = (
            'supported' if grammar['ranking'] >= MIN_AUC
            and grammar['gain_interval_95'][0] > 0
            and all(splits[str(s)]['gain_over_frequency'] > 0
                    for s in RESERVED) else 'not_supported')
    return out


def write_json(path, data):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write('\n')


def write_csv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        writer = csv.writer(fh)
        writer.writerow(header)
        writer.writerows(rows)


def site_rows(cx, ms):
    for m in ms:
        p = m['passage']
        A, B = cx.recs[p['a']], cx.recs[p['b']]
        front = [p['cluster'], A['panel'], m['lang'], p['relation'],
                 {0: 'a', 1: 'b', None: ''}[m['later']]]
        for head_a, head_b, ga, gb, result in m['calls']:
            if result != 'kept':
                yield front + [
                    'call', result, ga, gb, '', A['pin'],
                    '' if head_a is None else cx.place(head_a), B['pin'],
                    '' if head_b is None else cx.place(head_b)]
        for side, t, before, result in m['sites']:
            at_a, at_b = (t, before) if side == 0 else (before, t)
            yield front + ['second_person', result, '', '', 'ab'[side],
                           A['pin'], cx.place(at_a), B['pin'], cx.place(at_b)]


SITE_HEADER = ('cluster panel lang recipients later_text site outcome grade_a '
               'grade_b seen_in pin_a at_a pin_b at_b').split()


def say(text):
    print(text, file=sys.stderr, flush=True)


def main():
    if len(sys.argv) != 3:
        stop('usage: python3 -B recast.py RAW OUT')
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    for name in ('records.csv', 'forms.tsv', 'catalog.csv'):
        if not (raw / name).is_file():
            stop('missing %s' % (raw / name))
    if raw.resolve() == out.resolve():
        stop('OUT must not be RAW')
    out.mkdir(parents=True, exist_ok=True)
    csv.field_size_limit(2 ** 31 - 1)
    faults = self_check()
    if faults:
        write_json(out / 'summary.json',
                   {'status': 'self_check_failed', 'faults': faults})
        stop('self-check failed: ' + ', '.join(faults))

    say('reading')
    table, catalogue = read_table(raw), read_catalogue(raw)
    cx = Corpus(raw, table)
    say('searching')
    pairs = find_pairs(cx)
    found = find_passages(cx, pairs)

    def entry(rec):
        return (catalogue.get(rec['family']) or catalogue.get(rec['pin'])
                or ((), None))

    for p in found:
        (name_a, when_a), (name_b, when_b) = (entry(cx.recs[p['a']]),
                                              entry(cx.recs[p['b']]))
        p['relation'], p['later'] = relation(name_a, name_b), None
        if when_a and when_b:
            if when_a[1] < when_b[0]:
                p['later'] = 1
            elif when_b[1] < when_a[0]:
                p['later'] = 0

    say('measuring')
    split_of = {rec['family']: rec['split'] for rec in cx.recs}
    chosen, census = defaultdict(list), Counter()
    groups = cluster(cx, found)
    for number, members in enumerate(groups, 1):
        members = [found[i] for i in members]
        recs = [cx.recs[p[side]] for p in members for side in 'ab']
        split = split_of[min(rec['family'] for rec in recs)]
        part = ('known' if any(is_known(rec) for rec in recs) else
                'reserved' if split in RESERVED else 'explore')
        for p in members:
            p.update(cluster=number, part=part, representative=0)
        panel = recs[0]['panel']
        usable = [p for p in members if not p['outside']]
        if part == 'known' or not usable:
            census[panel, part, 'excluded' if part == 'known'
                   else 'also_in_another_author'] += 1
            continue
        for kind in ('different', 'same', 'unclear'):
            pool = [p for p in usable if p['relation'] == kind]
            if pool:
                break
        best = min(pool, key=lambda p: digest('|'.join((
            cx.recs[p['a']]['pin'], str(p['a0'] - cx.recs[p['a']]['lo']),
            cx.recs[p['b']]['pin'], str(p['b0'] - cx.recs[p['b']]['lo'])))))
        best['representative'] = 1
        census[panel, part, kind] += 1
        if kind != 'unclear':
            m = measure_passage(cx, pairs, best)
            m['split'] = split
            chosen[panel, part, kind].append(m)

    say('testing')
    rng = random.Random(SEED)
    controls = planted(cx, rng)
    known = calibrate(cx, pairs, found)
    train = chosen['BH', 'explore', 'different']
    for part in ('explore', 'reserved'):
        different = chosen['BH', part, 'different']
        same = chosen['BH', part, 'same']
        report = {
            'different_recipients': study(different, rng),
            'same_recipient': study(same, rng),
            'different_minus_same': contrast(different, same, rng),
            'the_bab_different_recipients_descriptive': study(
                chosen['BB', part, 'different'], rng)}
        if part == 'reserved':
            grammar = grammar_test(train, different, rng)
            report['grammar'] = grammar
            report['decision'] = verdict(report['different_recipients'],
                                         report['different_minus_same'],
                                         grammar)
        write_json(out / (part + '.json'), report)
        write_csv(out / (part + '_sites.csv'), SITE_HEADER,
                  site_rows(cx, different + same
                            + chosen['BB', part, 'different']))

    write_json(out / 'known.json', known)
    write_csv(
        out / 'passages.csv',
        'cluster part representative recipients also_in_another_author '
        'later_text matched_words seeds pin_a from_a to_a pin_b from_b '
        'to_b'.split(),
        ([p['cluster'], p['part'], p['representative'], p['relation'],
          int(p['outside']), {0: 'a', 1: 'b', None: ''}[p['later']],
          p['matched'], p['seeds'],
          cx.recs[p['a']]['pin'], cx.place(p['a0']), cx.place(p['a1'] - 1),
          cx.recs[p['b']]['pin'], cx.place(p['b0']), cx.place(p['b1'] - 1)]
         for p in found))
    write_json(out / 'summary.json', {
        'status': 'complete',
        'can_detect_planted_changes': controls['sensitive'],
        'known_repetition_recovered': known['recovered'],
        'settings': {
            'seed': SEED, 'seed_words': K, 'max_families': MAX_FAMILIES,
            'max_occurrences': MAX_OCCURRENCES, 'min_seeds': MIN_SEEDS,
            'min_matched': MIN_MATCHED, 'max_step': MAX_STEP,
            'max_skew': MAX_SKEW, 'local_gap': LOCAL, 'draws': DRAWS,
            'min_clusters': MIN_CLUSTERS, 'alpha': ALPHA, 'min_auc': MIN_AUC,
            'reserved_splits': list(RESERVED), 'known': sorted(KNOWN),
            'skipped': sorted(SKIP)},
        'corpus': {
            'records': len(cx.recs), 'scored_tokens': len(cx.tok),
            'word_counts_that_disagree_with_records_csv': cx.disagree,
            'passages': len(found), 'clusters': len(groups),
            'largest_cluster_passages': max(map(len, groups), default=0),
            'passages_with_clear_date_order': sum(
                p['later'] is not None for p in found)},
        'clusters': {' '.join(k): v for k, v in sorted(census.items())},
        'planted_copies': controls,
        'read_next': ['explore.json', 'reserved.json', 'known.json']})
    say('done')


if __name__ == '__main__':
    main()

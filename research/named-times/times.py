#!/usr/bin/env python3
"""Census of passages that set two texts beside two named times.

Usage: python3 -B times.py RAW OUT

Reads RAW/records.csv and RAW/forms.tsv, and RAW/records.tsv as a check.
Writes OUT/public (counts and coordinates, no source wording) and
OUT/private (numbered contexts, key, blank answer sheet).

The rules are described in times.md. Python 3.9 standard library only.
No network, no subprocesses. OUT must be absent or empty.
"""
import bisect
import csv
import hashlib
import json
import os
import sys
import unicodedata
from collections import Counter, defaultdict, namedtuple
from types import SimpleNamespace

# ---------------------------------------------------------------- settings

SEED = 'times-v1'
MAX_GAP = 30        # most words between the two times
REACH = 10          # most words between a numbered unit and its time
PLAIN_REACH = 6     # the same for a text without a number
NEAR = 12           # words searched on each side for a verb or noun
DATE_NEAR = 6       # words searched on each side for a year or date word
LABEL_GAP = 60      # most words between two texts named by the same time
LINK_NEAR = 6       # words between a time and a word such as "corresponding to"
MARGIN = 15         # words shown on each side in a context
SHIFTS = 19         # displaced comparisons
SHIFT_WORDS = 620   # shortest record used for them (smallest shift is 31)
RESERVED = '4'      # split whose contexts go to a separate file

# Passage taken to be the motivating instruction: pin, paragraph, first word.
# This is an inference from seam.md. Correct it here if it is wrong.
SOURCE = (('BB00461', 8, 33), ('BB00674', 1, 1))

# None shows every distinct passage. A number shows that many formulas.
SHOW = {
    'direct.order': None, 'direct.possible': None, 'direct.stated': None,
    'label.pair': None, 'date.numbered': None, 'ritual.numbered': None,
    'direct.unnumbered': 40, 'label.list': 40, 'link.time': 40,
    'ritual.list': 20, 'date.list': 20, 'day_night': 20, 'other': 20,
}
SAMPLED = ('ritual.list', 'date.list', 'day_night', 'other')
CANDIDATES = ('direct.order', 'direct.possible', 'direct.stated',
              'direct.unnumbered', 'date.numbered', 'label.pair', 'link.time')
NAMED = ('weekday', 'month', 'part', 'feast', 'badi', 'hour')

Time = namedtuple('Time', 'start end code kind')
Unit = namedtuple('Unit', 'start end rank kind noun')

# ----------------------------------------------------------------- spelling

LETTERS = {}
for _group, _plain in (
        ('آأإٱا', 'ا'),              # alif
        ('ؤو', 'و'),                                # waw
        ('ئيىیېے', 'ی'),        # yeh
        ('كکڪ', 'ک'),                          # kaf
        ('ةۃهەہھۀۂ', 'ه'),  # heh
        ('ء', '')):                                           # hamza
    for _ch in _group:
        LETTERS[_ch] = _plain


def pieces(raw):
    """Search spelling of one written token. Punctuation inside it divides it."""
    out = []
    for ch in unicodedata.normalize('NFKC', raw):
        if ch in LETTERS:
            out.append(LETTERS[ch])
            continue
        cat = unicodedata.category(ch)
        if cat in ('Mn', 'Me', 'Cf', 'Lm'):
            continue
        if cat[0] == 'L':
            out.append(ch)
        elif cat == 'Nd':
            out.append(str(unicodedata.digit(ch)))
        else:
            out.append(' ')
    return tuple(''.join(out).split())


def lex(text):
    return [pieces(word)[0] for word in text.split()]


def table(groups):
    return {word: code for code, text in groups.items() for word in lex(text)}


def first_person(raw):
    """True for a form written with hamza on its first alif, as in 'I write'."""
    letters = [c for c in unicodedata.normalize('NFKC', raw)
               if unicodedata.category(c)[0] == 'L']
    if len(letters) > 3 and letters[0] in 'وف':
        letters = letters[1:]
    return bool(letters) and letters[0] == 'أ'


# --------------------------------------------------------------- word lists

AL = pieces('ال')[0]
LL = pieces('لل')[0]
AND = pieces('وف')[0]
JOINED = pieces('بلك')[0]

WEEKDAY_FA = table({
    'sat': 'شنبه', 'sun': 'یکشنبه', 'mon': 'دوشنبه', 'tue': 'سهشنبه',
    'wed': 'چهارشنبه چارشنبه', 'thu': 'پنجشنبه', 'fri': 'آدینه'})
COUNT_FA = table({
    'sun': 'یک', 'mon': 'دو', 'tue': 'سه', 'wed': 'چهار چار', 'thu': 'پنج'})
WEEKDAY_AR = table({
    'sat': 'سبت', 'sun': 'احد', 'mon': 'اثنین', 'tue': 'ثلثاء ثلاثاء',
    'wed': 'اربعاء', 'thu': 'خمیس', 'fri': 'جمعة'})
SUNDAY, MONDAY = lex('احد اثنین')

DAYWORD = set(lex('یوم روز نهار ایام لیلة شب لیل'))
DAY_OPEN = DAYWORD | set(lex('صبح عصر شام ظهر غروب نماز صلاة صلوة'))
COUNTED_DAY = set(lex('یوم روز لیلة شب'))
NIGHTWORD = set(lex('لیلة شب'))
YAWM = set(lex('یوم'))
SHAHR = set(lex('شهر'))
MONTHWORD = set(lex('شهر ماه'))

MONTH = table({
    'rajab': 'رجب', 'shaban': 'شعبان', 'ramadan': 'رمضان', 'shawwal': 'شوال',
    'qada': 'ذیقعده ذوالقعده ذیالقعده', 'hijja': 'ذیحجه ذوالحجه ذیالحجه'})
MONTH_TWIN = table({'rabi': 'ربیع', 'jumada': 'جمادی'})
MONTH_DHU = table({'qada': 'قعده', 'hijja': 'حجه'})
DHU = set(lex('ذی ذو'))
MONTH_SHY = table({'muharram': 'محرم', 'safar': 'صفر'})
HONOUR = set(lex('حرام مظفر خیر'))
LAST = set(lex('آخر آخرة أخرى'))

BADI_DAY = table({
    'b.jalal': 'جلال', 'b.jamal': 'جمال', 'b.kamal': 'کمال', 'b.fidal': 'فضال',
    'b.idal': 'عدال', 'b.istijlal': 'استجلال', 'b.istiqlal': 'استقلال'})
BADI_MONTH = table({
    'm.baha': 'بهاء', 'm.jalal': 'جلال', 'm.jamal': 'جمال', 'm.azamat': 'عظمة',
    'm.nur': 'نور', 'm.rahmat': 'رحمة', 'm.kalimat': 'کلمات', 'm.kamal': 'کمال',
    'm.asma': 'اسماء', 'm.izzat': 'عزة', 'm.mashiyyat': 'مشیة', 'm.ilm': 'علم',
    'm.qudrat': 'قدرة', 'm.qawl': 'قول', 'm.masail': 'مسائل', 'm.sharaf': 'شرف',
    'm.sultan': 'سلطان', 'm.mulk': 'ملک', 'm.ala': 'علاء'})

FEAST_CLEAR = table({'nawruz': 'نوروز نیروز', 'ashura': 'عاشوراء'})
FEAST = table({
    'arafa': 'عرفة', 'ghadir': 'غدیر', 'fitr': 'فطر', 'adha': 'اضحی',
    'nahr': 'نحر', 'mabath': 'مبعث', 'qadr': 'قدر', 'ridvan': 'رضوان'})
FEAST_OPEN = set(lex('یوم روز لیلة شب عید'))

HOUR = set(lex('ساعة ساعت'))
PLANET = table({
    'h.sun': 'شمس', 'h.moon': 'قمر', 'h.venus': 'زهرة', 'h.jupiter': 'مشتری',
    'h.saturn': 'زحل', 'h.mars': 'مریخ', 'h.mercury': 'عطارد'})

PART = table({
    'night': 'لیل لیلا لیالی نیمشب', 'day': 'نهار نهارا',
    'morning': 'صبح صباح صباحا بامداد صبحگاه بکرة بکور غدو غداة',
    'evening': 'مساء شامگاه عشی عشیا عشیة آصال', 'dawn': 'اسحار سحرگاه'})
PART_NEAR = table({'evening': 'شام اصیل اصیلا', 'morning': 'ابکار'})
PART_OPEN = table({
    'noon': 'ظهر زوال', 'afternoon': 'عصر', 'sunset': 'مغرب غروب',
    'evening': 'عشاء', 'dawn': 'فجر سحر طلوع شروق ضحی اشراق'})
GENERIC = table({'day': 'یوم روز ایام', 'night': 'لیلة شب'})
DAY_NIGHT = table({'day': 'یوم روز ایام نهار نهارا',
                   'night': 'لیلة شب لیل لیلا لیالی'})
OPENER = set(lex('وقت صلاة صلوة نماز عند هنگام حین فریضة لدی طلوع مطلع'))
PRAYER_OPEN = set(lex('وقت صلاة صلوة نماز فریضة'))
ZUHR = lex('ظهر')[0]
SUN_MOVES = set(lex('طلوع غروب زوال شروق'))
SUN = set(lex('شمس آفتاب'))
QADR = lex('قدر')[0]
SIDE = {'morning': 'light', 'dawn': 'light', 'day': 'light',
        'night': 'dark', 'evening': 'dark', 'sunset': 'dark'}

ORDINAL = table({
    1: 'اول اولی اولین اولا یکم نخست نخستین', 2: 'ثانی ثانیة ثانیا دوم دویم دومین',
    3: 'ثالث ثالثة ثالثا سوم سومین', 4: 'رابع رابعة رابعا چهارم',
    5: 'خامس خامسة پنجم', 6: 'سادس سادسة ششم', 7: 'سابع سابعة هفتم',
    8: 'ثامن ثامنة هشتم', 9: 'تاسع تاسعة نهم', 10: 'عاشر عاشرة دهم'})
AWWAL, ULA = lex('اول اولی')
ONE_OF_AR = set(lex('احدهما احداهما احدیهما'))
ONE_OF_FA = set(lex('یکی'))
OTHER_AR = set(lex('آخر أخرى'))
OTHER_FA = set(lex('دیگری'))

NOUN = {}
for _code, _text in {
        'verse': 'آیة آیات آیت', 'sura': 'سورة سور', 'gate': 'باب ابواب',
        'word': 'کلمة کلمات', 'letter': 'حرف حروف', 'name': 'اسم',
        'prayer': 'دعاء دعای مناجات', 'tablet': 'لوح الواح', 'book': 'کتاب',
        'scroll': 'صحیفة', 'sermon': 'خطبة', 'chapter': 'فصل جزو',
        'line': 'سطر', 'page': 'ورقة ورق صفحة', 'copy': 'نسخة',
        'epistle': 'رسالة مکتوب توقیع نامه', 'figure': 'هیکل هیاکل دائرة شکل',
        'writing': 'کتابة کتابت خط'}.items():
    for _word in lex(_text):
        NOUN[_word] = ('text', _code)
for _word in lex('صلاة صلوة نماز رکعة رکعت رکعات سجده رکوع صوم صیام روزه غسل '
                 'وضوء قنوت تسبیح تکبیر تکبیرة زیارة زیارت طواف حج'):
    NOUN[_word] = ('ritual', 'ritual')
for _word in lex('مرة مرات دفعة نوبت نوبة بار'):
    NOUN[_word] = ('occasion', 'occasion')
PLAIN = {'verse', 'sura', 'prayer', 'tablet', 'scroll', 'sermon', 'line',
         'page', 'copy', 'epistle', 'figure', 'writing'}

# S: order. P: present or verbal noun, which may prescribe. R: report.
VERB = {}
for _code, _text in (
        ('R', 'کتب کتبت کتبنا نوشت نوشته مرقوم قرأت قرأنا نزل نزلت نازل انزل '
              'خواند خواندم'),
        ('P', 'یکتب تکتب یکتبون تکتبون یکتبه تکتبه یکتبها تکتبها یکتبهما '
              'تکتبهما ینقش تنقش بنویسد بنویسند نویسد نویسند مینویسد یقرأ تقرأ '
              'یقرأون تقرأون یقرأه یقرأها یتلو تتلو یتلون تتلون بخواند بخوانند '
              'قرائت قراءة تلاوت تلاوة'),
        ('S', 'اکتب اکتبوا اکتبه اکتبها اکتبهما اکتبن لتکتب لتکتبوا لتکتبن '
              'لیکتب لیکتبن انقش انقشه ارقم ارسم بنویس بنویسید نویس اقرأ '
              'اقرأوا اقرءوا اقرأه اقرأها لتقرأ لتقرءوا لتقرأن لتقرئن لیقرأ '
              'لیقرأن اتل اتلوا اتله اتلها لتتل لتتلن لیتل بخوان بخوانید')):
    for _word in lex(_text):
        VERB[_word] = _code
DUTY = set(lex('باید بایست یجب ینبغی فرض واجب مأمور لازم'))
DATE = set(lex('سنة سال تاریخ مورخ مورخه هجری هجریة خلون بقین مضین'))
LINK = set(lex('مقابل مطابق مناسب نظیر بازاء موافق تطبیق قرین'))
NUMERAL = {'#', '#4'}

WHO = set(lex('من ما'))
OF = set(lex('من از'))
NOT = set(lex('لا ولا فلا لم ولم فلم لن نباید'))

KNOWN = set()
for _part in (WEEKDAY_FA, WEEKDAY_AR, DAY_OPEN, MONTHWORD, MONTH, MONTH_TWIN,
              MONTH_DHU, DHU, MONTH_SHY, HONOUR, LAST, BADI_DAY, BADI_MONTH,
              FEAST_CLEAR, FEAST, FEAST_OPEN, HOUR, PLANET, PART, PART_NEAR,
              PART_OPEN, GENERIC, DAY_NIGHT, OPENER, SUN, ORDINAL, ONE_OF_AR,
              ONE_OF_FA, OTHER_AR, OTHER_FA, NOUN, VERB, DUTY, DATE, LINK):
    KNOWN.update(_part)


def stems(word):
    """Listed words found in a token, each with whether an article was removed."""
    if word.isdigit():
        return {'#4' if len(word) == 4 else '#': False}
    found = {}
    bases = [word]
    if len(word) > 3 and word[0] in AND:
        bases.append(word[1:])
    for base in bases:
        options = [(base, False)]
        if base.startswith(AL) or base.startswith(LL):
            options.append((base[2:], True))
        if len(base) > 3 and base[0] in JOINED:
            options.append((base[1:], False))
            if base[1:].startswith(AL):
                options.append((base[3:], True))
        for stem, article in options:
            if stem in KNOWN:
                found[stem] = found.get(stem, False) or article
    return found or None


def pick(info, group):
    for stem in info or ():
        if stem in group:
            return stem
    return None


def has_article(word):
    if word[:2] == AL and len(word) > 3:
        return True
    return len(word) > 4 and word[0] in AND + JOINED and word[1:3] == AL


# ---------------------------------------------------------------- detection

def find_times(words, hit):
    """Named times, the positions they use, and positions that show a date."""
    times, used, dated = [], set(), set()

    def has(i, group):
        return pick(hit.get(i), group)

    def add(start, end, code, kind):
        times.append(Time(start, end, code, kind))
        used.update(range(start, end + 1))

    order = sorted(hit)
    for i in order:
        if i in used:
            continue
        info = hit[i]
        free = i - 1 not in used
        back = i - 1 if free and has(i - 1, DAY_OPEN) else i
        strict = free and has(i - 1, DAYWORD) is not None

        name = has(i, WEEKDAY_FA)
        if name:
            code, start = WEEKDAY_FA[name], back
            if code == 'sat' and i and words[i - 1] in COUNT_FA:
                code, start = COUNT_FA[words[i - 1]], i - 1
                if i - 2 not in used and has(i - 2, DAY_OPEN):
                    start = i - 2
            add(start, i, code, 'weekday')
            continue

        name = has(i, WEEKDAY_AR)
        if name:
            if name == SUNDAY:
                accept = strict and info[name]
            elif name == MONDAY:
                accept = strict
            else:
                accept = back != i or info[name]
            if accept:
                add(back, i, WEEKDAY_AR[name], 'weekday')
                continue

        start = i - 1 if free and has(i - 1, MONTHWORD) else i
        name = has(i, MONTH)
        if name:
            add(start, i, MONTH[name], 'month')
            continue
        name = has(i, MONTH_TWIN)
        if name:
            rank = ORDINAL.get(has(i + 1, ORDINAL))
            if rank not in (1, 2):
                rank = 2 if has(i + 1, LAST) else None
            if rank:
                add(start, i + 1, MONTH_TWIN[name] + str(rank), 'month')
                continue
        name = has(i, MONTH_DHU)
        if name and free and has(i - 1, DHU):
            first = i - 2 if i - 2 not in used and has(i - 2, MONTHWORD) else i - 1
            add(first, i, MONTH_DHU[name], 'month')
            continue
        name = has(i, MONTH_SHY)
        if name and (start != i or has(i + 1, HONOUR)):
            add(start, i, MONTH_SHY[name], 'month')
            continue

        name = has(i, BADI_DAY)
        if name and info[name] and free and has(i - 1, YAWM):
            add(i - 1, i, BADI_DAY[name], 'badi')
            continue
        name = has(i, BADI_MONTH)
        if name and info[name] and free and has(i - 1, SHAHR):
            add(i - 1, i, BADI_MONTH[name], 'badi')
            continue

        name = has(i, FEAST_CLEAR)
        if name:
            add(back, i, FEAST_CLEAR[name], 'feast')
            continue
        name = has(i, FEAST)
        if name and free and has(i - 1, FEAST_OPEN):
            if name != QADR or has(i - 1, NIGHTWORD):
                add(i - 1, i, FEAST[name], 'feast')
                continue

        if has(i, HOUR):
            name = has(i + 1, PLANET)
            if name:
                add(i, i + 1, PLANET[name], 'hour')
                continue
            name = has(i + 1, ORDINAL)
            if name:
                add(i, i + 1, 'h%d' % ORDINAL[name], 'numbered')
                continue

        if has(i, COUNTED_DAY):
            name = has(i + 1, ORDINAL)
            if name:
                add(i, i + 1, 'd%d' % ORDINAL[name], 'numbered')
                continue
            # "First day", but not "the first tablet, on the day of ...".
            name = has(i - 1, ORDINAL)
            weekday = (has(i + 1, WEEKDAY_AR) or has(i + 1, WEEKDAY_FA)
                       or has(i + 2, WEEKDAY_FA))
            if (name and free and ORDINAL[name] == 1 and not hit[i - 1][name]
                    and not weekday and not has(i - 2, NOUN)):
                add(i - 1, i, 'd1', 'numbered')
                continue

    named = set(used)
    for i in order:
        if i in used:
            continue
        info, code = hit[i], None
        around = [j for j in range(i - 3, i + 4) if j != i and j not in named]
        name = has(i, PART)
        if name:
            code = PART[name]
        if code is None:
            name = has(i, GENERIC)
            if name and any(DAY_NIGHT.get(has(j, DAY_NIGHT), GENERIC[name])
                            != GENERIC[name] for j in around):
                code = GENERIC[name]
        if code is None:
            name = has(i, PART_NEAR)
            if name and any(has(j, PART) for j in around):
                code = PART_NEAR[name]
        if code is None:
            name = has(i, PART_OPEN)
            if name:
                opener = has(i - 1, OPENER)
                moves = name in SUN_MOVES and has(i + 1, SUN)
                if moves or (opener and (name != ZUHR or info[name]
                                         or opener in PRAYER_OPEN)):
                    code = PART_OPEN[name]
        if code:
            add(i, i, code, 'part')

    times.sort()
    # "The fifth of Rajab" is a date, so its ordinal does not number a text.
    for k, t in enumerate(times):
        if t.kind != 'month':
            continue
        j = t.start - 1
        while j >= 0 and words[j] in OF:
            j -= 1
        if j not in used and has(j, ORDINAL) and not has(j - 1, NOUN):
            used.add(j)
            dated.add(t.start)
        if any(has(j, NUMERAL) for j in range(t.start - 3, t.end + 3)):
            dated.add(t.start)
        if k and times[k - 1].kind == 'numbered' \
                and t.start - times[k - 1].end - 1 <= 3:
            dated.add(t.start)
    return times, used, dated


def find_units(words, hit, used):
    """Ordinals that may number a text, a prayer or an occasion."""
    units = []
    for i in sorted(hit):
        info = hit[i]
        name = None if i in used else pick(info, ORDINAL)
        if name:
            rank, article = ORDINAL[name], info[name]
            after = words[i + 1] if i + 1 < len(words) else ''
            if name == AWWAL and not article and after in WHO:
                continue                            # "the first who"
            if name == ULA and not article and has_article(after):
                continue                            # "those possessed of"
            if rank == 1 and any(pick(hit.get(j), LAST) for j in (i + 1, i + 2)):
                continue                            # "the First and the Last"
            noun = None
            for j in (i - 1,) if article else (i - 1, i + 1):
                found = pick(hit.get(j), NOUN)
                if found and j not in used:
                    noun = (j,) + NOUN[found]
                    break
            if noun:
                units.append(Unit(min(i, noun[0]), max(i, noun[0]), rank,
                                  noun[1], noun[2]))
            elif article and i and i - 1 not in used and has_article(words[i - 1]):
                continue                            # numbers some other noun
            else:
                units.append(Unit(i, i, rank, 'bare', ''))
        for one, other, need in ((ONE_OF_AR, OTHER_AR, True),
                                 (ONE_OF_FA, OTHER_FA, False)):
            if not pick(info, one):
                continue
            for j in range(i + 1, i + 16):
                found = pick(hit.get(j), other)
                if found and j not in used and (hit[j][found] or not need):
                    units.append(Unit(i, i, 'one', 'bare', ''))
                    units.append(Unit(j, j, 'other', 'bare', ''))
                    break
    units.sort(key=lambda u: (u.start, u.end))
    return units


PIECES, INFO, MISSING = {}, {}, object()


def analyse(tokens):
    words, at, hit = [], [], {}
    for n, token in enumerate(tokens):
        parts = PIECES.get(token)
        if parts is None:
            parts = PIECES[token] = pieces(token)
        for part in parts:
            words.append(part)
            at.append(n)
    for i, word in enumerate(words):
        info = INFO.get(word, MISSING)
        if info is MISSING:
            info = INFO[word] = stems(word)
        if info:
            hit[i] = info
    rec = SimpleNamespace(tokens=tokens, words=words, at=at, text_at=[],
                          ritual_at=[], verb_at=[], duty_at=[], link_at=[],
                          force={}, plain=[], labels={})
    rec.times, used, dated = find_times(words, hit)
    rec.units = find_units(words, hit, used)
    rec.unit_at = [u.start for u in rec.units]
    for i in sorted(hit):
        info = hit[i]
        noun = pick(info, NOUN)
        if noun:
            kind, code = NOUN[noun]
            if kind == 'text':
                rec.text_at.append(i)
                if code in PLAIN:
                    rec.plain.append(Unit(i, i, i, 'text', code))
            else:
                rec.ritual_at.append(i)
        found = {VERB[stem] for stem in info if stem in VERB}
        force = next((level for level in 'SPR' if level in found), '')
        if force and i and words[i - 1] in NOT:
            force = ''
        if force == 'S' and first_person(tokens[at[i]]):
            force = ''
        if force:
            rec.verb_at.append(i)
            rec.force[i] = force
        if pick(info, DUTY):
            rec.duty_at.append(i)
        if pick(info, LINK):
            rec.link_at.append(i)
        if pick(info, DATE) or '#4' in info:
            dated.add(i)
    rec.plain_at = [u.start for u in rec.plain]
    rec.date_at = sorted(dated)
    for t in rec.times:
        noun = pick(hit.get(t.start - 1), NOUN)
        if noun and NOUN[noun][1] in PLAIN:
            code = NOUN[noun][1]
            if code == 'verse' and t.kind == 'part':
                continue        # "the sign of the night" is not a text
            rec.labels[t] = code
    return rec


def between(positions, lo, hi):
    return positions[bisect.bisect_left(positions, lo):
                     bisect.bisect_right(positions, hi)]


def distance(x, t):
    return max(0, t.start - x.end - 1, x.start - t.end - 1)


def time_pairs(times):
    """Each time with the next different one of its kind, or a near neighbour."""
    for i, a in enumerate(times):
        for j in range(i + 1, len(times)):
            b = times[j]
            gap = b.start - a.end - 1
            if gap > MAX_GAP:
                break
            if a.kind == b.kind:
                if a.code != b.code:
                    yield a, b
                break
            if j == i + 1 and gap >= 3:
                yield a, b


def choose(units, starts, a, b, reach):
    """The closest two different units, one for each time, or None."""
    def near(t):
        lo = bisect.bisect_left(starts, t.start - reach - 3)
        hi = bisect.bisect_right(starts, t.end + reach + 1)
        return [u for u in units[lo:hi] if distance(u, t) <= reach]

    best = None
    for x in near(a):
        for y in near(b):
            if x.rank == y.rank or isinstance(x.rank, str) != isinstance(y.rank, str):
                continue
            cost = (distance(x, a) + distance(y, b), x.start > y.start,
                    x.start, y.start)
            if best is None or cost < best[0]:
                best = (cost, x, y)
    return best[1:] if best else None


def unit_basis(rec, x, y):
    """Why two numbered units count as texts, or 'ritual', or None."""
    kinds = {x.kind, y.kind} - {'bare'}
    lo, hi = min(x.start, y.start) - NEAR, max(x.end, y.end) + NEAR
    acts = between(rec.verb_at, lo, hi)
    if 'ritual' in kinds:
        return 'ritual'
    if 'occasion' in kinds:
        return 'occasion' if acts else 'ritual'
    if 'text' in kinds:
        return 'text'
    if acts or between(rec.text_at, lo, hi):
        return 'context'
    if between(rec.ritual_at, lo, hi):
        return 'ritual'
    return None


def numbered_pair(rec, a, b):
    pair = choose(rec.units, rec.unit_at, a, b, REACH)
    basis = unit_basis(rec, *pair) if pair else None
    return (pair, basis) if basis else (None, None)


def force_in(rec, lo, hi):
    found = {rec.force[i] for i in between(rec.verb_at, lo, hi)}
    if 'S' in found or ('P' in found and between(rec.duty_at, lo, hi)):
        return 'S'
    return 'P' if 'P' in found else ''


def classify(rec, a, b):
    """Give one pair of times exactly one class. The order of tests matters."""
    conventional = (a.kind == b.kind == 'part' and b.start - a.end - 1 <= 2
                    and a.code in SIDE and b.code in SIDE
                    and SIDE[a.code] != SIDE[b.code])
    pair, basis = numbered_pair(rec, a, b)
    plain = None if pair else choose(rec.plain, rec.plain_at, a, b, PLAIN_REACH)
    items = [a, b] + list(pair or ())
    lo, hi = min(x.start for x in items), max(x.end for x in items)
    force = force_in(rec, lo - NEAR, hi + NEAR)
    date = bool(between(rec.date_at, lo - DATE_NEAR, hi + DATE_NEAR))
    ritual = bool(between(rec.ritual_at, lo - NEAR, hi + NEAR))
    if pair and basis == 'ritual':
        name = 'ritual.numbered'
    elif pair and force == 'S':
        name = 'direct.order'
    elif pair and force == 'P':
        name = 'direct.possible'
    elif pair and date:
        name = 'date.numbered'
    elif pair:
        name = 'direct.stated'
    elif plain and force and not conventional:
        name, pair, basis = 'direct.unnumbered', plain, 'unnumbered'
        lo = min([lo] + [u.start for u in plain])
        hi = max([hi] + [u.end for u in plain])
    elif all(rec.labels.get(t, 'sura') != 'sura' for t in (a, b)):
        name = 'label.list'
    elif conventional:
        name = 'day_night'
    elif date:
        name = 'date.list'
    elif ritual or force:
        name = 'ritual.list'
    else:
        name = 'other'
    return {'class': name, 'a': a, 'b': b, 'pair': pair, 'basis': basis or '',
            'force': force, 'conventional': conventional, 'date': date,
            'ritual': ritual, 'link': False, 'lo': lo, 'hi': hi}


def find_hits(rec):
    """All pairs of times, then two searches for a time used to join texts."""
    hits = [classify(rec, a, b) for a, b in time_pairs(rec.times)]

    def add(name, a, b, lo, hi):
        hits.append({
            'class': name, 'a': a, 'b': b, 'pair': None, 'basis': '',
            'force': force_in(rec, lo - NEAR, hi + NEAR),
            'conventional': False,
            'date': bool(between(rec.date_at, lo - DATE_NEAR, hi + DATE_NEAR)),
            'ritual': bool(between(rec.ritual_at, lo - NEAR, hi + NEAR)),
            'link': bool(between(rec.link_at, lo - LINK_NEAR, hi + LINK_NEAR)),
            'lo': lo, 'hi': hi})

    marked = [t for t in rec.times if rec.labels.get(t, 'sura') != 'sura']
    for a, b in zip(marked, marked[1:]):
        if a.code == b.code and b.start - a.end - 1 <= LABEL_GAP:
            add('label.pair', a, b, a.start - 1, b.end)
    for t in rec.times:
        if (t.kind != 'part'
                and between(rec.link_at, t.start - LINK_NEAR, t.end + LINK_NEAR)
                and between(rec.text_at, t.start - NEAR, t.end + NEAR)):
            add('link.time', t, t, t.start, t.end)      # one time, given twice
    return hits


# --------------------------------------------------------------- self-check

# Invented phrases, not quotations.
EXAMPLES = (
    ('اكتب الاول فى يوم الخميس والثانى فى يوم الثلثاء',
     ('direct.order', 'thu', 'tue')),
    ('بنويس لوح اول و دوم را در پنجشنبه و سه شنبه',
     ('direct.order', 'thu', 'tue')),
    ('لوح اول روز پنجشنبه و لوح دوم روز سه شنبه بنویسید',
     ('direct.order', 'thu', 'tue')),
    ('دعای اول را صبح جمعه بخواند و دعای دوم را صبح شنبه',
     ('direct.possible', 'fri', 'sat')),
    ('نزلت السورة الاولى يوم السبت ونزلت السورة الثانية يوم الاحد',
     ('direct.stated', 'sat', 'sun')),
    ('الكتاب الاول فى شهر رجب والكتاب الثانى فى شهر شعبان',
     ('direct.stated', 'rajab', 'shaban')),
    ('دعاء يوم الجمعة مقابل خطبة يوم الجمعة',
     ('label.pair', 'fri', 'fri')),
    ('آيات هذا اللوح مقابل يوم الخميس',
     ('link.time', 'thu', 'thu')),
    ('صم يوم الخميس وصل يوم الجمعة الف مرة',
     ('ritual.list', 'thu', 'fri')),
    ('فى يوم الخميس من شهر رجب سنة ستين ويوم الاربعاء من شهر شعبان',
     ('date.list', 'thu', 'wed')),
    ('يسبحون له فى الليل والنهار',
     ('day_night', 'night', 'day')),
    ('شهر ربيع الاول وشهر جمادى الثانية',
     ('other', 'rabi1', 'jumada2')),
    ('أكتب الاول يوم الخميس والثانى يوم الثلثاء',
     ('other', 'thu', 'tue')),
)


def self_check():
    failed = []
    for number, (phrase, expected) in enumerate(EXAMPLES, 1):
        found = [(h['class'], h['a'].code, h['b'].code)
                 for h in find_hits(analyse(phrase.split()))]
        stray = (not expected[0].startswith('direct')
                 and any(name.startswith('direct') for name, _, _ in found))
        if expected not in found or stray:
            failed.append({'example': number, 'expected': list(expected),
                           'found': [list(x) for x in found]})
    return failed


# -------------------------------------------------------------------- input

def load_forms(path, counts):
    rows = defaultdict(list)
    with open(path, 'rb') as handle:
        for number, line in enumerate(handle):
            if number == 0 and line.startswith(b'\xef\xbb\xbf'):
                line = line[3:]
            line = line.rstrip(b'\r\n')
            if not line.strip():
                continue
            parts = line.split(b'\t', 2)
            if len(parts) < 3 or not parts[2].strip():
                counts['rows_without_words'] += 1
                continue
            try:
                paragraph = int(parts[1])
            except ValueError:
                counts['rows_with_unreadable_paragraph_number'] += 1
                continue
            rows[parts[0].decode('utf-8').strip()].append((paragraph, parts[2]))
    return rows


def split_words(data, counts):
    fields = data.decode('utf-8').split('\t')
    words = [field for field in fields if field.strip()]
    counts['empty_fields_skipped'] += len(fields) - len(words)
    return words


def compare_lengths(path, lengths):
    """Compare paragraph ends with records.tsv. Nothing else is read from it."""
    result = Counter()
    with open(path, 'rb') as handle:
        for line in handle:
            head = line.strip().split(b' ', 5)
            if len(head) < 6:
                continue
            try:
                n = int(head[4])
                rest = head[5].split(b' ', n + 1)
                ends, total = [int(x) for x in rest[:n]], int(rest[n])
            except (ValueError, IndexError):
                result['unreadable'] += 1
                continue
            own = lengths.get(head[0].decode('utf-8'))
            if own is None:
                result['record_not_in_forms'] += 1
                continue
            result['paragraph_ends_agree' if own == ends
                   else 'paragraph_ends_differ'] += 1
            result['totals_agree' if own[-1] == total else 'totals_differ'] += 1
    return dict(result)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


# ------------------------------------------------------------------ results

def rank_key(*parts):
    text = '|'.join([SEED] + [str(part) for part in parts])
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def runs(words, size):
    return {tuple(words[k:k + size]) for k in range(len(words) - size + 1)}


def place(rec, i):
    """Paragraph number and word number, both from 1, of a search position."""
    token = rec.at[i]
    k = bisect.bisect_right(rec.starts, token) - 1
    return rec.numbers[k], token - rec.starts[k] + 1


def excerpt(rec, lo, hi):
    first = rec.at[max(0, lo - MARGIN)]
    last = rec.at[min(len(rec.at) - 1, hi + MARGIN)]
    out = []
    for n in range(first, last + 1):
        if n > first and n in rec.breaks:
            out.append('¶')
        out.append(rec.tokens[n])
    return ' '.join(out)


def add_formulas(hits):
    """Number groups of one class linked by a shared run of five words."""
    parent = list(range(len(hits)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    seen = {}
    for i, h in enumerate(hits):
        for run in runs(h['span'], 5) or {h['span']}:
            key = (h['class'], run)
            if key in seen:
                parent[root(i)] = root(seen[key])
            else:
                seen[key] = i
    numbers = {}
    for i, h in enumerate(hits):
        h['formula'] = numbers.setdefault(root(i), len(numbers) + 1)


def tally(hits):
    families = {(h['family'], h['panel']) for h in hits}
    return {'pairs': len(hits), 'families': len(families),
            'formulas': len({h['formula'] for h in hits}),
            'families_by_panel': dict(sorted(
                Counter(panel for _, panel in families).items()))}


def choose_cards(hits, names):
    """Lists of hits that share one card, in hashed order, and what was left."""
    cards, report = [], {}
    for name in names:
        cap = SHOW[name]
        groups = defaultdict(list)
        for h in hits:
            if h['class'] == name:
                groups[h['span'] if cap is None else h['formula']].append(h)
        ordered = [sorted(group, key=lambda h: rank_key('pick', h['id']))
                   for group in groups.values()]
        ordered.sort(key=lambda group: rank_key('order', group[0]['id']))
        taken = ordered if cap is None else ordered[:cap]
        report[name] = {'available': len(ordered), 'shown': len(taken)}
        cards.extend(taken)
    cards.sort(key=lambda group: rank_key('card', group[0]['id']))
    return cards, report


QUESTIONS = '''Read each passage on its own. ¶ marks a new paragraph.
Copy the words that answer each question. Leave a space if there are none.

1. Which two texts or writings are mentioned, and is either one numbered?
2. Which two times are named?
3. Which word joins each text to its time?
4. Is someone told to act? Copy the verb.
5. Are these two texts, or two occasions of writing or reading one text?
6. Level:
   0  Times are mentioned, but nothing is assigned to them.
   1  An act, a prayer or an event is assigned to a time.
   2  One text is assigned to a time, or the same text to two times.
   3  Two different texts are assigned to two times, without numbers.
   4  Two numbered texts or writings are assigned to two named times.
   5  A time is used as the name of a text.
   6  The passage says that texts belong together because of their times.
   Give every level that applies.
7. Do you recognize a quotation?
'''


def write_csv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def write_cards(path, cards, prefix):
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(QUESTIONS)
        for number, group in enumerate(cards, 1):
            handle.write('\n[%s%03d]\n%s\n' % (prefix, number, group[0]['text']))


HIT_HEADER = ['id', 'pin', 'family', 'panel', 'lang', 'split', 'status', 'class',
              'formula', 'time1', 'kind1', 'time1_paragraph', 'time1_word',
              'time2', 'kind2', 'time2_paragraph', 'time2_word',
              'unit1', 'unit1_type', 'unit1_paragraph', 'unit1_word',
              'unit2', 'unit2_type', 'unit2_paragraph', 'unit2_word',
              'arrangement', 'basis', 'verb', 'adjacent_day_night', 'date_word',
              'ritual_word', 'linking_word', 'crosses_paragraph']


def hit_row(h):
    row = [h['id'], h['pin'], h['family'], h['panel'], h['lang'], h['split'],
           h['status'], h['class'], h['formula'],
           h['a'].code, h['a'].kind] + list(h['a_at'])
    row += [h['b'].code, h['b'].kind] + list(h['b_at'])
    for k in (0, 1):
        if h['pair']:
            unit = h['pair'][k]
            rank = '' if h['basis'] == 'unnumbered' else unit.rank
            row += [rank, unit.noun or unit.kind] + list(h['units_at'][k])
        else:
            row += ['', '', '', '']
    return row + [h['arrangement'], h['basis'], h['force']] + [
        int(h[key]) for key in ('conventional', 'date', 'ritual', 'link', 'crosses')]


def main(argv):
    if len(argv) != 3:
        sys.exit('Usage: python3 -B times.py RAW OUT')
    raw, out = argv[1], argv[2]
    inputs = {name: os.path.join(raw, name)
              for name in ('records.csv', 'forms.tsv', 'records.tsv')}
    for name in ('records.csv', 'forms.tsv'):
        if not os.path.isfile(inputs[name]):
            sys.exit('Missing input: ' + inputs[name])
    if os.path.exists(out) and (not os.path.isdir(out) or os.listdir(out)):
        sys.exit('OUT must be absent or empty')

    failed = self_check()
    counts = Counter()
    with open(inputs['records.csv'], encoding='utf-8-sig', newline='') as handle:
        records = list(csv.DictReader(handle))
    rows = load_forms(inputs['forms.tsv'], counts)

    # The motivating passage, read first so that copies of it can be recognized.
    source_runs, source_text = set(), []
    for pin, paragraph, first in SOURCE:
        for number, data in sorted(rows.get(pin, ())):
            if number == paragraph:
                tokens = split_words(data, Counter())[first - 1:]
                source_text.append((pin, paragraph, first, ' '.join(tokens)))
                source_runs |= runs([p for t in tokens for p in pieces(t)], 4)
    source_pins = {pin for pin, _, _ in SOURCE}
    source_families = {r['family'] for r in records if r['pin'] in source_pins}

    hits, labels, lengths = [], [], {}
    panel_counts = defaultdict(Counter)
    kinds = defaultdict(Counter)
    shifted = [[0, set()] for _ in range(SHIFTS + 1)]
    for meta in records:
        paragraphs = sorted(rows.pop(meta['pin'], ()))
        if not paragraphs:
            counts['records_without_words'] += 1
            continue
        tokens, starts, numbers, ends = [], [], [], []
        for number, data in paragraphs:
            starts.append(len(tokens))
            numbers.append(number)
            tokens.extend(split_words(data, counts))
            ends.append(len(tokens))
        lengths[meta['pin']] = ends
        if str(meta.get('words', '')).strip() != str(len(tokens)):
            counts['records_where_words_column_differs'] += 1
        rec = analyse(tokens)
        rec.starts, rec.numbers, rec.breaks = starts, numbers, set(starts)
        panel, family = meta['panel'], meta['family']
        panel_counts[panel]['records'] += 1
        panel_counts[panel]['words'] += len(tokens)
        for t in rec.times:
            kinds[panel][t.kind] += 1
        base = {key: meta[key] for key in ('pin', 'family', 'panel', 'lang', 'split')}

        for t, code in rec.labels.items():
            paragraph, word = place(rec, t.start - 1)
            labels.append([base['pin'], family, panel, base['lang'], base['split'],
                           paragraph, word, code, t.code, t.kind,
                           int(code == 'sura'), int(family in source_families)])

        for h in find_hits(rec):
            h.update(base)
            lo, hi = h['lo'], h['hi']
            wide = rec.words[max(0, lo - 5):hi + 6]
            if family in source_families:
                h['status'] = 'source'
            elif len(runs(wide, 4) & source_runs) >= 3:
                h['status'] = 'copy'
            else:
                h['status'] = 'other_text'
            h['span'] = tuple(rec.words[max(0, lo - 2):hi + 3])
            h['text'] = excerpt(rec, lo, hi)
            h['a_at'], h['b_at'] = place(rec, h['a'].start), place(rec, h['b'].start)
            h['units_at'] = [place(rec, u.start) for u in h['pair'] or ()]
            marks = [(h['a'].start, 'T'), (h['b'].start, 'T')]
            marks += [(u.start, 'U') for u in h['pair'] or ()]
            h['arrangement'] = ''.join(mark for _, mark in sorted(marks))
            h['crosses'] = place(rec, lo)[0] != place(rec, hi)[0]
            h['id'] = len(hits) + 1
            hits.append(h)

        # Move all times of a long record together and count accidental pairs.
        n = len(rec.words)
        if n >= SHIFT_WORDS and family not in source_families:
            counts['records_in_shift_check'] += 1
            if len(rec.times) > 1 and len(rec.units) > 1:
                for k in range(SHIFTS + 1):
                    move = k * n // (SHIFTS + 1)
                    moved = []
                    for t in rec.times:
                        start = (t.start + move) % n
                        moved.append(Time(start, start + t.end - t.start,
                                          t.code, t.kind))
                    moved.sort()
                    for a, b in time_pairs(moved):
                        if numbered_pair(rec, a, b)[1] not in (None, 'ritual'):
                            shifted[k][0] += 1
                            shifted[k][1].add(family)
    counts['form_records_not_in_records_csv'] = len(rows)

    add_formulas(hits)
    elsewhere = [h for h in hits if h['status'] == 'other_text']
    core = [h for h in elsewhere
            if h['class'] in ('direct.order', 'direct.possible')
            and h['a'].kind in NAMED and h['b'].kind in NAMED
            and not h['conventional']]
    source_pairs = [h for h in hits if h['status'] == 'source'
                    and (h['a'].code, h['b'].code) == ('thu', 'tue')]
    if failed:
        status = 'self_check_failed'
    elif not source_pairs:
        status = 'not_calibrated'
    elif any(h['class'] in CANDIDATES for h in elsewhere):
        status = 'candidates_need_reading'
    else:
        status = 'no_candidate_under_these_rules'

    opened = [h for h in elsewhere if h['split'] != RESERVED]
    held = [h for h in elsewhere if h['split'] == RESERVED]
    cards, card_report = choose_cards(opened, list(SHOW))
    held_cards, held_report = choose_cards(
        held, [name for name in SHOW if name not in SAMPLED])

    public, private = os.path.join(out, 'public'), os.path.join(out, 'private')
    os.makedirs(public)
    os.makedirs(private)

    observed = shifted[0]
    summary = {
        'status': status,
        'self_check': {'examples': len(EXAMPLES), 'failed': failed},
        'calibration': {
            'source_passages_found': [[pin, p, w] for pin, p, w, _ in source_text],
            'thursday_then_tuesday': [
                {'id': h['id'], 'pin': h['pin'], 'class': h['class'],
                 'thursday': list(h['a_at']), 'tuesday': list(h['b_at'])}
                for h in source_pairs]},
        'main_count': tally(core),
        'other_texts': {name: tally([h for h in elsewhere if h['class'] == name])
                        for name in SHOW},
        'source_and_copies': {
            name: tally([h for h in hits if h['status'] == name])
            for name in ('source', 'copy')},
        'thursday_and_tuesday_in_other_texts': dict(sorted(Counter(
            '%s %s-%s' % (h['class'], h['a'].code, h['b'].code)
            for h in elsewhere
            if {h['a'].code, h['b'].code} == {'thu', 'tue'}).items())),
        'texts_named_by_a_time': dict(sorted(Counter(
            '%s %s %s' % (row[2], row[7], row[9])
            for row in labels if not row[11]).items())),
        'shift_check': {
            'records': counts['records_in_shift_check'],
            'observed_pairs': observed[0],
            'observed_families': len(observed[1]),
            'shifted_pairs': [x[0] for x in shifted[1:]],
            'shifted_families': [len(x[1]) for x in shifted[1:]],
            'shifts_with_at_least_as_many_pairs':
                sum(x[0] >= observed[0] for x in shifted[1:]),
            'shifts_with_at_least_as_many_families':
                sum(len(x[1]) >= len(observed[1]) for x in shifted[1:])},
        'cards': {'open': card_report, 'reserved_split': held_report},
        'coverage': {panel: dict(c, times=dict(sorted(kinds[panel].items())))
                     for panel, c in sorted(panel_counts.items())},
        'input_checks': dict(sorted(counts.items())),
        'settings': {
            'seed': SEED, 'max_gap': MAX_GAP, 'reach': REACH,
            'plain_reach': PLAIN_REACH, 'near': NEAR, 'date_near': DATE_NEAR,
            'label_gap': LABEL_GAP, 'link_near': LINK_NEAR,
            'shifts': SHIFTS, 'shift_words': SHIFT_WORDS,
            'reserved_split': RESERVED, 'source': [list(x) for x in SOURCE]},
        'sha256': {name: sha256_file(path) for name, path in inputs.items()
                   if os.path.isfile(path)},
    }
    summary['sha256']['times.py'] = sha256_file(os.path.abspath(__file__))
    if os.path.isfile(inputs['records.tsv']):
        summary['records_tsv'] = compare_lengths(inputs['records.tsv'], lengths)

    with open(os.path.join(public, 'summary.json'), 'w', encoding='utf-8',
              newline='\n') as handle:
        json.dump(summary, handle, indent=1, ensure_ascii=False)
        handle.write('\n')
    write_csv(os.path.join(public, 'pairs.csv'), HIT_HEADER, map(hit_row, hits))
    write_csv(os.path.join(public, 'labels.csv'),
              ['pin', 'family', 'panel', 'lang', 'split', 'paragraph', 'word',
               'text_type', 'time', 'kind', 'sura_title', 'source_family'], labels)

    write_cards(os.path.join(private, 'contexts.txt'), cards, '')
    write_cards(os.path.join(private, 'reserved.txt'), held_cards, 'R')
    with open(os.path.join(private, 'source.txt'), 'w', encoding='utf-8',
              newline='\n') as handle:
        handle.write(QUESTIONS)
        for number, (pin, p, w, text) in enumerate(source_text, 1):
            handle.write('\n[S%d] %s, paragraph %d, from word %d\n%s\n'
                         % (number, pin, p, w, text))
    key = []
    for prefix, group_list in (('', cards), ('R', held_cards)):
        for number, group in enumerate(group_list, 1):
            for position, h in enumerate(group):
                key.append(['%s%03d' % (prefix, number), int(position == 0)]
                           + hit_row(h))
    write_csv(os.path.join(private, 'key.csv'),
              ['card', 'text_shown'] + HIT_HEADER, key)
    write_csv(os.path.join(private, 'answers.csv'),
              ['card', 'text1', 'number1', 'time1', 'text2', 'number2', 'time2',
               'joining_words', 'verb', 'texts_or_occasions', 'levels',
               'quotation', 'note'],
              [['%03d' % n] + [''] * 12 for n in range(1, len(cards) + 1)])

    print('status:', status)
    print('main count:', json.dumps(summary['main_count']))
    print('cards: %d open, %d reserved' % (len(cards), len(held_cards)))


if __name__ == '__main__':
    main(sys.argv)

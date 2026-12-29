"""Shared loaders and spelling rules for comparing the Qayyum al-Asma with the Qur'an word by word.

The Qur'an file uses Uthmani spelling; the typed transcription of the commentary uses ordinary spelling.
Both are reduced to the same bare consonantal form so that spelling conventions do not count as changed words.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'forty-two-verses'))
import qa_parse

VOCATIVE = re.compile(r'(?<![ء-يٱ])يَـ?ٰٓ?(?=[ء-يٱ])')
LETTERS = re.compile(r'[ء-ي]+')
FOLD = str.maketrans({'ٱ': 'ا', 'ى': 'ي', 'ة': 'ه', 'ک': 'ك', 'ی': 'ي', 'ۀ': 'ه', 'ہ': 'ه', 'ھ': 'ه'})
DROP = {'ـ', 'ۥ', 'ۦ'}
WAW_FOR_ALIF = re.compile(r'(صل|زك|حي|نج|غد|مشك|من)وه$')
MEDIAL_MAQSURA = re.compile(r'\u0649\u0670(?=[\u0621-\u064a\u0671])')
FINAL_WAW_HAMZA = re.compile(r'\u0624[\u064b-\u0652]*\u0627\u0652?(?![\u0621-\u064a\u0671\u064b-\u0652])')
RASM = str.maketrans('تثنيخجذزشضظغقة', 'بببيححدرسصطعفه')
ONE_LAM = re.compile(r'^(ا|[وفبكل]+)لل(يل|يله|يلي|تي|ذن|ذين)$')


def bare(raw):
    """Strip vowel signs and fold letter variants; returns a string of letters and spaces."""
    s = unicodedata.normalize('NFKD', raw)
    s = ''.join(c for c in s if not unicodedata.category(c).startswith('M') and c not in DROP)
    return s.translate(FOLD)


def reduce(token, quranic=False):
    """Bare consonantal form of one word: no hamza sign, no alif after the first letter."""
    t = token.replace('ء', '')
    if not t:
        return ''
    t = (t[0] + t[1:].replace('ا', '')).replace('يي', 'ي')
    if quranic:
        t = WAW_FOR_ALIF.sub(lambda m: m.group(1) + 'ه', t)
        if t.endswith('ربو'):
            t = t[:-1]
        if t == 'ر':
            t = 'ري'
    return ONE_LAM.sub(r'\1ل\2', t)


def key(token):
    """Matching form: one leading conjunction (wa- or fa-) is ignored."""
    return token[1:] if len(token) > 2 and token[0] in 'وف' else token


def undotted(token):
    """The word as it would look without dots: letters that differ only by dots are merged."""
    return key(token).translate(RASM).replace('ي', 'ب')


def spelling_only(a, b):
    """True when two words differ only by dots, by the letter ya, by open or tied final ta, or by one added final letter."""
    a, b = key(a), key(b)
    if undotted(a) == undotted(b) or a.replace('ي', '') == b.replace('ي', ''):
        return True
    if a[:-1] == b[:-1] and {a[-1], b[-1]} == {'ت', 'ه'}:
        return True
    short, long_ = sorted((a, b), key=len)
    return len(long_) - len(short) == 1 and long_.startswith(short)


def words(raw, quranic=False):
    """Return (reduced word, original spelling) pairs."""
    if quranic:
        raw = FINAL_WAW_HAMZA.sub('', MEDIAL_MAQSURA.sub('ا', VOCATIVE.sub('يا ', raw)))
    out, pending = [], None
    for piece in raw.split():
        for m in LETTERS.finditer(bare(piece)):
            t = m.group()
            if not quranic and t in ('و', 'ف') and pending is None:
                pending = t
                continue
            if pending:
                t, pending = pending + t, None
            r = reduce(t, quranic)
            if r:
                out.append((r, piece))
    return out


def quran(path):
    """All Qur'an words in order: parallel lists of reduced words, (sura, verse) and original spellings."""
    toks, refs, raws = [], [], []
    data = json.loads(open(path, encoding='utf-8').read())
    count = 0
    for sura in data:
        for verse in sura['verses']:
            count += 1
            for r, raw in words(verse['text'], quranic=True):
                toks.append(r); refs.append((sura['id'], verse['id'])); raws.append(raw)
    assert count == 6236
    return toks, refs, raws


def commentary(path):
    """Chapters of the typed transcription: for each, reduced words, original spellings and the typed verse number of each word."""
    qa_parse.SRC = Path(path)
    chapters = []
    for ch in qa_parse.load():
        toks, raws, verse = [], [], []
        segs, _ = qa_parse.segments(ch)
        v = 0
        for seg in segs:
            if not seg['text']:
                continue
            v += 1
            for r, raw in words(seg['text']):
                toks.append(r); raws.append(raw); verse.append(v)
        chapters.append(dict(n=ch['n'], toks=toks, raws=raws, verse=verse))
    return chapters


if __name__ == '__main__':
    qt, qr, qraw = quran(sys.argv[2])
    chs = commentary(sys.argv[1])
    print('quran words', len(qt), 'distinct', len(set(qt)))
    print('commentary words', sum(len(c['toks']) for c in chs), 'chapters', len(chs))
    vocab = set(qt)
    allb = [t for c in chs for t in c['toks']]
    print('share of commentary words whose form occurs in the Qur\'an: %.3f' % (sum(1 for t in allb if key(t) in {key(x) for x in vocab}) / len(allb)))
    i = qr.index((2, 255))
    print(' '.join(qt[i:i + 14]))
    c = chs[2]
    print(' '.join(c['toks'][:40]))

#!/usr/bin/env python3
"""Parallel texts and changes of addressee.  Usage: python3 -B parallels.py RAW OUT

Offline, standard library, Python 3.9.  The method and its limits are in twins.md.
Catalogue titles, manuscripts and publications are never read by this program.
OUT receives counts, catalogue metadata and coordinates, never source wording.
"""
import csv
import hashlib
import html
import json
import math
import random
import re
import sys
import time
import unicodedata
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

# ---- Frozen settings (chosen before any result; see twins.md) ----
K = 5               # words in a seed
MAXDF = 8           # a seed is rare if at most this many families contain it
MINSEED = 12        # rare seeds two records must share before they are aligned
SITE = 12           # longest local change, in words on either side
FILL_GAP = 120      # gaps up to this size are searched for common wording
FILL = 3            # shortest run accepted inside such a gap
MINWORDS = 50       # shortest eligible text and shortest extended match
COVER = 0.5         # share of a text that must be matched
CTX = 3             # words after a call that count as the person called
DRAWS = 1999        # matched draws for the two named recipients
SHUFFLES = 499      # shuffles of recipient labels
PLANTS = 40         # source texts for planted twins
LEVELS = (0.05, 0.15, 0.30, 0.45)   # planted edit rates
CHUNK = 12          # words per piece in the reordered control
SEED = 1
LETTER = 'BH00383'  # the letter that mentions the two epistles; never a candidate
PAIR_PANELS = ('BH', 'BB')

POSBITS = 24
POSMASK = (1 << POSBITS) - 1
KEYMASK = (1 << 40) - 1
NBUCKET = 32
SKETCHBITS = 24
SEEDCAP = 12000000

RANK = {'weak': 0, 'passage': 1, 'contained': 2, 'whole': 3}

# ---- Word lists for address (folded by the same function as the texts) ----
CALLS = 'يا اي ايها ايتها ياايها يايها'.split()
NAMES = ('محمد علي حسين حسن احمد ابراهيم اسمعيل اسماعيل موسي عيسي يوسف يعقوب '
         'جعفر باقر تقي نقي رضا صادق كاظم مهدي هادي رحيم كريم جواد اكبر اصغر '
         'نبيل عبدالله فاطمه زينب مريم خديجه رقيه سكينه').split()
INDEPENDENT = {'انت': 's', 'تو': 's', 'ترا': 's', 'انتما': 'd',
               'انتم': 'p', 'شما': 'p', 'شمارا': 'p'}
NOT_SUFFIX = ('ذلك كذلك تلك ملك الملك مالك المالك ممالك هنالك اولئك فلك الفلك '
              'افلاك الافلاك املاك هلاك ادراك مشرك المشرك مبارك المبارك تبارك '
              'يك اينك نزديك پاك خاك حكم الحكم بحكم يحكم تحكم محكم المحكم').split()

# ---- Word lists for catalogue recipients (Latin script, folded) ----
TITLES = set('''aqa mirza haji hajji siyyid sayyid mulla shaykh khan ustad karbilai
mashhadi jinab janab bibi khanum i y the of in from to at a an ibn bin al ul son
daughter wife widow brother sister mother father family others other known as
surnamed unknown unidentified one some several his her and'''.split())
COMMON = set('''muhammad ali husayn hasan ahmad mahdi mihdi rida jafar baqir taqi naqi
ibrahim ismail yusuf musa isa abdul abdu abdullah karim rahim qasim kazim sadiq hadi
javad akbar asghar fatimih zaynab maryam sakinih friends believers'''.split())

A_STRICT = re.compile(r'\bnabil (?:i )?akbar\b|\bmuhammad i qainiy?\b'
                      r'|\bfadil (?:i )?qainiy?\b'
                      r'|^(?:(?:aqa|mulla|mirza|haji|jinab i) )*qainiy?$')
A_WIDE = re.compile(r'\bnabil\b|\bqain(?:iy?)?\b')
B_NAME = re.compile(r'\bmuhammad (?:qabl (?:i )?)?aliy?\b')

T0 = time.time()


def say(text):
    print('[%6.1fs] %s' % (time.time() - T0, text), file=sys.stderr, flush=True)


# ---- Spelling ----
AR_MAP = str.maketrans({'ى': 'ي', 'ی': 'ي', 'ک': 'ك', 'ہ': 'ه', 'ە': 'ه', 'ھ': 'ه',
                        'ة': 'ه', 'ٱ': 'ا', 'ء': None, 'ـ': None})


def fold_ar(word):
    """Drop marks, hamza, tatweel and joiners; unify alif, ya, kaf and ha."""
    out = unicodedata.normalize('NFKD', word)
    out = ''.join(c for c in out if unicodedata.category(c) not in ('Mn', 'Cf'))
    return out.translate(AR_MAP)


def fold_latin(text):
    out = unicodedata.normalize('NFKD', text)
    out = ''.join(c for c in out if unicodedata.category(c) != 'Mn').lower()
    out = re.sub("[‘’ʻʼʾʿ'`´]", '', out)
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', out).split())


def clean(field):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', '', field or '')).split())


INDEP = {fold_ar(k): v for k, v in INDEPENDENT.items()}
NOSUF = {fold_ar(w) for w in NOT_SUFFIX}


def second_person(word):
    """(stem, class) for a second-person form, otherwise None."""
    if word in INDEP:
        return ('', INDEP[word])
    if word in NOSUF:
        return None
    for suffix in ('كما', 'كم', 'ك'):
        if word.endswith(suffix) and len(word) > len(suffix):
            return (word[:-len(suffix)], suffix)
    return None


# ---- Recipients ----
def label_parts(text):
    parts = []
    for part in re.split(r'[;,/&()]|\s+and\s+', text):
        words = []
        for w in fold_latin(part).split():
            if len(w) > 3:
                w = re.sub(r'(?<=[aiu])y$', '', w)   # 'Aliy-i- and Riday-i- forms
            if w not in TITLES:
                words.append(w)
        if words:
            parts.append(tuple(words))
    return tuple(sorted(set(parts)))


REL_CACHE = {}


def relation(la, lb):
    """same, different, weak (only a common name shared), unclear or unknown."""
    if not la or not lb:
        return 'unknown'
    key = (la, lb) if la <= lb else (lb, la)
    got = REL_CACHE.get(key)
    if got is None:
        kinds = set()
        for p in la:
            for q in lb:
                if p == q:
                    kinds.add('same')
                    continue
                sp, sq = set(p), set(q)
                shared = sp & sq
                if not shared:
                    kinds.add('different')
                elif shared <= COMMON and sp - shared and sq - shared:
                    kinds.add('weak')
                else:
                    kinds.add('unclear')
        got = next(k for k in ('same', 'unclear', 'weak', 'different') if k in kinds)
        if len(REL_CACHE) > 400000:
            REL_CACHE.clear()
        REL_CACHE[key] = got
    return got


def is_diff(rel):
    return rel in ('different', 'weak')


# ---- Loading ----
class Data:
    pass


def load(raw):
    d = Data()
    vocab, cls = {}, {}
    with open(raw / 'forms-index.tsv', encoding='utf-8-sig') as f:
        for line in f:
            p = line.rstrip('\n').split('\t')
            if len(p) < 3:
                if line.strip():
                    raise SystemExit('forms-index.tsv: expected three fields: %r' % line[:60])
                continue
            word = fold_ar(p[2]) or '\0' + p[2]
            cls[int(p[0])] = vocab.setdefault(word, len(vocab))
    d.newname = len(vocab)                      # class used only in planted texts
    d.flag = array('B', bytes(len(vocab) + 1))  # 1 call, 2 name, 4 second person
    d.second = {}
    for w in CALLS:
        c = vocab.get(fold_ar(w))
        if c is not None:
            d.flag[c] |= 1
    for w in NAMES:
        c = vocab.get(fold_ar(w))
        if c is not None:
            d.flag[c] |= 2
    for w, c in vocab.items():
        s = second_person(w)
        if s:
            d.second[c] = s
            d.flag[c] |= 4
    d.vocab_size = len(vocab)
    del vocab

    panel = {}
    with open(raw / 'records.csv', encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            panel[row['pin'].strip()] = row['panel'].strip()

    d.tok = array('I')
    d.pin, d.fam, d.panel, d.lang, d.split = [], [], [], [], []
    d.start, d.end, d.ends = [], [], []
    d.famname, famid, seen = [], {}, set()
    d.duplicate_pins = 0
    with open(raw / 'records.tsv', encoding='utf-8-sig') as f:
        for line in f:
            p = line.split()
            if not p:
                continue
            pin, family, lang, split, n = p[0], p[1], p[2], int(p[3]), int(p[4])
            ends = array('I', map(int, p[5:5 + n]))
            total, ids = int(p[5 + n]), p[6 + n:]
            if len(ids) != total or (n and ends[-1] != total):
                raise SystemExit('records.tsv: token counts disagree for ' + pin)
            if pin in seen:
                d.duplicate_pins += 1
                continue
            seen.add(pin)
            if family not in famid:
                famid[family] = len(d.famname)
                d.famname.append(family)
            d.pin.append(pin)
            d.fam.append(famid[family])
            d.panel.append(panel.get(pin, pin[:2]))
            d.lang.append(lang)
            d.split.append(split)
            d.start.append(len(d.tok))
            try:
                d.tok.extend(map(cls.__getitem__, map(int, ids)))
            except KeyError as e:
                raise SystemExit('records.tsv: id %s of %s is not in forms-index.tsv' % (e, pin))
            d.end.append(len(d.tok))
            d.ends.append(ends)
    d.nreal = len(d.pin)
    d.real_tokens = len(d.tok)
    d.famid = famid
    if not d.nreal:
        raise SystemExit('records.tsv: no records')
    return d


def load_catalog(raw):
    csv.field_size_limit(10 ** 8)
    out = {}
    with open(raw / 'catalog.csv', encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            pin = (row['PIN'] or '').strip()
            if pin:
                out[pin] = (clean(row['Recipient']), clean(row['Date']))
    return out


# ---- Planted controls, appended after the real records ----
def add_plants(d):
    rng = random.Random(SEED)
    pool, used = [], set()
    for r in range(d.nreal):
        if d.panel[r] == 'BH' and 150 <= d.end[r] - d.start[r] <= 1500:
            pool.append((hashlib.sha256(('twins|' + d.pin[r]).encode()).hexdigest(), r))
    sources = []
    for _, r in sorted(pool):
        if d.fam[r] not in used:
            used.add(d.fam[r])
            sources.append(r)
        if len(sources) == PLANTS:
            break
    d.src, d.level, d.calls_changed = {}, {}, {}
    for level in LEVELS + ('reordered',):
        for r in sources:
            text = list(d.tok[d.start[r]:d.end[r]])
            changed, out = 0, []
            if level == 'reordered':
                pieces = [text[i:i + CHUNK] for i in range(0, len(text), CHUNK)]
                rng.shuffle(pieces)
                out = [t for piece in pieces for t in piece]
            else:
                for i, t in enumerate(text):
                    if i and d.flag[text[i - 1]] & 1:
                        out.append(d.newname)
                        changed += 1
                    elif rng.random() < level:
                        kind = rng.randrange(3)
                        if kind == 0:
                            out.append(rng.choice(text))
                        elif kind == 1:
                            out.extend((rng.choice(text), t))
                    else:
                        out.append(t)
            q = len(d.pin)
            d.pin.append('planted')
            d.fam.append(-1)
            d.panel.append('PL')
            d.start.append(len(d.tok))
            d.tok.extend(out)
            d.end.append(len(d.tok))
            d.src[q], d.level[q], d.calls_changed[q] = r, level, changed
    if len(d.tok) > POSMASK:
        raise SystemExit('Too many tokens for %d position bits' % POSBITS)


# ---- Rare seeds ----
def slot(a, b, n):
    return (((a * n + b) * 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF) >> (64 - SKETCHBITS)


def find_seeds(d):
    """Return {(record, record): seeds} and {planted record: seeds}."""
    nrec, nreal = len(d.pin), d.nreal
    buckets = [array('Q') for _ in range(NBUCKET)]
    add = [b.append for b in buckets]
    for r in range(nrec):
        t = d.tok[d.start[r]:d.end[r]]
        p = d.start[r]
        for g in zip(*(t[i:] for i in range(K))):
            h = hash(g)                          # integers only, so not randomized
            add[h & (NBUCKET - 1)]((((h >> 5) & KEYMASK) << POSBITS) | p)
            p += 1
    say('hashed %d word positions' % len(d.tok))

    starts, fam, panel, src = d.start, d.fam, d.panel, d.src
    pairable = [panel[r] in PAIR_PANELS for r in range(nrec)]
    sketch = array('H', bytes(2 << SKETCHBITS))
    kept_pos, kept_rec = array('I'), array('I')
    kept_len, kept_df = array('I'), array('B')
    plant_seeds = defaultdict(lambda: array('Q'))

    def group(chunk):
        seen = {}
        for item in chunk:
            p = item & POSMASK
            r = bisect_right(starts, p) - 1
            seen[r] = -1 if r in seen else p     # -1: repeated within the record
        df = len({fam[r] for r in seen if r < nreal})
        if not df or df > MAXDF:
            return
        if df < MAXDF:
            for r, p in seen.items():
                if r >= nreal and p >= 0:
                    q = seen.get(src[r], -1)
                    if q >= 0:
                        plant_seeds[r].append(q << 32 | p << 8 | (df + 1))
        if df < 2:
            return
        single = [(r, p) for r, p in seen.items() if r < nreal and p >= 0 and pairable[r]]
        useful = False
        for i, (ra, _) in enumerate(single):
            for rb, _ in single[i + 1:]:
                if fam[ra] != fam[rb] and panel[ra] == panel[rb]:
                    s = slot(ra, rb, nrec)
                    if sketch[s] < 65535:
                        sketch[s] += 1
                    useful = True
        if useful:
            kept_len.append(len(single))
            kept_df.append(df)
            for r, p in single:
                kept_rec.append(r)
                kept_pos.append(p)

    for b in range(NBUCKET):
        items = sorted(buckets[b])
        buckets[b] = None
        add[b] = None
        i, n = 0, len(items)
        while i < n - 1:
            key = items[i] >> POSBITS
            if items[i + 1] >> POSBITS != key:
                i += 1
                continue
            j = i + 2
            while j < n and items[j] >> POSBITS == key:
                j += 1
            group(items[i:j])
            i = j
    say('%d rare groups shared between families' % len(kept_len))

    # The sketch can only overcount, so no pair with MINSEED seeds is lost here.
    seeds, total, at = {}, 0, 0
    for length, df in zip(kept_len, kept_df):
        for i in range(at, at + length):
            ra, pa = kept_rec[i], kept_pos[i]
            for j in range(i + 1, at + length):
                rb = kept_rec[j]
                if (fam[ra] != fam[rb] and panel[ra] == panel[rb]
                        and sketch[slot(ra, rb, nrec)] >= MINSEED):
                    got = seeds.get((ra, rb))
                    if got is None:
                        got = seeds[(ra, rb)] = array('Q')
                    got.append(pa << 32 | kept_pos[j] << 8 | df)
                    total += 1
        at += length
        if total > SEEDCAP:
            raise SystemExit('Seed cap reached; nothing was truncated. Raise SEEDCAP or MINSEED.')
    seeds = {k: v for k, v in seeds.items() if len(v) >= MINSEED}
    say('%d record pairs to align' % len(seeds))
    return seeds, plant_seeds


# ---- Alignment ----
def chain(blocks, sign):
    """Heaviest run of blocks in common order (sign 1) or in reverse order (-1)."""
    ys = sorted({sign * b[1] for b in blocks})
    rank = {y: i + 1 for i, y in enumerate(ys)}
    size = len(ys)
    score, who = [0] * (size + 1), [-1] * (size + 1)
    prev, best, last = [-1] * len(blocks), 0, -1
    for i in sorted(range(len(blocks)), key=lambda i: (blocks[i][0], -sign * blocks[i][1])):
        q = rank[sign * blocks[i][1]]
        k, s, w = q - 1, 0, -1
        while k:
            if score[k] > s:
                s, w = score[k], who[k]
            k &= k - 1
        s += blocks[i][2]
        prev[i] = w
        if s > best:
            best, last = s, i
        while q <= size:
            if s > score[q]:
                score[q], who[q] = s, i
            q += q & -q
    out = []
    while last >= 0:
        out.append(blocks[last])
        last = prev[last]
    return best, out[::-1]


def fill(tok, blocks, sa, ea, sb, eb):
    """Trim overlaps, then look for shorter common runs inside modest gaps."""
    out, x0, y0 = [], sa, sb
    for x, y, n in blocks + [(ea, eb, 0)]:
        t = max(0, x0 - x, y0 - y)
        if n and t >= n:
            continue
        x, y, n = x + t, y + t, n - t if n else 0
        if 0 < x - x0 <= FILL_GAP and 0 < y - y0 <= FILL_GAP:
            sm = SequenceMatcher(None, list(tok[x0:x]), list(tok[y0:y]), False)
            for i, j, m in sm.get_matching_blocks():
                if m >= FILL:
                    out.append((x0 + i, y0 + j, m))
        if n:
            out.append((x, y, n))
        x0, y0 = x + n, y + n
    return out


class Row:
    __slots__ = ('ra', 'rb', 'seeds', 'meddf', 'M', 'cs', 'cl', 'stretch', 'nsites',
                 'longgaps', 'fwd', 'rev', 'call', 'pron', 'name', 'added', 'ag', 'gt',
                 'ab', 'bt', 'cls', 'blocks', 'sites')

    def address(self):
        return bool(self.call or self.pron or self.name)


def called(d, lo, hi, first, last):
    """Up to CTX words after the first call in or just before a change."""
    for i in range(max(first, lo - CTX), hi):
        if d.flag[d.tok[i]] & 1:
            return tuple(d.tok[i + 1:min(last, i + 1 + CTX)])
    return None


def code_site(d, site, ra, rb):
    x0, x1, y0, y1 = site
    ca = called(d, x0, x1, d.start[ra], d.end[ra])
    cb = called(d, y0, y1, d.start[rb], d.end[rb])
    wa, wb = set(d.tok[x0:x1]), set(d.tok[y0:y1])
    pron = False
    for s in (d.second[t] for t in wa if t in d.second):
        for u in (d.second[t] for t in wb if t in d.second):
            if s[0] == u[0] and s[1] != u[1]:
                pron = True
    na = {t for t in wa if d.flag[t] & 2}
    nb = {t for t in wb if d.flag[t] & 2}
    codes = []
    if ca is not None and cb is not None and ca != cb:
        codes.append('call')
    if (ca is None) != (cb is None):
        codes.append('call_added')
    if pron:
        codes.append('pronoun')
    if na and nb and na != nb:
        codes.append('name')
    return codes


def address_words(d, lo, hi, first):
    """Words that belong to an address, by one rule for changed and unchanged text."""
    n = 0
    for p in range(lo, hi):
        if d.flag[d.tok[p]] or any(d.flag[d.tok[q]] & 1 for q in range(max(first, p - CTX), p)):
            n += 1
    return n


def analyze(d, ra, rb, seeds, keep_all):
    tok = d.tok
    sa, ea, sb, eb = d.start[ra], d.end[ra], d.start[rb], d.end[rb]
    pts, dfs = [], []
    for s in seeds:
        pa, pb = s >> 32, (s >> 8) & POSMASK
        pts.append((pb - pa, pa))
        dfs.append(s & 255)
    pts.sort()
    blocks, diag, stop = [], None, -1
    for g, pa in pts:
        if g == diag and pa < stop:
            continue
        if tok[pa:pa + K] != tok[pa + g:pa + g + K]:
            continue                              # hash collision
        x, e = pa, pa + K
        while x > sa and x + g > sb and tok[x - 1] == tok[x + g - 1]:
            x -= 1
        while e < ea and e + g < eb and tok[e] == tok[e + g]:
            e += 1
        blocks.append((x, x + g, e - x))
        diag, stop = g, e
    if not blocks:
        return None
    r = Row()
    r.ra, r.rb, r.seeds = ra, rb, len(seeds)
    r.meddf = sorted(dfs)[len(dfs) // 2]
    r.fwd, forward = chain(blocks, 1)
    r.rev = chain(blocks, -1)[0]
    final = fill(tok, forward, sa, ea, sb, eb)
    r.M = sum(b[2] for b in final)
    r.cs = r.M / min(ea - sa, eb - sb)
    r.cl = r.M / max(ea - sa, eb - sb)
    sites, r.longgaps, run, r.stretch = [], 0, 0, 0
    x0, y0 = sa, sb
    for x, y, n in final + [(ea, eb, 0)]:
        if x > x0 or y > y0:
            if x - x0 <= SITE and y - y0 <= SITE:
                sites.append((x0, x, y0, y))
            else:
                r.longgaps += 1
                run = 0
        run += n
        r.stretch = max(r.stretch, run)
        x0, y0 = x + n, y + n
    r.nsites = len(sites)
    if r.M >= MINWORDS and r.cl >= COVER:
        r.cls = 'whole'
    elif r.M >= MINWORDS and r.cs >= COVER:
        r.cls = 'contained'
    elif r.stretch >= MINWORDS:
        r.cls = 'passage'
    else:
        r.cls = 'weak'
    r.call = r.pron = r.name = r.added = r.ag = r.gt = r.ab = r.bt = 0
    r.blocks = r.sites = None
    if r.cls == 'weak':
        return r
    coded = []
    for site in sites:
        codes = code_site(d, site, ra, rb)
        r.call += 'call' in codes
        r.added += 'call_added' in codes
        r.pron += 'pronoun' in codes
        r.name += 'name' in codes
        r.ag += address_words(d, site[0], site[1], sa) + address_words(d, site[2], site[3], sb)
        r.gt += site[1] - site[0] + site[3] - site[2]
        coded.append((site, codes))
    for x, _, n in final:
        r.ab += address_words(d, x, x + n, sa)
        r.bt += n
    if r.cls == 'whole' or keep_all:
        r.blocks, r.sites = final, coded
    return r


# ---- Small exact statistics ----
def fisher(a, b, c, e):
    n, row, col = a + b + c + e, a + b, a + c
    if not n:
        return None

    def ways(x):
        return math.comb(row, x) * math.comb(n - row, col - x)

    here = ways(a)
    total = sum(w for w in (ways(x) for x in range(max(0, col - (n - row)), min(row, col) + 1))
                if w <= here)
    return total / math.comb(n, col)


def sign_test(up, down):
    n = up + down
    if not n:
        return None
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(up, down) + 1)) / 2 ** n)


def share(a, b):
    return round(a / b, 6) if b else None


def rounded(x):
    return None if x is None else float('%.4g' % x)


# ---- Written forms and coordinates ----
class Written:
    """Checks reported records against forms.tsv and supplies paragraph numbers."""

    def __init__(self, raw, d, need):
        self.d = d
        want = {d.pin[r]: r for r in need}
        rows = {r: [] for r in need}
        self.hash = {r: array('q') for r in need}
        with open(raw / 'forms.tsv', encoding='utf-8-sig') as f:
            for line in f:
                pin, _, rest = line.partition('\t')
                r = want.get(pin)
                if r is None:
                    continue
                p = rest.rstrip('\n').split('\t')
                words = [w for w in p[1:] if w]
                if words:
                    rows[r].append((int(p[0]), len(words)))
                    self.hash[r].extend(map(hash, words))   # used for equality only
        self.number, self.ok = {}, {}
        for r in need:
            last, index, sizes = 0, [], []
            for i, e in enumerate(d.ends[r]):
                if e > last:
                    index.append(i)
                    sizes.append(e - last)
                last = e
            self.ok[r] = sizes == [n for _, n in rows[r]]
            self.number[r] = dict(zip(index, (k for k, _ in rows[r]))) if self.ok[r] else {}

    def coord(self, r, pos):
        ends = self.d.ends[r]
        off, extra = pos - self.d.start[r], 0
        if ends and off >= ends[-1]:             # change at the very end of a text
            off, extra = ends[-1] - 1, 1
        i = bisect_right(ends, off)
        before = ends[i - 1] if i else 0
        return self.number[r].get(i, i + 1), off - before + 1 + extra

    def same(self, row):
        if not (self.ok[row.ra] and self.ok[row.rb]):
            return None
        ha, hb = self.hash[row.ra], self.hash[row.rb]
        sa, sb = self.d.start[row.ra], self.d.start[row.rb]
        n = sum(ha[x - sa + i] == hb[y - sb + i] for x, y, m in row.blocks for i in range(m))
        return share(n, row.M)


# ---- Output helpers ----
def table(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def product_bin(n):
    for top, name in ((1, '1'), (9, '2-9'), (99, '10-99'), (999, '100-999')):
        if n <= top:
            return name
    return '1000+'


# ---- Main ----
def main():
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python3 -B parallels.py RAW OUT')
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    d = load(raw)
    catalog = load_catalog(raw)
    say('%d records, %d tokens, %d catalogue rows' % (d.nreal, d.real_tokens, len(catalog)))

    # One entry per family.
    nfam = len(d.famname)
    words, lang, split, fpanel = [0] * nfam, [''] * nfam, [None] * nfam, [''] * nfam
    label = [''] * nfam
    for r in range(d.nreal):
        f, n = d.fam[r], d.end[r] - d.start[r]
        if split[f] is None:
            split[f], fpanel[f] = d.split[r], d.panel[r]
        if n > words[f] or not lang[f]:
            words[f], lang[f] = max(n, words[f]), d.lang[r]
        if not label[f]:
            for pin in (d.famname[f], d.pin[r]):
                if catalog.get(pin, ('',))[0]:
                    label[f] = catalog[pin][0]
                    break
    parts = [label_parts(x) for x in label]
    eligible = [f for f in range(nfam) if fpanel[f] == 'BH' and words[f] >= MINWORDS]
    known = [f for f in eligible if parts[f]]
    knownset = set(known)

    # The two named recipients, from the catalogue's Recipient field alone.
    pin_fam = dict(d.famid)
    for r in range(d.nreal):
        pin_fam.setdefault(d.pin[r], d.fam[r])
    eligible_set = set(eligible)
    lists = {'A_strict': [], 'A_wide': [], 'B': []}
    for pin in sorted(catalog):
        if not pin.startswith('BH') or pin == LETTER or pin_fam.get(pin) == d.famid.get(LETTER, -2):
            continue
        name = fold_latin(catalog[pin][0])
        for key, rule in (('A_strict', A_STRICT), ('A_wide', A_WIDE), ('B', B_NAME)):
            if rule.search(name):
                lists[key].append(pin)
    with_text = {k: sorted({pin_fam[p] for p in v if pin_fam.get(p) in eligible_set})
                 for k, v in lists.items()}
    side_a, side_b = set(with_text['A_wide']) | set(with_text['A_strict']), set(with_text['B'])

    def is_target(fa, fb):
        return (fa in side_a and fb in side_b) or (fb in side_a and fa in side_b)

    add_plants(d)
    seeds, plant_seeds = find_seeds(d)

    # Best record pair for each pair of families.
    best = {}
    for ra, rb in sorted(seeds):
        fa, fb = d.fam[ra], d.fam[rb]
        row = analyze(d, ra, rb, seeds.pop((ra, rb)), is_target(fa, fb))
        if row is None:
            continue
        key = (min(fa, fb), max(fa, fb))
        old = best.get(key)
        if old is None or (RANK[row.cls], row.M) > (RANK[old.cls], old.M):
            best[key] = row
    say('%d family pairs aligned' % len(best))

    rel = {k: relation(parts[k[0]], parts[k[1]]) for k, r in best.items() if r.cls != 'weak'}
    bh = {k: r for k, r in best.items() if fpanel[k[0]] == 'BH'}
    whole = {k: r for k, r in bh.items() if r.cls == 'whole'}

    # ---- How often, in general ----
    counts = Counter()
    for k, r in best.items():
        if r.cls != 'weak':
            counts[(fpanel[k[0]], r.cls, rel[k], 'address_change' if r.address() else 'none')] += 1

    def family_rate(test):
        hit = {f for k, r in whole.items() if is_diff(rel[k]) and test(r) for f in k}
        hit &= knownset
        by_split = []
        for s in range(5):
            base = [f for f in known if split[f] == s]
            by_split.append(share(sum(f in hit for f in base), len(base)))
        return {'families': len(hit), 'eligible': len(known),
                'rate': share(len(hit), len(known)), 'rate_by_split': by_split}

    same_label = Counter(parts[f] for f in known)
    pairs_known = math.comb(len(known), 2)
    pairs_not_identical = pairs_known - sum(math.comb(n, 2) for n in same_label.values())
    n_diff = sum(is_diff(rel[k]) for k in whole)
    n_diff_change = sum(is_diff(rel[k]) and r.address() for k, r in whole.items())

    # Connected groups of whole parallels; the first pair by catalogue number stands for each.
    parent = {}

    def root(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in whole:
        parent[root(a)] = root(b)

    def names(k):
        return tuple(sorted((d.famname[k[0]], d.famname[k[1]])))

    reps = {}
    for k in sorted(whole, key=names):
        reps.setdefault(root(k[0]), k)
    groups = Counter(root(f) for f in list(parent))

    # ---- Does the wording change where a person is addressed? ----
    def two_by_two(keys):
        t = Counter()
        for k in keys:
            if is_diff(rel[k]) or rel[k] == 'same':
                t[(is_diff(rel[k]), whole[k].address())] += 1
        a, b, c, e = t[(True, True)], t[(True, False)], t[(False, True)], t[(False, False)]
        return {'different_changed': a, 'different_unchanged': b,
                'same_changed': c, 'same_unchanged': e, 'fisher_two_sided': rounded(fisher(a, b, c, e))}

    def placement(keys):
        ag = gt = ab = bt = up = down = tie = 0
        for k in keys:
            r = whole[k]
            ag, gt, ab, bt = ag + r.ag, gt + r.gt, ab + r.ab, bt + r.bt
            if r.gt and r.bt:
                x, y = r.ag * r.bt, r.ab * r.gt
                up, down, tie = up + (x > y), down + (x < y), tie + (x == y)
        return {'address_share_in_changes': share(ag, gt), 'words_in_changes': gt,
                'address_share_in_unchanged': share(ab, bt), 'words_unchanged': bt,
                'pairs_higher_in_changes': up, 'pairs_lower': down, 'ties': tie,
                'sign_test_two_sided': rounded(sign_test(up, down))}

    rep_keys = list(reps.values())
    diff_keys = [k for k in rep_keys if is_diff(rel[k])]
    same_keys = [k for k in rep_keys if rel[k] == 'same']

    # ---- Recipient labels shuffled within language and length ----
    def stratum(f):
        return (lang[f], int(math.log2(max(1, words[f]))))

    strata = defaultdict(list)
    for f in known:
        strata[stratum(f)].append(f)
    labelled = [k for k in whole if k[0] in knownset and k[1] in knownset]
    observed_same = sum(rel[k] == 'same' for k in labelled)
    rng = random.Random(SEED + 1)
    shuffled = []
    for _ in range(SHUFFLES if labelled else 0):
        given = {}
        for s in sorted(strata):
            pool = [parts[f] for f in strata[s]]
            rng.shuffle(pool)
            given.update(zip(strata[s], pool))
        shuffled.append(sum(relation(given[a], given[b]) == 'same' for a, b in labelled))

    # ---- Real pairs of recipients, by the number of chances they have ----
    sizes = Counter(same_label.values())
    chance, hit_groups = Counter(), set()
    for s in sizes:
        for t in sizes:
            if s < t:
                chance[product_bin(s * t)] += sizes[s] * sizes[t]
            elif s == t:
                chance[product_bin(s * t)] += math.comb(sizes[s], 2)
    for k in labelled:
        if is_diff(rel[k]):
            hit_groups.add(tuple(sorted((parts[k[0]], parts[k[1]]))))
    hits = Counter(product_bin(same_label[a] * same_label[b]) for a, b in hit_groups)

    # ---- The two named recipients ----
    adjacent = defaultdict(dict)
    for (a, b), r in bh.items():
        adjacent[a][b] = adjacent[b][a] = r

    def score(xs, ys):
        found = {}
        for a in xs:
            for b, r in adjacent.get(a, {}).items():
                if b in ys and a != b:
                    found[(min(a, b), max(a, b))] = r
        rows = found.values()
        return (sum(r.cls == 'whole' for r in rows), sum(r.cls != 'weak' for r in rows),
                max((r.M for r in rows), default=0), found)

    excluded = side_a | side_b | {d.famid.get(LETTER, -1)}
    pools = {s: [f for f in v if f not in excluded] for s, v in strata.items()}

    def named(key_a, salt):
        xs, ys = with_text[key_a], with_text['B']
        w, anyhit, top, found = score(xs, set(ys))
        res = {'catalogued_A': len(lists[key_a]), 'catalogued_B': len(lists['B']),
               'eligible_text_A': len(xs), 'eligible_text_B': len(ys),
               'pairs_compared': len({(min(a, b), max(a, b)) for a in xs for b in ys if a != b}),
               'whole': w, 'any_extended': anyhit, 'longest_match_words': top,
               'whole_with_address_change':
                   sum(r.cls == 'whole' and r.address() for r in found.values())}
        if not xs or not ys:
            return res
        na, nb = Counter(map(stratum, xs)), Counter(map(stratum, ys))
        g = random.Random(SEED + salt)
        ge, total_w, short = [0, 0, 0], 0, 0
        for s in set(na) | set(nb):
            short += max(0, na[s] + nb[s] - len(pools.get(s, [])))
        for _ in range(DRAWS):
            da, db = [], set()
            for s in sorted(set(na) | set(nb)):
                pool, n = pools.get(s, []), na[s] + nb[s]
                if len(pool) >= n:
                    pick = g.sample(pool, n)
                else:
                    pick = g.choices(pool, k=n) if pool else []
                da.extend(pick[:na[s]])
                db.update(pick[na[s]:])
            nw, ne, nt, _ = score(da, db)
            total_w += nw
            ge = [ge[0] + (nw >= w), ge[1] + (ne >= anyhit), ge[2] + (nt >= top)]
        res.update({'draws': DRAWS, 'texts_without_a_distinct_match': short,
                    'mean_whole_in_draws': round(total_w / DRAWS, 5),
                    'p_whole': rounded((1 + ge[0]) / (DRAWS + 1)),
                    'p_any_extended': rounded((1 + ge[1]) / (DRAWS + 1)),
                    'p_longest_match': rounded((1 + ge[2]) / (DRAWS + 1)),
                    'chance_bin': product_bin(len(xs) * len(ys))})
        return res

    target = {'strict': named('A_strict', 2), 'wide': named('A_wide', 3)}
    say('named recipients compared')

    # ---- Planted twins ----
    planted = {}
    for q in sorted(d.src):
        t = planted.setdefault(str(d.level[q]), Counter())
        t['planted'] += 1
        got = plant_seeds.get(q)
        row = analyze(d, d.src[q], q, got, False) if got and len(got) >= MINSEED else None
        t['whole'] += bool(row and row.cls == 'whole')
        t['any_extended'] += bool(row and row.cls != 'weak')
        if d.calls_changed[q]:
            t['with_changed_call'] += 1
            t['call_recovered'] += bool(row and row.call)
    middle = planted.get('0.15', Counter())
    sensitivity = share(middle['whole'], middle['planted'])

    def decide(t):
        if not t['eligible_text_A'] or not t['eligible_text_B']:
            return 'could not test'
        if t['whole_with_address_change'] and t['p_whole'] <= 0.01:
            return 'parallel text supported; read the coordinates before accepting it'
        if t['any_extended']:
            return 'shared text found, below the rule for parallel texts'
        if sensitivity is None or sensitivity < 0.8:
            return 'inconclusive; planted twins were missed too often'
        if (t['eligible_text_A'] < t['catalogued_A'] or t['eligible_text_B'] < t['catalogued_B']):
            return 'none among the available texts; other catalogued texts could not be tested'
        return 'none found'

    for t in target.values():
        t['decision'] = decide(t)

    # ---- Thresholds, all reported ----
    grid = []
    for m in (30, 50, 100):
        for c in (0.3, 0.5, 0.7):
            keys = [k for k, r in bh.items() if r.M >= m and r.cl >= c]
            kinds = Counter(relation(parts[a], parts[b]) for a, b in keys)
            grid.append([m, c, kinds['different'] + kinds['weak'], kinds['same'],
                         kinds['unclear'], kinds['unknown'],
                         sum(is_target(a, b) for a, b in keys)])

    # ---- Files ----
    targets = sorted((k for k in bh if is_target(*k)), key=names)
    detail = sorted(set(whole) | {k for k in targets if bh[k].cls != 'weak'}, key=names)
    whole_bb = [k for k, r in best.items() if r.cls == 'whole' and fpanel[k[0]] == 'BB']
    detail += sorted(whole_bb, key=names)
    need = sorted({r for k in detail for r in (best[k].ra, best[k].rb)})
    written = Written(raw, d, need)
    detailset = set(detail)

    def fields(k):
        r = best[k]
        same = written.same(r) if k in detailset else None
        return [fpanel[k[0]], d.famname[d.fam[r.ra]], d.pin[r.ra], d.famname[d.fam[r.rb]], d.pin[r.rb],
                d.end[r.ra] - d.start[r.ra], d.end[r.rb] - d.start[r.rb], r.cls,
                rel.get(k) or relation(parts[k[0]], parts[k[1]]), int(is_target(*k)),
                r.M, round(r.cs, 4), round(r.cl, 4), r.stretch, r.seeds, r.meddf,
                r.fwd, r.rev, r.nsites, r.longgaps, r.call, r.pron, r.name, r.added,
                r.ag, r.gt, r.ab, r.bt, '' if same is None else same]

    head = ['panel', 'family_a', 'pin_a', 'family_b', 'pin_b', 'words_a', 'words_b', 'class',
            'recipients', 'target', 'matched', 'cover_shorter', 'cover_longer', 'longest_stretch',
            'rare_seeds', 'median_families_per_seed', 'in_order', 'in_reverse_order', 'local_changes',
            'long_gaps', 'call', 'pronoun', 'name', 'call_added', 'address_words_changed',
            'words_changed', 'address_words_unchanged', 'words_unchanged', 'written_agreement']
    reported = sorted((k for k, r in best.items() if r.cls != 'weak'),
                      key=lambda k: (fpanel[k[0]], names(k)))
    table(out / 'pairs.csv', head, (fields(k) for k in reported))
    table(out / 'target_pairs.csv', head, (fields(k) for k in targets))

    rows = []
    for k in detail:
        r = best[k]
        for (x0, x1, y0, y1), codes in r.sites:
            if codes or is_target(*k):
                pa, wa = written.coord(r.ra, x0)
                pb, wb = written.coord(r.rb, y0)
                rows.append([d.pin[r.ra], pa, wa, x1 - x0, d.pin[r.rb], pb, wb, y1 - y0, ' '.join(codes)])
    table(out / 'sites.csv', ['pin_a', 'paragraph_a', 'word_a', 'length_a', 'pin_b', 'paragraph_b',
                              'word_b', 'length_b', 'codes'], rows)

    rows = []
    for key in ('A_strict', 'A_wide', 'B'):
        for pin in lists[key]:
            f = pin_fam.get(pin)
            state = ('no text' if f is None else 'compared' if f in eligible_set else 'under %d words' % MINWORDS)
            rows.append([key, pin, catalog[pin][0][:80], catalog[pin][1][:40], state,
                         words[f] if f is not None else ''])
    table(out / 'target_records.csv', ['list', 'pin', 'recipient', 'date', 'state', 'words'], rows)

    table(out / 'thresholds.csv', ['min_words', 'min_cover_longer', 'different', 'same', 'unclear',
                                   'unknown', 'target_pairs'], grid)

    summary = {
        'settings': {'seed_words': K, 'max_families_per_seed': MAXDF, 'min_seeds': MINSEED,
                     'local_change': SITE, 'fill_gap': FILL_GAP, 'fill_run': FILL,
                     'min_words': MINWORDS, 'cover': COVER, 'call_window': CTX, 'random_seed': SEED},
        'input': {'records': d.nreal, 'tokens': d.real_tokens, 'families': nfam,
                  'folded_words': d.vocab_size, 'catalogue_rows': len(catalog),
                  'duplicate_pins_skipped': d.duplicate_pins,
                  'BH_families_with_enough_text': len(eligible), 'of_these_recipient_known': len(known),
                  'reported_records_checked_in_forms': len(need),
                  'of_these_paragraphs_agree': sum(written.ok.values())},
        'general': {
            'pair_counts': [list(k) + [n] for k, n in sorted(counts.items())],
            'whole_different_recipients': family_rate(lambda r: True),
            'whole_different_recipients_with_address_change': family_rate(Row.address),
            'pairs_with_known_recipients': pairs_known,
            'pairs_without_identical_recipient': pairs_not_identical,
            'whole_pairs_different': n_diff,
            'whole_pairs_different_with_address_change': n_diff_change,
            'whole_pairs_different_per_million': (rounded(1e6 * n_diff / pairs_not_identical)
                                                  if pairs_not_identical else None),
            'connected_groups': len(reps), 'largest_group': max(groups.values(), default=0)},
        'address': {'all_pairs': two_by_two(whole), 'one_pair_per_group': two_by_two(rep_keys),
                    'placement_different_recipients': placement(diff_keys),
                    'placement_same_recipient': placement(same_keys)},
        'controls': {
            'planted': {k: dict(sorted(v.items())) for k, v in planted.items()},
            'sensitivity_at_0.15': sensitivity,
            'shuffled_labels': {
                'pairs': len(labelled), 'observed_same_recipient': observed_same,
                'mean_in_shuffles': round(sum(shuffled) / len(shuffled), 4) if shuffled else None,
                'p_at_least_observed': (rounded((1 + sum(x >= observed_same for x in shuffled))
                                                / (len(shuffled) + 1)) if shuffled else None)},
            'recipient_pairs_by_chances': [
                [b, hits[b], chance[b], share(hits[b], chance[b])]
                for b in ('1', '2-9', '10-99', '100-999', '1000+')]},
        'target': target}
    with open(out / 'summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
        f.write('\n')
    say('done')


if __name__ == '__main__':
    main()

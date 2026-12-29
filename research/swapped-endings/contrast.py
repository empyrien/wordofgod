#!/usr/bin/env python3
"""Does an ending belong to its opening, or only sound as if it does?

python3 -B contrast.py RAW OUT [--candidates FILE] [--open-seal EARLIER_OUT]

Two passages from different families are cut and their endings exchanged. Every
half appears once in a true join and once in a false one, so nothing that is a
property of one half can help. See contrast.md. Standard library, Python 3.9.
Written before any data or result was available. No source text goes to OUT.
"""
import argparse
import csv
import hashlib
import json
import math
import random
import sys
import unicodedata
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path

# ---- Frozen settings. Changing any of these makes a new experiment. ----
SEED = 'contrast-1'
HALF = 12            # words in an opening and in an ending
GAP = 24             # words skipped in the "same passage, later" comparison
WIDE = 40            # words each side used for topic
OWN = 150            # commonest non-name words that keep their own class
SHRINK = 5.0         # pulls thinly attested class pairs toward zero
PER_FAMILY, TRIES, SCAN = 8, 80, 400
REFS, CAND_REFS, MIN_REFS = 299, 1999, 99
MIN_QUADS, MIN_SUB = 200, 80
FLOOR = 0.55         # the lower limit must exceed this, not merely 0.5
Z, Z_SUB = 2.2414, 1.645   # 95% over two languages; one-sided 95% for subsets
MAIN = ('BB', 'BH')  # panels that decide; others are described only
LANGS = ('ar', 'fa')
CHANNELS = ('edge', 'back', 'ahead', 'frame')

FOLDS = {0x622: 0x627, 0x623: 0x627, 0x625: 0x627, 0x671: 0x627, 0x64A: 0x6CC,
         0x649: 0x6CC, 0x626: 0x6CC, 0x643: 0x6A9, 0x629: 0x647, 0x6C0: 0x647,
         0x6C1: 0x647, 0x6C2: 0x647, 0x6D5: 0x647, 0x624: 0x648, 0x621: None,
         0x640: None}


def fold(w):
    w = unicodedata.normalize('NFC', w).translate(FOLDS)
    return ''.join(c for c in w if c.isalpha()) or '#'


def bag(text):
    return tuple(fold(w) for w in text.split())


LEADS = bag('وال بال فال کال نمی لل ال می ی ت ن م ا ب ل ف و')
TAILS = bag('هما هم کم هن ها نا ون ین ات ان وا تم ند ست ید یم ه ک ی ا ت د م')
ARTICLES = bag('وال بال فال کال ال لل')
ENDINGS = bag('هما هم کم ها نا ات ون ین ان ه ک ی ا ت')
NAMES = set(bag('الله لله بالله والله فالله تالله اللهم اله رب ربک ربکم ربی ربنا ربهم '
                'رحمن رحمان رحیم عزیز حکیم علیم قدیر مقتدر مهیمن قیوم غفور کریم وهاب '
                'فضال متعال متعالی ابهی اعلی العلی عظیم محبوب حمید مجید قدوس جبار '
                'مختار احد صمد خبیر سمیع بصیر لطیف غنی قوی حق خدا خداوند یزدان '
                'پروردگار محمد حسین موسی عیسی مسیح ابراهیم نوح بهاء'))
PERSIAN = set(bag('که را است از در این هر اگر شد شود شده باشد باشند بود بوده نمود '
                  'نموده نماید نمایند خود نیست گردد گردید گشت ایشان شما اند کرد کند کنند'))
ARABIC = set(bag('فی من ان ما لا الی علی عن قد هو هذا ذلک الذی التی الذین انه انت انا '
                 'کل لم لن ثم قل یا به له لک منه فیه بما لمن کان'))
PRAYER = set(bag('اللهم الهی سبحانک ربی ربنا اسألک اسئلک الها پروردگارا خداوندا یزدانا'))
ADDRESS = set(bag('قل ایها یاایها ای اسمع اسمعوا بشنو بشنوید بگو'))
PUNCT = set('.,:;!?()[]{}«»"\'-–—…،؛؟۔*/')


def is_name(w):
    if w in NAMES:
        return True
    return any(w.startswith(p) and w[len(p):] in NAMES for p in ARTICLES) or (
        len(w) > 4 and w[0] in 'وبفل' and w[1:] in NAMES)


def shape(w):
    if len(w) <= 2:
        return 'short%d' % len(w)
    lead = next((p for p in LEADS if w.startswith(p) and len(w) - len(p) >= 2), '')
    rest = len(w) - len(lead)
    tail = next((t for t in TAILS if w.endswith(t) and rest - len(t) >= 2), '')
    return lead + '~' + tail


def stem(w):
    for p in ARTICLES:
        if w.startswith(p) and len(w) - len(p) >= 3:
            w = w[len(p):]
            break
    for t in ENDINGS:
        if w.endswith(t) and len(w) - len(t) >= 3:
            return w[:-len(t)]
    return w


def tongue(fa_a, fa_b, ar_a, ar_b):
    """Language of the two halves themselves, not the catalogue label."""
    if fa_a and fa_b:
        return 'fa'
    if not fa_a and not fa_b and ar_a and ar_b and ar_a + ar_b >= 3:
        return 'ar'
    return None


def runs(t):
    return set(zip(t, t[1:]))


# ---- Reading the files ----
class Rec:
    __slots__ = ('pin', 'fam', 'panel', 'split', 'tok', 'spans', 'paras', 'marks')

    def __init__(self, pin, fam, panel, split, tok, spans, paras):
        self.pin, self.fam, self.panel, self.split = pin, fam, panel, split
        self.tok, self.spans, self.paras, self.marks = tok, spans, paras, None


def load(raw, keep):
    """Splits outside keep are counted from their first fields; words stay unparsed."""
    vocab, lookup = {}, {}
    with open(raw / 'forms-index.tsv', encoding='utf-8-sig') as f:
        for line in f:
            p = line.rstrip('\r\n').split('\t')
            if len(p) >= 3 and p[0].strip():
                lookup[int(p[0])] = vocab.setdefault(fold(p[2]), len(vocab))
    unknown = vocab.setdefault('#', len(vocab))
    with open(raw / 'records.csv', encoding='utf-8-sig', newline='') as f:
        panel = {row['pin'].strip(): row['panel'].strip() for row in csv.DictReader(f)}
    recs, info, homes, unread, first_bad = [], Counter(), defaultdict(set), Counter(), None
    with open(raw / 'records.tsv', encoding='utf-8-sig') as f:
        for line in f:
            head = line.split(None, 4)
            if not head:
                continue
            info['records'] += 1
            if len(head) < 5:
                info['malformed'] += 1
                first_bad = first_bad or head[0]
                continue
            pin, fam, split = head[0], head[1], int(head[3])
            homes[fam].add(split)
            if split not in keep:
                unread[str(split)] += 1
                continue
            x = head[4].split()
            n = int(x[0])
            ends = [int(v) for v in x[1:n + 1]]
            total = int(x[n + 1]) if len(x) > n + 1 else -1
            ids = x[n + 2:]
            if total == 0 and not ids:
                info['empty'] += 1
                continue
            if len(ids) != total or not ends or ends[-1] != total or ends != sorted(ends):
                info['malformed'] += 1
                first_bad = first_bad or pin
                continue
            tok = array('i', (lookup.get(int(v), unknown) for v in ids))
            info['words'] += total
            info['unknown_words'] += tok.count(unknown)
            spans = [(a, b) for a, b in zip([0] + ends, ends) if b > a]
            paras = ['~%d' % i for i, (a, b) in enumerate(zip([0] + ends, ends), 1) if b > a]
            recs.append(Rec(pin, fam, panel.get(pin, pin[:2]), split, tok, spans, paras))
    if info['malformed'] > 0.005 * max(1, info['records']):
        sys.exit('records.tsv does not match the described layout, first at %s' % first_bad)
    crossing = {f for f, s in homes.items() if len(s) > 1}
    info['families_in_several_splits_dropped'] = len(crossing)
    recs = [r for r in recs if r.fam not in crossing]
    attach_marks(raw / 'forms.tsv', recs, info)
    info = dict(info)
    info['records_left_unread_by_split'] = dict(sorted(unread.items()))
    return recs, vocab, info


def marks(words):
    out = bytearray(len(words))
    for i, t in enumerate(words):
        if t[-1] in PUNCT:
            out[i] = 1
        if i and t[0] in PUNCT:
            out[i - 1] = 1
    return bytes(out)


def attach_marks(path, recs, info):
    """Paragraph numbers and written punctuation. Used for matching, never scored."""
    by = {r.pin: r for r in recs}
    rows = defaultdict(list)
    with open(path, encoding='utf-8-sig') as f:
        for line in f:
            pin, _, rest = line.partition('\t')
            if pin not in by:
                continue
            p = rest.rstrip('\r\n').split('\t')
            words = [t.strip() for t in p[1:]]
            words = [t for t in words if t]
            if not words:
                continue
            forms = [marks(words)]
            if any(not t[0].isalpha() for t in words):
                joined = []          # a free-standing mark belongs to the word before
                for t in words:
                    if any(c.isalpha() for c in t):
                        joined.append(t)
                    elif joined:
                        joined[-1] += t
                forms.append(marks(joined))
            rows[pin].append((int(p[0]), forms))
    for r in recs:
        got = sorted(rows.pop(r.pin, []), key=lambda x: x[0])
        if len(got) != len(r.spans):
            continue
        fit = [next((m for m in forms if len(m) == b - a), None)
               for (_, forms), (a, b) in zip(got, r.spans)]
        if all(m is not None for m in fit):
            r.marks = b''.join(fit)
            r.paras = [str(n) for n, _ in got]
            info['records_aligned_with_forms'] += 1
            info['punctuated_words'] += sum(r.marks)


# ---- Word classes and the once-only joins ----
class Lexicon:
    def __init__(self, words):
        def flag(test):
            return bytearray(1 if test(w) else 0 for w in words)
        self.words = words
        self.name = flag(is_name)
        self.fa = flag(lambda w: w in PERSIAN or any(c in 'پچژگ' for c in w))
        self.ar = flag(lambda w: w in ARABIC or (w.startswith('ال') and len(w) > 3))
        self.prayer = flag(PRAYER.__contains__)
        self.address = flag(ADDRESS.__contains__)
        self.shape = [shape(w) for w in words]
        ids = {}
        self.stem = array('i', (ids.setdefault(stem(w), len(ids)) for w in words))
        self.stems = list(ids)
        self.dead = words.index('#') if '#' in words else -1

    def language(self, left, right):
        return tongue(sum(self.fa[w] for w in left), sum(self.fa[w] for w in right),
                      sum(self.ar[w] for w in left), sum(self.ar[w] for w in right))

    def genre(self, t):
        if any(self.prayer[w] for w in t):
            return 'prayer'
        return 'address' if any(self.address[w] for w in t) else 'other'


def links(a, b):
    out = [(0, a[1], b[0]), (1, a[0], b[0]), (2, a[1], b[1])]
    if a[2] >= 0 and b[2] >= 0 and not (a[3] and b[3]):
        out.append((3, a[2], b[2]))
    return out


class Model:
    """Learns only from word pairs found in exactly one training family. By
    Good and Turing's argument these are the best guide to pairs found in none.
    A formula repeated in several families therefore teaches the model nothing."""

    def __init__(self, lex, recs):
        self.lex, size = lex, len(lex.words)
        self.V = V = size
        fams = defaultdict(list)
        for r in recs:
            fams[r.fam].append(r)
        groups = [fams[f] for f in sorted(fams)]
        self.nf = nf = len(groups)
        df, sdf = array('i', [0]) * size, array('i', [0]) * len(lex.stems)
        for rs in groups:
            s = set()
            for r in rs:
                s.update(r.tok)
            for w in s:
                df[w] += 1
            for x in {lex.stem[w] for w in s}:
                sdf[x] += 1
        ranked = sorted((w for w in range(size) if df[w] and not lex.name[w] and w != lex.dead),
                        key=lambda w: (-df[w], lex.words[w]))
        self.own = bytearray(size)
        for w in ranked[:OWN]:
            self.own[w] = 1
        labels = {}
        self.cls = array('i', (labels.setdefault(
            '=' + lex.words[w] if self.own[w] else lex.shape[w], len(labels)) for w in range(size)))
        self.labels, self.M = list(labels), len(labels)
        self.band = bytearray(2 if d >= .05 * nf else 1 if d >= .0025 * nf else 0 for d in df)
        self.content = bytearray(
            1 if (len(lex.stems[lex.stem[w]]) >= 3 and not lex.name[w] and not self.own[w]
                  and sdf[lex.stem[w]] <= .1 * nf) else 0 for w in range(size))
        self.idf = [math.log((nf + 1) / (d + 1)) for d in sdf]
        self.seen = seen = {}
        for f, rs in enumerate(groups):
            for r in rs:
                for a, b in r.spans:
                    t = r.tok[a:b]
                    for x, y in zip(t, t[1:]):
                        k = x * V + y
                        v = seen.get(k)
                        if v is None:
                            seen[k] = f
                        elif v != f:
                            seen[k] = -1
        self.memo = {}
        self.tab = {L: [[defaultdict(int), defaultdict(int), defaultdict(int), 0]
                        for _ in CHANNELS] for L in LANGS}
        dead, M = lex.dead, self.M
        for f, rs in enumerate(groups):
            for r in rs:
                t = r.tok
                fa = list(accumulate(map(lex.fa.__getitem__, t), initial=0))
                ar = list(accumulate(map(lex.ar.__getitem__, t), initial=0))
                for a, b in r.spans:
                    for j in range(a + 2, b - 1):
                        k = t[j - 1] * V + t[j]
                        if seen[k] != f or t[j - 1] == dead or t[j] == dead:
                            continue
                        x, y = max(a, j - HALF), min(b, j + HALF)
                        L = tongue(fa[j] - fa[x], fa[y] - fa[j], ar[j] - ar[x], ar[y] - ar[j])
                        if L is None:
                            continue
                        seen[k] = -2        # used once; still known from one family
                        for c, u, v in links(self.left(t, j, a), self.right(t, j, b)):
                            T = self.tab[L][c]
                            T[0][u * M + v] += 1
                            T[1][u] += 1
                            T[2][v] += 1
                            T[3] += 1

    def left(self, t, j, a):
        c = self.cls
        for i in range(j - 1, max(a, j - 5) - 1, -1):
            if self.own[t[i]]:
                return c[t[j - 2]], c[t[j - 1]], c[t[i]], i == j - 1
        return c[t[j - 2]], c[t[j - 1]], -1, False

    def right(self, t, k, b):
        c = self.cls
        for i in range(k, min(b, k + 5)):
            if self.own[t[i]]:
                return c[t[k]], c[t[k + 1]], c[t[i]], i == k
        return c[t[k]], c[t[k + 1]], -1, False

    def channels(self, L, a, b):
        out = [0.0] * len(CHANNELS)
        for c, u, v in links(a, b):
            key = (L, c, u, v)
            if key not in self.memo:
                n, row, col, total = self.tab[L][c]
                e = row.get(u, 0) * col.get(v, 0) / total if total else 0.0
                self.memo[key] = math.log((n.get(u * self.M + v, 0) + SHRINK) / (e + SHRINK))
            out[c] = self.memo[key]
        return out

    def stems(self, t):
        return frozenset(self.lex.stem[w] for w in t if self.content[w])

    def level(self, l, q):
        v = self.seen.get(l * self.V + q)
        return 0 if v is None else 2 if v == -1 else 1


# ---- Matched exchanges ----
class Item:
    __slots__ = ('r', 'f', 'p', 'j', 'gap', 'L', 'key', 'l', 'q', 'a', 'b', 'A', 'B',
                 'left', 'right', 'near', 'cut', 'ctx')


def make(model, r, p, j, gap, unseen):
    lex, t, k = model.lex, r.tok, j + gap
    a, b = r.spans[p]
    l, q = t[j - 1], t[k]
    if l == q or lex.dead in (l, q) or (unseen and l * model.V + q in model.seen):
        return None
    left, right = t[j - HALF:j], t[k:k + HALF]
    L = lex.language(left, right)
    if L is None:
        return None
    A, B = model.stems(left), model.stems(right)
    if A & B or runs(left) & runs(right):
        return None
    it, s = Item(), max(a, j - WIDE)
    it.r, it.f, it.p, it.j, it.gap, it.L = r, r.fam, p, j, gap, L
    it.l, it.q, it.A, it.B, it.left, it.right = l, q, A, B, left, right
    it.a, it.b = model.left(t, j, a), model.right(t, k, b)
    it.near, it.cut = t[s:min(b, k + WIDE)], j - s
    it.ctx = model.stems(it.near)
    m = (2, 2) if r.marks is None else (r.marks[j - 1], r.marks[k - 1])
    it.key = (r.panel, L, lex.genre(it.near),
              min(2, sum(lex.name[w] for w in left)), min(2, sum(lex.name[w] for w in right)),
              model.band[l], model.band[q], lex.name[l], lex.name[q]) + m
    return it


def sample(model, recs, gap, unseen):
    fams, need, out = defaultdict(list), 2 * HALF + gap, {}
    for r in recs:
        fams[r.fam].append(r)
    for fam in sorted(fams):
        # The same paragraphs qualify for every comparison, whether or not words are skipped.
        spans = [(r, p) for r in fams[fam] for p, (a, b) in enumerate(r.spans)
                 if b - a >= 2 * HALF + GAP]
        if not spans:
            continue
        sizes = list(accumulate(r.spans[p][1] - r.spans[p][0] - need + 1 for r, p in spans))
        rng = random.Random('%s|cut|%d|%d|%s' % (SEED, gap, unseen, fam))
        got = []
        for x in rng.sample(range(sizes[-1]), min(sizes[-1], TRIES)):
            s = bisect_right(sizes, x)
            r, p = spans[s]
            j = r.spans[p][0] + HALF + x - (sizes[s - 1] if s else 0)
            it = make(model, r, p, j, gap, unseen)
            if it:
                got.append(it)
                if len(got) == PER_FAMILY:
                    break
        if got:
            out[fam] = got
    return out


def copied(x, y):
    def four(t):
        return set(zip(t, t[1:], t[2:], t[3:]))
    return bool(four(x.near) & four(y.near))


def partner(model, x, cell, used, unseen):
    """The closest passage in topic. The score under test is never consulted."""
    found, n, V, seen = [], 0, model.V, model.seen
    for y in cell:
        if y.f == x.f or y.f in used:
            continue
        n += 1
        if n > SCAN:
            break
        common = x.ctx & y.ctx
        if len(common) < 2 or x.A & y.B or y.A & x.B or x.l == y.q or y.l == x.q:
            continue
        if unseen and (x.l * V + y.q in seen or y.l * V + x.q in seen):
            continue
        if runs(x.left) & runs(y.right) or runs(y.left) & runs(x.right):
            continue
        near = sum(model.idf[s] for s in sorted(common)) / math.sqrt(len(x.ctx) * len(y.ctx))
        found.append((round(near, 6), -n, y))
    for _, _, y in sorted(found, key=lambda z: z[:2], reverse=True):
        if not copied(x, y):
            return y
    return None


def match(model, items, unseen, tag):
    """Each family enters at most one exchange, so exchanges are separate trials."""
    rng = random.Random('%s|match|%s' % (SEED, tag))
    cells = defaultdict(list)
    for fam in sorted(items):
        for it in items[fam]:
            cells[it.key].append(it)
    for c in cells.values():
        rng.shuffle(c)
    order, used, quads = sorted(items), set(), []
    rng.shuffle(order)
    for fam in order:
        if fam in used:
            continue
        for x in items[fam]:
            y = partner(model, x, cells[x.key], used, unseen)
            if y:
                quads.append((x, y))
                used.update((fam, y.f))
                break
    return quads


def exchange(score, x, y):
    """True joins minus exchanged joins. Any property of one half cancels."""
    return score(x, x) + score(y, y) - score(x, y) - score(y, x)


def contrast(model, x, y):
    c = {(i, j): model.channels(x.L, u.a, v.b) for i, u in enumerate((x, y))
         for j, v in enumerate((x, y))}
    return [c[0, 0][i] + c[1, 1][i] - c[0, 1][i] - c[1, 0][i] for i in range(len(CHANNELS))]


def fit_weights(rows):
    """Four non-negative weights, chosen so that true joins beat exchanged ones."""
    k = len(CHANNELS)
    if len(rows) < 50:
        return [1.0] * k
    ridge, w = 0.01, [0.0] * k
    step = 1 / (0.25 * sum(d * d for r in rows for d in r) / len(rows) + ridge)
    for _ in range(400):
        g = [0.0] * k
        for r in rows:
            m = max(-30.0, min(30.0, sum(a * b for a, b in zip(w, r))))
            s = 1 / (1 + math.exp(m))
            for i in range(k):
                g[i] += s * r[i]
        w = [max(0.0, w[i] + step * (g[i] / len(rows) - ridge * w[i])) for i in range(k)]
    return w


def credit(v):
    return 1.0 if v > 1e-9 else 0.0 if v < -1e-9 else 0.5


def where(it):
    a = it.r.spans[it.p][0]
    return '%s:p%sw%d>w%d' % (it.r.pin, it.r.paras[it.p], it.j - a, it.j + it.gap - a + 1)


def trial(model, weights, arm, x, y):
    def overlap(u, v):
        shared = model.stems(u.near[:u.cut]) & model.stems(v.near[v.cut + v.gap:])
        return sum(model.idf[s] for s in sorted(shared))
    d = contrast(model, x, y)
    total = (exchange(lambda u, v: model.level(u.l, v.q), x, y) if arm == 'recall'
             else sum(a * b for a, b in zip(weights, d)))
    row = {'arm': arm, 'lang': x.L, 'panel': x.r.panel, 'genre': x.key[2],
           'marks': '%d%d' % x.key[9:11], 'first': where(x), 'second': where(y)}
    row.update({c: round(v, 4) for c, v in zip(CHANNELS, d)})
    row.update(total=round(total, 4), credit=credit(total),
               wide=round(exchange(overlap, x, y), 4))
    return row


def experiment(lex, recs, target, arms):
    def part(*s):
        return [r for r in recs if r.split in s]
    first = Model(lex, part(0, 1))
    pairs = match(first, sample(first, part(2), 0, True), True, 'fit')
    weights = fit_weights([contrast(first, x, y) for x, y in pairs])
    del first
    model, rows, kept, sizes = Model(lex, part(0, 1, 2)), {}, [], {'fit': len(pairs)}
    for arm in arms:
        unseen = arm != 'recall'
        items = sample(model, part(target), GAP if arm == 'gap' else 0, unseen)
        quads = match(model, items, unseen, arm)
        sizes[arm] = {'families_offered': len(items), 'exchanges': len(quads)}
        rows[arm] = [trial(model, weights, arm, x, y) for x, y in quads]
        if arm == 'next':
            kept = quads
    return model, weights, rows, kept, sizes


# ---- Estimates and the fixed decision ----
def spread(v):
    m = sum(v) / len(v)
    return m, max(sum((x - m) ** 2 for x in v) / (len(v) - 1), 1e-9) / len(v)


def est(v, z=Z):
    if len(v) < 2:
        return {'n': len(v), 'mean': None, 'low': None, 'high': None}
    m, var = spread(v)
    h = z * math.sqrt(var)
    return {'n': len(v), 'mean': round(m, 4), 'low': round(m - h, 4), 'high': round(m + h, 4)}


def decide(rows, L, working):
    def pick(arm, test=lambda r: True):
        return [r for r in rows[arm] if r['lang'] == L and r['panel'] in MAIN and test(r)]

    def marks_of(rs):
        return [r['credit'] for r in rs]
    v = {arm: marks_of(pick(arm)) for arm in ('next', 'gap', 'recall')}
    g = {arm: est(x) for arm, x in v.items()}
    g['topic_against'] = est(marks_of(pick('next', lambda r: r['wide'] <= 0)), Z_SUB)
    g['no_punctuation'] = est(marks_of(pick('next', lambda r: r['marks'] == '00')), Z_SUB)
    g['rival_shared_words'] = est([credit(r['wide']) for r in pick('next')])
    if not working or min(g[a]['n'] for a in v) < MIN_QUADS or g['recall']['low'] <= FLOOR:
        return 'CANNOT TEST', g
    (m1, s1), (m2, s2) = spread(v['next']), spread(v['gap'])
    h = Z * math.sqrt(s1 + s2)
    g['next_minus_gap'] = {'mean': round(m1 - m2, 4), 'low': round(m1 - m2 - h, 4),
                           'high': round(m1 - m2 + h, 4)}
    if g['next']['low'] <= FLOOR:
        return 'STOP: no usable signal', g
    if m1 - m2 - h <= 0 or m2 - .5 > .5 * (m1 - .5):
        return 'STOP: not local', g
    if min(g['topic_against']['n'], g['no_punctuation']['n']) < MIN_SUB:
        return 'CANNOT TEST', g
    if g['topic_against']['low'] <= .5:
        return 'STOP: topic or repetition', g
    if g['no_punctuation']['low'] <= .5:
        return 'STOP: punctuation', g
    return 'PROCEED', g


# ---- How unusual is one join? ----
class Reference:
    """Other people's endings for this opening, and other openings for this ending."""

    def __init__(self, model, weights, recs):
        self.m, self.w = model, weights
        self.ends, self.opens = defaultdict(list), defaultdict(list)
        for its in sample(model, recs, 0, False).values():
            for it in its:
                k = it.key
                self.ends[k[1], k[2], k[6], k[8]].append((it.q, it.b))
                self.opens[k[1], k[2], k[5], k[7]].append((it.l, it.a))

    def score(self, L, a, b):
        return sum(x * y for x, y in zip(self.w, self.m.channels(L, a, b)))

    def rank(self, L, genre, l, a, q, b, n, tag):
        m, rng = self.m, random.Random('%s|rank|%s' % (SEED, tag))
        base = self.score(L, a, b)

        def side(pool, ending):
            high = used = 0
            for w, z in rng.sample(pool, min(len(pool), 3 * n)):
                if (l * m.V + w if ending else w * m.V + q) in m.seen:
                    continue
                used += 1
                high += (self.score(L, a, z) if ending else self.score(L, z, b)) >= base - 1e-9
                if used == n:
                    break
            return (high + 1) / (used + 1), used
        pe, ne = side(self.ends[L, genre, m.band[q], m.lex.name[q]], True)
        po, no = side(self.opens[L, genre, m.band[l], m.lex.name[l]], False)
        few = min(ne, no)
        return base, pe, po, (max(pe, po) if few >= MIN_REFS else None), few


def calibrate(ref, quads):
    out = {}
    for L in LANGS:
        true, false = [], []
        for x, y in quads:
            if x.L != L or x.r.panel not in MAIN:
                continue
            for bucket, e in ((true, x), (false, y)):
                p = ref.rank(L, x.key[2], x.l, x.a, e.q, e.b, REFS, where(x) + where(e))[3]
                if p is not None:
                    bucket.append(1.0 if p <= .05 else 0.0)
        t, f = est(true), est(false)
        usable = bool(len(true) >= MIN_QUADS and len(false) >= MIN_QUADS
                      and t['low'] > .15 and f['mean'] <= .075)
        out[L] = {'true_joins_reaching_p05': t, 'exchanged_joins_reaching_p05': f,
                  'single_joins_usable': usable}
    return out


def read_candidates(path, vocab):
    out = []
    with open(path, encoding='utf-8-sig') as f:
        for n, line in enumerate(f, 1):
            p = [x.strip() for x in line.rstrip('\r\n').split('\t')]
            if not any(p):
                continue
            words = [x for x in p[3:] if x]
            if len(words) < 4 or int(p[1]) < 1 or not 2 <= int(p[2]) <= len(words) - 2:
                sys.exit('candidates line %d: need label, tries, cut, then the words' % n)
            tok = array('i', (vocab.setdefault(fold(w), len(vocab)) for w in words))
            out.append((p[0], int(p[1]), int(p[2]), tok))
    return out


def score_candidates(cands, model, ref, decision, calibration):
    rows, batch = [], defaultdict(list)
    for label, tries, cut, t in cands:
        left, right = t[max(0, cut - HALF):cut], t[cut:cut + HALF]
        l, q, L = t[cut - 1], t[cut], model.lex.language(left, right)
        known = ('no', 'one family', 'several families')[model.level(l, q)]
        shared = len(model.stems(left) & model.stems(right)) + len(runs(left) & runs(right))
        row = {'label': label, 'lang': L or '-', 'tries': tries, 'join_known': known,
               'shared_words': shared}
        if L is None:
            row['verdict'] = 'not scored: language unclear or mixed'
        elif decision[L] != 'PROCEED':
            row['verdict'] = 'not scored: the test did not pass'
        elif known != 'no':
            row['verdict'] = 'known join: look up the source'
        elif shared:
            row['verdict'] = 'not scored: repeated words cross the join'
        else:
            s, pe, po, p, few = ref.rank(
                L, model.lex.genre(t[max(0, cut - WIDE):cut + WIDE]), l, model.left(t, cut, 0),
                q, model.right(t, cut, len(t)), CAND_REFS, 'candidate|%s|%d' % (label, cut))
            row.update(score=round(s, 4), p_other_endings=round(pe, 5),
                       p_other_openings=round(po, 5), references=few)
            if p is None:
                row['verdict'] = 'too few references'
            else:
                row['p'] = round(p, 5)
                batch[L].append((p, tries))
                if not calibration[L]['single_joins_usable']:
                    row['verdict'] = 'use the batch result only'
                elif 1 / (few + 1) > .05 / tries:
                    row['verdict'] = 'too many tries for these references'
                else:
                    row['verdict'] = 'unusual join' if p <= .05 / tries else 'not unusual'
        rows.append(row)
    totals = {}
    for L, v in batch.items():
        n, hits, tries = len(v), sum(p <= .05 for p, _ in v), max(t for _, t in v)
        tail = sum(math.comb(n, i) * .05 ** i * .95 ** (n - i) for i in range(hits, n + 1))
        totals[L] = {'joins': n, 'reaching_p05': hits, 'expected': round(.05 * n, 2),
                     'p_after_tries': round(min(1.0, tail * tries), 6)}
    return rows, totals


# ---- Invented language: a planted agreement rule, then the same words shuffled ----
def selftest():
    out = {}
    for kind in ('planted', 'shuffled'):
        rng = random.Random('%s|self|%s' % (SEED, kind))
        roots = sorted({''.join(rng.choice('بتثجحخدرزسشصضطظعغقلمنه') for _ in range(3))
                        for _ in range(1700)})
        vocab, recs = {}, []
        for f, split in enumerate([0] * 200 + [1] * 200 + [2] * 300 + [3] * 400):
            seq = []
            for _ in range(60):
                s, v = rng.choice(roots), rng.choice(roots)
                seq += ['ال' + s + 'ون', 'ی' + v + 'ون'] if rng.random() < .5 else [
                    'ال' + s + 'ات', 'ت' + v]
            if kind == 'shuffled':
                rng.shuffle(seq)
            tok = array('i', (vocab.setdefault(fold(w), len(vocab)) for w in seq))
            recs.append(Rec('T%04d' % f, 'T%04d' % f, 'BB', split, tok, [(0, len(tok))], ['1']))
        rows = experiment(Lexicon(list(vocab)), recs, 3, ('next',))[2]['next']
        out[kind] = est([r['credit'] for r in rows])
    p, s = out['planted'], out['shuffled']
    out['passed'] = bool(min(p['n'], s['n']) >= 100 and p['mean'] >= .70
                         and abs(s['mean'] - .5) <= .12)
    return out


def rules(model):
    """The strongest attractions and repulsions learned at the join itself."""
    out = []
    for L in LANGS:
        n, row, col, total = model.tab[L][0]
        rs = []
        for u in row:
            for v in col:
                c, e = n.get(u * model.M + v, 0), row[u] * col[v] / total
                if max(c, e) >= 20:
                    rs.append((round(math.log((c + SHRINK) / (e + SHRINK)), 3),
                               model.labels[u], model.labels[v], c, round(e, 1)))
        rs.sort(reverse=True)
        for s, u, v, c, e in (rs if len(rs) <= 50 else rs[:25] + rs[-25:]):
            out.append({'lang': L, 'before': u, 'after': v, 'once_only_joins': c,
                        'expected': e, 'association': s})
    return out


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def write_csv(path, rows, fields):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fields, restval='', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description='Matched-exchange test of a join')
    ap.add_argument('raw', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('--candidates', type=Path)
    ap.add_argument('--open-seal', type=Path, metavar='EARLIER_OUT')
    args = ap.parse_args()
    raw, out = args.raw.resolve(), args.out.resolve()
    if out == raw or raw in out.parents:
        sys.exit('OUT must lie outside RAW')
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        sys.exit('OUT must be new or empty')
    script, target = sha(Path(__file__).resolve()), 3
    inputs = {n: sha(raw / n) for n in ('records.tsv', 'records.csv', 'forms-index.tsv', 'forms.tsv')}
    if args.open_seal:
        old = json.loads((args.open_seal / 'summary.json').read_text(encoding='utf-8'))
        if (old['script_sha256'] != script or old['input_sha256'] != inputs
                or old['evaluated_split'] != 3 or 'PROCEED' not in old['decision'].values()):
            sys.exit('Split 4 stays sealed: it needs a passing split 3 run of this exact '
                     'script on these exact files')
        target = 4
    out.mkdir(parents=True, exist_ok=True)
    check = selftest()
    recs, vocab, info = load(raw, {0, 1, 2, target})
    cands = read_candidates(args.candidates, vocab) if args.candidates else []
    lex = Lexicon(list(vocab))
    model, weights, rows, quads, sizes = experiment(lex, recs, target, ('next', 'gap', 'recall'))
    ref = Reference(model, weights, [r for r in recs if r.split == 2])
    decision, gates = {}, {}
    for L in LANGS:
        decision[L], gates[L] = decide(rows, L, check['passed'])
    calibration = calibrate(ref, quads)
    described = {}
    for arm, rs in rows.items():
        groups = defaultdict(list)
        for r in rs:
            groups['%s %s' % (r['panel'], r['lang'])].append(r['credit'])
        described[arm] = {k: est(v) for k, v in sorted(groups.items())}
    summary = {
        'decision': decision, 'evaluated_split': target, 'gates': gates,
        'calibration': calibration, 'by_panel_description_only': described,
        'weights': dict(zip(CHANNELS, (round(w, 4) for w in weights))), 'exchanges': sizes,
        'selftest': check, 'corpus': info,
        'settings': {k: globals()[k] for k in (
            'SEED', 'HALF', 'GAP', 'WIDE', 'OWN', 'SHRINK', 'PER_FAMILY', 'TRIES', 'SCAN', 'REFS',
            'CAND_REFS', 'MIN_REFS', 'MIN_QUADS', 'MIN_SUB', 'FLOOR', 'Z', 'Z_SUB', 'MAIN')},
        'script_sha256': script, 'input_sha256': inputs}
    if cands:
        scored, summary['candidate_batches'] = score_candidates(
            cands, model, ref, decision, calibration)
        write_csv(out / 'joins.csv', scored, [
            'label', 'lang', 'tries', 'join_known', 'shared_words', 'score', 'p_other_endings',
            'p_other_openings', 'p', 'references', 'verdict'])
    write_csv(out / 'trials.csv', [r for rs in rows.values() for r in rs], [
        'arm', 'lang', 'panel', 'genre', 'marks', 'first', 'second', *CHANNELS,
        'total', 'credit', 'wide'])
    write_csv(out / 'rules.csv', rules(model), [
        'lang', 'before', 'after', 'once_only_joins', 'expected', 'association'])
    (out / 'summary.json').write_text(
        json.dumps(summary, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'evaluated_split': target, 'selftest_passed': check['passed'],
                      'decision': decision}))


if __name__ == '__main__':
    main()

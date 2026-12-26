#!/usr/bin/env python3
"""Detached و in the Summary (BB00016), and the names beside it in BB00003.

Usage: python3 -B study.py RAW OUT

The design is in protocol-waw.md. The protocol.md in this folder describes a
different study. Python 3.9, standard library only, no network.
"""
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

SUMMARY, LONG = 'BB00016', 'BB00003'
N = range(1, 20)
WAW = 'و'
FOCUS = (11, 12, 13)
WINDOW = 55  # words allowed for a verse quoted elsewhere, from the earlier study
CLAIMED = {(u, 5 if u == 12 else 6) for u in N}
# Figures printed in README.md, used only to check that headings were read.
KNOWN = {'headings': 176, 'addresses': 175, 'with a name': 157,
         'same number': 119, 'one gate later': 13}
FOLD = str.maketrans('أإآٱىیکھہە', 'اااايي' + 'كههه')
ORDINALS = {'اول': 1, 'ثاني': 2, 'ثالث': 3, 'رابع': 4, 'خامس': 5, 'سادس': 6,
            'سابع': 7, 'ثامن': 8, 'تاسع': 9, 'عاشر': 10}
ONE_BEFORE_TEN = {'حادي', 'احد', 'واحد', 'احدي'}
TEN = {'عشر', 'العشر', 'وعشر', 'والعشر', 'عشره'}
CACHE = {}


# Reading words

def bare(token):
    """Letters only: no marks, tatweel, digits or punctuation. Alif, ya and kaf folded."""
    if token not in CACHE:
        text = unicodedata.normalize('NFKC', token)
        letters = ''.join(c for c in text if unicodedata.category(c) == 'Lo')
        CACHE[token] = letters.translate(FOLD)
    return CACHE[token]


def clean(tokens):
    """Written positions (from 1) and bare words, dropping tokens without letters."""
    kept = [(n, bare(t)) for n, t in enumerate(tokens, 1) if bare(t)]
    return [n for n, _ in kept], [w for _, w in kept]


def join(words):
    """The fixed equivalence: a و standing alone is joined to the next word."""
    out, i = [], 0
    while i < len(words):
        if words[i] == WAW and i + 1 < len(words):
            out.append(WAW + words[i + 1])
            i += 2
        else:
            out.append(words[i])
            i += 1
    return out


def loose(name):
    return name.replace('ء', '').replace('ئ', 'ي').replace('ؤ', 'و')


def distance(a, b):
    """Edit distance between two sequences."""
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1,
                               previous[j - 1] + (x != y)))
        previous = current
    return previous[-1]


def paragraphs(path):
    with path.open(encoding='utf-8-sig', newline='\n') as handle:
        for line in handle:
            cells = line.rstrip('\r\n').split('\t')
            tokens = [c for c in cells[2:] if c.strip()]
            if tokens:
                yield cells[0], int(cells[1]), tokens


# Reading formulas

def verses(words):
    """Openings قل الله X فوق as (start, place of فوق, X). X may be in three pieces."""
    found = []
    for i in range(len(words) - 3):
        if words[i] == 'قل' and words[i + 1] == 'الله':
            for j in range(i + 3, min(i + 6, len(words))):
                if words[j] == 'فوق':
                    found.append((i, j, ''.join(words[i + 2:j])))
                    break
    return found


def invocations(words):
    """Names in بسم الله A A as (start, A without its article)."""
    return [(i, words[i + 2][2:]) for i in range(len(words) - 3)
            if words[i] == 'بسم' and words[i + 1] == 'الله'
            and words[i + 2] == words[i + 3]
            and words[i + 2].startswith('ال') and len(words[i + 2]) > 3]


def form(words, left, word, right=None):
    """After left, is و written together with word, apart from it, or absent?"""
    for k in range(len(words) - 1):
        if words[k] != left:
            continue
        rest = words[k + 1:k + 4]
        if rest[:1] == [WAW + word] and (right is None or rest[1:2] == [right]):
            return 'together'
        if rest[:2] == [WAW, word] and (right is None or rest[2:3] == [right]):
            return 'apart'
    return 'absent'


def read_row(tokens):
    places, words = clean(tokens)
    found = verses(words)
    if not found:
        return None
    start, above, name = found[0]
    places, words = places[start:], words[start:]
    cut = None
    for k in range(above - start, len(words) - 1):
        if words[k:k + 2] == ['من', 'احد']:
            cut = k + 2
            break
    waws = [k for k, w in enumerate(words) if w == WAW]
    return {'name': name, 'words': words, 'places': places, 'cut': cut,
            'openings': len(found), 'split_name': above - start > 3,
            'before': [k for k in waws if cut is None or k < cut],
            'after': [k for k in waws if cut is not None and k >= cut]}


# Reading headings

def ordinal(words, i):
    """A number from 1 to 19 written in words at place i, or None."""
    if i >= len(words):
        return None
    stem = words[i][2:] if words[i].startswith('ال') else words[i]
    ten = i + 1 < len(words) and words[i + 1] in TEN
    if stem in ONE_BEFORE_TEN:
        return 11 if ten else None
    value = ORDINALS.get(stem)
    return value + 10 if value and value < 10 and ten else value


def number_after(words, cues):
    for i, word in enumerate(words):
        if word in cues:
            value = ordinal(words, i + 1)
            if value:
                return value
    return None


def digits_in(tokens):
    return [int(n) for n in re.findall(r'\d+', ' '.join(tokens))]


def heading(tokens):
    """(kind, first number, second number, tokens used) or None.

    Digits are returned in printed order. Words are returned as unit, gate.
    """
    zone = tokens
    if tokens[0].lstrip('‎‏‪‫﻿')[:1] in ('[', '('):
        for n, token in enumerate(tokens, 1):
            if ']' in token or ')' in token:
                zone = tokens[:n]
                break
    if len(zone) > 15:
        return None
    digits = digits_in(zone)
    if len(digits) == 2 and all(1 <= n <= 19 for n in digits):
        return 'digits', digits[0], digits[1], len(zone)
    words = join(clean(zone)[1])
    unit = number_after(words, {'الواحد', 'واحد'})
    gate = number_after(words, {'الباب', 'باب'})
    return ('words', unit, gate, len(zone)) if unit and gate else None


def steps(pairs):
    """How often the next label is the next gate of the same unit."""
    return sum(p[0] == q[0] and p[1] + 1 == q[1] for p, q in zip(pairs, pairs[1:]))


def read_sections(text):
    """Labeled sections of the long work. Names play no part in reading a label."""
    heads = [(p,) + heading(text[p]) for p in sorted(text) if heading(text[p])]
    printed = [(a, b) for _, kind, a, b, _ in heads if kind == 'digits']
    unit_first, gate_first = steps(printed), steps([(b, a) for a, b in printed])
    order = ('none printed' if not printed else 'unit first' if unit_first > gate_first
             else 'gate first' if gate_first > unit_first else 'undecided')
    sections = []
    for p, kind, a, b, size in heads:
        if kind == 'digits' and order == 'undecided':
            continue
        swap = kind == 'digits' and order == 'gate first'
        sections.append({'paragraph': p, 'size': size, 'kind': kind,
                         'address': (b, a) if swap else (a, b)})
    ends = [s['paragraph'] for s in sections[1:]] + [max(text) + 1]
    for section, end in zip(sections, ends):
        calls = []
        for p in range(section['paragraph'], end):
            tokens = text.get(p, [])
            if p == section['paragraph']:
                tokens = tokens[section['size']:]  # the heading is not body text
            calls += [(p, name) for _, name in invocations(clean(tokens)[1])]
        section.update(end=end, calls=calls, name=calls[0][1] if calls else None)
    return sections, order


# Comparing names

def compare(address, sections, names, where):
    """Status of the name found under the same printed label."""
    if address not in names:
        return 'Summary row unread', ''
    here = sections.get(address, [])
    if not here:
        return 'no heading', ''
    found = {s['name'] for s in here if s['name']}
    if not found:
        return 'heading without a name', ''
    if len(found) > 1:
        return 'repeated label, names differ', ''
    name, own = found.pop(), names[address]
    if name == own:
        return 'same', ''
    spots = where.get(name, [])
    if len(spots) > 1:
        return 'ambiguous', ' '.join(key(s) for s in spots)
    if spots:
        return 'at another address', key(spots[0])
    if loose(name) == loose(own):
        return 'same except hamza', ''
    return 'not in the Summary', 'letters apart: %d' % distance(name, own)


def pair(a, b, names, heard):
    """Do two neighboring names keep their order? An exchange needs both to reverse."""
    x, y, p, q = names.get(a), names.get(b), heard.get(a), heard.get(b)
    if not x or not y or x == y:
        return 'unusable'
    if p is None and q is None:
        return 'both missing'
    if p is None or q is None:
        if p == x or q == y:
            return 'one missing, one in place'
        if p == y or q == x:
            return 'one missing, one reversed'
        return 'one missing, one different'
    if (p, q) == (x, y):
        return 'in place'
    if (p, q) == (y, x):
        return 'exchanged'
    return 'mixed'


def key(address):
    return '%d.%d' % address


def self_check():
    """Invented examples. A failure here means the script, not the text, is wrong."""
    assert join(['قال', 'و', 'لا', 'كتب']) == ['قال', 'ولا', 'كتب']
    assert form(['قال', 'و', 'لا'], 'قال', 'لا') == 'apart'
    assert form(['قال', 'ولا'], 'قال', 'لا') == 'together'
    assert verses(['قل', 'الله', 'اكتب', 'فوق']) == [(0, 3, 'اكتب')]
    assert invocations(['بسم', 'الله', 'الاكتب', 'الاكتب']) == [(0, 'اكتب')]
    assert heading(['[12', '5]']) == ('digits', 12, 5, 2)
    assert heading(['الباب', 'التاسع', 'والعشر', 'من', 'الواحد', 'السادس']) == \
        ('words', 6, 19, 6)
    names = {(1, 1): 'ا', (1, 2): 'ب'}
    assert pair((1, 1), (1, 2), names, {(1, 1): 'ب', (1, 2): 'ا'}) == 'exchanged'


def write(path, header, lines, tab=True):
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.writer(handle, delimiter='\t' if tab else ',', lineterminator='\n')
        writer.writerow(header)
        writer.writerows(lines)


def main():
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B study.py RAW OUT')
    self_check()
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    private = out / 'private'
    private.mkdir(parents=True, exist_ok=True)
    problems = []

    with (raw / 'records.csv').open(encoding='utf-8-sig', newline='') as handle:
        records = {r['pin']: r for r in csv.DictReader(handle)}

    def family(pin):
        return records.get(pin, {}).get('family') or pin

    texts = {SUMMARY: {}, LONG: {}}
    for pin, p, tokens in paragraphs(raw / 'forms.tsv'):
        if pin in texts:
            texts[pin][p] = tokens
    if not texts[SUMMARY] or not texts[LONG]:
        sys.exit('BB00016 or BB00003 is missing from forms.tsv')
    totals = {pin: {'words in forms.tsv': sum(map(len, text.values())),
                    'words in records.csv': records.get(pin, {}).get('words'),
                    'unknown in records.csv': records.get(pin, {}).get('unknown')}
              for pin, text in texts.items()}

    # 1. The Summary's rows, found by address and checked by their opening.
    rows = {}
    for u in N:
        for g in N:
            p = 46 + 20 * (u - 1) + g
            row = read_row(texts[SUMMARY].get(p, []))
            if row:
                row['paragraph'] = p
                rows[u, g] = row
    if len(rows) < 355:
        sys.exit('Only %d of 361 Summary rows were read. No comparison made.' % len(rows))
    if len(rows) < 361:
        problems.append('%d Summary rows unread' % (361 - len(rows)))
    addressed = {row['paragraph'] for row in rows.values()}
    stray = [p for p, t in texts[SUMMARY].items()
             if p >= 46 and p not in addressed and verses(clean(t)[1])]
    if stray:
        problems.append('%d Summary paragraphs have an opening outside the table' % len(stray))
    several = sum(row['openings'] > 1 for row in rows.values())
    if several:
        problems.append('%d Summary rows contain more than one opening' % several)
    no_cut = sum(row['cut'] is None for row in rows.values())
    if no_cut:
        problems.append('%d Summary rows lack من احد' % no_cut)

    names = {a: row['name'] for a, row in rows.items()}
    where = defaultdict(list)
    for a, name in names.items():
        where[name].append(a)

    group_headings = {}
    for u in N:
        tokens = texts[SUMMARY].get(46 + 20 * (u - 1), [])
        words = join(clean(tokens)[1])
        numbers = digits_in(tokens) + [ordinal(words, i) for i in range(len(words))]
        numbers = [n for n in numbers if n]
        group_headings[u] = ('missing' if not tokens else 'agrees' if u in numbers
                             else 'other number' if numbers else 'no number')

    # 2. Each detached و after من احد, tested by one equivalence.
    waw = [a for a in rows if rows[a]['after']]
    if not waw:
        sys.exit('No detached و after من احد was found. The premise is not reproduced.')
    seen = Counter()
    for row in rows.values():
        seen.update(set(row['words']) | set(join(row['words'])))
    recurring = {w for w, n in seen.items() if n >= 19} | {WAW}

    def mask(words):
        return tuple(w if w in recurring else '*' for w in words)

    plain = [row for row in rows.values() if not row['after'] and row['cut'] is not None]
    plain_frames = {mask(join(row['words'][row['cut']:])) for row in plain}
    contexts, tests = {}, {}
    for a in waw:
        row = rows[a]
        words, k = row['words'], row['after'][0]
        left = words[k - 1]
        after = words[k + 1] if k + 1 < len(words) else ''
        right = words[k + 2] if k + 2 < len(words) else None
        together = apart = 0
        if after:
            contexts[a] = (left, after)
            for b, other in rows.items():
                if b != a and other['cut'] is not None:
                    found = form(other['words'][other['cut'] - 2:], left, after, right)
                    together += found == 'together'
                    apart += found == 'apart'
        same_frame = mask(join(words[row['cut']:])) in plain_frames
        tests[a] = {'next is لا': after == 'لا', 'together': together, 'apart': apart,
                    'result': 'space only' if together and same_frame else 'unresolved'}
    if not contexts:
        sys.exit('Every detached و ends its row. The construction cannot be compared.')
    usual = Counter(contexts.values()).most_common(1)[0][0]

    def frames(unit):
        """Compare rows 5 and 6 of a group with the usual rows 5 and 6 of the others."""
        report = {}
        for label, shape in (('as written', list), ('after joining', join)):
            usual_row = {}
            for g in (5, 6):
                usual_row[g] = Counter(mask(shape(rows[u, g]['words'])) for u in N
                                       if u != unit and (u, g) in rows).most_common(1)[0]
            report[label] = {
                'groups sharing the usual row 5 and row 6': [usual_row[5][1], usual_row[6][1]],
                'usual rows 5 and 6 differ': usual_row[5][0] != usual_row[6][0],
                'distance to usual row 5 and row 6': {
                    key((unit, g)): [distance(mask(shape(rows[unit, g]['words'])),
                                              usual_row[h][0]) for h in (5, 6)]
                    for g in (5, 6) if (unit, g) in rows}}
        return report

    # 3. Headings and bodies of the long work, read separately.
    long = texts[LONG]
    sections, digit_order = read_sections(long)
    labeled = defaultdict(list)
    label_of = {}
    for section in sections:
        labeled[section['address']].append(section)
        for p in range(section['paragraph'], section['end']):
            label_of[p] = key(section['address'])
    heard = {}
    for a, group in labeled.items():
        found = {s['name'] for s in group if s['name']}
        if len(found) == 1:
            heard[a] = found.pop()
    called = defaultdict(list)
    for p in sorted(long):
        for _, name in invocations(clean(long[p])[1]):
            called[name].append(p)

    read = {'headings': len(sections), 'addresses': len(labeled),
            'with a name': sum(bool(s['name']) for s in sections),
            'same number': sum(s['name'] is not None and s['name'] == names.get(s['address'])
                               for s in sections),
            'one gate later': sum(
                s['name'] is not None
                and s['name'] == names.get((s['address'][0], s['address'][1] % 19 + 1))
                for s in sections)}
    usable = len(labeled) >= 158
    if not usable:
        problems.append('Too few BB00003 labels were read (%d). Do not use label comparisons.'
                        % len(labeled))
    for item, n in KNOWN.items():
        if read[item] != n:
            problems.append('BB00003 %s: %d here, %d in README.md' % (item, read[item], n))

    status = {(u, g): compare((u, g), labeled, names, where) for u in N for g in N}
    neighbors = {(u, g): pair((u, g), (u, g + 1), names, heard) for u in N for g in range(1, 19)}

    # 4. Quotations elsewhere, and the order of the same names in other works.
    watched = {names[a]: a for a in rows if len(where[names[a]]) == 1
               and (a[1] in (5, 6) or a in tests or a[0] in FOCUS)}
    followers = {after for _, after in contexts.values()}
    fused = {WAW + after for after in followers}
    related = {family(SUMMARY), family(LONG)}
    spacing, quoted = defaultdict(Counter), defaultdict(Counter)
    quoted_families = defaultdict(set)
    first, quotations = {}, []
    for pin, p, tokens in paragraphs(raw / 'forms.tsv'):
        places, words = clean(tokens)
        source = pin if pin in texts else records.get(pin, {}).get('panel') or 'unlisted'
        for k, w in enumerate(words):
            if w == WAW:
                if k + 1 < len(words) and words[k + 1] in followers:
                    spacing[source]['apart'] += 1
            elif w in fused:
                spacing[source]['together'] += 1
        if pin == SUMMARY:
            continue
        label = label_of.get(p, '') if pin == LONG else ''
        if 'قل' in words:
            found = verses(words)
            for n, (i, _, name) in enumerate(found):
                stop = found[n + 1][0] if n + 1 < len(found) else len(words)
                stop = min(stop, i + WINDOW)
                a = watched.get(name)
                shape = form(words[i:stop], *contexts.get(a, usual))
                quoted[source][shape] += 1
                if family(pin) not in related:
                    quoted_families[shape].add(family(pin))
                if a:
                    first.setdefault((pin, 'verse', a), (p, i))
                    quotations.append(('verse', a, pin, p, places[i], label, shape,
                                       ' '.join(tokens[places[i] - 1:places[stop - 1]])))
        if 'بسم' in words:
            for i, name in invocations(words):
                a = watched.get(name)
                if a and (pin, 'invocation', a) not in first:
                    first[pin, 'invocation', a] = (p, i)
                    quotations.append(('invocation', a, pin, p, places[i], label, '',
                                       ' '.join(tokens[places[i] - 1:places[i + 3]])))

    def order_elsewhere(unit):
        """Which of names 5 and 6 comes first in works that use both? A lead only."""
        report = {}
        for kind in ('invocation', 'verse'):
            inside, families = 'not both present', {'kept': set(), 'reversed': set()}
            for pin in sorted({k[0] for k in first}):
                x = first.get((pin, kind, (unit, 5)))
                y = first.get((pin, kind, (unit, 6)))
                if x and y:
                    direction = 'kept' if x < y else 'reversed'
                    if pin == LONG:
                        inside = direction
                    elif family(pin) not in related:
                        families[direction].add(family(pin))
            report[kind] = {LONG: inside, 'other families, order kept': len(families['kept']),
                            'other families, order reversed': len(families['reversed'])}
        return report

    # 5. The fixed reading of group XII.
    reproduced = set(waw) == CLAIMED
    exception = (12, 5) in tests and (12, 6) in rows and (12, 6) not in tests
    if not exception:
        verdict = 'exception at XII.5 not reproduced'
    elif usable and neighbors[12, 5] == 'exchanged':
        verdict = 'names exchanged between the lists'
    elif usable and neighbors[12, 5] == 'in place':
        verdict = 'names in place, only the detached waw is a row early'
    else:
        verdict = 'undetermined'

    def quotes_for(a):
        inside, outside = Counter(), defaultdict(set)
        for kind, b, pin, _, _, _, shape, _ in quotations:
            if kind == 'verse' and b == a:
                if pin == LONG:
                    inside[shape] += 1
                elif family(pin) not in related:
                    outside[shape].add(family(pin))
        return [inside['together'], inside['apart'],
                len(outside['together']), len(outside['apart'])]

    table = []
    for u in N:
        for g in N:
            a, row = (u, g), rows.get((u, g))
            test = tests.get(a, {})
            focus = [t for t, use in (('waw', a in tests), ('claimed', a in CLAIMED),
                                      ('5-6', g in (5, 6)), ('XI-XIII', u in FOCUS)) if use]
            table.append([
                46 + 20 * (u - 1) + g, u, g, ' '.join(focus),
                len(row['before']) if row else '', len(row['after']) if row else '',
                '' if not test else 'yes' if test['next is لا'] else 'no',
                test.get('together', ''), test.get('apart', ''), test.get('result', ''),
                status[a][0], status[a][1],
                ' '.join(str(s['paragraph']) for s in labeled.get(a, [])),
                len(called[names[a]]) if a in names else '',
                len(where[names[a]]) if a in names else '',
                *(quotes_for(a) if a in tests else [''] * 4)])
    write(out / 'keyed.csv', [
        'paragraph', 'unit', 'gate', 'focus', 'waw_before_min_ahad', 'waw_after_min_ahad',
        'next_word_is_la', 'summary_rows_together', 'summary_rows_apart', 'result',
        'long_name_status', 'long_name_detail', 'long_heading_paragraphs',
        'long_invocations_of_name', 'summary_rows_with_name', 'long_verses_together',
        'long_verses_apart', 'other_families_together', 'other_families_apart'], table, tab=False)

    results = {
        'summary': {
            'group XII': verdict,
            'group XII names 5 and 6': neighbors[12, 5],
            'nineteen positions as claimed': reproduced,
            'detached waw rows': len(waw),
            'next word is la': sum(t['next is لا'] for t in tests.values()),
            'space only': sum(t['result'] == 'space only' for t in tests.values()),
            'long work labels usable': usable,
            'problems': problems},
        'reading checks': {
            'totals': totals, 'summary rows': len(rows),
            'split names in rows': sum(r['split_name'] for r in rows.values()),
            'group headings of the Summary': dict(Counter(group_headings.values())),
            'group headings XI-XIII': {u: group_headings[u] for u in FOCUS},
            'long work here': read, 'long work in README.md': KNOWN, 'digit order': digit_order},
        'names by unit': {u: dict(Counter(status[u, g][0] for g in N)) for u in N},
        'names 5 and 6 by unit': {u: neighbors[u, 5] for u in N},
        'neighboring names': {
            'XI': dict(Counter(neighbors[11, g] for g in range(1, 19))),
            'XII': dict(Counter(neighbors[12, g] for g in range(1, 19))),
            'XIII': dict(Counter(neighbors[13, g] for g in range(1, 19))),
            'all units': dict(Counter(neighbors.values()))},
        'order of names 5 and 6 without labels': {u: order_elsewhere(u) for u in FOCUS},
        'recurring words in rows 5 and 6': {u: frames(u) for u in FOCUS},
        'verses elsewhere': {
            'verses': {s: dict(c) for s, c in sorted(quoted.items())},
            'unrelated families': {s: len(f) for s, f in sorted(quoted_families.items())}},
        'same joined words in running text': {s: dict(c) for s, c in sorted(spacing.items())},
        'dependence': {
            'both works in one catalogue family': family(SUMMARY) == family(LONG),
            'labels that simply follow the last by one': steps([s['address'] for s in sections]),
            'labels in all': len(sections),
            'headings that contain their section name': sum(
                s['name'] is not None and 'ال' + s['name']
                in clean(long[s['paragraph']][:s['size']])[1] for s in sections),
            'sections calling more than one name': sum(
                len({name for _, name in s['calls']}) > 1 for s in sections),
            'labels used more than once': sum(len(g) > 1 for g in labeled.values()),
            'names at more than one Summary address': sum(len(w) > 1 for w in where.values())}}
    with (out / 'results.json').open('w', encoding='utf-8') as handle:
        json.dump(results, handle, ensure_ascii=False, indent=1)
        handle.write('\n')

    # Private checks in the original script: headings, rows, bodies, quotations.
    write(private / 'headings.tsv', ['work', 'address', 'paragraph', 'text'],
          [[SUMMARY, u, 46 + 20 * (u - 1), ' '.join(texts[SUMMARY].get(46 + 20 * (u - 1), []))]
           for u in N] +
          [[LONG, key(s['address']), s['paragraph'],
            ' '.join(long[s['paragraph']][:s['size']])] for s in sections])
    write(private / 'rows.tsv', ['address', 'paragraph', 'name', 'places_of_waw', 'text'],
          [[key(a), row['paragraph'], row['name'],
            ' '.join(str(row['places'][k]) for k in row['after']),
            ' '.join(texts[SUMMARY][row['paragraph']])]
           for a, row in rows.items() if a in tests or a[1] in (5, 6) or a[0] in FOCUS])
    write(private / 'bodies.tsv',
          ['label', 'heading_paragraph', 'status', 'detail', 'summary_name', 'first_name',
           'all_names_called'],
          [[key(s['address']), s['paragraph'], *status[s['address']],
            names.get(s['address'], ''), s['name'] or '',
            ' '.join('%s@%d' % (name, p) for p, name in s['calls'])]
           for s in sections if s['address'][0] in FOCUS or s['address'][1] in (4, 5, 6, 7)])
    write(private / 'quotations.tsv',
          ['kind', 'summary_address', 'pin', 'family', 'paragraph', 'word', 'long_label',
           'form', 'text'],
          [[kind, key(a), pin, family(pin), p, place, label, shape, text]
           for kind, a, pin, p, place, label, shape, text in
           sorted(quotations, key=lambda q: (q[1], q[0], q[2], q[3], q[4]))])


if __name__ == '__main__':
    main()

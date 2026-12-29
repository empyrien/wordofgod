#!/usr/bin/env python3
"""Which word stands before kana in the cognate endings?

Usage: python3 -B study.py RAW OUT

Offline, standard library, Python 3.9. The rule is described in protocol.md.
Writes OUT/results.json (counts only, no source text) and
OUT/private/shortlist.tsv (source wording, for inspection).
"""
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from pathlib import Path

SUMMARY, LONG = 'BB00016', 'BB00003'
SLOTS = range(1, 20)
TARGET = (3, 11)
ADJACENT = (2, 4, 10, 12)
WINDOW = 55                      # the length used in extracts.md
QUL, ALLAH, FAWQ, BISM, KANA = 'قل', 'الله', 'فوق', 'بسم', 'كان'
READINGS = {'ان': 'an', 'وان': 'an', 'فان': 'an',
            'انه': 'annahu', 'وانه': 'annahu', 'فانه': 'annahu'}
CLASSES = ('an', 'annahu', 'other')
WEAK = set('اويءئؤ')
FOLD = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ى': 'ي',
                      'ی': 'ي', 'ک': 'ك', 'ة': 'ه', 'ۀ': 'ه', 'ە': 'ه'})

# Paragraphs quoted or described in the supplied notes.
EXPOSED = [(LONG, 2339, 2357), (LONG, 2821, 2821), (LONG, 3690, 3690),
           (LONG, 3740, 3740), (LONG, 3994, 3996), (LONG, 4391, 4394),
           (LONG, 4419, 4419), (LONG, 4927, 4928), (LONG, 5030, 5030),
           (LONG, 5114, 5114), (LONG, 5356, 5377),
           ('BB00005', 583, 583), ('BB00005', 611, 611), ('BB00005', 839, 839),
           ('BB00276', 4, 4), ('BB00373', 1, 9), ('BB00305', 3, 11),
           ('BB00539', 2, 2), ('BB00312', 10, 10), ('BB00271', 2, 2)]

_cache = {}


def fold(word):
    """Search spelling: no marks, joined alif, ya, kaf and final ha forms."""
    if word not in _cache:
        s = unicodedata.normalize('NFKC', word).translate(FOLD)
        _cache[word] = ''.join(c for c in s if c != 'ـ'
                               and unicodedata.category(c)[0] in 'LN')
    return _cache[word]


def skeleton(word):
    """Strong letters only, with a doubled letter written once."""
    out = []
    for c in word:
        if c not in WEAK and (not out or out[-1] != c):
            out.append(c)
    return ''.join(out)


class Text:
    """One record as a flat run of words with source coordinates."""

    def __init__(self, rows):
        self.raw, self.norm, self.pos = [], [], []
        for par, words in rows:
            for i, w in enumerate(words, 1):
                f = fold(w)
                if f:
                    self.raw.append(w)
                    self.norm.append(f)
                    self.pos.append((par, i))


def stream(path, only=None):
    """Yield (pin, [(paragraph, words), ...]) for each contiguous record."""
    pin, rows = None, []
    with open(path, encoding='utf-8') as f:
        for line in f:
            head = line.split('\t', 1)[0]
            if only is not None and head not in only:
                continue
            parts = line.rstrip('\r\n').split('\t')
            if len(parts) < 3:
                continue
            words = [w for w in parts[2:] if w]
            if not words:
                continue
            if head != pin:
                if rows:
                    yield pin, rows
                pin, rows = head, []
            rows.append((int(parts[1]), words))
    if rows:
        yield pin, rows


def cognates(words, root):
    return (len(words) == 3 and root != ''
            and all(len(w) >= 3 and skeleton(w) == root for w in words))


def endings(t, start, stop, root):
    """Every kana in the span that is followed by three cognates of the name.

    The word before kana is not consulted.
    """
    n = t.norm
    return [k for k in range(start + 1, min(stop, len(n)) - 3)
            if n[k] == KANA and cognates(n[k + 1:k + 4], root)]


def reading(t, k):
    return READINGS.get(t.norm[k - 1], 'other')


def word_before(t, k):
    """The word before the tested word, passing over a separate waw."""
    j = k - 2
    if j >= 0 and t.norm[j] == 'و':
        j -= 1
    return t.norm[j] if j >= 0 else ''


def has_waw(t, k):
    return t.norm[k - 1].startswith('و') or (k >= 2 and t.norm[k - 2] == 'و')


def context(t, k):
    return ' '.join(t.raw[max(0, k - 9):k + 4])


def exposed(pin, par):
    return any(pin == p and lo <= par <= hi for p, lo, hi in EXPOSED)


def group(slot):
    if slot in TARGET:
        return 'target'
    return 'adjacent' if slot in ADJACENT else 'rest'


# ---------------------------------------------------------------- the Summary

def read_summary(rows):
    by = defaultdict(list)
    for par, words in rows:
        by[par].extend(words)
    table = {}
    for u in SLOTS:
        for g in SLOTS:
            par = 46 + 20 * (u - 1) + g
            t = Text([(par, by.get(par, []))])
            n = t.norm
            i = next((i for i in range(len(n) - 3) if n[i] == QUL
                      and n[i + 1] == ALLAH and n[i + 3] == FAWQ), None)
            if i is None:
                continue
            name = n[i + 2]
            ks = [k for k in range(1, len(n)) if n[k] == KANA]
            k = ks[-1] if ks else None
            table[(u, g)] = {
                'par': par, 'name': name, 'triple': tuple(n[-3:]),
                'reading': reading(t, k) if k else 'other',
                'before': word_before(t, k) if k else '',
                'waw': bool(k) and has_waw(t, k),
                'rule_finds_it': bool(endings(t, i + 3, len(n), skeleton(name)))}
    return table


def check_rows(table):
    """Compare with the supplied rows.csv from the paired-leaves diagnostic."""
    path = Path(__file__).resolve().parent.parent / 'paired-leaves' / 'diagnostic' / 'by_row.csv'
    if not path.is_file():
        return 'rows.csv not beside script'
    tally = Counter()
    with open(path, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            row = table.get((int(r['group']), int(r['slot'])))
            if row is None:
                tally['address missing'] += 1
                continue
            flag = 'an' if r['has_an'] == '1' else (
                'annahu' if r['has_anna_hu'] == '1' else 'other')
            tally['reading agrees' if flag == row['reading']
                  else 'reading differs'] += 1
            tally['waw agrees' if (r['has_waw'] == '1') == row['waw']
                  else 'waw differs'] += 1
    return dict(tally)


# ------------------------------------------------------------ the longer work

def sections(t):
    """Runs opened by bism Allah A A, up to a doubled name that differs."""
    n, runs = t.norm, []
    for i in range(len(n) - 3):
        a = n[i + 2]
        if (n[i] == BISM and n[i + 1] == ALLAH and a == n[i + 3]
                and a.startswith('ال') and len(a) > 3 and a != ALLAH):
            if runs and runs[-1][1] == a[2:]:
                continue
            runs.append((i, a[2:]))
    stops = [i for i, _ in runs[1:]] + [len(n)]
    return [(i, name, stop) for (i, name), stop in zip(runs, stops)]


def printed_numbers(t, i):
    """Two numbers 1-19 in the nearest of this and three earlier paragraphs."""
    par, found, j = t.pos[i][0], defaultdict(list), i - 1
    while j >= 0 and t.pos[j][0] >= par - 3:
        for d in reversed(re.findall(r'\d+', t.raw[j])):
            if 1 <= int(d) <= 19:
                found[t.pos[j][0]].append(int(d))
        j -= 1
    for p in sorted(found, reverse=True):
        if len(found[p]) == 2:
            return tuple(reversed(found[p]))
    return None


def old_rule(t, start, stop):
    """The earlier anchor: first annahu kana after the name."""
    n = t.norm
    return next((i + 1 for i in range(start, min(stop, len(n)) - 4)
                 if n[i] == 'انه' and n[i + 1] == KANA), None)


def read_long(t, summary, names, shortlist):
    units, notes, order = {}, Counter(), []
    for start, name, stop in sections(t):
        notes['sections'] += 1
        par = t.pos[start][0]
        row = {'part': 'long', 'pin': LONG, 'paragraph': par, 'name': name}
        where = names.get(name, [])
        if len(where) != 1:
            why = 'ambiguous name' if where else 'name not in Summary'
            notes[why] += 1
            shortlist.append(dict(row, reading=why))
            continue
        addr = where[0]
        order.append(addr)
        printed = printed_numbers(t, start)
        heading = ('absent' if printed is None else
                   'unit-gate' if printed == addr else
                   'gate-unit' if printed == addr[::-1] else 'neither')
        notes['printed numbers: ' + heading] += 1
        hits = endings(t, start + 4, stop, skeleton(name))
        old = old_rule(t, start + 4, stop)
        row.update(unit=addr[0], gate=addr[1], group=group(addr[1]),
                   heading=heading)
        if addr in units:
            notes['repeat section'] += 1
            units[addr]['repeats'] += 1
            row['reading'] = 'repeat section'
            if hits:
                row.update(written=t.raw[hits[0] - 1],
                           context=context(t, hits[0]))
            shortlist.append(row)
            continue
        unit = {'reading': 'no ending', 'before': '', 'waw': False,
                'exposed': exposed(LONG, par), 'repeats': 0, 'mixed': False,
                'old': 'none' if old is None else 'no neutral ending',
                'old_match': False, 'new_match': False}
        want = summary[addr]['triple']
        if old is not None:
            unit['old_match'] = tuple(t.norm[old + 1:old + 4]) == want
        if hits:
            k = hits[0]
            kinds = {reading(t, h) for h in hits}
            unit.update(reading=reading(t, k), before=word_before(t, k),
                        waw=has_waw(t, k), mixed=len(kinds) > 1,
                        exposed=exposed(LONG, t.pos[k][0]) or unit['exposed'],
                        new_match=tuple(t.norm[k + 1:k + 4]) == want)
            if old is not None:
                unit['old'] = ('same' if old == k else
                               'later' if old > k else 'earlier')
            row.update(paragraph=t.pos[k][0], word=t.pos[k][1],
                       written=t.raw[k - 1], context=context(t, k))
        units[addr] = unit
        row.update(reading=unit['reading'], endings=len(hits),
                   mixed=unit['mixed'], exposed=unit['exposed'],
                   old_rule=unit['old'])
        shortlist.append(row)
    pairs = list(zip(order, order[1:]))
    notes['neighbouring sections'] = len(pairs)
    notes['neighbouring sections in Summary order'] = sum(a < b for a, b in pairs)
    return units, dict(notes)


# ---------------------------------------------------------------- comparisons

def upper_tail(a, row, col, total):
    """Chance of a or more marked items in a draw of size row."""
    return (sum(comb(col, x) * comb(total - col, row - x)
                for x in range(a, min(row, col) + 1)) / comb(total, row))


def pair_rank(cells):
    all_an = sum(cells[g]['an'] for g in SLOTS)
    all_n = all_an + sum(cells[g]['annahu'] for g in SLOTS)
    gaps = {}
    for pair in combinations(SLOTS, 2):
        an = sum(cells[g]['an'] for g in pair)
        n = an + sum(cells[g]['annahu'] for g in pair)
        if n and all_n > n:
            gaps[pair] = an / n - (all_an - an) / (all_n - n)
    if TARGET not in gaps:
        return None
    own = gaps[TARGET]
    return {'pairs': len(gaps), 'gap': round(own, 4),
            'at_least_as_large': sum(v >= own - 1e-12 for v in gaps.values())}


def compare(units, local_an, local_known):
    """units: {(unit, gate): {'reading', 'before'}}"""
    cells = {g: Counter() for g in SLOTS}
    for (_, g), x in units.items():
        cells[g][x['reading']] += 1
    table = {name: Counter() for name in ('target', 'adjacent', 'rest')}
    for g in SLOTS:
        table[group(g)].update(cells[g])
    two = {a: x for a, x in units.items() if x['reading'] in ('an', 'annahu')}
    total = len(two)
    total_an = sum(x['reading'] == 'an' for x in two.values())
    row = table['target']['an'] + table['target']['annahu']
    neighbours = Counter()
    for (u, g), x in two.items():
        if g in TARGET:
            for h in (g - 1, g + 1):
                if (u, h) in two:
                    neighbours['target %s, neighbour %s' % (
                        x['reading'], two[(u, h)]['reading'])] += 1
    right = {
        'gate': sum((g in TARGET) == (x['reading'] == 'an')
                    for (_, g), x in two.items()),
        'word before': sum((x['before'] in local_an) == (x['reading'] == 'an')
                           for x in two.values()),
        'always annahu': total - total_an}
    out = {
        'by_slot': {str(g): dict(cells[g]) for g in SLOTS},
        'by_group': {k: dict(v) for k, v in table.items()},
        'an_or_annahu': total, 'an': total_an, 'target_endings': row,
        'exact_tail': (upper_tail(table['target']['an'], row, total_an, total)
                       if total and row else None),
        'pair_rank': pair_rank(cells), 'neighbours': dict(neighbours),
        'correct': right,
        'word_before_known_from_summary': sum(
            x['before'] in local_known for x in two.values())}
    out['outcome'] = outcome(out, table['target']['an'])
    return out


def outcome(r, target_an):
    """The reading fixed in protocol.md."""
    if r['target_endings'] < 10 or r['an_or_annahu'] < 60:
        return 'too few endings'
    rank, right = r['pair_rank'], r['correct']
    if (2 * target_an >= r['target_endings'] and r['exact_tail'] <= 0.01
            and rank and rank['at_least_as_large'] <= 8
            and right['gate'] > right['always annahu']
            and right['gate'] > right['word before']):
        return 'gate choice carried'
    return 'carry-over not shown'


# ---------------------------------------------------------------- other works

def read_others(path, meta, skip, names, shortlist):
    seen, wording = set(), set()
    notes = Counter()
    table = {name: Counter() for name in ('target', 'adjacent', 'rest')}
    target_names, target_families = set(), set()
    frames, base = set(), defaultdict(Counter)
    for pin, rows in stream(path):
        family, panel = meta.get(pin, (pin, pin[:2], 0))[:2]
        if family in skip or pin in (SUMMARY, LONG):
            continue
        t = Text(rows)
        n = t.norm
        starts = []
        for i, w in enumerate(n):
            if w == QUL and i + 3 < len(n):
                if n[i + 1] == ALLAH and n[i + 3] == FAWQ:
                    starts.append(i)
            elif w == KANA and i:
                three = n[i + 1:i + 4]
                root = skeleton(three[0]) if len(three) == 3 else ''
                if (len(root) >= 2 and len(set(three)) > 1
                        and cognates(three, root)):
                    key = (family, tuple(three))
                    if key not in frames:
                        frames.add(key)
                        base[panel][reading(t, i)] += 1
        for j, i in enumerate(starts):
            notes['starts'] += 1
            name = n[i + 2]
            where = names.get(name, [])
            if len(where) != 1:
                notes['ambiguous name' if where else 'name not in Summary'] += 1
                continue
            stop = i + 4 + WINDOW
            if j + 1 < len(starts):
                stop = min(stop, starts[j + 1])
            hits = endings(t, i + 3, stop, skeleton(name))
            if not hits:
                notes['no ending'] += 1
                continue
            k, addr = hits[0], where[0]
            words = tuple(n[i:k + 4])
            if (family, name) in seen:
                status = 'repeat in family'
            elif words in wording:
                status = 'same wording elsewhere'
            else:
                status = 'counted'
                table[group(addr[1])][reading(t, k)] += 1
                if addr[1] in TARGET:
                    target_names.add(name)
                    target_families.add(family)
            seen.add((family, name))
            wording.add(words)
            notes[status] += 1
            shortlist.append({
                'part': 'other', 'pin': pin, 'paragraph': t.pos[k][0],
                'word': t.pos[k][1], 'unit': addr[0], 'gate': addr[1],
                'group': group(addr[1]), 'reading': reading(t, k),
                'written': t.raw[k - 1], 'name': name, 'endings': len(hits),
                'exposed': exposed(pin, t.pos[k][0]), 'status': status,
                'context': context(t, k)})
    enough = len(target_names) >= 5 and len(target_families) >= 3
    return {'notes': dict(notes),
            'by_group': {k: dict(v) for k, v in table.items()},
            'target_names': len(target_names),
            'target_families': len(target_families),
            'enough_to_compare': enough,
            'all_cognate_endings_by_panel': {
                p: {c: base[p][c] for c in CLASSES} for p in sorted(base)}}


# ----------------------------------------------------------------------- main

FIELDS = ['part', 'status', 'group', 'unit', 'gate', 'pin', 'paragraph', 'word',
          'reading', 'written', 'name', 'endings', 'mixed', 'exposed',
          'old_rule', 'heading', 'context']


def write(out, results, shortlist):
    with open(out / 'results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=1, sort_keys=True)
        f.write('\n')
    rank = {'target': 0, 'adjacent': 1, 'rest': 2}
    shortlist.sort(key=lambda r: (r['part'], rank.get(r.get('group'), 3),
                                  r.get('gate', 0), r.get('unit', 0),
                                  r['pin'], r['paragraph']))
    private = out / 'private'
    private.mkdir(parents=True, exist_ok=True)
    with open(private / 'shortlist.tsv', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, FIELDS, delimiter='\t', restval='',
                           lineterminator='\n')
        w.writeheader()
        w.writerows(shortlist)
    print(results['status'])


def main():
    if len(sys.argv) != 3:
        sys.exit('usage: study.py RAW OUT')
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    shortlist = []
    meta = {}
    with open(raw / 'records.csv', encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            meta[r['pin']] = (r['family'], r['panel'], int(r['words'] or 0))

    main_rows = defaultdict(list)
    for pin, rows in stream(raw / 'forms.tsv', {SUMMARY, LONG}):
        main_rows[pin].extend(rows)
    summary = read_summary(main_rows[SUMMARY])
    results = {
        'word_totals': {
            p: {'forms': sum(len(w) for _, w in main_rows[p]),
                'records.csv': meta.get(p, ('', '', None))[2]}
            for p in (SUMMARY, LONG)},
        'summary_addresses_found': len(summary)}
    if len(summary) < 355 or not main_rows[LONG]:
        results['status'] = 'stopped: Summary addresses or longer work not found'
        write(out, results, shortlist)
        return

    names = defaultdict(list)
    for addr in sorted(summary):
        names[summary[addr]['name']].append(addr)
    names = dict(names)
    by_slot = {g: Counter() for g in SLOTS}
    for (_, g), x in summary.items():
        by_slot[g][x['reading']] += 1
        by_slot[g]['with waw'] += x['waw']
        by_slot[g]['ending found by rule'] += x['rule_finds_it']
    said_an = {x['before'] for x in summary.values() if x['reading'] == 'an'}
    said_annahu = {x['before'] for x in summary.values()
                   if x['reading'] == 'annahu'}
    results['summary'] = {
        'by_slot': {str(g): dict(by_slot[g]) for g in SLOTS},
        'names_at_more_than_one_address': sum(len(v) > 1 for v in names.values()),
        'words_only_before_an': len(said_an - said_annahu),
        'words_before_both': len(said_an & said_annahu),
        'against_rows_csv': check_rows(summary)}

    text = Text(main_rows[LONG])
    units, notes = read_long(text, summary, names, shortlist)
    local_an, known = said_an - said_annahu, said_an | said_annahu
    clean = {a: x for a, x in units.items()
             if not x['exposed'] and not x['mixed'] and not x['repeats']}
    old = {name: Counter() for name in ('target', 'adjacent', 'rest')}
    for (_, g), x in units.items():
        c = old[group(g)]
        c['neutral %s / old rule %s' % (x['reading'], x['old'])] += 1
        c['old rule gives the three Summary words'] += x['old_match']
        c['neutral rule gives the three Summary words'] += x['new_match']
    waw = Counter(g for (_, g), x in units.items() if x['waw'])
    results['long'] = {
        'notes': notes, 'addresses_with_a_section': len(units),
        'mixed_sections': sum(x['mixed'] for x in units.values()),
        'exposed_sections': sum(x['exposed'] for x in units.values()),
        'waw_by_slot': {str(g): waw[g] for g in SLOTS},
        'earlier_anchor': {k: dict(v) for k, v in old.items()},
        'primary': compare(units, local_an, known),
        'without_exposed_mixed_or_repeated': compare(clean, local_an, known)}

    skip = {meta.get(p, (p,))[0] for p in (SUMMARY, LONG)}
    results['others'] = read_others(raw / 'forms.tsv', meta, skip, names,
                                    shortlist)
    found = sum(x['rule_finds_it'] for (_, g), x in summary.items()
                if g in TARGET)
    results['rule_finds_target_endings_in_summary'] = found
    results['status'] = ('ending rule misses the known cases' if found < 19
                         else results['long']['primary']['outcome'])
    write(out, results, shortlist)


if __name__ == '__main__':
    main()

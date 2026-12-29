"""Recount the original paths with each detached waw attached to the next word.

Usage: python3 -B test.py RAW OUT
RAW needs forms-index.tsv, records.tsv, forms.tsv and sites.csv.gz.
Only the receiving side is recounted. See protocol.md for the fixed rules.
"""
from array import array
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import csv
import gzip
import io
import sys
import unicodedata

TABLE_SHA = '76441a3ede6681b488d73dc02af6c110590b80ac18dfa44375073dbb4345e479'
WAW = 'و'
SIX = (30, 30, 5, 1, 30, 1)
PRINTED = (1, 30, 30, 5, 1, 30, 1, 100, 4, 60, 1, 30, 1, 70, 30, 10, 102, 66)
PRINTED_AT = [1, 31, 61, 66, 67, 97, 98, 198, 202, 262, 263, 293,
              294, 364, 394, 404, 506, 572]
SETS = ('all', 'contains', 'begins', 'para29', 'printed')
MADE = ('checks.csv', 'paths.csv', 'focus.csv', 'counts.csv', 'exits.csv',
        'waw_forms.csv', 'read', 'hold')

INSTRUCTIONS = """\
Each line holds a card number and twelve written words in Arabic or Persian.
Some cards may be ordinary prose. Some may have no connected sense.

Read the words in the order given. Do not reorder, remove, add or respell any.
A card may begin or end in the middle of a sentence. The conjunction waw may
stand alone or be attached to the next word. Neither counts as an error.
Work alone and do not look anything up.

Return every card once, one line each, with five fields separated by tabs:

card   the card number
mark   clear     at least eight consecutive words, the last of them word 12,
                 read together and you can explain every join between them
       doubtful  the same, with exactly one uncertain join
       none      anything else
first  the number of the word where that stretch begins, blank for none
gloss  a literal English rendering that shows who does what, blank for none
known  any quotation or set formula you recognize, otherwise blank
"""


def need(ok, message):
    if not ok:
        raise SystemExit('stopped: ' + message)


def h(s):
    return sha256(s.encode('utf8')).hexdigest()


def ints(s):
    return [int(x) for x in s.split()]


def dump(path, header, rows):
    with path.open('w', encoding='utf8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def walk(steps, room):
    """Return the running counts that fit in room and why counting stopped."""
    at, total = [], 0
    for x in steps:
        if x <= 0:
            return at, 'zero step'
        total += x
        if total > room:
            return at, 'left work'
        at.append(total)
    return at, 'complete' if len(steps) == 24 else 'source ended'


def join(ends, waw):
    """End a unit at every word except a waw that has a word after it.

    A waw never crosses a paragraph end. Returns the zero-based last token of
    each unit and the cumulative unit count at each paragraph end.
    """
    last, uends = array('q'), [0]
    for a, b in zip(ends, ends[1:]):
        last.extend(t for t in range(a, b) if not waw[t] or t == b - 1)
        uends.append(len(last))
    return last, uends


def span(work, unit):
    """First and last zero-based tokens of a one-based unit of the work."""
    last = work['last']
    return (last[unit - 2] + 1 if unit > 1 else 0), last[unit - 1]


def rival(steps):
    """The rearrangement in screen.py, with the same digest label."""
    label = 'continuous/permute/' + ','.join(map(str, steps)) + '/'
    movable = [j for j, x in enumerate(steps) if j != 0 and x != 1]
    order = sorted(movable, key=lambda j: h(label + str(j)))
    out = list(steps)
    for j, k in zip(movable, order):
        out[j] = steps[k]
    need(out[0] == steps[0] and sorted(out) == sorted(steps), 'rival steps')
    need([x == 1 for x in out] == [x == 1 for x in steps], 'rival unit steps')
    return out


def toy():
    """A W B W W C | D W  becomes  A, WB, WWC | D, W."""
    last, uends = join([0, 6, 8], [0, 1, 0, 1, 1, 0, 0, 1])
    need(list(last) == [0, 2, 5, 6, 7] and uends == [0, 3, 5], 'toy joining')
    need(span({'last': last}, 3) == (3, 5), 'toy span')
    need(walk([5, 6, 4, 10], 25) == ([5, 11, 15, 25], 'source ended'), 'toy walk')
    need(walk([5, 6, 4, 10], 24) == ([5, 11, 15], 'left work'), 'toy exit')
    need(list(accumulate(PRINTED)) == PRINTED_AT, 'printed offsets')


def read_sites(raw):
    path = raw / 'sites.csv.gz'
    need(path.is_file(), 'RAW/sites.csv.gz is required')
    data = path.read_bytes()
    need(sha256(data).hexdigest() == TABLE_SHA, 'sites.csv.gz has another digest')
    text = gzip.decompress(data).decode('utf8')
    table = list(csv.DictReader(io.StringIO(text, newline='')))
    sites = [r for r in table if len(r['continuous'].split()) >= 18]
    need(len(sites) == 9257, 'expected 9,257 rows with room for 18')
    need(len({r['id'] for r in sites}) == len(sites), 'route ids repeat')
    return table, sites


def read_records(raw, sites):
    value, waws = {}, set()
    with (raw / 'forms-index.tsv').open(encoding='utf8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line:
                continue
            i, n, word = line.split('\t')
            value[i] = int(n)
            if word == WAW:
                waws.add(i)
    need(waws and all(value[i] == 6 for i in waws), 'waw missing or not worth 6')
    targets = {r['target'] for r in sites}
    wanted = targets | {r['source'] for r in sites}
    works = {}
    with (raw / 'records.tsv').open(encoding='utf8') as f:
        for line in f:
            if line.partition(' ')[0] not in wanted:
                continue
            p = line.split()
            n = int(p[4])
            ends = [0] + [int(x) for x in p[5:5 + n]]
            ids = p[6 + n:]
            need(len(ids) == int(p[5 + n]) == ends[-1], p[0] + ' token count')
            work = dict(family=p[1], lang=p[2], ends=ends,
                        values=[value[i] for i in ids])
            if p[0] in targets:
                work['waw'] = bytearray(i in waws for i in ids)
                work['last'], work['uends'] = join(ends, work['waw'])
            works[p[0]] = work
    need(wanted == set(works), 'records.tsv lacks a needed work')
    return works, len(waws)


def trace(r, works):
    """Replay one original path, then recount it. Coordinates only."""
    s, t = works[r['source']], works[r['target']]
    where = 'route ' + r['id'] + ' '
    i, j = int(r['start']) - 1, int(r['paragraph'])
    base = t['ends'][j - 1]
    size = t['ends'][j] - base
    need(s['family'] == r['family'] != r['target'] == t['family'], where + 'family')
    need(s['ends'][int(r['source_paragraph']) - 1] + int(r['word']) - 1 == i,
         where + 'source location')
    need(int(r['base']) == base and int(r['size']) == size, where + 'paragraph')
    steps = s['values'][i:i + 24]
    old, old_stop = walk(steps, t['ends'][-1] - base)
    need(old == ints(r['continuous']) and old[11] <= size, where + 'path')
    need(steps[:12] == ints(r['steps'])[:12], where + 'steps')
    need(old[:12] == ints(r['positions'])[:12], where + 'positions')

    ubase = t['uends'][j - 1]
    units = t['uends'][j] - ubase
    new, new_stop = walk(steps, t['uends'][-1] - ubase)
    inside = sum(c <= units for c in new[:12])
    if inside < 12:
        outcome = 'left paragraph'
    elif len(new) < 18:
        outcome = 'left work'
    else:
        outcome = 'kept'
    same = []
    for c in new[:12]:
        lo, hi = span(t, ubase + c)
        same.append(lo <= base + c - 1 <= hi)
    same += [False] * (12 - len(same))
    shift = ''
    if len(new) >= 12:
        shift = span(t, ubase + new[11])[1] - (base + new[11] - 1)

    sets = {'all'}
    if any(tuple(steps[k:k + 6]) == SIX for k in range(7)):
        sets.add('contains')
    if tuple(steps[:6]) == SIX:
        sets.add('begins')
    if r['target'] == 'BH00002' and j == 29:
        sets.add('para29')
        if tuple(steps[:18]) == PRINTED:
            sets.add('printed')
    return dict(id=r['id'], source=r['source'], source_paragraph=r['source_paragraph'],
                word=r['word'], target=r['target'], paragraph=j, lang=t['lang'],
                base=base, ubase=ubase, size=size, units=units, steps=steps,
                old=old, old_stop=old_stop, new=new, new_stop=new_stop,
                inside=inside, outcome=outcome, same=sum(same),
                change=same.index(False) + 1 if False in same else '',
                shift=shift, sets=sets)


def bare(word):
    return ''.join(c for c in word if unicodedata.category(c) == 'Lo')


def read_forms(raw, works, targets, keep):
    """Check every receiving paragraph. Keep written words only where needed."""
    words = {pin: [''] * works[pin]['ends'][-1] for pin in keep}
    seen, spelled = set(), Counter()
    with (raw / 'forms.tsv').open(encoding='utf8') as f:
        for line in f:
            pin, _, rest = line.rstrip('\n').partition('\t')
            if pin not in targets:
                continue
            para, *row = rest.split('\t')
            row = [w for w in row if w]
            if not row:
                continue
            j, work = int(para), works[pin]
            where = pin + ' paragraph ' + para
            need(1 <= j < len(work['ends']) and (pin, j) not in seen, where)
            a, b = work['ends'][j - 1], work['ends'][j]
            need(len(row) == b - a, where + ' length')
            seen.add((pin, j))
            for word, flag in zip(row, work['waw'][a:b]):
                if flag or (WAW in word and bare(word) == WAW):
                    spelled[word, 'yes' if flag else 'no'] += 1
            if pin in keep:
                words[pin][a:b] = row
    for pin in targets:
        ends = works[pin]['ends']
        for j in range(1, len(ends)):
            need(ends[j] == ends[j - 1] or (pin, j) in seen,
                 pin + ' paragraph ' + str(j) + ' missing from forms.tsv')
    return words, spelled


def places(x, works, counting, order):
    """Counts and token spans of all selections that fit in the work."""
    t, n = works[x['target']], len(x['old'])
    steps = x['steps'][:n]
    if order == 'rival':
        steps = rival(steps[:12]) + steps[12:]
    if counting == 'detached':
        room = t['ends'][-1] - x['base']
        counts = [c for c in accumulate(steps) if c <= room]
        return counts, [(x['base'] + c - 1,) * 2 for c in counts]
    room = t['uends'][-1] - x['ubase']
    counts = [c for c in accumulate(steps) if c <= room]
    return counts, [span(t, x['ubase'] + c) for c in counts]


def cite(spans):
    return ' '.join(str(a + 1) if a == b else '%d-%d' % (a + 1, b + 1)
                    for a, b in spans)


def write_out(words, spans):
    text = ' '.join(''.join(words[a:b + 1]) for a, b in spans)
    need(len(text.split()) == len(spans), 'a written word contains a space')
    return text


def make_decks(cases, works, words):
    """Two decks. An original order and its rival under the same counting always
    go to different decks. Alternate cases swap which deck gets which pair."""
    hands = {'A': defaultdict(list), 'B': defaultdict(list)}

    def put(deck, role, name, spans):
        x = cases[name][0]
        hands[deck][write_out(words[x['target']], spans)].append((role, name, spans))

    names = sorted(cases, key=lambda s: h('waw/v1/case/' + s))
    for n, name in enumerate(names):
        x = cases[name][0]
        one, two = ('A', 'B') if n % 2 == 0 else ('B', 'A')
        for deck, counting, order in ((one, 'detached', 'order'),
                                      (one, 'joined', 'rival'),
                                      (two, 'detached', 'rival'),
                                      (two, 'joined', 'order')):
            spans = places(x, works, counting, order)[1][:12]
            put(deck, counting + ' ' + order, name, spans)
    for n in range(16):
        name = names[n % len(names)]
        x = cases[name][0]
        t = works[x['target']]
        seed = '%d/%s' % (n, name)
        first = x['ubase'] + 1 + int(h('waw/v1/prose/' + seed), 16) % (x['units'] - 11)
        run = [span(t, u) for u in range(first, first + 12)]
        mix = sorted(run, key=lambda s: h('waw/v1/mixed/%s/%d' % (seed, s[0])))
        one, two = ('A', 'B') if n < 8 else ('B', 'A')
        put(one, 'prose', name, run)
        put(two, 'mixed', name, mix)

    decks, key = {}, []
    for deck, hand in hands.items():
        texts = sorted(hand, key=lambda s: h('waw/v1/card/' + s))
        decks[deck] = []
        for n, text in enumerate(texts, 1):
            card = '%s%02d' % (deck, n)
            decks[deck].append(card + '\t' + text + '\n')
            for role, name, spans in hand[text]:
                x = cases[name][0]
                tie = rival(x['steps'][:12]) == x['steps'][:12]
                key.append([card, role, ' '.join(y['id'] for y in cases[name]),
                            x['target'], x['paragraph'], 'yes' if tie else 'no',
                            cite(spans), h(text)])
    return decks, key


def main(raw, out):
    toy()
    out.mkdir(parents=True, exist_ok=True)
    need(not any((out / n).exists() for n in MADE), 'OUT already holds results')
    table, sites = read_sites(raw)
    works, waw_ids = read_records(raw, sites)
    rows = [trace(r, works) for r in sites]
    targets = {x['target'] for x in rows}
    core = [x for x in rows if x['sets'] & {'begins', 'printed'}]
    words, spelled = read_forms(raw, works, targets, {x['target'] for x in core})

    member = {n: [x for x in rows if n in x['sets']] for n in SETS}
    checks = [
        ('eligible paths replayed', 9257, len(rows), len(rows) == 9257),
        ('openings that begin with the six', 19, len(member['begins']),
         len(member['begins']) == 19),
        ('openings that contain the six', 81, len(member['contains']),
         len(member['contains']) == 81),
    ]
    n = len({x['target'] for x in member['contains']})
    checks.append(('receiving works of those 81', 15, n, n == 15))
    n = len(member['printed'])
    checks.append(('printed path at BH00002 paragraph 29', '1 or more', n, n > 0))
    n = sum(len(x['new']) > len(x['old']) for x in rows)
    checks.append(('paths that gained room', 0, n, n == 0))
    good = all(c[3] for c in checks)
    final = sum(works[p]['waw'][b - 1] for p in targets
                for a, b in zip(works[p]['ends'], works[p]['ends'][1:]) if b > a)
    notes = [
        ('table rows set aside for under 18 places', len(table) - len(sites)),
        ('index entries spelled as bare waw', waw_ids),
        ('receiving works', len(targets)),
        ('tokens in receiving works', sum(works[p]['ends'][-1] for p in targets)),
        ('detached waws in receiving works', sum(sum(works[p]['waw']) for p in targets)),
        ('of these ending a paragraph and left alone', final),
        ('all routes at BH00002 paragraph 29', len(member['para29'])),
        ('route ids of the printed path', ' '.join(x['id'] for x in member['printed'])),
    ]
    dump(out / 'checks.csv', 'check expected observed ok',
         [[a, b, c, 'yes' if d else 'no'] for a, b, c, d in checks]
         + [[a, '', c, 'reported'] for a, c in notes])

    dump(out / 'paths.csv',
         'route sets source source_paragraph source_word target paragraph lang '
         'paragraph_tokens paragraph_units detached_fit detached_stop joined_fit '
         'joined_stop joined_inside_of_12 outcome same_word_of_12 first_change '
         'token_shift_at_12',
         [[x['id'], ' '.join(s for s in SETS if s in x['sets']), x['source'],
           x['source_paragraph'], x['word'], x['target'], x['paragraph'], x['lang'],
           x['size'], x['units'], len(x['old']), x['old_stop'], len(x['new']),
           x['new_stop'], x['inside'], x['outcome'], x['same'], x['change'],
           x['shift']] for x in rows])

    focus = []
    for x in rows:
        if x['sets'] & {'contains', 'para29'}:
            for counting in ('detached', 'joined'):
                for order in ('order', 'rival'):
                    counts, spans = places(x, works, counting, order)
                    focus.append([x['id'], ' '.join(s for s in SETS if s in x['sets']),
                                  x['target'], x['paragraph'], counting, order,
                                  x['outcome'], ' '.join(map(str, counts)), cite(spans)])
    dump(out / 'focus.csv',
         'route sets target paragraph counting order outcome counts tokens', focus)

    counts, exits = [], Counter()
    for name in SETS:
        for lang in ['every'] + sorted({x['lang'] for x in member[name]}):
            xs = [x for x in member[name] if lang in ('every', x['lang'])]
            c = Counter(x['outcome'] for x in xs)
            counts.append([name, lang, len(xs), len({x['target'] for x in xs}),
                           len({(x['target'], x['paragraph']) for x in xs}),
                           c['kept'], c['left paragraph'], c['left work'],
                           sum(x['same'] == 12 for x in xs)])
        for x in member[name]:
            for counting, at, stop in (('detached', x['old'], x['old_stop']),
                                       ('joined', x['new'], x['new_stop'])):
                if stop != 'complete':
                    exits[name, counting, stop, len(at) + 1] += 1
            if x['inside'] < 12:
                exits[name, 'joined', 'left paragraph', x['inside'] + 1] += 1
    dump(out / 'counts.csv',
         'set lang sites receiving_works receiving_paragraphs kept left_paragraph '
         'left_work_before_18 same_twelve_words', counts)
    dump(out / 'exits.csv', 'set counting reason at_step sites',
         [list(k) + [exits[k]] for k in sorted(exits)])
    dump(out / 'waw_forms.csv', 'written matched tokens',
         [[w, m, spelled[w, m]] for w, m in sorted(spelled)])

    for c in checks:
        print('%-42s expected %-10s observed %s' % c[:3])
    for name in SETS:
        c = Counter(x['outcome'] for x in member[name])
        print('%-9s sites %5d  kept %5d  left paragraph %5d  left work %5d'
              % (name, len(member[name]), c['kept'], c['left paragraph'], c['left work']))
    if not good:
        print('A check differs. No cards were written. Explain it before reading.')
        return 1

    cases = defaultdict(list)
    for x in core:
        if x['outcome'] == 'kept':
            name = '%s/%d/%s' % (x['target'], x['paragraph'],
                                 ','.join(map(str, x['steps'][:12])))
            cases[name].append(x)
    if not cases:
        print('No focal path still has room. There is nothing to read.')
        return 0
    decks, key = make_decks(cases, works, words)
    (out / 'read').mkdir()
    (out / 'hold').mkdir()
    (out / 'read' / 'instructions.txt').write_text(INSTRUCTIONS, encoding='utf8')
    for deck, cards in decks.items():
        (out / 'read' / (deck + '.txt')).write_text(''.join(cards), encoding='utf8')
    dump(out / 'hold' / 'key.csv',
         'card role routes target paragraph rival_equals_order tokens sha256', key)
    later = []
    for xs in cases.values():
        for x in xs:
            for counting in ('detached', 'joined'):
                spans = places(x, works, counting, 'order')[1][12:18]
                later.append([x['id'], counting, cite(spans),
                              write_out(words[x['target']], spans)])
    dump(out / 'hold' / 'next.csv', 'route counting tokens words_13_to_18', later)
    print('cases to read %d, cards in A %d, cards in B %d'
          % (len(cases), len(decks['A']), len(decks['B'])))
    return 0


if __name__ == '__main__':
    need(len(sys.argv) == 3, 'usage: python3 -B test.py RAW OUT')
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))

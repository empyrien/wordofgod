#!/usr/bin/env python3
"""Turn the catalogue's Date column into intervals of days, or say why not.

Usage: python3 -B dates.py RAW OUT

Offline, Python 3.9 standard library only. Reads catalog.csv and records.csv from
RAW. Reads neither the texts nor the split column. The rules are explained in
dates.md and were fixed without seeing the catalogue.
"""
import csv
import hashlib
import html
import json
import re
import sys
import unicodedata
from bisect import bisect_right
from calendar import monthrange
from collections import Counter, defaultdict, namedtuple
from datetime import date
from pathlib import Path

AH_SLACK = 2            # days either side: calculated calendar against local sighting
APPROX_SLACK = 366      # days either side for '?', 'ca.' and similar words
WELL_SEPARATED = 365    # days between two intervals
YEARS = {'AH': (1230, 1345), 'CE': (1815, 1930)}    # the number decides the calendar
LIFE = {panel: tuple(date.fromisoformat(d).toordinal() for d in days) for panel, days in {
    'BB': ('1819-10-20', '1850-07-09'),
    'BH': ('1817-11-12', '1892-05-29'),
    'AB': ('1844-05-23', '1921-11-28')}.items()}
PUBLISHED_YEARS = (1840, 1893)      # response.py refuses anything outside these

MONTHS = ('january february march april may june july august september october '
          'november december').split()
APPROX = re.compile(r'\[\s*\?\s*\]|[?~]|\bca?(?=\d)|\b(?:c|ca|circa|about|around|approx|'
                    r'approximately|probably|perhaps|possibly|early|mid|late)\b\.?')
BEFORE = re.compile(r'(?:\bor )?\b(?:earlier|before|until)\b')
AFTER = re.compile(r'(?:\bor )?\b(?:later|after|since)\b')
SIDES = re.compile(r'([^\[\]]*)(?:\[([^\[\]]*)\]\s*)?')
RANGE = re.compile(r'(?:(?:from|between) )?(.+?)(?: (?:to|and|or|-) |[-/] ?(?=\d{4}))(.+)')

Span = namedtuple('Span', 'cal first last')
# status: closed, before, after, excluded, blank. Days are ordinals; None is unbounded.
Reading = namedtuple('Reading', 'status reason start end basis approx ah ce',
                     defaults=('', None, None, '', False, None, None))


class Refused(Exception):
    """Carries the reason a date is not used."""

# ---------------------------------------------------------------- calendars


def day(cal, y, m, d):
    """Ordinal of a day. AH uses the 30-year arithmetical (civil) calendar."""
    if not 1 <= m <= 12 or not 1 <= d <= (30 if cal == 'AH' else monthrange(y, m)[1]):
        raise Refused('impossible')
    if cal == 'CE':
        return date(y, m, d).toordinal()
    return (11 * y + 3) // 30 + 354 * y + 30 * m - (m - 1) // 2 + d + 226630


def month_end(cal, y, m):
    return day(cal, y + m // 12, m % 12 + 1, 1) - 1


def era(y):
    for cal, (low, high) in YEARS.items():
        if low <= y <= high:
            return cal
    raise Refused('year out of range')


def years(a, b):
    if era(a) != era(b):
        raise Refused('calendars mixed')
    return Span(era(a), day(era(a), a, 1, 1), month_end(era(a), b, 12))


def iso(n):
    return '' if n is None else date.fromordinal(n).isoformat()

# ---------------------------------------------------------------- reading


def tidy(text):
    t = html.unescape(re.sub(r'<[^>]*>', ' ', text or ''))
    t = re.sub('[‐-―−]', '-', unicodedata.normalize('NFKC', t).lower())
    return ' '.join(t.replace('(', '[').replace(')', ']').split())


def is_year(word):
    return len(word) == 4 and word.isdecimal()


def month(word, cal):
    if word.isdecimal():
        return int(word)
    hits = [n for n, name in enumerate(MONTHS, 1) if name.startswith(word)]
    return hits[0] if cal == 'CE' and len(word) > 2 and len(hits) == 1 else None


def point(text):
    """One date in one calendar, or None if the text is not shaped like one."""
    if re.fullmatch(r'\d{3}0s', text):
        return years(int(text[:4]), int(text[:4]) + 9)
    t = [w for w in re.split(r'[-/ ,.]+', text) if w]
    if t and is_year(t[-1]) and not is_year(t[0]):      # 29 Nov 1889, Nov 1889
        t = t[-1:] + sorted(t[:-1], key=str.isdecimal)
        if t[1].isdecimal():                            # 05/04/1889: day or month first?
            return None
    if not 1 <= len(t) <= 3 or not is_year(t[0]) or any(map(is_year, t[1:])):
        return None
    y = int(t[0])
    cal = era(y)
    if len(t) == 1:
        return years(y, y)
    if len(t) == 2 and t[1].isdecimal():                # 1877-78. 1307-08 could be either,
        size = 10 ** len(t[1])                          # and two years include the month
        last = y - y % size + int(t[1])
        if last == y + 1 or (last > y and int(t[1]) > 12):
            return years(y, last)
    m = n = month(t[1], cal)
    if len(t) == 3 and not t[2].isdecimal():            # 1889-Nov-Dec
        n = month(t[2], cal)
    if m is None or n is None:
        return None
    if len(t) == 3 and t[2].isdecimal():
        d = day(cal, y, m, int(t[2]))
        return Span(cal, d, d)
    if n < m:
        raise Refused('reversed')
    return Span(cal, day(cal, y, m, 1), month_end(cal, y, n))


def span(text):
    """One date, or a range in one calendar."""
    text = ' '.join(text.split())
    got = point(text)
    pair = None if got else RANGE.fullmatch(text)
    if pair:
        a, b = point(pair.group(1)), point(pair.group(2))
        if a and b:
            if a.cal != b.cal:
                raise Refused('calendars mixed')
            if a.first > b.first or a.last > b.last:
                raise Refused('reversed')
            got = Span(a.cal, a.first, b.last)
    if not got:
        raise Refused('unread')
    return got


def touched(ah):
    """The whole Gregorian years, and whole months, that an AH date falls in."""
    a, b = date.fromordinal(ah.first), date.fromordinal(ah.last)
    return [(day('CE', a.year, 1, 1), month_end('CE', b.year, 12)),
            (day('CE', a.year, a.month, 1), month_end('CE', b.year, b.month))]


def combine(ah, ce):
    if not ah:
        return ce.first, ce.last, 'CE'
    first, last = ah.first - AH_SLACK, ah.last + AH_SLACK
    if not ce:
        return first, last, 'AH'
    if ce.first > last or ce.last < first:
        raise Refused('conflict')
    if (first <= ce.first and ce.last <= last) or (ce.first, ce.last) in touched(ah):
        return first, last, 'AH+CE'
    return min(first, ce.first), max(last, ce.last), 'hull'


def normalise(text, panel=''):
    """Reading of one Date cell. With a panel, also check it against the author's life."""
    t = tidy(text)
    if not t:
        return Reading('blank')
    approx = bool(APPROX.search(t))
    t = APPROX.sub(' ', t)
    before, after = bool(BEFORE.search(t)), bool(AFTER.search(t))
    t = AFTER.sub(' ', BEFORE.sub(' ', t))
    sides = {}
    try:
        parts = SIDES.fullmatch(t)
        if not parts or (before and after):
            raise Refused('unread')
        for part in parts.groups(default=''):
            if part.strip():
                s = span(part)
                if s.cal in sides:
                    raise Refused('calendar repeated')
                sides[s.cal] = s
        if not sides:
            raise Refused('unread')
        start, end, basis = combine(sides.get('AH'), sides.get('CE'))
        if approx:
            start, end = start - APPROX_SLACK, end + APPROX_SLACK
        start, end = None if before else start, None if after else end
        if panel in LIFE:
            born, died = LIFE[panel]
            if (start is not None and start > died) or (end is not None and end < born):
                raise Refused('outside life')
    except Refused as why:
        return Reading('excluded', str(why), approx=approx, ah=sides.get('AH'), ce=sides.get('CE'))
    status = 'before' if before else 'after' if after else 'closed'
    return Reading(status, '', start, end, basis, approx, sides.get('AH'), sides.get('CE'))


def relation(a, b, gap=0):
    """1: b is later than a by more than gap days. -1: earlier. 0: cannot be ordered.

    None: one of them has no usable date, which is not the same as overlapping.
    """
    if {a.status, b.status} & {'blank', 'excluded'}:
        return None
    if a.end is not None and b.start is not None and b.start - a.end > gap:
        return 1
    if b.end is not None and a.start is not None and a.start - b.end > gap:
        return -1
    return 0

# ---------------------------------------------------------------- hand-worked checks

ANCHORS = [     # equivalents commonly given in Bahá'í histories
    ((1233, 1, 2), '1817-11-12'), ((1235, 1, 1), '1819-10-20'),
    ((1260, 5, 5), '1844-05-23'), ((1266, 8, 28), '1850-07-09'),
    ((1309, 11, 2), '1892-05-29'), ((1340, 3, 27), '1921-11-28')]
CASES = [
    # the five supplied examples
    ('1307-04-05 [1889-Nov-29]', 'closed', '1889-11-27', '1889-12-01'),
    ('1304 ? [1886-1887]', 'closed', '1885-09-27', '1888-09-20'),
    ('1290 [1873] or earlier', 'before', '', '1874-02-19'),
    ('ca. 1307 [1889-1890]', 'closed', '1888-08-25', '1891-08-19'),
    ('1297 ? [1879-1880]', 'closed', '1878-12-12', '1881-12-06'),
    # invented, readable
    ('1307', 'closed', '1889-08-26', '1890-08-18'),
    ('١٣٠٧', 'closed', '1889-08-26', '1890-08-18'),
    ('1290 [1873]', 'closed', '1873-01-01', '1874-02-19'),
    ('1290-1291 [1873-1875]', 'closed', '1873-02-27', '1875-02-08'),
    ('1307-04 [1889-Nov-Dec]', 'closed', '1889-11-23', '1889-12-25'),
    ('1307 [1889-Nov-29]', 'closed', '1889-08-26', '1890-08-18'),
    ('1307-08', 'closed', '1889-08-26', '1891-08-08'),
    ('1307-02-30', 'closed', '1889-10-24', '1889-10-28'),
    ('1304 (?) [1886-1887]', 'closed', '1885-09-27', '1888-09-20'),
    ('after 1290', 'after', '1873-02-27', ''),
    ('1889', 'closed', '1889-01-01', '1889-12-31'),
    ('29 Nov 1889', 'closed', '1889-11-29', '1889-11-29'),
    ('1889-90', 'closed', '1889-01-01', '1890-12-31'),
    ('between 1889 and 1890', 'closed', '1889-01-01', '1890-12-31'),
    ('1880s', 'closed', '1880-01-01', '1889-12-31'),
    # invented, adversarial
    ('1307-04-05 [1889-Dec-01]', 'closed', '1889-11-27', '1889-12-01'),
    ('1307-04-05 [1889-Dec-02]', 'conflict', '', ''),
    ('1290 [1911]', 'conflict', '', ''),            # solar year in place of lunar
    ('1291 [1873]', 'conflict', '', ''),
    ('1307 [1308]', 'calendar repeated', '', ''),
    ('1307/1889', 'calendars mixed', '', ''),
    ('1890-1889', 'reversed', '', ''),
    ('1889-Dec-Jan', 'reversed', '', ''),
    ('1889-02-30', 'impossible', '', ''),
    ('1307-04-31', 'impossible', '', ''),
    ('1307-13-05', 'impossible', '', ''),
    ('1790', 'year out of range', '', ''),
    ('05/04/1889', 'unread', '', ''),
    ('not before 1290', 'unread', '', ''),
    ('after 1285 and before 1290', 'unread', '', ''),
    ('from 1889', 'unread', '', ''),
    ('1290 [1873', 'unread', '', ''),
    ('1290 [1873] [1874]', 'unread', '', ''),
    ('1307 [1889-1890] Baghdad', 'unread', '', ''),
    ('1889 spring', 'unread', '', ''),
    ('1889 C.E.', 'unread', '', ''),
    ('13O7', 'unread', '', ''),
    ('n.d.', 'unread', '', ''),
    ('<i> </i>', 'blank', '', '')]
ORDER = [
    ('1290 [1873]', '1307', 0, 1), ('1308', '1306', 0, -1), ('1307', '1308', 0, 0),
    ('1306', '1308', WELL_SEPARATED, 0), ('1305', '1308', WELL_SEPARATED, 1),
    ('1290 or earlier', '1307', 0, 1), ('1290 or earlier', '1260', 0, 0),
    ('', '1307', 0, None), ('1290 [1911]', '1307', 0, None)]


def self_check():
    bad = []

    def expect(name, got, want):
        if got != want:
            bad.append('%s gave %s, expected %s' % (name, got, want))
    for ah, want in ANCHORS:
        expect(ah, iso(day('AH', *ah)), want)
    for text, *want in CASES:
        x = normalise(text)
        expect(text, [x.reason or x.status, iso(x.start), iso(x.end)], want)
    for a, b, gap, want in ORDER:
        expect((a, b, gap), relation(normalise(a), normalise(b), gap), want)
    expect('1310 for BH', normalise('1310', 'BH').reason, 'outside life')
    return bad

# ---------------------------------------------------------------- files


def read_csv(path, needed):
    csv.field_size_limit(2 ** 31 - 1)
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        lost = [c for c in needed if c not in (reader.fieldnames or [])]
        if lost:
            sys.exit('%s lacks columns: %s' % (path.name, ', '.join(lost)))
        return [{c: row[c] or '' for c in needed} for row in reader]


def table(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def shape(text):
    return re.sub(r'[^\W\d_]', 'a', re.sub(r'\d', '9', tidy(text)))[:60]


def for_published(x):
    """A string that response.py already reads, or counts as open, unread or empty."""
    if x.status == 'closed':
        return iso(x.start) + ' to ' + iso(x.end)
    return '' if x.status == 'blank' else x.status


def refused_by_published(x):
    low, high = PUBLISHED_YEARS
    return x.status == 'excluded' or (x.status == 'closed' and not (
        low <= date.fromordinal(x.start).year and date.fromordinal(x.end).year <= high))


def orderable(xs, gap):
    """Share of all pairs whose intervals are more than gap days apart."""
    starts, n = sorted(x.start for x in xs), len(xs)
    apart = sum(n - bisect_right(starts, x.end + gap) for x in xs)
    return round(apart / (n * (n - 1) / 2), 4) if n > 1 else None


def main():
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B dates.py RAW OUT')
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    bad = self_check()
    if bad:
        sys.exit('self-check failed, nothing written:\n' + '\n'.join(bad))
    catalog = read_csv(raw / 'catalog.csv', ('PIN', 'Title', 'Date', 'Recipient', 'Manuscripts'))
    records = read_csv(raw / 'records.csv', ('pin', 'family', 'panel', 'lang', 'words'))
    if out.exists() and any(out.iterdir()):
        sys.exit('OUT is not empty')
    out.mkdir(parents=True, exist_ok=True)

    # One reading for each catalogue number
    rows, readings, repeated = {}, {}, 0
    for row in catalog:
        pin = row['PIN'].strip()
        if pin not in rows:
            rows[pin], readings[pin] = row, normalise(row['Date'], pin[:2])
        else:
            repeated += 1
            if tidy(row['Date']) != tidy(rows[pin]['Date']):
                readings[pin] = Reading('excluded', 'pin repeated')
    ends = lambda s: [iso(s.first), iso(s.last)] if s else ['', '']
    table(out / 'dates.csv', ['pin', 'stated', 'status', 'reason', 'start', 'end', 'width_days', 'basis',
                              'approximate', 'ah_start', 'ah_end', 'ce_start', 'ce_end'],
          [[p, ' '.join(rows[p]['Date'].split()), x.status, x.reason, iso(x.start), iso(x.end),
            x.end - x.start + 1 if x.status == 'closed' else '', x.basis, int(x.approx)]
           + ends(x.ah) + ends(x.ce) for p, x in readings.items()])

    # One worked example for every shape of date and outcome
    shapes = defaultdict(list)
    for p, x in readings.items():
        shapes[x.reason or x.status, shape(rows[p]['Date'])].append(p)
    table(out / 'shapes.csv', ['outcome', 'shape', 'records', 'pin', 'stated', 'start', 'end'],
          [[outcome, form, len(ps), ps[0], ' '.join(rows[ps[0]]['Date'].split()),
            iso(readings[ps[0]].start), iso(readings[ps[0]].end)]
           for (outcome, form), ps in sorted(shapes.items(), key=lambda s: (s[0][0], -len(s[1]), s[0][1]))])

    # Who has a date?
    cover, families = defaultdict(Counter), defaultdict(list)
    for r in records:
        x = readings.get(r['pin'].strip(), Reading('no_row'))
        n = int(r['words'])
        band = '1: under 100' if n < 100 else '2: 100-499' if n < 500 else '3: 500 or more'
        cover[r['panel'], r['lang'], band].update([x.status, 'records'] + ['approx'] * x.approx)
        if x.status in ('closed', 'before', 'after'):
            families[r['family'], r['panel']].append(x)
    kinds = ['records', 'closed', 'before', 'after', 'excluded', 'blank', 'no_row', 'approx']
    table(out / 'coverage.csv', ['panel', 'lang', 'words'] + kinds + ['share_closed'],
          [list(k) + [c[s] for s in kinds] + [round(c['closed'] / c['records'], 4)]
           for k, c in sorted(cover.items())])

    # Do records of one work by one author disagree?
    clashes, several = [], 0
    for (family, panel), xs in sorted(families.items()):
        several += len(xs) > 1
        start = max((x.start for x in xs if x.start is not None), default=None)
        end = min((x.end for x in xs if x.end is not None), default=None)
        if None not in (start, end) and start > end:
            clashes.append([family, panel, len(xs), iso(end), iso(start), start - end])
    table(out / 'families.csv', ['family', 'panel', 'dated_records', 'earliest_end', 'latest_start',
                                 'days_apart'], clashes)

    # Is one interval used again and again?
    closed = defaultdict(list)
    for p, x in readings.items():
        if x.status == 'closed':
            closed[p[:2]].append(x)
    table(out / 'heaps.csv', ['panel', 'start', 'end', 'records', 'share_of_closed'],
          [[panel, iso(a), iso(b), n, round(n / len(xs), 4)] for panel, xs in sorted(closed.items())
           for (a, b), n in Counter((x.start, x.end) for x in xs).most_common(15)])

    # Catalogues for the published test, with and without approximate dates
    share = {}
    for name in ('published', 'published_firm'):
        use = {p: Reading('blank') if x.approx and name == 'published_firm' else x
               for p, x in readings.items()}
        (out / name).mkdir()
        table(out / name / 'catalog.csv', ['PIN', 'Title', 'Date', 'Recipient', 'Manuscripts'],
              [[p, r['Title'], for_published(use[p]), r['Recipient'],
                'listed' if tidy(r['Manuscripts']) else ''] for p, r in rows.items()])
        stated = [x for p, x in use.items() if p.startswith(('BH', 'BB')) and x.status != 'blank']
        share[name] = sum(map(refused_by_published, stated)) / len(stated) if stated else 1.0

    outcomes = Counter((p[:2], x.reason or x.status) for p, x in readings.items())
    result = {
        'checks_passed': len(ANCHORS) + len(CASES) + len(ORDER) + 1,
        'outcomes': {panel: {o: n for (q, o), n in sorted(outcomes.items()) if q == panel}
                     for panel in sorted({q for q, _ in outcomes})},
        'approximate': dict(sorted(Counter(p[:2] for p, x in readings.items() if x.approx).items())),
        'basis': dict(sorted(Counter(x.basis for x in readings.values() if x.basis).items())),
        'share_of_pairs_ordered': {panel: {'not_overlapping': orderable(xs, 0),
                                           'well_separated': orderable(xs, WELL_SEPARATED)}
                                   for panel, xs in sorted(closed.items())},
        'families_with_several_dates': several, 'families_that_clash': len(clashes),
        'repeated_catalogue_rows': repeated,
        'expected_unread_date_share_in_response_py': share,
        'rules': {'ah_slack_days': AH_SLACK, 'approximate_slack_days': APPROX_SLACK,
                  'well_separated_days': WELL_SEPARATED},
        'catalog_sha256': hashlib.sha256((raw / 'catalog.csv').read_bytes()).hexdigest(),
    }
    with open(out / 'result.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('checks passed;', len(readings), 'catalogue rows;',
          sum(map(len, closed.values())), 'closed intervals')


if __name__ == '__main__':
    main()

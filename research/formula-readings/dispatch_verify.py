"""Check the T190 and T202 readings against prepared inventory words.

python3 -B dispatch_verify.py RAW
Uses the standard library and reads the archived site and location tables.
Paragraphs and word positions start at one. No output files are created.
"""
import csv
import hashlib
from pathlib import Path
import sys
import unicodedata


DATA = Path(__file__).with_name('data')
FOLD = str.maketrans('کىیة', 'كييه')


def letters(word):
    s = unicodedata.normalize('NFKD', word).translate(FOLD)
    return ''.join(c for c in s if c.isalpha() and c != 'ٴ')


def rows(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def distance(a, b):
    """Unit-cost edit distance between complete strings."""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        nxt = [i]
        for j, y in enumerate(b, 1):
            nxt.append(min(row[j] + 1, nxt[-1] + 1, row[j-1] + (x != y)))
        row = nxt
    return row[-1]


def run(raw):
    text = {k: {} for k in ('BH00046', 'BH00142', 'BH05841', 'BH05781')}
    with (raw / 'forms.tsv').open(encoding='utf-8') as f:
        for line in f:
            if line[:7] in text:
                pin, p, *words = line.split()
                text[pin][int(p)] = [x for w in words if (x := letters(w))]

    def at(pin, p, j, phrase):
        want = [letters(w) for w in phrase.split()]
        assert text[pin][p][j-1:j-1+len(want)] == want, (pin, p, j)
        print(pin, f'{p}.{j}', phrase)

    def span(pin, lo, hi):
        return ''.join(w for p in range(lo, hi+1) for w in text[pin][p])

    # Recreate both masked inventory excerpts, including their exact cutoffs.
    sites = {r['code']: r for r in rows(DATA / 'dispatch-sites.csv')}
    for code in ('T190', 'T243'):
        r = sites[code]
        seq = [(p, j, w) for p, ws in text[r['source']].items()
               for j, w in enumerate(ws, 1)]
        words = [x[2] for x in seq]
        i = int(r['word']) - 1
        end = i + int(r['width']) + 35
        assert sum(map(len, words[:i])) == int(r['offset'])
        assert words[i:end-35] == ['دو', 'لوح']
        cue = ' '.join(words[i-110:i] + ['⟦'] + words[i:end-35] + ['⟧'] + words[end-35:end])
        assert hashlib.sha256(cue.encode()).hexdigest() == r['sha256']
        if code == 'T190':
            assert seq[end-1] == (61, 24, 'تجد')
            window = seq[end:end+500]
        else:
            assert seq[i][:2] == (23, 70)

    assert len(window) == 500 and window[-1][:2] == (68, 62)
    joined = ''.join(w for p, j, w in window)
    hits = [joined.count(w) for w in ('ياباقر', 'باقر')]
    print('T190', window[0][:2], window[-1][:2], 'يا باقر / باقر', *hits)
    assert hits == [0, 1]
    assert [(p, j) for p, j, w in window if w == 'يا'] == [(66, 20)]
    for p, j, words in [(61, 1, 'یا علی'), (63, 7, 'سیّد باقر'), (64, 1, 'هو المهیمن'),
                         (66, 20, 'یا حزب اللّه')]:
        at('BH00046', p, j, words)

    # T243 is the inventory excerpt at the same location as the typed T202.
    loc = {r['code']: r for r in rows(DATA / 'dispatch-map.csv')
           if r['code'] in ('T202', 'T243') and r['volume'] == '41'}
    for r in loc.values():
        assert (r['first'], r['para']) == ('268', '850')
    assert max(int(loc[c]['begin']) for c in ('T202', 'T243')) < min(
        int(loc[c]['end']) for c in ('T202', 'T243'))
    print('T202 / T243', 'INBA 41 p. 268')
    for p, j, words in [(18, 1, 'یا نبیل'), (23, 60, 'میرزا کبیر'), (23, 64, 'محمّد قبل ص'),
                         (23, 94, 'لمن سمّی بعلی'), (25, 87, 'یا ملأ الأرض'),
                         (26, 8, 'لمیرزا ابوالقاسم'), (28, 50, 'یا قلم الأعلی'),
                         (29, 10, 'بمحمّد قبل علی'), (34, 1, 'یا صادق'),
                         (38, 1, 'یا محمّد قبل صادق')]:
        at('BH00142', p, j, words)
    at('BH05841', 3, 44, 'یا ملأ الأرض')
    at('BH05781', 3, 26, 'یا قلم الأعلی')
    for pin, lo, hi, target, expected in [
            ('BH00142', 23, 26, 'كبير', 1), ('BH05841', 1, 3, 'كبير', 0),
            ('BH00142', 27, 29, 'محمدقبلص', 0), ('BH05781', 1, 3, 'محمدقبلص', 0)]:
        count = span(pin, lo, hi).count(target)
        assert count == expected
        print(pin, f'{lo}–{hi}', target, count)

    # Follow-up after reading the introductions. Keep the original spans too.
    for pin, original, revised in [('BH05841', (24, 26), (24, 25)),
                                    ('BH05781', (28, 29), (27, 28))]:
        short = span(pin, 1, 3)
        for lo, hi in (original, revised):
            long = span('BH00142', lo, hi)
            print(pin, f'BH00142 {lo}–{hi}', len(short), len(long), 'edits', distance(short, long))


if __name__ == '__main__':
    run(Path(sys.argv[1]))

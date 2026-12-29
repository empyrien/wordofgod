"""Map PI BB00001 and BB00020 by section boundaries. No lexical comparison.

    python3 -B gates.py RAW_DIRECTORY [OUTPUT_CSV]
    from gates import load
    for unit, gate, fa_exposition, fa_arabic_rubric, ar_post_marker in load(raw):
        ...

See gates-map.md for sources, exceptional cuts and coordinate definitions.
"""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import unicodedata

# Hash only the prepared rows of each work, including tabs and line endings.
PINS = {
    b'BB00001\t': (1652, 'bae99e34d56d3ba8238232b0c36570fcade372a400beb84334606a5484032158'),
    b'BB00020\t': (233, '5ae2f190b9ca7e8506c372dd901c5a51746a25654bd753e633787c59f5096de9'),
}
ORDINAL = ('- الاول الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع العاشر '
           'الحادي الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع').split()
FOLD = str.maketrans('کیىٱ', 'كييا')
# Inventory line breaks in the middle of the preceding word.
HEAD_PREFIX = {823: 'ن', 905: 'ع', 1084: 'ون'}
SUMMARY_PREFIX = {182: 'ة', 859: 'ن'}
FUSED_FI = {286, 426, 591, 748}
# The summary formula is absent. Locate the start of Persian by its own text.
DIRECT = {744: 'مخفي نباشدكه', 1335: 'بدانكه خداوند عالم', 1621: 'بدانكه اصل منهيات'}


def sources(raw):
    paths = Path(raw)
    if paths.is_dir():
        paths = paths / 'forms.tsv'
    digests = {pin: hashlib.sha256() for pin in PINS}
    texts = {pin: {} for pin in PINS}
    with paths.open('rb') as f:
        for line in f:
            pin = line[:8]
            if pin in texts:
                digests[pin].update(line)
                _, n, *tokens = line.decode('utf-8').rstrip('\r\n').split('\t')
                assert int(n) == len(texts[pin]) + 1
                texts[pin][int(n)] = ' '.join(tokens)
    for pin, (count, expected) in PINS.items():
        if digests[pin].hexdigest() != expected or len(texts[pin]) != count:
            raise ValueError('Unexpected prepared text for ' + pin.decode().strip())
    return tuple(texts.values())


def indexed(s):
    """Normalize only for locating markers. Keep offsets into the unaltered string."""
    letters, offsets = [], []
    for j, ch in enumerate(s):
        for c in unicodedata.normalize('NFKD', ch).translate(FOLD):
            if c != 'ـ' and c.isalpha():
                letters.append(c)
                offsets.append(j)
    return ''.join(letters), offsets + [len(s)]


def key(t):
    return indexed(t)[0]


def at(n, k=0):
    return f'{n}@{k}'


def point(site):
    return tuple(map(int, site.split('@')))


def cut(text, start, stop):
    """Return the exact slices, joining interrupted word endings without a space."""
    if not start or not stop:
        return ''
    i, a = point(start)
    j, b = point(stop)
    assert (i, a) <= (j, b) and 0 <= a <= len(text[i]) and 0 <= b <= len(text[j])
    if i == j:
        return text[i][a:b].strip()
    pieces = [text[i][a:]] + [text[k] for k in range(i + 1, j)]
    part = text[j][:b]
    if part and part in (HEAD_PREFIX.get(j), SUMMARY_PREFIX.get(j)):
        pieces[-1] += part
    elif part:
        pieces.append(part)
    return ' '.join(pieces).strip()


def persian(p):
    # Title shape is verified separately from chapter order. Do not silently
    # reassign headings on the strength of a wrong unit or repeated numeral.
    titles = [24] + [i for i in p if i >= 40 and
                     (key(p[i]).startswith('الباب') or i in HEAD_PREFIX or i == 406)]
    assert len(titles) == 162 and titles[::19] == [24,88,406,591,802,960,1196,1375,1569]
    assert titles[:19] == [24,40,*range(52,78,2),80,82,84,86]
    starts = {}
    for n in titles:
        prefix = HEAD_PREFIX.get(n, '')
        assert p[n].startswith(prefix)
        starts[n] = at(n, len(prefix))
    start_text = []
    for index, n in enumerate(titles):
        unit, gate = index // 19 + 1, index % 19 + 1
        nxt = titles[index+1] if index+1 < len(titles) else len(p)+1
        end = starts[nxt] if nxt in starts else at(len(p), len(p[len(p)]))
        flags = []
        if n in HEAD_PREFIX:
            flags.append('leading_fragment')
        rubric = cue = ''
        after = at(n+1)
        if n in FUSED_FI:
            word, ix = indexed(p[n])
            assert word.endswith('في')
            after = at(n, ix[-3])
            flags.append('joined_fi')
        if unit == 1:
            if n == 24:
                title = 'درباباولازعددكلشي'
                s, ix = indexed(p[n])
                assert s.startswith(title)
                after = at(n, ix[len(title)])
            elif n == 84:
                s, ix = indexed(p[n])
                assert s.endswith('در')
                after = at(n, ix[-3])
            body = after
            how = 'no_arabic_rubric'
            if n == 40:
                cue = after
                s, ix = indexed(p[n+1])
                assert s.startswith('ملخصاينبابانكه')
                body = at(n+1, ix[len('ملخصاينبابانكه')])
        else:
            rubric = after
            direct = [i for i in DIRECT if n < i < nxt]
            found = [i for i in range(n+1, nxt) if 'ملخصاينباب' in key(p[i])]
            if direct:
                i, = direct
                assert not found
                s, ix = indexed(p[i])
                anchor = key(DIRECT[i])
                assert s.count(anchor) == 1
                body, how = at(i, ix[s.index(anchor)]), 'direct'
            elif n == 156:
                s, ix = indexed(p[157])
                assert not found and s.endswith('ملخص')
                cue = at(157, ix[-len('ملخص')-1])
                s, ix = indexed(p[158])
                assert s.startswith('اينبابانكه')
                body, how = at(158, ix[len('اينبابانكه')]), 'split_cue'
            else:
                i, = found
                s, ix = indexed(p[i])
                start = s.index('ملخصاينباب')
                assert p[i][:ix[start]] == SUMMARY_PREFIX.get(i, '')
                if start:
                    flags.append('split_rubric_end')
                cue = at(i, ix[start])
                marker = re.match('ملخصاينباب(?:انكه|اينكه)?', s[start:])[0]
                if marker == 'ملخصاينباب':
                    # آنچه can begin the substance of the explanation.
                    assert i in (165,481) and s[start+len(marker):].startswith('انچه')
                body = at(i, ix[start+len(marker)])
                how = {'ملخصاينبابانكه':'standard', 'ملخصاينباباينكه':'inkih',
                       'ملخصاينباب':'short'}[marker]
            if n in (398,426):
                flags.append('long_rubric')
            assert cut(p, rubric, cue or body)
        expected = ('الباب' + ORDINAL[gate] + ('والعشر' if gate > 10 else '') +
                    'منالواحد' + ORDINAL[unit])
        if key(cut(p, starts[n], after)) != expected:
            flags.append('nonstandard_label')
        assert cut(p, body, end)
        start_text.append(dict(unit=unit, gate=gate, fa_label=starts[n], fa_rubric=rubric,
                               fa_cue=cue, fa_exposition=body, fa_end=end,
                               fa_cut=how, fa_flags='|'.join(flags)))
    return start_text


# Header paragraph, start of the first gate, start of the second.
AR_UNITS = {
    2: (16,18,19), 3: (37,40,41), 4: (59,61,62), 5: (80,82,83),
    6: (103,105,107), 7: (125,127,128), 8: (146,148,149), 9: (167,169,172),
    10: (191,194,195), 11: (213,215,216),
}
FIRST = {2: 'في الباب الاول من الواحد الثاني', 3: 'و انما الاول في الواحد الثالث',
         5: 'في باب الاول من الخامس الخامس', 10: 'قل الاول',
         11: 'قل ان في الواحد الحادي من بعد العشر انتم في الاول'}


def ordinal_end(a, n, gate):
    s, ix = indexed(a[n])
    number = ORDINAL[gate] if gate != 11 else '(?:الواحد|الحادي)'
    suffix = '(?:منبعد(?:ال)?عشر|والعشر)' if gate > 10 else ''
    m = re.match(r'(?:ثم(?:انتمفي|في)?|في|قل(?:انما|ان|في)?|وانما|وان)' +
                 number + suffix, s)
    if not m:
        raise ValueError(f'Missing expected Arabic ordinal {gate} in paragraph {n}')
    return at(n, ix[m.end()])


def arabic(a):
    # Unit I is a single unsegmented Arabic opening and Persian synopsis.
    yield dict(unit=1, gate=0, ar_start=at(3), ar_post_marker=at(3),
               ar_cut='', ar_resume='', ar_end=at(16), ar_flags='undivided')
    for unit, (heading, first, second) in AR_UNITS.items():
        title = 'الواحد' + ORDINAL[unit] + ('منبعدالعشر' if unit == 11 else '')
        assert key(a[heading]) == title and 'بسمالله' in key(a[heading+1])
        starts = [first] + [second + g - 2 + int(unit == 9 and g > 10)
                            for g in range(2,20)]
        nxt = AR_UNITS[unit+1][0] if unit < 11 else len(a)+1
        for gate, (n, j) in enumerate(zip(starts, starts[1:]+[nxt]), 1):
            end = at(j) if j <= len(a) else at(len(a), len(a[len(a)]))
            flags = ['multi_paragraph'] if j > n+1 else []
            pause = resume = ''
            if gate == 1 and unit in FIRST:
                s, ix = indexed(a[n])
                marker = key(FIRST[unit])
                assert s.count(marker) == 1
                post = at(n, ix[s.index(marker)+len(marker)])
                flags.append('initial_first')
            elif gate == 1:
                # Some first gates put the numeral at the end. Keep the
                # opening text and omit only the ordinal where it occurs.
                post = at(n)
                s, ix = indexed(a[j-1])
                marker = 'هذاواحدالاولمنالرابع' if unit == 4 else 'ذلكواحدالاول'
                assert s.count(marker) == 1
                k = s.index(marker)
                pause, resume = at(j-1, ix[k]), at(j-1, ix[k+len(marker)])
                flags.append('late_first')
            else:
                post = ordinal_end(a, n, gate)
            if (unit,gate) == (9,10):
                assert (n,j) == (180,182)
                pause, resume = at(181), ordinal_end(a, 181, 10)
                flags.append('tenth_twice')
            yield dict(unit=unit, gate=gate, ar_start=at(n), ar_post_marker=post,
                       ar_cut=pause, ar_resume=resume, ar_end=end, ar_flags='|'.join(flags))


def blocks(row, p, a):
    """Return the three passages without any scoring normalization."""
    body = cut(p, row['fa_exposition'], row['fa_end'])
    rubric = cut(p, row['fa_rubric'], row['fa_cue'] or row['fa_exposition'])
    left = cut(a, row['ar_post_marker'], row['ar_cut'] or row['ar_end'])
    right = cut(a, row['ar_resume'], row['ar_end'])
    return body, rubric, ' '.join(t for t in (left, right) if t)


def coordinates(p, a):
    fa = {(r['unit'],r['gate']): r for r in persian(p)}
    ar = {(r['unit'],r['gate']): r for r in arabic(a)}
    assert len(fa) == 162 and len(ar) == 191 and len(fa.keys() & ar.keys()) == 143
    blank_fa = dict.fromkeys(next(iter(fa.values())), '')
    blank_ar = dict.fromkeys(next(iter(ar.values())), '')
    rows = []
    for pair in sorted(fa.keys() | ar.keys()):
        side = ('paired' if pair in fa and pair in ar else
                'persian_only' if pair in fa else
                'undivided' if pair == (1,0) else 'arabic_only')
        row = dict(unit=pair[0], gate=pair[1], status=side)
        for data in (fa.get(pair, blank_fa), ar.get(pair, blank_ar)):
            row.update({k:v for k,v in data.items() if k not in ('unit','gate')})
        body, rubric, other = blocks(row, p, a)
        assert bool(body) == (pair in fa) and bool(other) == (pair in ar)
        assert bool(rubric) == (side == 'paired')
        rows.append(row)
    return rows


def load(raw, paired_only=True):
    """Yield integer unit and gate, Persian body, Arabic rubric, Arabic gate.

    raw may be forms.tsv itself or its directory. With paired_only=False,
    absent texts are empty strings. (1, 0) is the whole Arabic opening
    with its Persian synopsis. It is never replicated across Persian I.
    """
    p, a = sources(raw)
    for row in coordinates(p, a):
        if not paired_only or row['status'] == 'paired':
            yield row['unit'], row['gate'], *blocks(row, p, a)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('raw', type=Path)
    args.add_argument('csv', nargs='?', type=Path,
                      default=Path(__file__).with_name('data') / 'gates.csv')
    opt = args.parse_args()
    p, a = sources(opt.raw)
    rows = coordinates(p, a)
    with opt.csv.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    with opt.csv.open(encoding='utf-8') as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == len(rows)
    for row, stored in zip(rows, saved):
        assert stored == {k:str(v) for k,v in row.items()}
        assert blocks(stored, p, a) == blocks(row, p, a)
    print(f"{len(rows)} rows, {sum(r['status']=='paired' for r in rows)} paired ordinals")


if __name__ == '__main__':
    main()

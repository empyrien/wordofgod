"""What happens outside the four-word comparison? Coordinates and counts only.
Use unchanged Qur'an JSON 3.1.2 and the Tanzil Project Simple Clean 1.1 text,
https://tanzil.net/ (retain its copyright and terms, never rewritten by this code).
python3 -B research/formula-readings/moon_limits.py QURAN_JSON SIMPLE_CLEAN OUT
"""
import sys
import json
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
from moon import SHA, value, plain, save

SIMPLE = '7c74ab21103b99d8d0bacd94e7c11f5f5855b22d3f0d32e1f09fb6cd73764b58'


def source(j, t):
    assert hashlib.sha256(j.read_bytes()).hexdigest() == SHA
    full = {(s['id'], v['id']): tuple(map(plain, v['text'].split()))
            for s in json.loads(j.read_text()) for v in s['verses']}
    assert all(all(words) for words in full.values())
    lines = [x for x in t.read_text().splitlines() if x[:1].isdigit()]
    assert hashlib.sha256('\n'.join(lines).encode()).hexdigest() == SIMPLE
    simple = {}
    for line in lines:
        a, b, s = line.split('|')
        key = int(a), int(b)
        w = tuple(s.split())
        assert all(x == plain(x) and 'ٱ' not in x for x in w)
        # Exclude the unnumbered invocation at the start of 112 suras
        # when measuring the numbered content. Keep 1:1 and 27:30.
        if key[1] == 1 and key[0] not in (1, 9):
            assert w[:4] == simple[1, 1]
            w = w[4:]
        assert w
        simple[key] = w
    assert len(full) == len(simple) == 6236 and list(full) == list(simple)
    return {'json': full, 'simple': simple}


def spans(s, v, row, size):
    yield 'whole', 0, row
    if len(row) >= 2:
        yield 'opening', 0, row[:2]
        if v == 1:
            yield 'sura_opening', 0, row[:2]
        if len(row) == 4:
            yield 'four_opening', 0, row[:2]
    for i in range(len(row)-1):
        pair = row[i:i+2]
        yield 'pair', i, pair
        same = sum(map(len, pair)) == sum(size)
        waw = i+2 < len(row) and row[i+2].startswith('و')
        if waw:
            yield 'before_waw', i, pair
        if same:
            yield 'same_length', i, pair
            if tuple(map(len, pair)) == size:
                yield 'both_lengths', i, pair
            if waw:
                yield 'same_before_waw', i, pair
                if not i:
                    yield 'opening_same_before_waw', i, pair
            if not i:
                yield 'opening_same', i, pair
    for i in range(len(row)-3):
        yield 'four', i, row[i:i+4]
    # More permissive diagnostic. Offsets in counted letters, no word boundaries.
    word = ''.join(row)
    for i in range(len(word)-sum(size)+1):
        yield 'letters', i, (word[i:i+sum(size)],)


def run(j, t, out):
    corpora = source(j, t)
    stats, hits, align = [], [], []
    out.mkdir(exist_ok=True, parents=True)
    for edition, src in corpora.items():
        marked = edition == 'json'
        size = tuple(map(len, src[54, 1][:2]))
        assert size == (6, 6)
        assert value(''.join(src[54, 1][:2])) == value(''.join(src[90, 2])) == 1270
        groups = defaultdict(Counter)
        for (s, v), row in src.items():
            for group, i, span in spans(s, v, row, size):
                groups[group][span] += 1
                txt = ''.join(span)
                if value(txt) == 1270:
                    hits.append([edition, group, s, v, i+1,
                                 i+(len(txt) if group == 'letters' else len(span)),
                                 value(txt, 'initial') if marked else ''])
            if marked:
                other = corpora['simple'][s, v]
                align.append([s, v, len(row), len(other),
                        int(tuple(x.replace('ٱ','ا') for x in row) == other),
                        int(value(''.join(row)) == value(''.join(other))),
                        int(len(row)>=2 and len(other)>=2 and
                            value(''.join(row[:2])) == value(''.join(other[:2])))])
        for group, counter in groups.items():
            exact = {x:k for x,k in counter.items() if value(''.join(x)) == 1270}
            pair = {x:k for x,k in exact.items() if value(''.join(x),'initial') == 1269}
            stats.append([edition,group,sum(counter.values()),len(counter),sum(exact.values()),len(exact),
                           sum(pair.values()) if marked else '',len(pair) if marked else ''])
        print(edition, len(src), sum(map(len,src.values())), sum(sum(map(len,w))for w in src.values()))
    save(out,'scope','edition kind positions forms written written_forms coupled coupled_forms',stats)
    save(out,'more','edition kind sura verse first last initial',hits)
    save(out,'align','sura verse tokens_json tokens_simple same_letters_and_boundaries same_total same_opening',align)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))

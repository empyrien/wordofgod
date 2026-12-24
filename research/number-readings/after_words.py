"""Run from research/number-readings using the prepared inventory cache."""
from pathlib import Path
import sys
import csv
from bisect import bisect_right
from collections import Counter

raw = Path(sys.argv[1])
pattern = bytes((30, 30, 5, 1, 30, 1))
methods = ('full', 'middle', 'small')
alpha = 'ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
ab = {c: (i % 9 + 1) * 10 ** (i // 9) for i, c in enumerate(alpha)}
ab.update({'ء': 1, 'ة': 5, 'پ': 2, 'چ': 3, 'ژ': 7, 'گ': 20,
           'ؤ': 6, 'ئ': 10, '\u0674': 1})

def root(value):
    return (value - 1) % 9 + 1 if value > 0 else 0

# Encode any value outside the requested set as zero; it cannot match.
values = {m: bytearray(1) for m in methods}
lengths = [0]
for line in (raw / 'forms-index.tsv').open(encoding='utf8'):
    key, total, word = line.rstrip().split('\t')
    total = int(total)
    middle = sum(root(ab[c]) for c in word) if all(c in ab for c in word) else 0
    assert int(key) == len(values['full'])
    lengths.append(len(word))
    assert total == (sum(ab[c] for c in word) if middle else -1)
    for m, v in zip(methods, (total, middle, root(total))):
        values[m].append(v if v in (30, 5, 1) else 0)

records = Counter()
tokens = Counter()
multiple = {m: Counter() for m in methods}
counts = {m: Counter() for m in methods}
sites = {m: {n: [] for n in range(3, 7)} for m in methods}

for line in (raw / 'records.tsv').open(encoding='utf8'):
    fields = line.split()
    key = fields[0]
    if not key.startswith(('BB', 'BH')) or key == 'BH00031':
        continue
    p = int(fields[4])
    ends = list(map(int, fields[5:5+p]))
    ids = list(map(int, fields[6+p:]))
    assert len(ids) == int(fields[5+p])
    records[key[:2]] += 1
    tokens[key[:2]] += len(ids)
    for m in methods:
        lookup = values[m]
        seq = bytes(lookup[i] for i in ids)
        for n in range(1, len(pattern)+1):
            pos = seq.find(pattern[:n])
            while pos >= 0:
                counts[m][n] += 1
                multiple[m][n] += all(lengths[i] > 1 for i in ids[pos:pos+n])
                if n >= 3:
                    para = bisect_right(ends, pos)
                    word = pos - (ends[para-1] if para else 0) + 1
                    shape = tuple(lengths[i] for i in ids[pos:pos+n])
                    sites[m][n].append((key, para+1, word, pos+1, shape))
                pos = seq.find(pattern[:n], pos+1)

assert sum(records.values())==12311 and sum(tokens.values())==6148723
f=csv.writer(sys.stdout,lineterminator='\n')
f.writerow(('method','matched','hits','all_multi','pin','para','word','absolute','lengths'))
for m in methods:
    for n in range(1,7):
        refs=sites[m].get(n,[])
        place=['']*5
        if len(refs)==1:
            k,j,w,i,l=refs[0]
            place=[k,j,w,i," ".join(map(str,l))]
        f.writerow([m,n,counts[m][n],multiple[m][n],*place])

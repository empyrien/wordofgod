"""Construct disjoint, matched restoration trials and count only needed spans."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import log1p
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'partial-inventory'))
import inventory

BASE = 'ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
VALUES = list(range(1, 10)) + list(range(10, 100, 10)) + list(range(100, 1001, 100))
FOLD = str.maketrans('پچگژةؤئ', 'بجكزهوي')
ALLOWED = set(BASE + 'ء')
VISIBLE = (0, 1, 3, 4)


def split(folder):
    seen = set()
    groups = [[], [], []]
    for pin, meta, raw in inventory.records(folder):
        lang = meta['Language'].strip()
        if lang not in ('Ara', 'Per'):
            continue
        rows = [inventory.normalize(p) for p in inventory.paragraphs(raw)]
        digest = sha256(' '.join(filter(None, rows)).encode()).digest()
        if digest in seen:
            continue
        seen.add(digest)
        group = max(0, int.from_bytes(digest, 'big') % 5 - 2)
        groups[group].append((pin, lang, [[sys.intern(w) for w in row.split()] for row in rows]))
    return groups


def trials(records):
    for pin, lang, rows in records:
        waiting = defaultdict(list)
        for row in rows:
            for i in range(0, len(row)-4, 5):
                b = tuple(row[i:i+5])
                if len(b[2]) < 3 or not set(''.join(b).translate(FOLD)) <= ALLOWED:
                    continue
                pool = waiting[len(b[2]), b[2][-1]]
                for j, a in enumerate(pool):
                    if a[2] != b[2] and a[:2]+a[3:] != b[:2]+b[3:]:
                        pool.pop(j)
                        yield pin, lang, (a, b, a[:2]+b[2:3]+a[3:], b[:2]+a[2:3]+b[3:])
                        break
                else:
                    pool.append(b)


def remove_seen(items, records):
    needed = {w for _, _, windows in items for w in windows}
    seen = set()
    for _, _, rows in records:
        for row in rows:
            for window in zip(row, row[1:], row[2:], row[3:], row[4:]):
                if window in needed:
                    seen.add(window)
    return [item for item in items if seen.isdisjoint(item[2])]


def spans(w):
    return (w[0:3:2], w[1:3], w[2:4], w[2:5:2], w[1:4])


def controls(w, counts):
    row = [log1p(counts[j][s]) for j, s in enumerate(spans(w))]
    c = w[2]
    letters = Counter(c)
    for i in VISIBLE:
        v = w[i]
        row.extend((sum((letters & Counter(v)).values()), c[:2] == v[:2], c[-2:] == v[-2:]))
    return row


def prepare(folder, extra_test=None):
    sources, fit, test = split(folder)
    if extra_test is not None:
        test += extra_test
    info = dict(records=[len(sources), len(fit), len(test)], revision=inventory.SNAPSHOT['commit'])
    a, b = list(trials(fit)), list(trials(test))
    info['before_exclusion'] = [len(a), len(b)]
    a = remove_seen(a, sources)
    b = remove_seen(remove_seen(b, sources), fit)
    info['pairs'] = [len(a), len(b)]
    info['contributing_records'] = [len({p for p, _, _ in items}) for items in (a, b)]
    print(info, flush=True)
    items = a + b
    counts = [{} for _ in range(5)]
    for _, _, windows in items:
        for w in windows:
            for d, span in zip(counts, spans(w)):
                d[span] = 0
    for _, _, rows in sources:
        for row in rows:
            for d, n in zip(counts, [2, 1, 1, 2, 0]):
                iterator = zip(row, row[n:]) if n else zip(row, row[1:], row[2:])
                for span in iterator:
                    if span in d:
                        d[span] += 1
    return info, [(pin, lang, windows, [controls(w, counts) for w in windows])
                  for pin, lang, windows in items]

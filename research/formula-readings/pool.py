"""Check a proposed change of source in BH00594 after inspecting the witnesses.

python3 -B pool.py RAW PREP ARCHIVES OUT
ARCHIVES holds the two original inventory tar files. Writes OUT/pool.csv.
Offsets count normalized letters from zero. Stops are exclusive.
"""
from difflib import SequenceMatcher
from functools import lru_cache
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import sys
import tarfile

from heading_check import letters, paras, read, stream, write
from heading_lock import cost


A, B = 'BH00594', 'BH00324'
HERE = Path(__file__).resolve().parent
PIVOT = letters('سبحان الله')


def records(raw):
    """Keep spelling and boundaries for each prepared inventory word."""
    with (raw / 'forms.tsv').open(encoding='utf-8') as f:
        lines = (s.split() for s in f if s.strip())
        for pin, rows in groupby(lines, key=lambda r: r[0]):
            yield pin, [(int(p), k, w) for _, p, *words in rows
                        for k, w in enumerate(words, 1)]


def windows(words):
    return {tuple(words[i:i+9]) for i in range(len(words)-8)}


def run(raw, prep, archives, out):
    snap = json.loads((HERE / '../sea-and-pearls/new-inventory.json').read_text())
    old = {r['pin']: r['original_sha256'] for r in read(HERE / '../partial-inventory/coverage.csv')}
    cat = {r['PIN']: r for r in read(raw / 'catalog.csv') if r['PIN'] in {A, B}}
    docs = {pin: rows for pin, rows in records(raw) if pin in {A, B}}
    results, suffixes = [], []
    for pin, part, pivot in [(A, 1, (14, 16)), (B, 8, (10, 27))]:
        path = archives / f'original-{part}.tar'
        assert sha256(path.read_bytes()).hexdigest() == snap['sha256'][path.name]
        with tarfile.open(path) as tar:
            src = tar.extractfile(f'original_texts - copy/{pin}.txt').read()
        assert sha256(src).hexdigest() == old[pin]
        original = src.decode('utf-8-sig')
        left, sep, right = original.partition('سبحان‌اللّه تا حین')
        assert sep and sep not in right
        right = sep + right
        pre = [w for p, k, w in docs[pin] if (p, k) < pivot]
        post = [w for p, k, w in docs[pin] if (p, k) >= pivot]
        assert letters(''.join(pre)) == letters(left)
        assert letters(''.join(post)) == letters(right)
        suffixes.append(post)
        row = dict(source=pin, catalogue_words=cat[pin]['Word count'],
                   archive_tokens=len(original.split()), prepared_words=len(pre)+len(post),
                   pivot_word='.'.join(map(str, pivot)), from_pivot_words=len(post),
                   start=0, pivot=len(letters(left)), stop=len(letters(original)))
        for label, text in [('before', left), ('after', right)]:
            # Include attached prefixes such as the b- of bi-in.
            for name, term in [('servant', 'این عبد'), ('beloved', 'آن محبوب')]:
                row[f'{label}_{name}_split'] = text.count(term)
                row[f'{label}_{name}_joined'] = text.count(term.replace(' ', ''))
        results.append(row)

    ref = next(r for r in read(prep / 'witness-manifest.tsv', '\t') if r['witness'] == '27')
    path = Path(ref['docx'])
    assert sha256(path.read_bytes()).hexdigest() == ref['sha256']
    inba, loc = stream(path)
    ends = {p: end for end, _, p in loc}
    start, stop = ends[1721], ends[1740]
    words = [w for s in paras(path)[1722:1741] if not s.strip().startswith('***')
             for w in s.split() if letters(w)]
    assert letters(''.join(words)) == inba[start:stop]
    results.append(dict(source='INBA27', prepared_words=len(words),
                        start=start, pivot=366825, stop=stop))
    texts = [letters(''.join(w for _, _, w in docs[pin])) for pin in (A, B)] + [inba]
    turn = results[0]['pivot']
    after = turn + len(PIVOT)
    for row, t in zip(results, texts):
        i = row['pivot']
        end = i + len(PIVOT)
        assert t[i:end] == PIVOT
        row['pivot_stop'] = end
        row['after100_edits_vs_A'] = cost(texts[0][after:after+100], t[end:end+100])
    x, y = (t[row['pivot']:row['stop']] for t, row in zip(texts[:2], results))
    changes = [i for i, (a, b) in enumerate(zip(x, y)) if a != b]
    assert len(x) == len(y) and len(changes) == cost(x, y)
    a, b = suffixes
    splits = other_words = 0
    for tag, i, j, k, l in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        if j-i == 2 and l-k == 1 and ''.join(a[i:j]) == b[k]:
            splits += 1
        else:
            assert j-i == l-k == 1
            other_words += 1
    turn_b = results[1]['pivot']
    results[1].update(before100_edits_vs_A=cost(texts[0][turn-100:turn], texts[1][turn_b-100:turn_b]),
                      tail_edits_vs_A=len(changes), tail_differences=' '.join(map(str, changes)),
                      tail_two_A_words_to_one_B=splits, tail_single_word_changes=other_words)
    results[2]['engraver_edits_vs_A'] = cost(texts[0][4828:turn], inba[366773:results[2]['pivot']])

    # Look for other exact parallels to the missing early portion and shared ending.
    fold = lru_cache(None)(letters)
    early = [fold(w) for p, k, w in docs[A] if (5, 1) <= (p, k) < (8, 31)]
    q, r = windows(early), windows([fold(w) for w in a])
    seen, hits = set(), []
    for pin, rows in records(raw):
        assert pin not in seen
        seen.add(pin)
        if pin != A:
            bank = windows([z for _, _, w in rows if (z := fold(w))])
            hits.append((pin, len(bank & q), len(bank & r)))
    other = [n for pin, _, n in hits if pin != B]
    results[0].update(others=len(hits), early_words=len(early), early_nines=len(q),
                      early_max=max(m for _, m, _ in hits), tail_nines=len(r),
                      tail_B=next(n for pin, _, n in hits if pin == B), tail_other_max=max(other))
    write(out / 'pool.csv', results)


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))

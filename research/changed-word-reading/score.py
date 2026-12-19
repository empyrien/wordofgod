"""Score replacement-word sequences: adjacency against shuffles, and unlabelled lists for readers.

Usage: python3 score.py <inba3.txt> <quran.json> <rows.json> <out.json> <reader_lists.txt> <reader_key.json>
"""
import json
import random
import sys

import text

SEED, SHUFFLES = 4662, 9999


def pairs(inba, quran_path):
    seen = set()
    qt, _, _ = text.quran(quran_path)
    streams = [[text.key(t) for t in qt]] + [[text.key(t) for t in ch['toks']] for ch in text.commentary(inba)]
    for s in streams:
        seen.update(zip(s, s[1:]))
    return seen


def adjacency(seq, seen):
    return sum(1 for a, b in zip(seq, seq[1:]) if (a, b) in seen)


def test(seq, seen, rng):
    observed = adjacency(seq, seen)
    work, hits, total = list(seq), 0, 0
    for _ in range(SHUFFLES):
        rng.shuffle(work)
        t = adjacency(work, seen)
        total += t
        hits += t >= observed
    return dict(words=len(seq), neighbouring_pairs=max(len(seq) - 1, 0), attested=observed,
                shuffle_mean=round(total / SHUFFLES, 3), p=(1 + hits) / (SHUFFLES + 1))


def plain(word):
    return ' '.join(m.group() for m in text.LETTERS.finditer(text.bare(word)))


if __name__ == '__main__':
    inba, quran_path, rows_path, out, lists_path, key_path = sys.argv[1:7]
    rows = json.load(open(rows_path, encoding='utf-8'))
    seen = pairs(inba, quran_path)
    rng = random.Random(SEED)
    primary = [r for r in rows if not r['set_aside']]
    sequences = {
        'primary': [text.key(r['replacement_form']) for r in primary],
        'secondary': [text.key(r['replacement_form']) for r in rows],
        'comparison': [text.key(r['quran_form']) for r in primary],
    }
    result = {name: test(seq, seen, rng) for name, seq in sequences.items()}
    result['primary_words'] = [plain(r['replacement']) for r in primary]
    result['comparison_words'] = [plain(r['quran_word']) for r in primary]
    json.dump(result, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    lists = {'primary': result['primary_words'], 'comparison': result['comparison_words']}
    for k in (1, 2, 3):
        s = list(result['primary_words'])
        rng.shuffle(s)
        lists['shuffle%d' % k] = s
    order = list(lists)
    rng.shuffle(order)
    labels = dict(zip('ABCDE', order))
    with open(lists_path, 'w', encoding='utf-8') as f:
        for label, name in labels.items():
            f.write('List %s\n%s\n\n' % (label, ' '.join(lists[name])))
    json.dump(labels, open(key_path, 'w'), indent=1)
    for name in sequences:
        print(name, result[name])

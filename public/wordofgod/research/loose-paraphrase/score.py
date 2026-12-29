"""Score the changed words of looser paraphrase: adjacency at the joins between places, power on Arabic prose, reader lists.

Each segment gives a block of one or more changed words in their own order. Neighbouring words inside a block are the
Bab's own phrase and stand in the commentary by construction, so only the joins between blocks are scored: the last
word of one place against the first word of the next. The null shuffles whole blocks.

Usage: python3 score.py <inba3.txt> <quran.json> <kitab-i-aqdas.xhtml> <held.json> <out.json> <reader_lists.txt> <reader_key.json>

The reference pairs, the adjacency score and the shuffles are those of ../changed-word-reading/score.py, imported
unchanged. Power is measured on contiguous runs of the Arabic Kitab-i-Aqdas, which is not among the reference texts.
"""
import html
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'changed-word-reading'))
import text  # noqa: E402
import score as earlier  # noqa: E402

SEED, ALPHA, POWER_RUNS, PLANT = 4662, 0.025, 200, 16
AQDAS_START = 'إنّ أوّل ما كتب الله على العباد'


def aqdas(path):
    """Reduced words of the Arabic text of the Kitab-i-Aqdas, from its first verse for 6,000 words."""
    s = html.unescape(re.sub(r'<[^>]+>', ' ', open(path, encoding='utf-8').read()))
    flat = ' '.join(s.split())
    start = text.bare(flat).find(text.bare(AQDAS_START))
    assert start >= 0, 'opening of the Aqdas not found'
    words = [t for t, _ in text.words(text.bare(flat)[start:])]
    return [text.key(w) for w in words[:6000]]


def blocks_of(words):
    out, last = [], None
    for w in words:
        k = (w['chapter'], w['segment'])
        if k != last:
            out.append([])
            last = k
        out[-1].append(w)
    return out


def joins(blocks, seen):
    return sum(1 for a, b in zip(blocks, blocks[1:]) if (a[-1], b[0]) in seen)


def block_test(blocks, seen, rng, shuffles=earlier.SHUFFLES):
    observed = joins(blocks, seen)
    work, hits, total = list(blocks), 0, 0
    for _ in range(shuffles):
        rng.shuffle(work)
        t = joins(work, seen)
        total += t
        hits += t >= observed
    return dict(places=len(blocks), words=sum(len(b) for b in blocks), joins=max(len(blocks) - 1, 0), attested=observed,
                shuffle_mean=round(total / shuffles, 3), p=(1 + hits) / (shuffles + 1))


def cut(seq, sizes):
    out, k = [], 0
    for n in sizes:
        out.append(seq[k:k + n]); k += n
    return out


def sequences(held):
    kept = [w for ch in held['chapters'] for s in ch['segments'] for w in s['changed'] if not w['set_aside']]
    kept.sort(key=lambda w: (w['chapter'], w['i']) if 'chapter' in w else 0)
    subs = [w for w in kept if w['kind'] == 'substituted']
    return kept, subs


def main():
    inba, quran_path, aqdas_path, held_path, out, lists_path, key_path = sys.argv[1:8]
    held = json.load(open(held_path, encoding='utf-8'))
    for ch in held['chapters']:
        for s in ch['segments']:
            for w in s['changed']:
                w['chapter'], w['segment'] = ch['chapter'], s['i0']
    kept, subs = sequences(held)
    seen = earlier.pairs(inba, quran_path)
    rng = random.Random(SEED)
    K = lambda ws, f: [[text.key(w[f]) for w in b] for b in blocks_of(ws)]
    seqs = {'primary': K(kept, 'commentary'), 'secondary': K(subs, 'commentary'), 'comparison': K(subs, 'quran')}
    result = {name: block_test(b, seen, rng) for name, b in seqs.items()}
    for name in ('primary', 'secondary'):
        result[name]['passes'] = result[name]['p'] <= ALPHA

    # Power: contiguous Arabic prose of the same length cut into blocks of the same sizes, and a 16-place run of
    # Arabic prose (one word per place) planted at a random place in the primary blocks.
    aq = aqdas(aqdas_path)
    prng = random.Random(SEED)
    sizes = [len(b) for b in seqs['primary']]
    n, m = sum(sizes), len(sizes)
    power, plant = [], []
    for _ in range(POWER_RUNS):
        k = prng.randrange(0, len(aq) - n)
        power.append(block_test(cut(aq[k:k + n], sizes), seen, random.Random(prng.random()), 999)['p'])
        k = prng.randrange(0, len(aq) - PLANT)
        at = prng.randrange(0, m - PLANT + 1)
        planted = [list(b) for b in seqs['primary']]
        for t in range(PLANT):
            planted[at + t] = [aq[k + t]]
        plant.append(block_test(planted, seen, random.Random(prng.random()), 999)['p'])
    attested_aq = sum(1 for a, b in zip(aq, aq[1:]) if (a, b) in seen) / (len(aq) - 1)
    result['power'] = dict(runs=POWER_RUNS, words=n, places=m, alpha=ALPHA,
                           whole_sequence_of_arabic_prose=sum(p <= ALPHA for p in power) / POWER_RUNS,
                           planted_run_of_16_places=sum(p <= ALPHA for p in plant) / POWER_RUNS,
                           share_of_aqdas_pairs_attested=round(attested_aq, 3))
    result['segments'] = sum(len(ch['segments']) for ch in held['chapters'])
    result['changed_words'] = sum(len(s['changed']) for ch in held['chapters'] for s in ch['segments'])
    result['primary_words'] = [earlier.plain(w['commentary_spelling']) for w in kept]
    result['comparison_words'] = [earlier.plain(w['quran_spelling']) for w in subs]
    json.dump(result, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    plain_blocks = [[earlier.plain(w['commentary_spelling']) for w in b] for b in blocks_of(kept)]
    lists = {'primary': result['primary_words'], 'comparison': result['comparison_words']}
    for k in (1, 2, 3):
        s = [list(b) for b in plain_blocks]
        rng.shuffle(s)
        lists['shuffle%d' % k] = [w for b in s for w in b]
    order = list(lists)
    rng.shuffle(order)
    labels = dict(zip('ABCDE', order))
    with open(lists_path, 'w', encoding='utf-8') as f:
        for label, name in labels.items():
            f.write('List %s\n%s\n\n' % (label, ' '.join(lists[name])))
    json.dump(labels, open(key_path, 'w'), indent=1)
    for name in seqs:
        print(name, result[name])
    print('power', result['power'])


if __name__ == '__main__':
    main()

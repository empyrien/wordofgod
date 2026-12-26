"""Split an already generated proof.py packet before interpretation."""
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
import sys


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def generate(folder, out):
    out.mkdir()
    arms = defaultdict(list)
    with (folder / 'KEY.tsv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            arms[r['pair_id']].append(r)
    with (folder / 'cards.tsv').open(encoding='utf-8') as f:
        text = {r['card_id']: r['text'] for r in csv.DictReader(f, delimiter='\t')}
    decks = defaultdict(list)
    identical = 0
    for tag in ('INTACT', 'CAND'):
        pairs = sorted((a for a in arms if a.startswith(tag+'|')), key=digest)
        for i, p in enumerate(pairs):
            x, y = sorted(arms[p], key=lambda z: z['arm'] != tag)
            assert x["arm"] == tag and len(arms[p]) == 2
            l, r = [text[a['card_id']].split() for a in (x, y)]
            assert len(l) == 6 and sorted(l) == sorted(r)
            identical += int(l == r)
            g = 2 * (i % 2)
            for j, z in enumerate((x, y)):
                decks[g + (j + (i//2) % 2) % 2].append(z['card_id'])
    assert len(text) == sum(map(len, decks.values())) == 314
    with (out / 'manifest.csv').open('w',encoding='utf-8', newline='') as f:
        wr = csv.writer(f, lineterminator='\n')
        wr.writerow(['list','item','base_id','text_digest'])
        for i in range(4):
            items = sorted(decks[i], key=lambda x: digest('deck39 '+x))
            for mode in ('x','y'):
                name = chr(97+i) + mode
                rows = []
                for j, id_ in enumerate(items if mode == 'x' else reversed(items), 1):
                    wr.writerow([name, j, id_, digest(text[id_])])
                    rows.append(str(j)+'\t'+text[id_])
                (out / (name + '.tsv')).write_text('\n'.join(rows)+'\n', encoding='utf-8')
    print([len(decks[i]) for i in range(4)], 'identical permutations', identical)


if __name__ == '__main__':
    generate(*map(Path,sys.argv[1:]))

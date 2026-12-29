"""Independent replay of order-*.csv, using the two frozen scorers and normalization.
python3 -B order_audit.py RAW DATA [ar|fa]
Does not import either experiment driver or write results. Run without -O.
"""
import csv
import math
import random
import sys
from bisect import bisect_left
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from ordered_words import make_scorer as ordered
from unspaced import clean
from word_breaks import make_scorer as lexical


def rows(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def digest(s):
    return sha256(s.encode()).hexdigest()


def stream(name):
    return random.Random(int(digest('27240 ' + name), 16))


def windows(text):
    return (text[i:i+32] for i in range(len(text)-31))


def sample(raw, lang, expected):
    # Only keys up to the last reported selection could have displaced any of it.
    # Screen their windows against all training paragraphs in BOTH languages.
    def key(pin, p):
        return digest('27240 ' + pin + ' ' + p)

    last = max(key(r['pin'], r['paragraph']) for r in expected)
    meta = rows(raw/'records.csv')
    blocked = {r['family'] for r in meta if r['panel'] in ('BB', 'BH')}
    preferred = {}
    for m in sorted(meta, key=lambda r: (-int(r['words']), r['pin'])):
        preferred.setdefault((m['panel'], m['family']), m)
    use = {m['pin']: m for (panel, fam), m in preferred.items()
           if m['lang'] in ('ar', 'fa') and
           ((panel == 'BH' and m['lang'] == lang) or (panel == 'AB' and fam not in blocked))}
    norm = lru_cache(150000)(clean)
    train, candidates, needles = [], [], set()
    with (raw/'forms.tsv').open(encoding='utf8') as f:
        for line in f:
            if not line.strip():
                continue
            pin, p, *tokens = line.rstrip('\n').split('\t')
            if pin not in use:
                continue
            m = use[pin]
            if m['panel'] == 'BH' and key(pin, p) > last:
                continue
            words = list(filter(None, map(norm, tokens)))
            if not words:
                continue
            if m['panel'] == 'AB':
                train.append((m['lang'], ' '.join(words)))
            elif len(text := ''.join(words)) >= 150:
                candidates.append((key(pin, p), pin, p, m['family'], words))
                needles.update(windows(text))
    overlap = set()
    for _, para in train:
        overlap.update(s for s in windows(para.replace(' ', '')) if s in needles)
    selected = {}
    for _, pin, p, fam, words in sorted(candidates):
        if not any(s in overlap for s in windows(''.join(words))):
            selected.setdefault(fam, (pin, p, words))
    assert len(selected) == 80
    return [p for l, p in train if l == lang], selected


def tiles(words, cuts):
    # Number tokens by source identity, including duplicates. Clip each interval
    # separately so that the two parts of a word crossing the midpoint stay fixed.
    fragments, groups = [], []
    for lo, hi in zip(cuts, cuts[1:]):
        group, pos = [], 0
        for token in words:
            end = pos + len(token)
            if end > lo and pos < hi:
                if pos >= lo and end <= hi:
                    group.append(len(fragments))
                fragments.append(token[max(0, lo-pos):hi-pos])
            pos = end
        groups.append(group)
    assert ''.join(fragments) == ''.join(words)[cuts[0]:cuts[-1]]
    return fragments, groups


def reorder(items, groups, rng=None):
    result = list(range(len(items)))
    for indices in groups:
        seq = indices[:]
        if rng is None:
            for i in range(0, len(seq)-1, 2):
                seq[i:i+2] = reversed(seq[i:i+2])
        else:
            rng.shuffle(seq)
        for slot, index in zip(indices, seq):
            result[slot] = index
    assert sorted(result) == list(range(len(items)))
    return [items[i] for i in result]


def rank(v, scores):
    # Equal scores count against the candidate. Use the same rounded values.
    assert len(scores) == 199
    return (200 - bisect_left(sorted(scores), v)) / 200


def controls(data, lang, model, lex, selected, table, old):
    lead = [r for r in rows(data/'vertical-letters.csv') if r['reader'] == 'lead']
    assert list(selected) == [r["family"] for r in table.values() if r["arm"] == "genuine"]
    summary = defaultdict(list)
    for i, (family, (pin, p, words)) in enumerate(selected.items()):
        tag = pin + ' ' + p
        col = ('inside_right', 'inside_left')[i % 2]
        lens = [len(clean(''.join(r[col].split()))) for r in lead]
        text = ''.join(words)
        a = stream('offset ' + tag).randrange(1, len(text)-sum(lens))
        cuts = (a, a+sum(lens[:17]), a+sum(lens))
        tokens, groups = tiles(words, cuts)
        current = iter(text[a:cuts[-1]])
        pieces = [''.join(next(current) for _ in range(n)) for n in lens]
        shuffled = reorder(pieces, [list(range(17)), list(range(17, 34))], stream('foil '+tag))
        trials = {'genuine': ''.join(pieces), 'pieces': ''.join(shuffled),
                  'words': ''.join(reorder(tokens, groups, stream('words '+tag)))}
        fresh = i >= 40
        stage = 'fresh' if fresh else 'development'
        if fresh:
            trials['pairs'] = ''.join(reorder(tokens, groups))
            gen = stream('order other words '+tag)
            null, base = [], []
            for _ in range(199):
                other = ''.join(reorder(tokens, groups, gen))
                null.append(round(model(other), 8))
                base.append(round(lex(other, lens)[0], 8))
            assert all(map(math.isfinite, null + base))
        for arm, s in trials.items():
            r = table.pop((pin, p, arm))
            assert (r['group'], r['family'], r['lengths']) == (stage, family, 'DH'[i % 2])
            assert int(r['whole_words']) == sum(map(len, groups)) and int(r['offset']) == a
            assert r['digest'] == digest(s), (tag, arm)
            sizes = [len(t) for t in shuffled] if arm == 'pieces' else lens
            x, y = round(model(s), 8), round(lex(s, sizes)[0], 8)
            assert (x, y) == (float(r['score']), float(r['lexical'])), (tag, arm)
            if not fresh:
                original = old.pop((pin, p, arm))
                assert original['digest'] == r['digest'] and float(original['score']) == y
            if arm == 'genuine':
                x0, y0 = x, y
                assert r['win'] == r['lex_win'] == ''
            else:
                assert int(r['win']) == (x < x0) and int(r['lex_win']) == (y < y0)
            if fresh and arm in ('words', 'genuine'):
                assert rank(x, null) == float(r['order_p']) and rank(y, base) == float(r['lex_p']), tag
            else:
                assert r['order_p'] == r['lex_p'] == ''
            summary[stage, arm].append(r)
        if (i+1) % 10 == 0:
            print(lang, i+1, 'passages verified', flush=True)
    assert not table and not old
    for row in rows(data/'order-summary.csv'):
        if row['lang'] != lang:
            continue
        block = summary.pop((row['group'], row['arm']))
        assert len(block) == int(row['n']) == 40
        for key in ('win', 'lex_win', 'order_p', 'lex_p'):
            values = [float(r[key]) for r in block if r[key] != '']
            tail = key.endswith('_p')
            total = sum(v <= .025 for v in values) if tail else int(sum(values))
            assert row[key + ('_pass' if tail else '')] == (str(total) if values else '')
    assert not summary


def history(data, model):
    # Recover the fixed 34-place panel rather than taking its order from the CSV.
    keys = {r['code']: r for r in rows(data/'vertical-key.csv')}
    old = {(r['reader'], r['code']): r['digest'] for r in rows(data/'breaks-historical.csv')}
    hist = {(r['leaf'], r['transcription'], r['code']): r for r in rows(data/'order-history.csv')}
    assert len(hist) == 32 and len(old) == 16 and len(keys) == 8
    panels = defaultdict(list)
    for r in rows(data/'vertical-letters.csv'):
        panels['15', r['reader']].append(r)
    for r in rows(data/'order-letters.csv'):
        assert int(r['canvas']) == 2 * int(r['leaf'][:-1]) + (1 if r['leaf'][-1] == 'a' else 2)
        panels[r['leaf'][:-1], 'new'].append(r)
    assert set(panels) == {('15','lead'), ('15','reserve'), ('21','new'), ('47','new')}
    seed = 271927
    rng = random.Random(seed)
    ids = list(range(34))
    for j, (col, codes) in enumerate([('inside_right', 'ABCD'), ('inside_left', 'EFGH')]):
        rules = ['top', 'reverse', 'pairs', 'local']
        random.Random(seed+100+j).shuffle(rules)
        # Historical pairs exchange indices 16 and 17 across the physical break.
        orders = {'reverse': ids[::-1], 'pairs': [i ^ 1 for i in ids], 'top': ids,
                  'local': reorder(ids, [ids[:17], ids[17:]], rng)}
        for (leaf, reader), lines in panels.items():
            assert [(r['leaf'], int(r['line'])) for r in lines] == [
                (leaf + side, n) for side in 'ab' for n in range(1,18)]
            pieces = [clean(''.join(r[col].split())) for r in lines]
            values = {}
            for code, rule in zip(codes, rules):
                idx = orders[rule]
                assert (keys[code]['col'], keys[code]['rule']) == (col, rule)
                assert keys[code]['order'].split() == [str(i+1) for i in idx]
                r = hist.pop((leaf, reader, code))
                assert r['rule'] == rule and r['col'] == col
                arranged = [pieces[i] for i in idx]
                text = ''.join(arranged)
                assert len(text) == int(r['n']) and digest(text) == r['digest']
                if leaf == '15':
                    assert digest(text) == old.pop((reader, code))
                sides = [[j for j, src in enumerate(idx) if src // 17 == side] for side in (0,1)]
                draws = stream('order history ' + ' '.join((leaf, reader, code)))
                scores = [round(model(''.join(reorder(arranged, sides, draws))), 8) for _ in range(199)]
                v = round(model(text), 8)
                assert all(map(math.isfinite, scores))
                assert v == float(r['score']) and rank(v, scores) == float(r['p'])
                values[code] = (v, int(r['strict_first']))
            for code, (v, flag) in values.items():
                assert flag == (v > max(x for c, (x, _) in values.items() if c != code))
            print(leaf, reader, col, 'strict first', [c for c, (_, w) in values.items() if w], flush=True)
    assert not hist and not old


def run(raw, data, lang):
    def index(name):
        block = [r for r in rows(data/name) if r['lang'] == lang]
        by_key = {(r['pin'], r['paragraph'], r['arm']): r for r in block}
        assert len(block) == len(by_key)
        return by_key

    table = index('order-controls.csv')
    old = index('breaks-controls.csv')
    assert len(table) == 280 and len(old) == 120
    train, selected = sample(raw, lang, table.values())
    print(lang, len(train), 'training paragraphs', sum(len(p.split()) for p in train), 'tokens', flush=True)
    model = ordered(train)
    controls(data, lang, model, lexical(train), selected, table, old)
    if lang == 'ar':
        history(data, model)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Assertions required")
    assert rank(1, [0]*195 + [1]*4) == .025 and rank(1, [0]*194 + [1]*5) == .03
    for language in sys.argv[3:] or ('ar', 'fa'):
        run(Path(sys.argv[1]), Path(sys.argv[2]), language)

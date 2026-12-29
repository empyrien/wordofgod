import hashlib
import random
from collections import Counter, defaultdict
from itertools import combinations
from math import prod

SEED = 'stair-2'                                 # fixed before any reading
STAIR, AS_WRITTEN = '123', 'as_written'          # '123' = opening of member 1, middle of 2, close of 3
ORDERS = (STAIR, '231', '312', '321', '213', '132')
SIGN = dict(zip(ORDERS, (1, 1, 1, -1, -1, -1)))  # each piece falls once on each side and cancels
ROW_MIN, ROW_MAX, PIECE_MIN = 8, 30, 2           # words per member, words per piece
FRAME_MAX, RUN, EDGE = 0.01, 6, 2                # chance limit, quotation length, words each side of a join

CRITERION = """Some cards are passages as written and others are rearranged; nothing marks which.
Read the words in the order given. You may supply vowels, pauses and an implied 'is', and ignore an 'and'
left at the very start or end. Add, drop or move nothing else.
First write one sentence saying what the text says. Then mark 1 only if all four hold, otherwise 0:
1. every word has a grammatical place;
2. person, gender and number stay consistent (a pronoun may refer outside the text, but consistently);
3. it is one thought: the close completes what the opening begins, by way of the middle;
4. your sentence needs something specific from the opening, the middle and the close.
If unsure, mark 0. Familiar phrases, devout tone and rhythm do not count."""

def rank(*parts):
    """Fixed arbitrary order, so no draw is anyone's choice."""
    return hashlib.sha256('|'.join(map(str, (SEED, *parts))).encode()).hexdigest()

def reading(words, place, starts, cuts, order):
    """Take slots 1, 2, 3 from the members named in order; words inside a piece never move."""
    out = {'parts': [], 'spans': []}
    for slot, member in enumerate(order):
        s, cut = starts[int(member) - 1], cuts[int(member) - 1]
        p, j = place[s]
        out['spans'].append([p, j + cut[slot], j + cut[slot + 1]])
        out['parts'].append(' '.join(words[s + cut[slot]:s + cut[slot + 1]]))
    return out

def series(words, place, common, opens, note):
    """Find three successive parallel members and their two cuts, logging every refusal in note."""
    at, last, found, kept = defaultdict(list), {}, [], []
    for i, w in enumerate(words):
        at[w].append(i)
        last[place[i][0]] = i + 1                # where each paragraph stops
    for opener, spots in at.items():
        spots.append(len(words))
        for a, b, c, stop in zip(spots, spots[1:], spots[2:], spots[3:]):
            note['series_examined'] += 1
            starts, stops = (a, b, c), (b, c, min(stop, last[place[c][0]]))
            size = [e - s for s, e in zip(starts, stops)]
            if b > last[place[a][0]] or c > last[place[b][0]]:
                note['broken_by_paragraph'] += 1
            elif min(size) < ROW_MIN or max(size) > min(ROW_MAX, 2 * min(size)):
                note['member_short_long_or_uneven'] += 1
            elif a and words[a - 1] == words[b - 1] == words[c - 1]:
                note['opening_lies_further_left'] += 1
            else:
                rows, options = [words[s:e] for s, e in zip(starts, stops)], []
                tally = [Counter(r) for r in rows]
                shared = [w for w in rows[0] if w != opener and all(t[w] == 1 for t in tally)]
                for h1, h2 in combinations(shared, 2):
                    cuts = [(0, r.index(h1) + 1, r.index(h2) + 1, len(r)) for r in rows]
                    pieces = [[tuple(r[x:y]) for x, y in zip(k, k[1:])] for r, k in zip(rows, cuts)]
                    least = min(len(p) for row in pieces for p in row)      # 0 if their order differs
                    if least >= PIECE_MIN and all(len(set(slot)) == 3 for slot in zip(*pieces)):
                        frame = (opener, h1, h2)
                        chance = prod(min(1, len(r) * common(w)) for r in rows for w in frame) ** (1 / 3)
                        options.append((least, -chance, cuts, frame))
                good = [o for o in options if -o[1] <= FRAME_MAX]
                if good:
                    _, minus, cuts, frame = max(good)
                    found.append((not opens(opener), a, stops[2], -minus, starts, cuts, frame))
                else:
                    note['frame_too_common' if options else 'no_two_shared_cuts'] += 1
    for s in sorted(found):                      # paragraph-type openers first, then the earliest
        if any(s[1] < t[2] and t[1] < s[2] for t in kept):
            note['overlaps_kept_series'] += 1
        else:
            kept.append(s)
    if not note:
        note['no_word_comes_three_times'] += 1
    return kept

def run(corpus, half=0):
    """half=0 returns the families to read now; half=1 the held-back ones, for the repeat only."""
    corpus, freq, head = list(corpus), defaultdict(Counter), defaultdict(Counter)
    for _, _, lang, paragraphs in corpus:
        for p in filter(None, paragraphs):
            freq[lang].update(p)
            head[lang][p[0]] += 1
    total = {k: (freq[k].total(), head[k].total()) for k in freq}
    blocks, tests, seen, outcome = [], [], {}, defaultdict(Counter)
    for n, (work, family, lang, paragraphs) in enumerate(corpus):
        words = [w for p in paragraphs for w in p]
        place = [(i, j) for i, p in enumerate(paragraphs) for j in range(len(p))]
        common = lambda w: freq[lang][w] / total[lang][0]
        opens = lambda w: head[lang][w] / total[lang][1] > common(w)
        for inner, start, _, chance, starts, cuts, frame in series(words, place, common, opens, outcome[work]):
            same = '123'[int(rank('member', work, start), 16) % 3] * 3
            read = {o: reading(words, place, starts, cuts, o) for o in ORDERS}
            read[AS_WRITTEN] = reading(words, place, starts, cuts, same)
            runs = {tuple(words[i:i + RUN]) for s, k in zip(starts, cuts) for i in range(s, s + k[3] - RUN + 1)}
            joins = set()
            for o in ORDERS:
                text = ' '.join(read[o]['parts']).split()
                x, y, _ = (e - s for _, s, e in read[o]['spans'])
                joins |= {tuple(text[max(0, q - EDGE):q + EDGE]) for q in (x, x + y)}
            seen.update((g, []) for g in runs | joins)
            tests.append((n, runs, joins))
            blocks.append({'work': work, 'family': family, 'author': work[:2], 'lang': lang,
                           'start': place[start], 'frame': frame, 'chance': chance,
                           'opener_heads_paragraphs': not inner, 'readings': read})
    lengths = {len(g) for g in seen}
    for n, (_, _, _, paragraphs) in enumerate(corpus):       # where else does this wording occur?
        words = [w for p in paragraphs for w in p]
        for size in lengths:
            for g in zip(*(words[i:] for i in range(size))):
                if g in seen:
                    seen[g].append(n)
    pool, queue, cards, key, counts = defaultdict(list), defaultdict(list), {}, {}, defaultdict(Counter)
    for i, (b, (n, runs, joins)) in enumerate(zip(blocks, tests)):
        if (any(corpus[m][1] != b['family'] for g in runs for m in seen[g])
                or any(seen[g].count(n) > 1 for g in runs)):
            b['status'] = 'quotation_or_refrain'
        elif any(seen[g] for g in joins):
            b['status'] = 'junction_already_attested'
        else:
            b['status'], b['use'] = 'eligible', 'family_already_represented'
            pool[b['family']].append((not b['opener_heads_paragraphs'], b['chance'],
                                      rank('block', b['work'], b['start']), i))
    for family, options in pool.items():                     # one block per family
        i = min(options)[-1]
        queue[blocks[i]['author']].append((rank('family', family), i))
    for line in queue.values():                              # alternate families are held back
        for k, (_, i) in enumerate(sorted(line)):
            blocks[i]['use'] = 'read_now' if k % 2 == half else 'other_half'
    for i, b in enumerate(blocks):
        use = b.get('use', b['status'])
        outcome[b['work']][use] += 1
        if use == 'read_now':
            shift = int(rank('packet', b['work'], b['start']), 16)
            for k, order in enumerate((*ORDERS, AS_WRITTEN)):
                card = rank('card', b['work'], b['start'], order)[:12]
                key[card] = (i, order)
                cards[card] = {'packet': (shift + k) % 7 + 1, 'lang': b['lang'],
                               'text': ' '.join(b['readings'][order]['parts'])}
        elif b['status'] == 'eligible':
            for r in b['readings'].values():
                r['parts'] = []                              # positions only, so nobody reads ahead
    for work, *_ in corpus:
        counts[work[:2]].update(outcome[work])
    return {'blocks': blocks, 'key': key, 'criterion': CRITERION,
            'cards': dict(sorted(cards.items(), key=lambda c: (c[1]['packet'], c[0]))),
            'counts': {a: dict(c) for a, c in counts.items()},
            'by_work': {w: dict(c) for w, c in outcome.items()}}

def score(result, passes, lang=None, draws=1999):
    """passes = {card: [1 or 0 per reader]}. Applies the decision rule fixed before any reading."""
    got, diff, out, rng = defaultdict(dict), {}, {}, random.Random(f'{SEED}|score')
    mean = lambda x: sum(x) / max(1, len(x))
    for card, votes in passes.items():
        block, order = result['key'][card]
        if votes and lang in (None, result['blocks'][block].get('lang')):
            got[block][order] = mean(votes)
    for side in ('BB+BH', 'AB'):
        rows = [got[k] for k in sorted(got) if len(got[k]) == 7
                and (result['blocks'][k]['author'] == 'AB') == (side == 'AB')]
        x = diff[side] = [sum(SIGN[o] * r[o] for o in ORDERS) for r in rows]
        m = mean(x)
        flips = sum(mean([v * rng.choice((1, -1)) for v in x]) >= m - 1e-12 for _ in range(draws))
        out[side] = {'families': len(x), 'excess': m, 'p': (1 + flips) / (1 + draws),
                     'upper95': m + 1.645 * (mean([(v - m) ** 2 for v in x]) / max(1, len(x))) ** 0.5,
                     'pass_rate': {o: mean([r[o] for r in rows]) for o in (*ORDERS, AS_WRITTEN)}}
    main, ab, both, beat = out['BB+BH'], out['AB'], diff['BB+BH'] + diff['AB'], 0
    n, gap, rate = main['families'], main['excess'] - ab['excess'], main['pass_rate']
    for _ in range(draws):
        rng.shuffle(both)
        beat += mean(both[:n]) - mean(both[n:]) >= gap - 1e-12
    out['p_over_AB'], out['incomplete_blocks'] = (1 + beat) / (1 + draws), sum(len(g) < 7 for g in got.values())
    if min(n, ab['families']) < 100 or min(rate[AS_WRITTEN], ab['pass_rate'][AS_WRITTEN]) < 0.7:
        out['verdict'] = 'uninformative'
    elif main['p'] < 0.01 and out['p_over_AB'] < 0.05 and all(rate[STAIR] > rate[o] for o in ORDERS[1:]):
        out['verdict'] = 'order effect: repeat on the held-back half'
    else:
        out['verdict'] = 'negative for this reading practice' if main['upper95'] < 0.10 else 'unresolved'
    return out

def selftest():
    a, b, c, d = (r.split() for r in (
        'كل مسافر صادق يطلب ظل النخيل حتي يهدا قلبه', 'كل ملاح ماهر يطلب نجم الشمال حتي يعبر البحر',
        'كل زارع صابر يطلب ماء النهر حتي يبلغ داره', 'كل شيء بعد ذلك سكون'))
    quote, noise = [[w + 'ن' for w in a + b + c + d]], [[f'س{n}' for n in range(5000)]]
    corpus = [('BH-plant', 'F1', 'ar', [a + b, c + d]), ('AB-plain', 'F2', 'ar', noise),
              ('BB-quote', 'F3', 'ar', quote), ('AB-quote', 'F4', 'ar', quote)]
    out, source = run(corpus), {work: paragraphs for work, _, _, paragraphs in corpus}
    found = {x['work']: x for x in out['blocks']}
    assert {w: x['status'] for w, x in found.items()} == {
        'BH-plant': 'eligible', 'BB-quote': 'quotation_or_refrain', 'AB-quote': 'quotation_or_refrain'}
    assert all(r['parts'] == [' '.join(source[w][p][s:e]) for p, s, e in r['spans']]
               for w, x in found.items() for r in x['readings'].values())
    stair = found['BH-plant']['readings'][STAIR]
    assert ' '.join(stair['parts']) == 'كل مسافر صادق يطلب نجم الشمال حتي يبلغ داره'
    assert stair['spans'] == [[0, 0, 4], [0, 13, 16], [1, 7, 9]] and len(out['cards']) == 7
    assert any(x['status'] == 'junction_already_attested'
               for x in run(corpus + [('AB-near', 'F5', 'ar', [a[1:4] + b[4:6]])])['blocks'])
    rng, ids = random.Random(1), range(300)
    fake = {'blocks': [{'author': 'BH' if k < 150 else 'AB'} for k in ids],
            'key': {(k, o): (k, o) for k in ids for o in (*ORDERS, AS_WRITTEN)}}
    worth = {(k, s, m): rng.random() / 2 for k in ids for s in range(3) for m in '123'}
    plain = {(k, o): [1 if o == AS_WRITTEN else sum(worth[k, s, m] for s, m in enumerate(o)) / 3]
             for k, o in fake['key']}   # worth attached to pieces only: must come out negative
    lifted = {(k, o): [v[0] + 0.4 * (o == STAIR and k < 150)] for (k, o), v in plain.items()}
    assert score(fake, plain)['verdict'][:8] == 'negative' and score(fake, lifted)['verdict'][:5] == 'order'
    return 'synthetic checks passed'

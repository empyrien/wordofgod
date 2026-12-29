"""Where two works share a passage and differ only by single words, do those words, read in order,
behave like running language? Standard library only, no I/O. Call run(rows)."""
import random
from array import array
from bisect import bisect_right
from collections import Counter
from itertools import accumulate, groupby

KINDS = ('change', 'near', 'run')
MIN_SITES, MIN_PASSAGES, BAR, MIN_GAP = 3, 30, 0.25, 0.3  # fixed before any run
ALIF = '\u0627'
FOLD = {ord(c): g[0] for g in (ALIF + 'أإآٱ', 'وؤ', 'يىئی', 'هة', 'كک') for c in g} | {0x621: None}

def skeleton(w):  # hamza, alif maqsura, ta marbuta and medial alif are spelling, not a change of word
    t = w.translate(FOLD)
    return t[0] + t[1:-1].replace(ALIF, '') + t[-1] if len(t) > 2 else t

def load(rows):  # one witness per family: the longest, then the lowest pin
    fam, skel = {}, {}
    for r in rows:
        fam.setdefault(r[0] if r[1] in (None, '', '-') else r[1], []).append(r)
    works = sorted((min(v, key=lambda r: (-len(r[4]), r[0])) for v in fam.values()), key=lambda r: r[0])
    ids = {w: skel.setdefault(skeleton(w), len(skel)) for w in dict.fromkeys(w for r in works for w in r[4])}
    S = array('I', (ids[w] for r in works for w in r[4]))
    return works, S, [0, *accumulate(len(r[4]) for r in works)], len(skel)

def shared(S, start):
    """Stretches that keep step around a 5-word string found once in each of two works and nowhere else.
    Every difference is one word for one word, with at least two shared words on either side of it."""
    bits, g, keys, seeds = len(S).bit_length(), random.Random(674), [], []
    low, (c0, c1, c2, c3, c4) = (1 << bits) - 1, [g.getrandbits(60) for _ in range(5)]
    for a, b in zip(start, start[1:]):
        t = S[a:b]
        keys += [((u*c0 + v*c1 + w*c2 + x*c3 + y*c4) % (2**61 - 1) >> (bits + 1)) << bits | n
                 for n, u, v, w, x, y in zip(range(a, b), t, t[1:], t[2:], t[3:], t[4:])]
    keys.sort()
    for _, group in groupby(keys, lambda k: k >> bits):
        ps = [k & low for k in group]
        if len(ps) == 2:
            seeds.append((ps[1] - ps[0]) << bits | ps[0])
    del keys
    found, cover, last, end = [], Counter(), -1, -1
    for s in sorted(seeds):
        d, p = s >> bits, s & low
        x, y = bisect_right(start, p) - 1, bisect_right(start, p + d) - 1
        if (d == last and p < end) or x == y or S[p:p + 5] != S[p + d:p + d + 5]:
            continue
        lo, hi, sites, ends = max(start[x], start[y] - d), min(start[x + 1], start[y + 1] - d), [], []
        same = lambda i: lo <= i < hi and S[i] == S[i + d]
        for i, step in (p + 5, 1), (p - 1, -1):
            while same(i) or (same(i + step) and same(i + 2 * step)):
                if not same(i):
                    sites.append(i)
                    i += 2 * step
                i += step
            ends.append(i)
        last, end, b = d, ends[0], ends[1] + 1
        cover[x, y] += end - b
        if len(sites) >= MIN_SITES:
            found.append((x, y, b, end, d, sorted(sites)))
    return found, cover

def choose(S, start, found, cover):
    """Most changes first, each word of the corpus used once; what a line says plays no part."""
    used, picked, why = bytearray(len(S)), [], Counter(copies=0, overlap=0, parallel=0)
    for x, y, b, e, d, sites in sorted(found, key=lambda f: (-len(f[5]), f[2], f[4])):
        k, size = len(sites), min(start[x + 1] - start[x], start[y + 1] - start[y])
        steps = [i for i in range(k - 1) if S[sites[i] - 1] != S[sites[i + 1] - 1]
                 and S[sites[i] + 1] != S[sites[i + 1] + 1]]  # skip changes standing in the same frame
        reason = ('copies' if 2 * cover[x, y] > size else
                  'overlap' if 1 in used[b:e] or 1 in used[b + d:e + d] else
                  'parallel' if len(steps) < 2 else None)
        if reason:
            why[reason] += 1
            continue
        used[b:e] = used[b + d:e + d] = b'\1' * (e - b)
        lines = {'change': [sites, [s + d for s in sites]],
                 'near': [[s + o for s in sites] for o in (-1, 1, -2, 2)],
                 'run': [range(b, b + k), range(e + d - k, e + d)]}
        pairs = {n: [(ln[i], ln[i + 1]) for ln in lines[n] for i in (range(k - 1) if n == 'run' else steps)]
                 for n in KINDS}
        picked.append((x, y, (b, e - 1, b + d, e + d - 1), lines, pairs, len(steps) == k - 1))
    return picked, why

def decide(table):
    """share: 0 = the changed words are ordered like the words beside them, 1 = like consecutive words."""
    n = {k: sum(t[k][1] for t in table) for k in KINDS}
    r = {k: sum(t[k][0] for t in table) / max(n[k], 1) for k in KINDS}
    gap, verdict, share, se = r['run'] - r['near'], 'INCONCLUSIVE', None, None
    if len(table) >= MIN_PASSAGES and min(n.values()) and gap >= MIN_GAP:
        share = (r['change'] - r['near']) / gap
        wt = {'change': 1, 'near': share - 1, 'run': -share}
        se = sum(sum(wt[k] * (t[k][0] - r[k] * t[k][1]) / n[k] for k in KINDS) ** 2 for t in table) ** .5 / gap
        if share >= BAR and share > 3 * se and r['change'] > 0:
            verdict = 'PASS'
        elif share + 3 * se < BAR:
            verdict = 'FAIL'
    return {'verdict': verdict, 'share': share, 'se': se, 'rates': r, 'counts': n, 'used': len(table)}

def analyse(rows):
    works, S, start, V = load(rows)
    found, cover = shared(S, start)
    picked, why = choose(S, start, found, cover)
    seen = {S[i] * V + S[j]: () for p in picked for n in KINDS for pair in p[4][n]
            for i, j in (pair, pair[::-1])}
    for w, r in enumerate(works):  # up to four works in which each needed pair is adjacent in a paragraph
        t, stops = S[start[w]:start[w + 1]], set(r[3])
        for i, (a, b) in enumerate(zip(t, t[1:]), 1):
            v = seen.get(a * V + b)
            if v is not None and len(v) < 4 and w not in v and i not in stops:
                seen[a * V + b] = v + (w,)
    def score(x, y, pairs):  # +1: known only in this order, -1: only reversed, in two or more other works
        known = [[sum(w not in (x, y) for w in seen[S[i] * V + S[j]]) > 1 for i, j in (ij, ij[::-1])]
                 for ij in pairs]
        return sum(f - b for f, b in known), sum(f != b for f, b in known)
    def word(p):  # 'pin:paragraph:word' and the word as spelled
        w = bisect_right(start, p) - 1
        r, i = works[w], p - start[w]
        k = bisect_right(r[3], i)
        return f'{r[0]}:{k + 1}:{i + 1 - (r[3][k - 1] if k else 0)}', r[4][i]
    table = [{n: score(p[0], p[1], p[4][n]) for n in KINDS} for p in picked]
    out = decide(table)
    if decide(table[1:])['verdict'] != out['verdict']:  # must not hang on the longest passage
        out['verdict'] = 'INCONCLUSIVE'
    clean = [m for m, p in enumerate(picked) if p[5]][:MIN_PASSAGES]
    items = [(m, n, ln) for m in clean for n in KINDS for ln in picked[m][3][n][:2]]
    random.Random(674).shuffle(items)
    authors = Counter(works[p[0]][0][:2] + '-' + works[p[1]][0][:2] for p in picked)
    return out | {
        'coverage': {'works': len(rows), 'witnesses': len(works), 'words': len(S), 'stretches': len(found),
                     'excluded': dict(why), 'authors': dict(authors)},
        'sheet': [(c, ' '.join(word(q)[1] for q in ln)) for c, (_, _, ln) in enumerate(items, 1)],
        'key': [(c, m, n) for c, (m, n, _) in enumerate(items, 1)],
        'passages': [{'lang': (works[x][2], works[y][2]), 'span': [word(q)[0] for q in span],
                      'lines': [[word(q) for q in ln] for ln in lines['change']], 'score': t}
                     for (x, y, span, lines, _, _), t in zip(picked, table)]}

def judge(key, readable):
    """Blind stage: readable = labels a reader marked as one sensible phrase before seeing the key."""
    table = {}
    for label, passage, kind in key:
        hits, n = table.setdefault(passage, {k: (0, 0) for k in KINDS})[kind]
        table[passage][kind] = (hits + (label in readable), n + 1)
    return decide(list(table.values()))

def synthetic(planted):
    """Toy language of 60 words with 15 permitted successors each; 201 shared passages, 9 changes in each."""
    g = random.Random(41)
    after = [g.sample(range(60), 15) for _ in range(60)]
    def prose(n):
        out = [g.randrange(60)]
        while len(out) < n:
            out.append(g.choice(after[out[-1]]))
        return out
    texts = [prose(500) for _ in range(60)]
    for i in range(201):
        old, line, pad = prose(66), prose(9), 80 if i else 1  # pair 0 is a near-complete copy: must be excluded
        if not planted:
            g.shuffle(line)
        new = old[:]
        new[4:62:7] = line
        texts += [prose(pad) + t + prose(pad) for t in (old, new)]
    return [(f'BB{i:05}', f'F{i}', '-', [len(t)], [f'w{v}' for v in t]) for i, t in enumerate(texts)]

def run(rows):
    tests = {name: analyse(synthetic(name == 'planted')) for name in ('planted', 'shuffled')}
    got = {k: (t['verdict'], t['coverage']['excluded']['copies']) for k, t in tests.items()}
    out = analyse(rows) | {'synthetic': got}
    if got != {'planted': ('PASS', 1), 'shuffled': ('FAIL', 1)}:
        out['verdict'] = 'INVALID'
    return out

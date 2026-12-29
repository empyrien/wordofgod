"""Word-by-word alignment of every chapter of the Qayyum al-Asma against the whole Qur'an.

Usage: python3 align.py <inba3.txt> <quran.json> <out.json> [--chapters dev|held|all]

Rule (fixed on the development chapters; see protocol.md):
  seeds      three consecutive equal words, or four equal words around one free position;
  extension  along the same diagonal, +1 for an equal word, -1 for a different word, stopping when the running
             score falls more than 1.5 below its best (so two different words in a row end a segment);
  retained   segments with at least four equal words holding at least thirteen letters;
  selection  best score first, then more letters, fewer differences, earlier Qur'an position; no commentary word
             may belong to two selected segments.
"""
import json
import sys
from collections import defaultdict
from multiprocessing import Pool

import text

XDROP = 1.5
MIN_EQUAL, MIN_LETTERS, NEAR = 4, 13, 8


def development(n):
    return n % 2 == 1 or n == 14


def build_index(qk):
    tri, spaced = defaultdict(list), defaultdict(list)
    for j in range(len(qk) - 2):
        tri[(qk[j], qk[j + 1], qk[j + 2])].append(j)
    for j in range(len(qk) - 4):
        spaced[(qk[j], qk[j + 1], qk[j + 3], qk[j + 4])].append(j)
    return tri, spaced


def extend(bk, qk, i, j, step):
    """Walk from (i, j) in one direction; return how many positions to keep and where the differences are."""
    score = best = 0
    keep, diffs, kept_diffs, p = 0, [], [], 0
    n, m = len(bk), len(qk)
    while 0 <= i < n and 0 <= j < m:
        if bk[i] == qk[j]:
            score += 1
        else:
            score -= 1
            diffs.append(i)
        p += 1
        if score > best:
            best, keep, kept_diffs = score, p, list(diffs)
        elif score < best - XDROP:
            break
        i += step; j += step
    return keep, kept_diffs


def segments(bk, qk, tri, spaced):
    """All maximal same-diagonal segments reachable from a seed: {(i0, i1, j0): [positions of differences]}."""
    found, done = {}, defaultdict(int)
    n = len(bk)
    for i in range(n - 2):
        hits = tri.get((bk[i], bk[i + 1], bk[i + 2]), ())
        seeds = [(j, 3) for j in hits]
        if i < n - 4:
            seeds += [(j, 5) for j in spaced.get((bk[i], bk[i + 1], bk[i + 3], bk[i + 4]), ()) if qk[j + 2] != bk[i + 2]]
        for j, width in seeds:
            d = j - i
            if done[d] > i:
                continue
            left, ldiff = extend(bk, qk, i - 1, j - 1, -1)
            right, rdiff = extend(bk, qk, i + width, j + width, 1)
            i0, i1 = i - left, i + width - 1 + right
            mid = [i + 2] if width == 5 else []
            found[(i0, i1, i0 + d)] = sorted(ldiff + mid + rdiff)
            done[d] = i1 + 1
    return found


def occurrences(qk, tri, seq):
    """How many times a word sequence stands in the Qur'an."""
    seq = tuple(seq)
    return sum(1 for j in tri.get(seq[:3], ()) if tuple(qk[j:j + len(seq)]) == seq)


def align_chapter(args):
    ch, = args
    bk = [text.key(t) for t in ch['toks']]
    found = segments(bk, QK, TRI, SPACED)
    rows = []
    for (i0, i1, j0), diffs in found.items():
        equal = [i for i in range(i0, i1 + 1) if i not in diffs]
        letters = sum(len(bk[i]) for i in equal)
        rows.append(dict(i0=i0, i1=i1, j0=j0, diffs=diffs, equal=len(equal), letters=letters, score=len(equal) - len(diffs)))
    strong = [r for r in rows if r['equal'] >= MIN_EQUAL and r['letters'] >= MIN_LETTERS]
    strong.sort(key=lambda r: (-r['score'], -r['letters'], len(r['diffs']), r['j0']))
    taken, chosen = [False] * len(bk), []
    ties = defaultdict(int)
    for r in strong:
        ties[(r['i0'], r['i1'], r['score'])] += 1
    for r in strong:
        if any(taken[r['i0']:r['i1'] + 1]):
            continue
        for i in range(r['i0'], r['i1'] + 1):
            taken[i] = True
        chosen.append(r)
    chosen.sort(key=lambda r: r['i0'])
    out = []
    for r in chosen:
        d = r['j0'] - r['i0']
        j1 = r['i1'] + d
        near = False
        for s in rows:
            if s is r or s['equal'] < 3:
                continue
            sj0, sj1 = s['j0'], s['i1'] + s['j0'] - s['i0']
            after = 0 < s['i0'] - r['i1'] <= NEAR and 0 < sj0 - j1 <= NEAR
            before = 0 < r['i0'] - s['i1'] <= NEAR and 0 < r['j0'] - sj1 <= NEAR
            if after or before:
                near = True
                break
        row = dict(chapter=ch['n'], i0=r['i0'], i1=r['i1'], j0=r['j0'], j1=j1, equal=r['equal'], letters=r['letters'],
                   differences=[dict(i=i, verse=ch['verse'][i], commentary=ch['toks'][i], commentary_spelling=ch['raws'][i],
                                     quran=QT[i + d], quran_spelling=QRAW[i + d]) for i in r['diffs']],
                   first=list(QREF[r['j0']]), last=list(QREF[j1]), verse=ch['verse'][r['i0']],
                   tied_places=ties[(r['i0'], r['i1'], r['score'])],
                   source_occurrences=occurrences(QK, TRI, QK[r['j0']:j1 + 1]),
                   continues_nearby=near,
                   commentary_text=' '.join(ch['raws'][r['i0']:r['i1'] + 1]), quran_text=' '.join(QRAW[r['j0']:j1 + 1]))
        if len(r['diffs']) == 1:
            m = r['diffs'][0]
            row['window'] = bk[m - 2:m + 3]
            row['changed_phrase_in_quran'] = occurrences(QK, TRI, bk[m - 2:m + 3])
            row['one_typed_verse'] = ch['verse'][r['i0']] == ch['verse'][r['i1']]
        out.append(row)
    return dict(chapter=ch['n'], words=len(bk), aligned_words=sum(taken), segments=out)


def setup(quran_path):
    global QT, QREF, QRAW, QK, TRI, SPACED
    QT, QREF, QRAW = text.quran(quran_path)
    QK = [text.key(t) for t in QT]
    TRI, SPACED = build_index(QK)


if __name__ == '__main__':
    inba, quran_path, out = sys.argv[1:4]
    which = sys.argv[5] if len(sys.argv) > 5 else 'dev'
    setup(quran_path)
    chapters = [c for c in text.commentary(inba)
                if which == 'all' or (which == 'dev') == development(c['n'])]
    with Pool(12, initializer=setup, initargs=(quran_path,)) as pool:
        results = pool.map(align_chapter, [(c,) for c in chapters])
    json.dump(dict(rule=dict(xdrop=XDROP, min_equal=MIN_EQUAL, min_letters=MIN_LETTERS, near=NEAR), which=which, chapters=results),
              open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    words = sum(r['words'] for r in results); aligned = sum(r['aligned_words'] for r in results)
    segs = [s for r in results for s in r['segments']]
    print(f'{len(results)} chapters, {words} words, {aligned} aligned ({aligned / words:.1%}), {len(segs)} segments')
    for k in (0, 1, 2, 3):
        print(f'  segments with {k} differences:', sum(1 for s in segs if len(s['differences']) == k))

"""Gapped alignment of the commentary on Joseph against the Qur'an, for paraphrase that the exact-run rule cannot see.

Usage: python3 loose.py <inba3.txt> <quran.json> <results.csv> <out.json> [dev|held|all]

INBA 3 is read as corrected from the photographs (the twelve corrections of ../disputed-runs/rerun.py).
Seeds are those of ../changed-word-reading/align.py. From each seed the alignment is extended in both directions by
dynamic programming within three diagonals of the seed: +1 for an equal word, -1 for a different word, -1.5 for a
word present on one side only; a direction stops when every cell of a row falls more than XDROP below its best.
A segment is kept when it has at least MIN_EQUAL equal words holding MIN_LETTERS letters, at least two differences,
and equal words make up at least MIN_SHARE of its commentary words. Segments are chosen best score first, and no
commentary word may belong to two.

The changed words of a segment are its substituted and inserted commentary words. A changed word is set aside when
it differs from its Qur'anic counterpart only by spelling (text.spelling_only, or equal once a leading conjunction,
lam or article and the long vowels are removed), when it is one Qur'anic word that the Qur'an file splits in two, or when the five commentary words centred on it stand three
or more times in the commentary (a stock phrase).
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'changed-word-reading'))
sys.path.insert(0, str(HERE.parent / 'disputed-runs'))
import text  # noqa: E402
import align  # noqa: E402
import rerun  # noqa: E402

MATCH, MISMATCH, GAP, XDROP, BAND, MAXLEN = 1.0, -1.0, -1.5, 4.0, 3, 80
MIN_EQUAL, MIN_LETTERS, MIN_SHARE, STOCK = 6, 16, 0.6, 3


def folded(t):
    """A looser spelling key: no leading conjunction, lam or article, and no long vowels."""
    t = re.sub(r'^[وف]?(ال|ل)?', '', t)
    return re.sub('[اوي]', '', t)


def spelling_like(a, b):
    return text.spelling_only(a, b) or folded(a) == folded(b)


def extend(bk, qk, i, j, step):
    """Gapped X-drop extension from (i, j) in one direction. Returns a list of aligned pairs (ci or None, qj or None)."""
    n, m = len(bk), len(qk)
    NEG = float('-inf')
    score = {(0, 0): 0.0}
    back = {}
    best, best_cell = 0.0, (0, 0)
    for a in range(0, MAXLEN + 1):
        row_best = NEG
        for b in range(max(0, a - BAND), a + BAND + 1):
            if (a, b) == (0, 0):
                row_best = 0.0
                continue
            cands = []
            ci, qj = i + step * (a - 1), j + step * (b - 1)
            if a > 0 and b > 0 and (a - 1, b - 1) in score and 0 <= ci < n and 0 <= qj < m:
                cands.append((score[(a - 1, b - 1)] + (MATCH if bk[ci] == qk[qj] else MISMATCH), 'd'))
            if a > 0 and (a - 1, b) in score and 0 <= ci < n:
                cands.append((score[(a - 1, b)] + GAP, 'i'))   # commentary word with no Qur'anic counterpart
            if b > 0 and (a, b - 1) in score and 0 <= qj < m:
                cands.append((score[(a, b - 1)] + GAP, 'q'))   # Qur'anic word left out
            if not cands:
                continue
            s, how = max(cands)
            if s < best - XDROP:
                continue
            score[(a, b)] = s
            back[(a, b)] = how
            row_best = max(row_best, s)
            if s >= best and how == 'd' and s > 0:   # ties go to the longer path, which must end on an equal word
                best, best_cell = s, (a, b)
        if row_best == NEG:
            break
    pairs, (a, b) = [], best_cell
    while (a, b) != (0, 0):
        how = back[(a, b)]
        if how == 'd':
            pairs.append((i + step * (a - 1), j + step * (b - 1))); a -= 1; b -= 1
        elif how == 'i':
            pairs.append((i + step * (a - 1), None)); a -= 1
        else:
            pairs.append((None, j + step * (b - 1))); b -= 1
    pairs.reverse()
    return pairs


def segments(bk, qk):
    found, done = {}, defaultdict(int)
    n = len(bk)
    for i in range(n - 2):
        hits = align.TRI.get((bk[i], bk[i + 1], bk[i + 2]), ())
        seeds = [(j, 3) for j in hits]
        if i < n - 4:
            seeds += [(j, 5) for j in align.SPACED.get((bk[i], bk[i + 1], bk[i + 3], bk[i + 4]), ()) if qk[j + 2] != bk[i + 2]]
        for j, width in seeds:
            d = j - i
            if done[d] > i:
                continue
            left = extend(bk, qk, i - 1, j - 1, -1)
            right = extend(bk, qk, i + width, j + width, 1)
            mid = [(i + k, j + k) for k in range(width)]
            path = list(reversed(left)) + mid + right
            cis = [c for c, _ in path if c is not None]
            key = (cis[0], cis[-1], d)
            if key not in found:
                found[key] = path
            done[d] = cis[-1] + 1
    return list(found.values())


def describe(path, bk, qk):
    equal = [c for c, q in path if c is not None and q is not None and bk[c] == qk[q]]
    subs = [(c, q) for c, q in path if c is not None and q is not None and bk[c] != qk[q]]
    ins = [c for c, q in path if q is None]
    dels = [q for c, q in path if c is None]
    cwords = [c for c, _ in path if c is not None]
    letters = sum(len(bk[c]) for c in equal)
    return dict(equal=len(equal), subs=subs, ins=ins, dels=dels, cwords=cwords, letters=letters,
                score=len(equal) - len(subs) + GAP * (len(ins) + len(dels)))


def align_chapter(args):
    ch, counts = args
    bk = [text.key(t) for t in ch['toks']]
    qk = align.QK
    rows = []
    for path in segments(bk, qk):
        d = describe(path, bk, qk)
        nd = len(d['subs']) + len(d['ins']) + len(d['dels'])
        if d['equal'] < MIN_EQUAL or d['letters'] < MIN_LETTERS or nd < 2:
            continue
        if d['equal'] / len(d['cwords']) < MIN_SHARE:
            continue
        rows.append((d, path))
    rows.sort(key=lambda r: (-r[0]['score'], -r[0]['letters'], r[1][0][0] if r[1][0][0] is not None else 0))
    taken = [False] * len(bk)
    out = []
    for d, path in rows:
        lo, hi = d['cwords'][0], d['cwords'][-1]
        if any(taken[lo:hi + 1]):
            continue
        for c in range(lo, hi + 1):
            taken[c] = True
        qs = [q for _, q in path if q is not None]
        changed = []
        for c, q in sorted(d['subs'] + [(c, None) for c in d['ins']]):
            window = tuple(bk[max(0, c - 2):c + 3])
            reason = ''
            if q is not None and spelling_like(qk[q], bk[c]):
                reason = 'spelling or ending only'
            elif q is not None and q + 1 in d['dels'] and spelling_like(qk[q] + qk[q + 1], bk[c]):
                reason = 'one word split in two in the Qur\'an file'
            elif counts[window] >= STOCK:
                reason = 'stock phrase of the commentary'
            changed.append(dict(i=c, verse=ch['verse'][c], kind='substituted' if q is not None else 'inserted',
                                commentary=ch['toks'][c], commentary_spelling=ch['raws'][c],
                                quran=align.QT[q] if q is not None else '', quran_spelling=align.QRAW[q] if q is not None else '',
                                set_aside=reason))
        out.append(dict(chapter=ch['n'], i0=lo, i1=hi, j0=qs[0], j1=qs[-1], first=list(align.QREF[qs[0]]),
                        last=list(align.QREF[qs[-1]]), equal=d['equal'], letters=d['letters'],
                        substituted=len(d['subs']), inserted=len(d['ins']), dropped=len(d['dels']),
                        changed=changed, dropped_words=[align.QRAW[q] for q in d['dels']],
                        commentary_text=' '.join(ch['raws'][lo:hi + 1]), quran_text=' '.join(align.QRAW[qs[0]:qs[-1] + 1])))
    out.sort(key=lambda r: r['i0'])
    return dict(chapter=ch['n'], words=len(bk), segments=out)


def corrected(inba, results_csv):
    chapters = text.commentary(inba)
    confirmed = []
    for r in csv.DictReader(open(results_csv, encoding='utf-8')):
        if r['verdict'] == "departs from the Qur'an" and r['role'] == 'unread' and r.get('correction_ink'):
            confirmed.append((int(r['chapter']), int(r['typed_verse']), r['correction_typed'], r['correction_ink']))
    log = rerun.apply(chapters, rerun.EARLIER + confirmed)
    return chapters, log


def phrase_counts(chapters):
    counts = Counter()
    for ch in chapters:
        k = [text.key(t) for t in ch['toks']]
        for i in range(len(k) - 4):
            counts[tuple(k[i:i + 5])] += 1
    return counts


if __name__ == '__main__':
    inba, quran_path, results_csv, out = sys.argv[1:5]
    which = sys.argv[5] if len(sys.argv) > 5 else 'dev'
    chapters, log = corrected(inba, results_csv)
    counts = phrase_counts(chapters)
    chosen = [c for c in chapters if which == 'all' or (which == 'dev') == align.development(c['n'])]
    with Pool(12, initializer=align.setup, initargs=(quran_path,)) as pool:
        results = pool.map(align_chapter, [(c, counts) for c in chosen])
    rule = dict(match=MATCH, mismatch=MISMATCH, gap=GAP, xdrop=XDROP, band=BAND, maxlen=MAXLEN, min_equal=MIN_EQUAL,
                min_letters=MIN_LETTERS, min_share=MIN_SHARE, stock=STOCK)
    json.dump(dict(rule=rule, which=which, corrections_applied=sum(1 for x in log if x['applied']), corrections=len(log),
                   chapters=results), open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    segs = [s for r in results for s in r['segments']]
    words = [w for s in segs for w in s['changed']]
    print(len(results), 'chapters;', len(segs), 'segments;', len(words), 'changed words;',
          sum(1 for w in words if not w['set_aside']), 'kept;', Counter(w['set_aside'] for w in words))

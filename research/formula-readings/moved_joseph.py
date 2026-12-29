"""Compare BB00002 with INBA 3 by chapter. See moved-joseph-plan.md.

python3 -B moved_joseph.py RAW_DIRECTORY INBA3_TXT OUTPUT_DIRECTORY
All normalized letter coordinates are zero-based and chapter-relative.
Paragraph, word and nonempty typed segment numbers start at one.
"""
import csv
import hashlib
import json
import sys
from bisect import bisect_right
from collections import Counter
from itertools import accumulate, groupby
from pathlib import Path

import moved_check as fixed
from heading_lock import cost

RESEARCH = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RESEARCH / 'loose-paraphrase'))
import loose
from text import qa_parse

FORMS = 'b6629eee412452b48af66984b2614ed89eeb96bb9cf98182b3f5d6499ba1e4d0'
READINGS = '5a098136cb1891bda2b29243469ecab240ebaea20adcbb5df8f09b816e7cc643'
INVOCATION = fixed.letters('بسم الله الرحمن الرحيم')
MARKER = fixed.letters('متفرقون خير أم باب الله')


def inventory(raw):
    assert hashlib.sha256((raw / 'forms.tsv').read_bytes()).hexdigest() == FORMS
    rows = fixed.paragraphs(raw, {'BB00002'})['BB00002']
    assert [p for p, _ in rows] == list(range(1, 2905))
    starts = [i for i, (_, w) in enumerate(rows) if ''.join(w) == INVOCATION]
    assert len(starts) == 111 and starts[0] == 1
    assert all('سور' in ''.join(rows[i - 1][1]) for i in starts)
    return [rows[i:j - 1] for i, j in zip(starts, starts[1:] + [len(rows) + 1])]


def transcripts(path):
    source = RESEARCH / 'disputed-runs' / 'results.csv'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == READINGS
    _, changes = loose.corrected(path, source)
    assert len(changes) == 12 and all(c['applied'] for c in changes)
    qa_parse.SRC = path
    typed = []
    for chapter in qa_parse.load():
        segments = [s['text'] for s in qa_parse.segments(chapter)[0] if s['text']]
        if chapter['n'] == 111:
            # Keep the manuscript colophon, remove the Word document footer.
            assert segments[-1].startswith('كتاب أحسن القصص PAGE 6')
            segments.pop()
        strings = [fixed.letters(s) for s in segments]
        assert ''.join(strings).startswith(INVOCATION)
        typed.append(strings)
    # loose.corrected locates the sites, but its token strings can lose a
    # detached conjunction. Substitute only the unique affected letters.
    edited = [s.copy() for s in typed]
    for c in changes:
        chapter = edited[c['chapter'] - 1]
        old, new = fixed.letters(c['old']), fixed.letters(c['new'])
        hits = [j for j, s in enumerate(chapter)
                if old in s and c['verse'] in (None, j + 1)]
        j, = hits
        assert chapter[j].count(old) == 1
        chapter[j] = chapter[j].replace(old, new)
    return typed, edited


def longest_clear(order, status):
    """Six selections need five retained separators in their own order."""
    return max((len(list(g)) for ok, g in groupby(order, lambda u:
                status[u]['status'] in ('retained', 'displaced')) if ok), default=0)


def check_marker(original, arm, a, b, loc, stats, ends):
    """Show every unit overlapping the shared phrase, including misses."""
    assert a.count(MARKER) == b.count(MARKER) == 1
    x, y = a.index(MARKER), b.index(MARKER)
    for start, stop, q, name, p, k, _ in fixed.units(original, 0, arm):
        if stop <= x or x + len(MARKER) <= start:
            continue
        assert p == 928
        if name in loc:
            state = stats[name]['status']
            assert loc[name][0] - start == y - x
        elif len(q) < 12 or len(name.split()) < 3:
            state = 'short_cut'
        elif a.find(q) != a.rfind(q):
            state = 'repeat_a'
        elif q not in b:
            state = 'absent'
        elif b.find(q) != b.rfind(q):
            state = 'repeat_b'
        else:
            state = 'overlap'
        yield dict(phrase_pi=x, phrase_inba=y, segment=bisect_right(ends, y) + 1,
                   final_segment=len(ends), paragraph=p, word=k, words=len(name.split()),
                   unit_pi=start, unit_inba=loc[name][0] if name in loc else '',
                   status=state)


def export(out, suffix, rows, fields=None):
    path = out / ('moved-joseph' + suffix + '.csv')
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields or list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    with path.open(encoding='utf-8') as f:
        assert list(csv.DictReader(f)) == [{k: str(v) for k, v in r.items()} for r in rows]


def run(raw, path, out):
    chapters = inventory(raw)
    fixed.test()
    fixed.plant(chapters[0])
    print('Exhaustive ties, planted joins, missing unit and identity passed.', flush=True)
    prior = json.loads((RESEARCH / 'changed-word-reading' / 'second-text.json').read_text())
    old = {r['chapter']: r['runs_matched_elsewhere'] for r in prior['by_chapter']}
    assert len(old) == 111
    summary, shifts, runs, marker = [], [], [], []
    for version, book in zip(('typed', 'corrected'), transcripts(path)):
        assert len(book) == len(chapters)
        for n, (original, segs) in enumerate(zip(chapters, book), 1):
            a = ''.join(t for _, w in original for t in w)
            words = sum(len(w) for _, w in original)
            b = ''.join(segs)
            ends = list(accumulate(map(len, segs)))
            edits = cost(a, b)
            for arm in ('para', 'five'):
                tag = dict(version=version, chapter=n, arm=arm)
                aa, bb, loc, flags, size = fixed.matches(original, 0, b, arm)
                assert size == len(a)
                result, credited = fixed.score(aa, bb)
                stats = result['units']
                counts = Counter(stats[t]['status'] for t in loc)
                assert set(counts) <= {'retained', 'ambiguous', 'displaced'}
                for unit, (x, y, i, j, _, p, k) in loc.items():
                    assert a[i:j] == b[x:y] == ''.join(unit.split())
                    if stats[unit]['status'] == 'retained':
                        continue
                    shifts.append(dict(**tag, paragraph=p, word=k, pi_letter=i,
                                       inba_letter=x, length=j-i, segment=bisect_right(ends, x)+1,
                                       end_segment=bisect_right(ends, y-1)+1, **stats[unit]))
                if n == 40:
                    marker.extend(dict(**tag, **row) for row in
                                  check_marker(original, arm, a, b, loc, stats, ends))
                for direction, block in credited:
                    starts = ' '.join('%s.%s' % loc[t][5:7] for t in block)
                    runs.append(dict(**tag, order='PI' if direction == 'A' else 'INBA',
                                     units=len(block), joins=len(block)-1,
                                     qualified=int(len(block) >= 6), sites=starts))
                spans = [len(r['units']) for d in 'AB' for r in result['runs_' + d]]
                clear = [longest_clear(layout, stats) for layout in (aa, bb)]
                best = max((len(s)-1 for _, s in credited), default=0)
                assert best == 0 or (max(clear) >= 2*best+1 and counts['displaced'] > best)
                summary.append(dict(**tag, previous_runs=old[n], pi_words=words,
                    pi_letters=len(a), inba_letters=len(b), edits=edits,
                    agreement=round(1-edits/len(a), 6), pass80=int(5*edits <= len(a)),
                    potential=len(loc)+sum(flags.values()),
                    **{q: flags[q] for q in ('short_cut','repeat_a','absent','repeat_b','overlap')},
                    accepted=len(loc), accepted_words=sum(stats[t]['words'] for t in loc),
                    accepted_letters=sum(j-i for _, _, i, j, *_ in loc.values()),
                    optimum=result['optimum'], optima=result['optima'],
                    **{q: counts[q] for q in ('retained','ambiguous','displaced')},
                    clear_pi=clear[0], clear_inba=clear[1],
                    longest_run=max(spans + [int(bool(counts['displaced']))]),
                    best_joins=best, qualified=sum(len(s)>=6 for _, s in credited)))
    assert len(summary) == 444 and marker
    export(out, '', summary)
    export(out, '-shifts', shifts, 'version chapter arm paragraph word pi_letter inba_letter length segment end_segment status words best_with loss optima_with'.split())
    export(out, '-joins', runs, 'version chapter arm order units joins qualified sites'.split())
    export(out, '-marker', marker)
    for (version, arm), subset in groupby(sorted(summary, key=lambda r: (r['version'], r['arm'])),
                                          key=lambda r: (r['version'], r['arm'])):
        rows = list(subset)
        assert len(rows) == 111
        print(version, arm, 'eligible, displaced, best joins, qualified',
              sum(r['accepted'] for r in rows), sum(r['displaced'] for r in rows),
              max(r['best_joins'] for r in rows), sum(r['qualified'] for r in rows))


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))

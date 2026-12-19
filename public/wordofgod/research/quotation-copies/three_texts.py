"""Set each quotation of the commentary on Joseph beside two texts of the commentary and sort their differences.

Usage: python3 three_texts.py <inba3.txt> <quran.json> <PI collection folder> <out folder>

Passages are found twice with quotes.py of the changed-word study, once from the typed transcription of INBA 3
and once from the second text (BB00002), and the two lists are joined. Each passage is aligned with both texts
by collate.py. A stretch where either text differs from the quotation is a place. Places are then joined across
the texts that quote the same words, by their position in INBA 3.
"""
import csv
import json
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'changed-word-reading'), str(HERE.parent / 'partial-inventory')]
import inventory
import quotes
import text
from collate import CLOSE, GAP, chain, collate, loose, runs, shaped, tokens
from second_text import HEADING, PIN

PRIMARY = 10  # compared words a passage needs for the primary count
# Places where the photographs of INBA 3 do not have the typed word: chapter, word after, typed word, word in the ink.
CORRECTED = [(30, 'الشجرة', 'هذا', 'هذه')]


def second_chapters(folder):
    """The second text in the form text.commentary gives; paragraph numbers stand in the place of verse numbers."""
    for name in inventory.SNAPSHOT['sha256']:
        if not name.startswith('original-'):
            continue
        for filename, raw in inventory.contents(folder, name):
            if filename not in (PIN, PIN + '.txt'):
                continue
            chapters = []
            for number, paragraph in enumerate(inventory.paragraphs(raw), 1):
                plain = ' '.join(text.bare(paragraph).replace('‌', ' ').split())
                if HEADING.match(plain) and len(plain.split()) <= 4:
                    chapters.append(dict(n=len(chapters) + 1, toks=[], raws=[], verse=[]))
                    continue
                for t, r in text.words(paragraph.replace('‌', ' ')):
                    chapters[-1]['toks'].append(t)
                    chapters[-1]['raws'].append(r)
                    chapters[-1]['verse'].append(number)
            assert len(chapters) == 111
            return chapters
    raise SystemExit('the second text was not found in the collection')


def correct(chapters):
    done = 0
    for n, after, typed, ink in CORRECTED:
        ch = chapters[n - 1]
        plain = [text.bare(r) for r in ch['raws']]
        for i in range(len(plain) - 1):
            if plain[i] == typed and plain[i + 1] == text.bare(after):
                ch['raws'][i] = ink
                ch['toks'][i] = text.reduce(ink)
                done += 1
    assert done == len(CORRECTED), done


def search(chapters, inba, quran, folder):
    """Passages (text, paragraph, chapter) that repeat seven words of these chapters, one of them not Qur'anic."""
    keep, text.commentary = text.commentary, lambda path: chapters
    argv = sys.argv
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / 'runs.json'
        sys.argv = ['quotes.py', inba, quran, folder, str(HERE.parent / 'partial-inventory'), str(out)]
        try:
            quotes.main()
        finally:
            sys.argv, text.commentary = argv, keep
        found = json.loads(out.read_text(encoding='utf-8'))['runs']
    return {(r['pin'], r['paragraph'], r['chapter']): r['title'] for r in found
            if r['pin'][:2] in ('BH', 'AB') and r['words_not_in_quran'] > 0}


def extent(mine, theirs):
    """Where the quoted stretch begins and ends in the commentary and in the quoting paragraph, as in collate.main."""
    found = runs([t[0] for t in mine], [t[0] for t in theirs])
    if not found:
        return None
    kept = chain(found, max(found, key=lambda r: r[2]))
    a0, a1 = kept[0][0], kept[-1][0] + kept[-1][2]
    b0, b1 = kept[0][1], kept[-1][1] + kept[-1][2]
    tail = [loose(t[2]) for t in theirs[b1:]]
    ahead = [loose(t[2]) for t in mine[a1:a1 + GAP]]
    if loose(CLOSE) in tail[1:GAP + 1]:
        more = tail.index(loose(CLOSE))
        a1, b1 = min(len(mine), a1 + more), b1 + more
    elif 0 < len(tail) <= GAP and tail[-1] in ahead:
        a1, b1 = a1 + ahead.index(tail[-1]) + 1, len(theirs)
    return a0, a1, b0, b1


def differences(mine, theirs, ext):
    """Differing stretches as (start, end in the commentary, start, end in the quotation)."""
    a0, a1, b0, b1 = ext
    return [(a0 + i1, a0 + i2, b0 + j1, b0 + j2) for _, i1, i2, j1, j2 in collate(mine[a0:a1], theirs[b0:b1])]


def touches(a, b):
    """Two stretches overlap, or one is empty and lies at or inside the other."""
    (s, e), (t, f) = a, b
    return max(s, t) < min(e, f) or ((s == e or t == f) and max(s, t) <= min(e, f))


def joined(stretches):
    out = []
    for s in sorted(stretches):
        hit = next((k for k, t in enumerate(out) if touches(s, t)), None)
        if hit is None:
            out.append(s)
        else:
            t = out.pop(hit)
            out.append((min(s[0], t[0]), max(s[1], t[1])))
    return sorted(out) if len(out) == len(stretches) else joined(out)


def across(diffs, ext, s, e, back=False):
    """The stretch of one side that stands opposite s..e of the other, when s..e cuts no difference in two."""
    a0, _, b0, _ = ext
    shift0 = shift1 = (a0 - b0) if not back else (b0 - a0)
    for i1, i2, j1, j2 in diffs:
        near, far = ((j1, j2), (i1, i2)) if not back else ((i1, i2), (j1, j2))
        if near[1] <= s and not (near[0] == near[1] == s):
            shift0 = far[1] - near[1]
        if near[1] <= e:
            shift1 = far[1] - near[1]
    return s + shift0, e + shift1


def said(words):
    return ' '.join(t[1] for t in words)


def same(a, b):
    return ''.join(t[0] for t in a) == ''.join(t[0] for t in b)


def respaced(a, b):
    """The same letters, divided into words differently or not at all."""
    return ''.join(t[2] for t in a) == ''.join(t[2] for t in b)


def main():
    inba, quran, folder, out = sys.argv[1:5]
    out = Path(out)
    first = text.commentary(inba)
    correct(first)
    second = second_chapters(Path(folder))
    from_first = search(first, inba, quran, folder)
    from_second = search(second, inba, quran, folder)
    wanted = defaultdict(list)
    for pin, para, n in sorted(set(from_first) | set(from_second)):
        wanted[pin].append((para, n))
    one = [shaped(zip(c['toks'], c['raws'])) for c in first]
    two = [shaped(zip(c['toks'], c['raws'])) for c in second]
    passages = []
    for name in inventory.SNAPSHOT['sha256']:
        if not name.startswith('original-'):
            continue
        for filename, raw in inventory.contents(Path(folder), name):
            pin = filename[:-4] if filename.endswith('.txt') else filename
            for para, n in wanted.get(pin, ()):
                q = tokens(inventory.paragraphs(raw)[para - 1])
                i, s = one[n - 1], two[n - 1]
                ei, es = extent(i, q), extent(s, q)
                key = (pin, para, n)
                p = dict(catalogue_id=pin, title=from_first.get(key) or from_second.get(key) or '', paragraph=para, chapter=n,
                         found_from='both' if key in from_first and key in from_second else 'INBA 3' if key in from_first else 'second text',
                         words_in_quotation_against_inba3=ei[3] - ei[2] if ei else 0,
                         words_in_quotation_against_second_text=es[3] - es[2] if es else 0)
                p['_'] = (q, i, s, ei, es)
                passages.append(p)
    # Places within each passage, in the quotation's own positions, then carried over to INBA 3's positions.
    by_chapter = defaultdict(list)
    for p in passages:
        q, i, s, ei, es = p['_']
        p['primary'] = False
        if not ei or not es:
            continue
        lo, hi = max(ei[2], es[2]), min(ei[3], es[3])
        p['words_compared_in_all_three'] = max(0, hi - lo)
        p['primary'] = hi - lo >= PRIMARY
        di, ds = differences(i, q, ei), differences(s, q, es)
        p['differs_from_inba3'], p['differs_from_second_text'] = len(di), len(ds)
        places = joined([(j1, j2) for *_, j1, j2 in di if lo <= j1 and j2 <= hi] + [(j1, j2) for *_, j1, j2 in ds if lo <= j1 and j2 <= hi])
        for j1, j2 in places:
            i1, i2 = across(di, ei, j1, j2)
            s1, s2 = across(ds, es, j1, j2)
            fi = any(touches((a, b), (j1, j2)) for *_, a, b in di)
            fs = any(touches((a, b), (j1, j2)) for *_, a, b in ds)
            mi, ms, mq = i[i1:i2], s[s1:s2], q[j1:j2]
            fi, fs = fi and not respaced(mi, mq), fs and not respaced(ms, mq)
            if not fi and not fs:
                continue
            kind = ('a' if fi and not fs else 'b' if fs and not fi else 'c' if same(mi, ms) else 'd')
            by_chapter[p['chapter']].append(dict(passage=p, at=(i1, i2), kind=kind, inba3=said(mi), second=said(ms), quotation=said(mq),
                                                 before=said(i[max(0, i1 - 6):i1]), after=said(i[i2:i2 + 6]),
                                                 verse=first[p['chapter'] - 1]['verse'][min(i1, len(i) - 1)],
                                                 paragraph=second[p['chapter'] - 1]['verse'][min(s1, len(s) - 1)]))
    rows = []
    for n in sorted(by_chapter):
        found = by_chapter[n]
        for s, e in joined(sorted({f['at'] for f in found})):
            here = [f for f in found if touches(f['at'], (s, e))]
            kinds = defaultdict(set)
            for f in here:
                kinds[f['kind']].add((f['passage']['catalogue_id'], f['quotation'], f['passage']['primary']))
            # A passage that covers the place and has no difference there quotes a wording that all three share.
            for p in passages:
                q, i, t, ei, es = p['_']
                if p['chapter'] == n and ei and ei[0] <= s and e <= ei[1] and not any(f['passage'] is p for f in here):
                    kinds['same in all'].add((p['catalogue_id'], '', p['primary']))
            primary = any(x[2] for v in kinds.values() for x in v)
            f = here[0]
            rows.append(dict(chapter=n, typed_verse=f['verse'], second_text_paragraph=f['paragraph'],
                             place_class=next(iter(kinds)) if len(kinds) == 1 else 'divided', primary='yes' if primary else 'no',
                             inba3_reads=f['inba3'], second_text_reads=f['second'],
                             quotation_reads=' / '.join(sorted({g['quotation'] for g in here})),
                             quoted_in='; '.join(f'{k}: ' + ' '.join(sorted({x[0] for x in v})) for k, v in sorted(kinds.items())),
                             words_before=f['before'], words_after=f['after']))
    for p in passages:
        p.pop('_')
    for name, table in (('places.csv', rows), ('passages.csv', passages)):
        with open(out / name, 'w', newline='', encoding='utf-8') as handle:
            fields = list(dict.fromkeys(k for r in table for k in r))
            w = csv.DictWriter(handle, fieldnames=fields, lineterminator='\n')
            w.writeheader()
            w.writerows(table)
    summary = {}
    for label, pick in (('primary', 'yes'), ('short passages', 'no')):
        mine = [r for r in rows if r['primary'] == pick]
        tally = defaultdict(Counter)
        for r in mine:
            tally[r['chapter']][r['place_class']] += 1
        summary[label] = dict(passages=sum(p['primary'] == (pick == 'yes') for p in passages), places=len(mine),
                              by_class=dict(sorted(Counter(r['place_class'] for r in mine).items())),
                              by_chapter={k: dict(sorted(v.items())) for k, v in sorted(tally.items())})
    summary['passages_found_from'] = dict(Counter(p['found_from'] for p in passages))
    (out / 'three-texts.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()

"""Collate the typed transcription of INBA 3 with a second text of the commentary, chapter by chapter.

Usage: python3 second_text.py <inba3.txt> <PI collection folder> <partial-inventory folder> <concordance.csv>
       <changed-words.csv> <quotation-variants.csv> <out folder>

The second text is the original-language text of BB00002 in the Partial Inventory collection. Its 111 chapters are
found by their headings. Two comparisons are made under the spelling rules of text.py.

1. Each chapter is aligned word by word with the same chapter of INBA 3, to count how much of the wording is
   shared. Passages that stand in a different place in the second text are counted separately.
2. The second text is read at four kinds of place: the detached letters of each chapter, the runs where INBA 3
   repeats the Qur'an exactly, the words where INBA 3 changes one word of a Qur'anic phrase, and the places
   where a quotation by Baha'u'llah or 'Abdu'l-Baha differs from INBA 3. For this the words around the place are
   looked up anywhere in the chapter of the second text, so a passage that has moved is still found.

Word division, a leading conjunction and the letter alif are ignored when two wordings are compared.
"""
import csv
import difflib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import text
import census
from collate import GAP, chain, loose, one_word, runs, shaped

PIN = 'BB00002'
HEADING = re.compile(r'^(هذا |هذه )?سور[هت]')
AROUND = 10  # words of context looked up on each side of a place
MOVED = 5    # shortest run counted as a passage standing elsewhere


def second_text(folder, inventory):
    """Chapters of the second text: for each, (matching form, spelling, letters, paragraph number) per word."""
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
                    chapters.append([])
                    continue
                chapters[-1].extend(t + (number,) for t in shaped(text.words(paragraph.replace('‌', ' '))))
            return chapters
    raise SystemExit('the second text was not found in the collection')


def find(raws, wording, verse, verses):
    """Start in a chapter of a wording taken from one of this study's tables, preferring the typed verse given.

    The tables print the chapter's own spellings, so the spellings are compared as they stand. A conjunction that
    the transcription writes as a separate word is not among the spellings and is skipped.
    """
    wanted = [piece for piece in wording.split() if piece not in ('و', 'ف')]
    starts = [s for s in range(len(raws) - len(wanted) + 1) if raws[s:s + len(wanted)] == wanted]
    near = [s for s in starts if verse in verses[s:s + len(wanted)]]
    return (near or starts or [None])[0], len(wanted)


def joined(words):
    """Letters of a stretch run together, so that word division does not count."""
    return ''.join(loose(w) for w in words)


def look_up(mine, theirs, i1, i2):
    """Read the second text where words i1..i2 of an INBA 3 chapter stand.

    The words around the place are found in the second text by their longest shared runs, and the two
    neighbourhoods are then aligned word by word. Returns INBA 3's letters just before, at and just after the
    place, as far as the nearest words that the two texts share, and the second text's words for that whole
    stretch; or None when the surroundings are not found.
    """
    start, stop = max(0, i1 - AROUND), min(len(mine), i2 + AROUND)
    window = mine[start:stop]
    found = runs([t[0] for t in window], [t[0] for t in theirs])
    best = None
    for anchor in sorted(found, key=lambda r: -r[2])[:6]:
        kept = chain(found, anchor)
        size = sum(r[2] for r in kept)
        if best is None or size > best[0]:
            best = (size, kept)
    if best is None:
        return None
    (a, b, _), (z, y, n) = best[1][0], best[1][-1]
    low = max(0, b - a - GAP)
    high = min(len(theirs), y + n + (len(window) - z - n) + GAP)
    where = {}
    for tag, a1, a2, b1, b2 in difflib.SequenceMatcher(None, [loose(t[2]) for t in window], [loose(t[2]) for t in theirs[low:high]], autojunk=False).get_opcodes():
        if tag == 'equal':
            where.update((start + a1 + k, low + b1 + k) for k in range(a2 - a1))
    # The stretch runs from the nearest shared word before the place to the nearest one after it. At the first
    # or last words of a chapter there may be none, and the stretch then runs to the edge of the neighbourhood.
    left = max((i for i in where if i < i1), default=None)
    right = min((i for i in where if i >= i2), default=None)
    if (left is None and start > 0) or (right is None and stop < len(mine)):
        return None
    first, begin = (start, low) if left is None else (left + 1, where[left] + 1)
    last, end = (stop, high) if right is None else (right, where[right])
    if end < begin:
        return None
    return [t[2] for t in mine[first:i1]], [t[2] for t in mine[i1:i2]], [t[2] for t in mine[i2:last]], theirs[begin:end]


def main():
    inba, folder, inv_folder, concordance_csv, changed_csv, variants_csv, out = sys.argv[1:8]
    sys.path.insert(0, inv_folder)
    import inventory
    out = Path(out)
    chapters = text.commentary(inba)
    second = second_text(Path(folder), inventory)
    assert len(second) == len(chapters) == 111, (len(second), len(chapters))

    # Whole chapters, word by word.
    mine_all, per_chapter, unmatched = [], [], Counter()
    for ch, theirs in zip(chapters, second):
        mine = shaped(zip(ch['toks'], ch['raws']))
        mine_all.append(mine)
        ops = difflib.SequenceMatcher(None, [t[0] for t in mine], [t[0] for t in theirs], autojunk=False).get_opcodes()
        same = sum(a2 - a1 for tag, a1, a2, b1, b2 in ops if tag == 'equal')
        for tag, a1, a2, b1, b2 in ops:
            if tag == 'replace' and a2 - a1 == b2 - b1:
                unmatched.update(one_word(x, y) for x, y in zip(mine[a1:a2], theirs[b1:b2]))
            elif tag != 'equal' and joined(t[2] for t in mine[a1:a2]) == joined(t[2] for t in theirs[b1:b2]):
                unmatched['word division only'] += a2 - a1
            elif tag == 'delete':
                unmatched['words only in INBA 3'] += a2 - a1
            elif tag == 'insert':
                unmatched['words only in the second text'] += b2 - b1
            elif tag == 'replace':
                unmatched['words of INBA 3 in a reworded stretch'] += a2 - a1
        # Words left over on both sides may be passages that stand elsewhere: look for runs among them.
        rest_mine, rest_theirs = [], []
        for x, (tag, a1, a2, b1, b2) in enumerate(ops):
            if tag != 'equal':
                rest_mine += [t[0] for t in mine[a1:a2]] + [f'<{x}']
                rest_theirs += [t[0] for t in theirs[b1:b2]] + [f'>{x}']
        moved, used_a, used_b, passages = 0, set(), set(), 0
        for a, b, n in sorted(runs(rest_mine, rest_theirs), key=lambda r: -r[2]):
            if n >= MOVED and not used_a & set(range(a, a + n)) and not used_b & set(range(b, b + n)):
                used_a |= set(range(a, a + n))
                used_b |= set(range(b, b + n))
                moved += n
                passages += 1
        per_chapter.append(dict(chapter=ch['n'], words_in_inba3=len(mine), words_in_second_text=len(theirs),
                                words_matched_in_place=same, words_matched_elsewhere=moved, runs_matched_elsewhere=passages,
                                share_of_inba3_matched=round((same + moved) / len(mine), 4)))

    # 1. The detached letters.
    def plain_letters(spelling):
        return ''.join(text.LETTERS.findall(text.bare(spelling)))

    letters = []
    for ch, mine, theirs in zip(chapters, mine_all, second):
        row = dict(chapter=ch['n'], inba3_reads='', second_text_reads='', second_text='no detached letters set apart in INBA 3')
        for v in range(2, 7):
            unit = [i for i, w in enumerate(ch['verse']) if w == v]
            if 0 < len(unit) <= 2 and census.LETTERS.match(census.plain(' '.join(ch['raws'][i] for i in unit))):
                ours = plain_letters(ch['raws'][unit[0]])
                row['inba3_reads'] = ch['raws'][unit[0]].strip('()')
                got = look_up(mine, theirs, unit[0], unit[-1] + 1)
                if got is None:
                    row['second_text'] = 'surroundings not found'
                    break
                # The stretch can hold neighbouring words; the letters are the word most like INBA 3's.
                scored = [(difflib.SequenceMatcher(None, ours, plain_letters(t[1])).ratio(), -k, t) for k, t in enumerate(got[3])]
                best = max(scored, default=(0, 0, None))
                if best[0] < 0.5:
                    row['second_text'] = 'no letters'
                    break
                found = plain_letters(best[2][1])
                row['second_text_reads'] = best[2][1]
                row['second_text'] = ('same letters' if found == ours else 'same but for a final alif'
                                      if ours == found + 'ا' or found == ours + 'ا' else 'different letters')
                break
        letters.append(row)

    # 2. Runs where INBA 3 repeats the Qur'an word for word.
    exact, differing = Counter(), []
    for row in csv.DictReader(open(concordance_csv, encoding='utf-8')):
        if row['different_words'] != '0':
            continue
        n = int(row['chapter'])
        ch, mine, theirs = chapters[n - 1], mine_all[n - 1], second[n - 1]
        start, size = find(ch['raws'], row['commentary'], int(row['typed_verse']), ch['verse'])
        assert start is not None, row
        got = look_up(mine, theirs, start, start + size)
        if got is None:
            kind, words = 'surroundings not found', []
        else:
            before, here, after, words = got
            if joined(before + here + after) == joined(t[2] for t in words) or joined(here) in joined(t[2] for t in words):
                kind = 'same wording'
            else:
                ours = mine[start - len(before):start + size + len(after)]
                kinds = []
                for tag, a1, a2, b1, b2 in difflib.SequenceMatcher(None, [loose(t[2]) for t in ours], [loose(t[2]) for t in words], autojunk=False).get_opcodes():
                    if tag == 'equal' or a2 <= len(before) and tag != 'insert' or a1 >= len(before) + size:
                        continue
                    if joined(t[2] for t in ours[a1:a2]) == joined(t[2] for t in words[b1:b2]):
                        continue  # the same letters divided into words differently
                    if tag == 'replace' and a2 - a1 == b2 - b1:
                        kinds += [one_word(a, b) for a, b in zip(ours[a1:a2], words[b1:b2])]
                    else:
                        kinds.append('words added or left out')
                real = [k for k in kinds if k in ('word changed', 'words added or left out')]
                kind = ('same wording' if not kinds else 'spelling, ending or article only' if not real
                        else 'one word differs' if kinds == ['word changed'] else 'reworded')
        exact[kind] += 1
        if kind not in ('same wording', 'spelling, ending or article only'):
            differing.append(dict(chapter=n, typed_verse=row['typed_verse'], quran=row['quran_from'], kind=kind,
                                  inba3_reads=row['commentary'], second_text_reads=' '.join(t[1] for t in words),
                                  second_text_paragraph=words[0][3] if words else ''))

    # 3. The words where INBA 3 changes one word of a Qur'anic phrase.
    changed = []
    for row in csv.DictReader(open(changed_csv, encoding='utf-8')):
        n = int(row['chapter'])
        ch, mine, theirs = chapters[n - 1], mine_all[n - 1], second[n - 1]
        quran = text.words(row['quran_text'], quranic=True)
        start, size = find(ch['raws'], row['commentary'], int(row['typed_verse']), ch['verse'])
        offs = [] if start is None or size != len(quran) else [k for k in range(size) if ch['raws'][start + k] == row['replacement']]
        if len(offs) > 1:
            offs = [k for k in offs if text.key(ch['toks'][start + k]) != text.key(quran[k][0])]
        got = look_up(mine, theirs, start + offs[0], start + offs[0] + 1) if len(offs) == 1 else None
        if len(offs) != 1:
            assert row['qualifies'] != 'yes', row
            verdict, words = 'place not located', []
        elif got is None:
            verdict, words = 'surroundings not found', []
        else:
            before, here, after, words = got
            seen = joined(t[2] for t in words)
            original = shaped([quran[offs[0]]])[0][2]
            if seen == joined(before + here + after) or loose(here[0]) in [loose(t[2]) for t in words]:
                verdict = 'same changed word'
            elif seen == joined(before + [original] + after) or loose(original) in [loose(t[2]) for t in words]:
                verdict = 'the Qur\'an\'s word'
            else:
                verdict = 'another word'
        changed.append(dict(chapter=n, typed_verse=row['typed_verse'], sample=row['sample'], quran=row['quran'],
                            qualifies=row['qualifies'], set_aside_because=row['set_aside_because'],
                            quran_word=row['quran_word'], inba3_reads=row['replacement'],
                            second_text_reads=' '.join(t[1] for t in words),
                            second_text_paragraph=words[0][3] if words else '', second_text=verdict))

    # 4. The places where a quotation differs from INBA 3.
    places = {}
    for row in csv.DictReader(open(variants_csv, encoding='utf-8')):
        key = (int(row['chapter']), row['typed_verse'], row['kind'], row['commentary_reads'], row['words_before'], row['words_after'])
        place = places.setdefault(key, dict(quotations=[], row=row))
        place['quotations'].append((row['catalogue_id'], row['quotation_reads']))
    quoted = []
    for place in places.values():
        row = place['row']
        n = int(row['chapter'])
        ch, mine, theirs = chapters[n - 1], mine_all[n - 1], second[n - 1]
        start, _ = find(ch['raws'], ' '.join((row['words_before'], row['commentary_reads'], row['words_after'])), int(row['typed_verse']), ch['verse'])
        assert start is not None, row
        i1 = start + find(ch['raws'], row['words_before'], 0, [])[1]
        i2 = i1 + find(ch['raws'], row['commentary_reads'], 0, [])[1]
        got = look_up(mine, theirs, i1, i2)
        readings = sorted({q for _, q in place['quotations']})
        if got is None:
            verdict, words = 'surroundings not found', []
        else:
            before, here, after, words = got
            seen = joined(t[2] for t in words)
            verdict = ('as INBA 3' if seen == joined(before + here + after)
                       else 'as the quotation' if any(seen == joined(before + [t[2] for t in shaped(text.words(q))] + after) for q in readings)
                       else 'neither')
        quoted.append(dict(chapter=n, typed_verse=row['typed_verse'], kind=row['kind'], inba3_reads=row['commentary_reads'],
                           quotation_reads=' / '.join(readings), quoted_in=' '.join(sorted({p for p, _ in place['quotations']})),
                           second_text_reads=' '.join(t[1] for t in words),
                           second_text_paragraph=words[0][3] if words else '', second_text=verdict,
                           words_before=row['words_before'], words_after=row['words_after']))

    for name, rows in (('second-text-letters.csv', letters), ('second-text-runs.csv', differing),
                       ('second-text-changed-words.csv', changed), ('second-text-quotations.csv', quoted)):
        with open(out / name, 'w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    total = sum(c['words_in_inba3'] for c in per_chapter)
    in_place = sum(c['words_matched_in_place'] for c in per_chapter)
    elsewhere = sum(c['words_matched_elsewhere'] for c in per_chapter)
    summary = dict(second_text=PIN, chapters=len(per_chapter), words_in_inba3=total,
                   words_in_second_text=sum(c['words_in_second_text'] for c in per_chapter),
                   words_matched_in_place=in_place, words_matched_elsewhere=elsewhere,
                   runs_matched_elsewhere=sum(c['runs_matched_elsewhere'] for c in per_chapter),
                   share_of_inba3_matched=round((in_place + elsewhere) / total, 4),
                   words_not_matched_in_place_by_kind=dict(sorted(unmatched.items())),
                   detached_letters=dict(sorted(Counter(r['second_text'] for r in letters).items())),
                   exact_quranic_runs_in_inba3=dict(sorted(exact.items())),
                   changed_words=dict(sorted(Counter(r['second_text'] for r in changed if r['qualifies'] == 'yes').items())),
                   changed_words_held_out=dict(sorted(Counter(r['second_text'] for r in changed if r['qualifies'] == 'yes' and r['sample'] == 'held out').items())),
                   one_word_differences_set_aside=dict(sorted(Counter(r['second_text'] for r in changed if r['qualifies'] != 'yes').items())),
                   quotation_differences=dict(sorted(Counter(r['second_text'] for r in quoted).items())),
                   by_chapter=per_chapter)
    (out / 'second-text.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print({k: v for k, v in summary.items() if k != 'by_chapter'})


if __name__ == '__main__':
    main()

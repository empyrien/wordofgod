"""Score the manuscript readings of verse marks against the typed transcription and the stated forty-two verses.

Usage: python3 count.py <typed transcription> <readings.json> <second-readings.json> <places.csv> <results.json>

The two reading files each hold a list of answer sheets, one per chapter. A folder of single sheets works too.
"""
import csv
import json
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import census
import kit
import qa_parse as q


def sheets(source):
    """Answer sheets from one JSON file that lists them, or from a folder with one JSON file per sheet."""
    source = Path(source)
    if source.is_dir():
        return [json.loads(path.read_text(encoding='utf-8')) for path in sorted(source.glob('ch*.json'))]
    return json.loads(source.read_text(encoding='utf-8'))


def places(ch):
    toks, cands = kit.candidates(ch)
    rows = [dict(k=k + 1, word=toks[i]['w'], written_page=toks[i]['page'], typed='D' if toks[i]['star'] else 'N')
            for k, i in enumerate(cands)]
    # The detached letters are a unit of one word (rarely repeated in brackets) between two typed marks near the chapter's start.
    marked = [(k, i) for k, i in enumerate(cands) if toks[i]['star']][:5]
    letters = None
    for (_, i0), (k1, i1) in zip(marked, marked[1:]):
        unit = census.plain(' '.join(t['w'] for t in toks[i0 + 1:i1 + 1]))
        if i1 - i0 <= 2 and census.LETTERS.match(unit):
            letters = k1 + 1
            break
    return rows, letters


def second_list(n, rows, extras):
    """Places for the second reader: every disputed place, mixed with at least as many seeded control places."""
    disputed = [r['k'] for r in rows if r['first'] == 'U' or r['first'] != r['typed']]
    rest = [r['k'] for r in rows if r['k'] not in disputed]
    controls = sorted(random.Random(4662 + n).sample(rest, min(len(rest), max(len(disputed), 6))))
    return dict(chapter=n, disputed=disputed, controls=controls, places=sorted(disputed + controls),
                extras=[dict(id=f'x{i + 1}', **e) for i, e in enumerate(extras)])


def units(rows, field, extras, after=1):
    """Divider-marked units after place `after`, plus one if text follows the last divider."""
    marked = sum(1 for r in rows if r['k'] > after and r[field] == 'D') + sum(1 for e in extras if e >= after)
    return marked + (0 if rows[-1][field] == 'D' else 1)


def main(source, readings, seconds, places_csv, results_json):
    q.SRC = Path(source)
    chapters = q.load()
    table, results = [], []
    second_sheets = sheets(seconds)
    for reading in sorted(sheets(readings), key=lambda sheet: int(sheet['chapter'])):
        n = int(reading['chapter'])
        rows, letters = places(chapters[n - 1])
        marks = {int(m['k']): m for m in reading['marks']}
        assert sorted(marks) == [r['k'] for r in rows], f'chapter {n}: the reading does not cover every numbered place once'
        for r in rows:
            r['first'] = marks[r['k']]['mark']
            r['confidence'] = marks[r['k']].get('confidence', '')
        extras = reading.get('extra_dividers', [])
        wanted = second_list(n, rows, extras)
        again = {}
        for second in second_sheets:
            if int(second['chapter']) == n:
                again = {str(m['k']): m['mark'] for m in second['marks']}
        if again:
            assert set(again) == {str(k) for k in wanted['places']} | {e['id'] for e in wanted['extras']}, f'chapter {n}: the second reading does not match its list'
        unresolved = []
        for r in rows:
            mark = again.get(str(r['k']), '')
            r['second'] = mark
            if r['k'] in wanted['disputed']:
                r['settled'] = mark if mark in ('D', 'N') else r['typed']
                r['role'] = 'disputed'
                if mark not in ('D', 'N'):
                    unresolved.append(r['k'])
            else:
                r['settled'] = r['first']
                r['role'] = 'control' if r['k'] in wanted['controls'] else ''
            table.append(dict(chapter=n, place=r['k'], word=r['word'], written_page=r['written_page'], typed=r['typed'],
                              first_reader=r['first'], confidence=r['confidence'], second_reader=r['second'],
                              role=r['role'], settled=r['settled']))
        extra_first = [int(e['between_candidates'][0]) for e in extras]
        extra_kept = [int(e['between_candidates'][0]) for e in wanted['extras'] if again.get(e['id']) == 'D']
        controls = [r for r in rows if r['role'] == 'control' and r['second']]
        # The first chapter has no verse of the Sura of Joseph and no detached letters: its rhymed verses follow the invocation.
        # A later chapter without detached letters is counted from the end of its verse of the Sura of Joseph.
        after = 1 if n == 1 else letters if letters is not None else next(r['k'] for r in rows if r['k'] > 1 and r['settled'] == 'D')
        results.append(dict(
            chapter=n, heading_as_read=reading.get('heading_as_read', ''),
            numbered_places=len(rows),
            first_reader_agrees_with_typed=sum(r['first'] == r['typed'] for r in rows),
            disputed_places=wanted['disputed'],
            settled_as_typed=[r['k'] for r in rows if r['role'] == 'disputed' and r['second'] in ('D', 'N') and r['settled'] == r['typed']],
            settled_against_typed=[r['k'] for r in rows if r['role'] == 'disputed' and r['second'] in ('D', 'N') and r['settled'] != r['typed']],
            unresolved_places=unresolved,
            control_places=len(controls), controls_where_two_readers_agree=sum(r['first'] == r['second'] for r in controls),
            dividers_elsewhere_first_reader=len(extra_first), dividers_elsewhere_confirmed=len(extra_kept),
            invocation_has_its_own_mark=rows[0]['settled'] == 'D',
            detached_letters=census.plain(rows[letters - 1]['word']) if letters else '',
            typed_marks=sum(r['typed'] == 'D' for r in rows),
            marks_settled=sum(r['settled'] == 'D' for r in rows) + len(extra_kept),
            units_typed=1 + units(rows, 'typed', []),
            units_first_reader=1 + units(rows, 'first', extra_first),
            units_settled=1 + units(rows, 'settled', extra_kept),
            rhymed_verses_typed=units(rows, 'typed', [], after),
            rhymed_verses_first_reader=units(rows, 'first', extra_first, after),
            rhymed_verses_settled=units(rows, 'settled', extra_kept, after),
            second_reading_done=bool(again)))
    with open(places_csv, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
    sample = [r for r in results if r['chapter'] != 1]
    summary = dict(
        calibration_chapter=1, sampled_chapters=[r['chapter'] for r in sample],
        places_read=sum(r['numbered_places'] for r in sample),
        first_reader_agrees_with_typed=sum(r['first_reader_agrees_with_typed'] for r in sample),
        disputed_places=sum(len(r['disputed_places']) for r in sample),
        settled_as_typed=sum(len(r['settled_as_typed']) for r in sample),
        settled_against_typed=sum(len(r['settled_against_typed']) for r in sample),
        unresolved=sum(len(r['unresolved_places']) for r in sample),
        control_places=sum(r['control_places'] for r in sample),
        controls_where_two_readers_agree=sum(r['controls_where_two_readers_agree'] for r in sample),
        chapters_with_forty_two_units=[r['chapter'] for r in sample if r['units_settled'] == 42],
        chapters_with_thirty_nine_rhymed_verses=[r['chapter'] for r in sample if r['rhymed_verses_settled'] == 39],
        chapters=results)
    Path(results_json).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for r in results:
        print(r['chapter'], 'places', r['numbered_places'], 'agree', r['first_reader_agrees_with_typed'], 'disputed', r['disputed_places'],
              '| units typed/first/settled', r['units_typed'], r['units_first_reader'], r['units_settled'],
              '| rhymed', r['rhymed_verses_typed'], r['rhymed_verses_first_reader'], r['rhymed_verses_settled'],
              '| controls', r['controls_where_two_readers_agree'], '/', r['control_places'], '| unresolved', r['unresolved_places'])


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--list':
        # python3 count.py --list <typed transcription> <first reading.json>: print the second reader's list for that chapter
        q.SRC = Path(sys.argv[2])
        first = json.loads(Path(sys.argv[3]).read_text(encoding='utf-8'))
        table, _ = places(q.load()[int(first['chapter']) - 1])
        found = {int(m['k']): m['mark'] for m in first['marks']}
        for row in table:
            row['first'] = found[row['k']]
        print(json.dumps(second_list(int(first['chapter']), table, first.get('extra_dividers', [])), ensure_ascii=False))
    else:
        main(*sys.argv[1:6])

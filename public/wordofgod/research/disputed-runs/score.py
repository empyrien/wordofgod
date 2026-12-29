"""Compare each transcription with the typed run (the Qur'an's wording) and apply the decision rules of protocol.md.

Usage: python3 score.py key.json readings.json confirmations.json results.csv results.json

readings.json maps a reader label (A-D) to that reader's list of answers; each place was read by two readers.
confirmations.json maps a place id to my own verdict on the image where both readers report the same departure
("confirmed" or "not confirmed"). Spelling differences are folded as in ../restored-runs/score.py.
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'changed-word-reading'))
_spec = importlib.util.spec_from_file_location('restored_score', HERE.parent / 'restored-runs' / 'score.py')
_earlier = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_earlier)
departures, clopper_pearson = _earlier.departures, _earlier.clopper_pearson
from collate import loose, shaped  # noqa: E402
import text  # noqa: E402

DEPARTS = 'departs from the Qur\'an'


def letters(words):
    return ''.join(loose(t[2]) for t in shaped(text.words(words)))


def like_second(place, typed, ink):
    """Does the typed run, corrected to the ink, stand in the second text's wording at this place (letters joined)?"""
    run = letters(place['typed_run'])
    old, new = letters(typed), letters(ink)
    return bool(old) and old in run and run.replace(old, new, 1) in letters(place['second_text_reads'])


def main():
    key_path, readings_path, confirm_path, out_csv, out_json = sys.argv[1:6]
    key = json.load(open(key_path, encoding='utf-8'))
    readings = json.load(open(readings_path, encoding='utf-8'))
    confirmations = json.load(open(confirm_path, encoding='utf-8')) if Path(confirm_path).exists() else {}
    answers = {label: {a['id']: a for a in rows} for label, rows in readings.items()}
    rows, tally = [], {}
    for place in sorted(key['places'], key=lambda p: p['id']):
        readers = [label for label in sorted(answers) if place['id'] in answers[label]]
        found = {}
        for label in readers:
            a = answers[label][place['id']]
            found[label] = None if not a.get('found') else departures(place['quran_text'], a['reads'])
        shared = set()
        if len(readers) < 2:
            verdict = 'unresolved: read by fewer than two'
        elif any(v is None for v in found.values()):
            verdict = 'unresolved: not found by a reader'
        else:
            shared = set.intersection(*({(d[0], loose(d[2])) for d in v} for v in found.values()))
            if not any(found.values()):
                verdict = 'as typed'
            elif shared:
                c = confirmations.get(place['id'])
                c = c.get('verdict') if isinstance(c, dict) else c
                verdict = DEPARTS if c == 'confirmed' else ('unresolved: shared departure not confirmed on the image'
                                                            if c else 'unresolved: awaiting my check')
            else:
                verdict = 'unresolved: readers differ'
        kind = ''
        c = confirmations.get(place['id'])
        if verdict == DEPARTS and isinstance(c, dict) and c.get('typed'):
            kind = 'as the second text' if like_second(place, c['typed'], c['ink']) else 'other'
        tally.setdefault(place['role'], {})
        tally[place['role']][verdict] = tally[place['role']].get(verdict, 0) + 1
        row = dict(id=place['id'], role=place['role'], chapter=place['chapter'], typed_verse=place['typed_verse'],
                   quran=place['quran'], written_pages=place['written_pages'], typed_inba3=place['typed_run'],
                   second_text=place['second_text_reads'], verdict=verdict, departure_kind=kind)
        for n, label in enumerate(readers, 1):
            a = answers[label][place['id']]
            row['reader_%d' % n] = label
            row['reader_%d_reads' % n] = a.get('reads', '')
            row['reader_%d_confidence' % n] = a.get('confidence', '')
            row['reader_%d_departures' % n] = '' if found[label] is None else '; '.join(
                '%s → %s (%s)' % (d[1], d[2], d[3]) for d in found[label])
            row['reader_%d_note' % n] = a.get('note', '')
        c = confirmations.get(place['id'], {})
        c = c if isinstance(c, dict) else dict(verdict=c)
        row['my_check'] = c.get('verdict', '')
        row['my_check_note'] = c.get('note', '')
        row['correction_typed'] = c.get('typed', '') if verdict == DEPARTS else ''
        row['correction_ink'] = c.get('ink', '') if verdict == DEPARTS else ''
        # Noticed afterwards: readers often wrote the scribe's verse mark (a small circle read as «ه») or a «و»
        # standing alone at the edge of the place. A secondary verdict drops such lone letters.
        if verdict == 'unresolved: readers differ':
            alone = {'ه', 'و', 'ه و', 'و ه'}
            again = [departures(place['quran_text'], ' '.join(w for w in answers[label][place['id']]['reads'].split()
                                                              if w not in ('ه', 'و'))) for label in readers]
            row['verdict_without_lone_marks'] = 'as typed' if not any(again) else 'still differ'
        else:
            row['verdict_without_lone_marks'] = verdict
        rows.append(row)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(out_csv, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator='\n', restval='')
        writer.writeheader()
        writer.writerows(rows)

    pos = tally.get('positive control', {}).get(DEPARTS, 0)
    neg = tally.get('negative control', {}).get(DEPARTS, 0)
    unread = tally.get('unread', {})
    hits, agree = unread.get(DEPARTS, 0), unread.get('as typed', 0)
    unresolved = sum(v for k, v in unread.items() if k.startswith('unresolved'))
    summary = dict(places=len(rows), unplaced=len(key['unplaced']), tally=tally, positive_controls_detected=pos,
                   negative_controls_with_departure=neg, reliable=pos >= 3 and neg == 0,
                   unread_without_lone_marks={v: sum(1 for r in rows if r['role'] == 'unread' and r['verdict_without_lone_marks'] == v)
                                              for v in sorted({r['verdict_without_lone_marks'] for r in rows if r['role'] == 'unread'})},
                   departures_by_kind={k: sum(1 for r in rows if r['role'] == 'unread' and r['departure_kind'] == k)
                                       for k in ('as the second text', 'other')})
    if summary['reliable']:
        n = hits + agree
        low, high = clopper_pearson(hits, n)
        # With the fourteen read before: three changed words and one omission restored by the typist.
        all_hits, all_n = hits + 4, n + 14
        a_low, a_high = clopper_pearson(all_hits, all_n)
        summary.update(resolved=n, departures=hits, unresolved=unresolved, rate=round(hits / n, 4) if n else None,
                       interval_95=[round(low, 4), round(high, 4)],
                       with_earlier_fourteen=dict(departures=all_hits, resolved=all_n,
                                                  interval_95=[round(a_low, 4), round(a_high, 4)]),
                       prediction='1 to 6 departures', prediction_met=1 <= hits <= 6)
    Path(out_json).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()

"""Score the two chapter-57 places and the two controls by the rules of protocol.md.

Usage: python3 score.py key.json readings.json confirmations.json results.csv results.json

readings.json maps a round (round1: chapter 57, round2: chapter 63) to reader labels (A, B or C, D), each with that
reader's answers keyed by the reader ids of key.json (Q1-Q4, R1-R3). The controls D35 and D45 are read in both rounds.
The comparison and folding are those of ../score.py (through ../../restored-runs/score.py).
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('restored_score', HERE.parent.parent / 'restored-runs' / 'score.py')
_earlier = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_earlier)
departures, clopper_pearson = _earlier.departures, _earlier.clopper_pearson
sys.path.insert(0, str(HERE.parent.parent / 'changed-word-reading'))
from collate import loose  # noqa: E402

DEPARTS = "departs from the Qur'an"
# The parent study: 6 departures among 32 resolved of its 42 places, and 4 among the 14 read before it.
PARENT_DEPARTURES, PARENT_RESOLVED = 10, 53


def main():
    key_path, readings_path, confirm_path, out_csv, out_json = sys.argv[1:6]
    key = json.load(open(key_path, encoding='utf-8'))
    readings = json.load(open(readings_path, encoding='utf-8'))
    confirmations = json.load(open(confirm_path, encoding='utf-8')) if Path(confirm_path).exists() else {}
    rows, verdicts = [], {}
    for place in key['places']:
        q, rnd = place['reader_id'], 'round%d' % place['round']
        if rnd not in readings:
            continue
        found = {}
        for label in sorted(readings[rnd]):
            a = next(x for x in readings[rnd][label] if x['id'] == q)
            found[label] = (a, None if not a.get('found') else departures(place['quran_text'], a['reads']))
        sets = [{(d[0], loose(d[2])) for d in v} for _, v in found.values() if v is not None]
        if any(v is None for _, v in found.values()):
            verdict = 'unresolved: not found by a reader'
        elif not any(v for _, v in found.values()):
            verdict = 'as typed'
        elif set.intersection(*sets):
            c = confirmations.get(place['id'], {})
            verdict = DEPARTS if c.get('verdict') == 'confirmed' else 'unresolved: shared departure not confirmed'
        else:
            verdict = 'unresolved: readers differ'
        verdicts[(rnd, place['id'])] = verdict
        row = dict(id=place['id'], round=place['round'], reader_id=q, real_disagreement=place.get('real_disagreement', ''), role=place['role'], chapter=place['chapter'], quran=place['quran'],
                   written_pages=place['written_pages'], typed_inba3=place['typed_run'], verdict=verdict)
        for label, (a, v) in found.items():
            row['reader_%s_reads' % label] = a.get('reads', '')
            row['reader_%s_departures' % label] = '' if v is None else '; '.join('%s → %s (%s)' % (d[1], d[2], d[3]) for d in v)
            row['reader_%s_confidence' % label] = a.get('confidence', '')
            row['reader_%s_note' % label] = a.get('note', '')
        c = confirmations.get(place['id'], {})
        row['my_check'] = c.get('verdict', '')
        row['my_check_note'] = c.get('note', '')
        rows.append(row)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(out_csv, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator='\n', restval='')
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(verdicts={'%s %s' % k: v for k, v in verdicts.items()})
    new = []
    for rnd in sorted({k[0] for k in verdicts}):
        ok = verdicts.get((rnd, 'D35')) == DEPARTS and verdicts.get((rnd, 'D45')) != DEPARTS
        summary['reliable_' + rnd] = ok
        if ok:
            new += [(p, verdicts[(rnd, p['id'])]) for p in key['places']
                    if 'round%d' % p['round'] == rnd and p['role'] == 'unread']
    hits = sum(v == DEPARTS for _, v in new)
    resolved = sum(v in (DEPARTS, 'as typed') for _, v in new)
    summary.update(departures=hits, resolved=resolved)
    # As fixed in advance: every place counts as a disagreement.
    h, n = PARENT_DEPARTURES + hits, PARENT_RESOLVED + resolved
    low, high = clopper_pearson(h, n)
    summary['total_as_registered'] = dict(departures=h, resolved=n, rate=round(h / n, 4), interval_95=[round(low, 4), round(high, 4)])
    # Noticed afterwards: the two chapter-57 places are not real disagreements between the typed texts.
    real = [(p, v) for p, v in new if p.get('real_disagreement')]
    h2 = PARENT_DEPARTURES + sum(v == DEPARTS for _, v in real)
    n2 = PARENT_RESOLVED + sum(v in (DEPARTS, 'as typed') for _, v in real)
    low, high = clopper_pearson(h2, n2)
    summary['total_real_disagreements'] = dict(departures=h2, resolved=n2, rate=round(h2 / n2, 4),
                                               interval_95=[round(low, 4), round(high, 4)])
    summary['predictions'] = {'chapter 57: neither place departs': all(v == 'as typed' for p, v in new if p['chapter'] == 57),
                              'chapter 63: as typed': [v for p, v in new if p['chapter'] == 63] == ['as typed']}
    Path(out_json).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()

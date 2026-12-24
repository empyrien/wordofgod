"""Compare each reader's transcription with the Qur'an and apply the decision rules of protocol.md.

Usage: python3 score.py key.json readings.json confirmations.json results.csv results.json

readings.json maps a reader label (A, B) to that reader's list of answers. confirmations.json maps a place id to my
own verdict on the image where both readers report the same departure ("confirmed" or "not confirmed").
Differences of vowel marks, hamza, alif, a leading conjunction, the article, dots, final ta or ya, and word
division are not counted, following ../changed-word-reading/collate.py.
"""
import csv
import difflib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'changed-word-reading'))
import text  # noqa: E402
from collate import loose, one_word, shaped  # noqa: E402

MINOR = {'conjunction or alif only', 'article only', 'spelling or ending'}


def departures(quran, reads):
    """Substantive differences of a transcription from the Qur'an, as (position in the run, Qur'an letters, read letters, kind)."""
    q = shaped(text.words(quran, quranic=True))
    r = shaped(text.words(reads)) if reads.strip() else []
    out = []
    for tag, a1, a2, b1, b2 in difflib.SequenceMatcher(None, [loose(t[2]) for t in q], [loose(t[2]) for t in r], autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        if ''.join(loose(t[2]) for t in q[a1:a2]) == ''.join(loose(t[2]) for t in r[b1:b2]):
            continue  # the same letters divided into words differently
        if tag == 'replace' and a2 - a1 == b2 - b1:
            for k, (x, y) in enumerate(zip(q[a1:a2], r[b1:b2])):
                kind = one_word(x, y)
                if kind not in MINOR:
                    out.append((a1 + k, x[2], y[2], kind))
        else:
            edge = a1 == 0 or a2 == len(q)
            out.append((a1, ' '.join(t[2] for t in q[a1:a2]), ' '.join(t[2] for t in r[b1:b2]),
                        'words added or left out at the edge' if edge else 'words added or left out'))
    return out


def clopper_pearson(k, n, alpha=0.05):
    """Exact two-sided interval for a binomial proportion, by bisection on the beta tails."""
    def cdf(x, p):
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(x + 1))

    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    low = 0.0 if k == 0 else solve(lambda p: 1 - cdf(k - 1, p) < alpha / 2)
    high = 1.0 if k == n else solve(lambda p: cdf(k, p) > alpha / 2)
    return low, high


def main():
    key_path, readings_path, confirm_path, out_csv, out_json = sys.argv[1:6]
    key = json.load(open(key_path, encoding='utf-8'))
    readings = json.load(open(readings_path, encoding='utf-8'))
    confirmations = json.load(open(confirm_path, encoding='utf-8')) if Path(confirm_path).exists() else {}
    answers = {label: {a['id']: a for a in rows} for label, rows in readings.items()}
    rows, tally = [], {'sample': {}, 'positive control': {}}
    for place in sorted(key['places'], key=lambda p: p['id']):
        found = {}
        for label in sorted(answers):
            a = answers[label].get(place['id'])
            found[label] = None if not a or not a.get('found') else departures(place['quran_text'], a['reads'])
        if any(v is None for v in found.values()):
            verdict = 'unresolved: not found by a reader'
        else:
            shared = set.intersection(*({(d[0], loose(d[2])) for d in v} for v in found.values()))
            if not any(found.values()):
                verdict = 'as the Qur\'an'
            elif shared:
                c = confirmations.get(place['id'])
                verdict = 'departs from the Qur\'an' if c == 'confirmed' else 'unresolved: shared departure not confirmed on the image' if c else 'unresolved: awaiting my check'
            else:
                verdict = 'unresolved: readers differ'
        tally[place['role']][verdict] = tally[place['role']].get(verdict, 0) + 1
        row = dict(id=place['id'], role=place['role'], chapter=place['chapter'], quran=place['quran'], written_pages=place['written_pages'],
                   typed_inba3=place['typed_run'], verdict=verdict)
        for label in sorted(answers):
            a = answers[label].get(place['id'], {})
            row['reader_%s_reads' % label] = a.get('reads', '')
            row['reader_%s_confidence' % label] = a.get('confidence', '')
            row['reader_%s_departures' % label] = '' if found[label] is None else '; '.join('%s → %s (%s)' % (d[1], d[2], d[3]) for d in found[label])
            row['reader_%s_note' % label] = a.get('note', '')
        row['my_check'] = confirmations.get(place['id'], '')
        rows.append(row)
    with open(out_csv, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    sample = tally['sample']
    hits = sample.get('departs from the Qur\'an', 0)
    agree = sample.get('as the Qur\'an', 0)
    unresolved = sum(v for k, v in sample.items() if k.startswith('unresolved'))
    controls_detected = tally['positive control'].get('departs from the Qur\'an', 0)
    summary = dict(population=key['population'], sample=sum(sample.values()), tally=tally, controls_detected=controls_detected,
                   sensitive=controls_detected >= 2)
    if summary['sensitive']:
        n = hits + agree
        low, high = clopper_pearson(hits, n)
        worst = clopper_pearson(hits + unresolved, n + unresolved)
        summary.update(resolved=n, hits=hits, rate=round(hits / n, 4) if n else None,
                       interval_95=[round(low, 4), round(high, 4)],
                       implied_runs=[round(low * key['population']), round(high * key['population'])],
                       unresolved_counted_as_hits_interval_95=[round(worst[0], 4), round(worst[1], 4)])
    Path(out_json).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()

"""Run the frozen changed-word rule again on a copy of the typed INBA 3 corrected from the photographs.

Usage: python3 rerun.py <inba3.txt> <quran.json> <results.csv> <out.json>

The rule itself is untouched: ../changed-word-reading/align.py and extract.py are imported as they stand, and only
the words of the transcription are replaced at the corrected places. Six corrections come from the earlier study
(its README, "The census of changed words depends on the text"); the rest are the confirmed departures in results.csv.
Each correction names a chapter, a typed verse, the typed words and the words of the ink.
"""
import csv
import json
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'changed-word-reading'))
import text  # noqa: E402
import align  # noqa: E402
import extract  # noqa: E402

EARLIER = [  # chapter, typed verse, typed words, ink (changed-word reading, photographs of INBA 3)
    (97, None, 'الأَشْهُرُ الْحُرُمُ', 'الاشهر المعلومات'),
    (97, 38, 'في سبيل اللّه', 'في سبيل ذكر اللّه'),
    (110, None, 'أَنا الله لا', 'انا الحق لا'),
    (56, None, 'مِن دون الله أَنداداً', 'من دون انداداً'),
    (30, None, 'هذا الشّجرة', 'هذه الشجرة'),
    (101, None, 'نزع', 'نزغ'),
]


def apply(chapters, corrections):
    log = []
    for n, verse, old, new in corrections:
        ch = chapters[n - 1]
        o = [t for t, _ in text.words(old)]
        hits = [i for i in range(len(ch['toks']) - len(o) + 1) if ch['toks'][i:i + len(o)] == o
                and (verse is None or ch['verse'][i] == verse)]
        if len(hits) != 1:
            log.append(dict(chapter=n, verse=verse, old=old, new=new, applied=False, matches=len(hits)))
            continue
        i = hits[0]
        w = text.words(new)
        ch['toks'][i:i + len(o)] = [t for t, _ in w]
        ch['raws'][i:i + len(o)] = [r for _, r in w]
        ch['verse'][i:i + len(o)] = [ch['verse'][i]] * len(w)
        log.append(dict(chapter=n, verse=verse, old=old, new=new, applied=True))
    return log


def run(inba, quran_path, corrections):
    chapters = text.commentary(inba)
    log = apply(chapters, corrections)
    align.setup(quran_path)
    with Pool(12, initializer=align.setup, initargs=(quran_path,)) as pool:
        results = pool.map(align.align_chapter, [(c,) for c in chapters])
    original = text.commentary
    text.commentary = lambda _path: chapters  # extract.run reads the transcription for its phrase counts
    try:
        path = HERE / '.alignment.tmp.json'
        json.dump(dict(chapters=results), open(path, 'w', encoding='utf-8'), ensure_ascii=False)
        rows = extract.run(inba, path)
        path.unlink()
    finally:
        text.commentary = original
    return log, [r for r in rows if not r['set_aside']]


def key(r):
    return (r['chapter'], r['quran_ref'], text.key(r['replacement_form']))


def main():
    inba, quran_path, results_csv, out = sys.argv[1:5]
    confirmed = []
    for r in csv.DictReader(open(results_csv, encoding='utf-8')):
        if r['verdict'] == 'departs from the Qur\'an' and r['role'] == 'unread' and r.get('correction_ink'):
            confirmed.append((int(r['chapter']), int(r['typed_verse']), r['correction_typed'], r['correction_ink']))
    _, base = run(inba, quran_path, [])
    log1, earlier = run(inba, quran_path, EARLIER)
    log2, now = run(inba, quran_path, EARLIER + confirmed)
    b, e = {key(r) for r in base}, {key(r) for r in earlier}
    new = [dict(r, half='development' if align.development(r['chapter']) else 'held out') for r in now if key(r) not in e]
    lost = [r for r in earlier if key(r) not in {key(x) for x in now}]
    summary = dict(qualifying_as_typed=len(base), qualifying_with_earlier_corrections=len(earlier),
                   earlier_corrections=log1, qualifying_with_all_corrections=len(now), corrections=log2[len(EARLIER):],
                   new_spans=new, spans_lost=lost, new_held_out=sum(1 for r in new if r['half'] == 'held out'),
                   earlier_minus_typed=[r for r in earlier if key(r) not in b])
    Path(out).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(base), len(earlier), len(now), 'new', [(r['chapter'], r['quran_ref'], r['replacement'], r['half']) for r in new],
          'lost', len(lost), Counter(x['applied'] for x in log1 + log2))


if __name__ == '__main__':
    main()

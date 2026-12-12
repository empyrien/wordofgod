"""Second pass for the order of INBA 3. See repair-plan.md."""
from scans import HERE, describe, compare, passes
import scans
import csv
import io
import cv2
import argparse
from pathlib import Path
from functools import lru_cache


def run(frames):
    source = list(csv.DictReader((HERE/'scans.csv').open()))
    first = {int(r['standard_pdf']): int(r['rescan_pdf']) for r in source
             if r['standard_pdf'] and r['rescan_pdf']}
    unmatched = sorted(set(range(7,246))-first.keys())
    other = sorted(set(range(1,236))-set(first.values()))
    scans.SIFT = cv2.SIFT_create(nfeatures=2200)
    @lru_cache(maxsize=65)
    def get(k, i):
        return describe(frames / f'{k}-{i:03}.pgm')

    checks = []
    for i in range(7, 226):
        v = compare(get('a',i), get('a',i+20))
        if passes(v) or i in range(8,25,2):
            checks.append(['plus20',i,i+20,*v])
        if i in range(8,25,2) or passes(v):
            print('Offset',i,i+20,v,flush=True)
    # Retain the original outcome even if higher feature density changes it.
    for i in unmatched:
        pairs = sorted(((compare(get('a',i),get('b',j)), j)
                         for j in sorted(set(other+list(range(max(1,i-5),min(236,i+1)))))), reverse=True)
        for pos,(v,j) in enumerate(pairs):
            if pos == 0 or passes(v):
                checks.append(['revisit',i,j,*v])
                print('Revisit',i,j,v,passes(v),flush=True)
    buf = io.StringIO()
    wr = csv.writer(buf, lineterminator='\n')
    wr.writerow(['check','standard_pdf','comparison_pdf','points','vertical_pct',
                 'horizontal_pct_of_height','ratio_candidates'])
    wr.writerows(checks)
    return buf.getvalue()


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('frames',type=Path)
    cli.add_argument('--create',action='store_true')
    args = cli.parse_args()
    text = run(args.frames)
    out = HERE/'repair.csv'
    if args.create:
        out.write_text(text,encoding='utf-8')
    else:
        def passed(txt):
            return [(a,b,c) for a,b,c,*v in list(csv.reader(io.StringIO(txt)))[1:]
                    if passes(list(map(int,v)))]
        if passed(text) != passed(out.read_text(encoding='utf-8')):
            raise ValueError('Accepted pairs differ')
        print('Accepted pairs match.')

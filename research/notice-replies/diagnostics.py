"""Post hoc sensitivity checks using only the published tables. No scores are replaced.
python3 -B diagnostics.py
"""
import csv,json
from collections import Counter
from pathlib import Path
from itertools import product

ROOT=Path(__file__).resolve().parent


def rows(fname):
    with (ROOT/fname).open() as f:
        return list(csv.DictReader(f))


def diagnostic():
    paired=rows('reading/results.csv')
    pairs=rows('challenge/pair_key.csv')
    gap_flags={r['pair'] for r in rows('challenge/gaps.csv') if int(r['name'])}
    bank=rows('challenge/bank.csv')
    bank_flags={r['report'] for r in bank if int(r['name']) or int(r['common_six'])}
    flagged=gap_flags | {r['pair'] for r in pairs if r['report1'] in bank_flags or r['report2'] in bank_flags}
    # Manual classification after seeing results. Explicit mention of an opening,
    # genre, letter/reply form, greeting, formal address or devotional passage.
    form={'A':{2,3,4,5,9,10,13,14,18},'B':{1,3,7,9,12,14}}
    clean={}
    for j in 'AB':
        all_rows=[r for r in paired if r['judge']==j]
        kept=[r for r in all_rows if r['pair'] not in flagged]
        clean[j]={'after_later_flags':[sum(int(r['correct']) for r in kept),len(kept)],
                  'mentions_form':len(form[j])}
    tight={}
    for j in 'EF':
        by={r['report']:r for r in bank if r['judge']==j}
        full=[]
        for pair in pairs:
            x,y=[by[pair['report'+k]] for k in '12']
            if x['offered']!=y['offered'] or x['offered']=='0':continue
            original=int(x['correct'])+int(y['correct'])
            swapped=int(x['picked']==y['block'])+int(y['picked']==x['block'])
            full.append((original,swapped))
        # Conditional on all choices. Enumerate every swap of both labels in the
        # original paired sets with both correct titles still offered.
        hits=sum(u for u,v in full)
        distribution=Counter(sum(scores) for scores in product(*full))
        n=sum(distribution.values())
        tail=sum(num for k,num in distribution.items() if k>=hits)
        tight[j]=dict(intact_pairs=len(full),correct_first=hits,swapped=sum(v for u,v in full),
                      equal_or_higher=tail,possible=n,probability=tail/n)
    return dict(also_flagged_pairs=sorted(map(int,flagged)),earlier=clean,
                conditional_on_intact_pairs=tight)


if __name__=='__main__':
    print(json.dumps(diagnostic(),indent=2))

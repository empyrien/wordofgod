"""Apply first.md to anonymous AI scores. Release no source text or free explanations.
python3 -B panel.py RUN SCORES.csv OUT [READER1 READER2]
"""
from collections import Counter
import csv
import json
from pathlib import Path
import sys


def marks(path,name,n):
    rows = [line.split('|') for line in (path/(name+'.psv')).read_text(encoding='utf8').splitlines()]
    assert all(len(r)==n and all(x.strip() for x in r) for r in rows)
    assert [r[0] for r in rows]==list(map(str,range(1,len(rows)+1)))
    return {r[0]:r[1].strip() for r in rows}


def main(run,scores,out,*folders):
    with (run/'packet-key.csv').open() as f:
        key=list(csv.DictReader(f))
    if folders:
        assert len(folders)==2
        with scores.open('x',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['item','reader','finished','continues'])
            for n,path in enumerate(folders):
                before,after=marks(path,'first',3),marks(path,'second',4)
                assert before.keys()==after.keys()==set(k['item'] for k in key)
                for i,done in before.items():
                    w.writerow([i,n,done,after[i]])
    with scores.open() as f:
        rows=list(csv.DictReader(f))
    votes={(r['item'],int(r['reader'])):(r['finished'],r['continues']) for r in rows}
    assert len(votes)==len(rows)==len(key)*2
    groups={name:Counter() for name in ('plain','return','loop')}
    for k in key:
        g=groups[k['kind']]
        g['items']+=1
        (f,a),(h,b)=[votes[k['item'],n] for n in (0,1)]
        assert {a,b} <= {'X','Y','both','neither'} and {f,h} <= {'yes','no','unclear'}
        g['joint_unfinished']+=int(f==h=='no')
        if a!=b:
            g['disagree']+=1
        elif a in ('X','Y'):
            g[k[a+'_is']]+=1
        else:
            g[a]+=1
    report={'sensitive':groups['plain']['next']>=15,
            'too_small':min(groups[g]['items'] for g in ('return','loop'))<15,
            'counts':groups}
    with out.open('x') as f:
        f.write(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))

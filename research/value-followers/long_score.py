"""Replay the two independent blind panels. No language model needed for scoring."""
from pathlib import Path
from collections import Counter
from coverage import save
import csv,sys

def load(d,n):
    with (d/(n+'.csv')).open() as f:return list(csv.DictReader(f))

def scores(data,out):
    deck=load(data,'long-deck')
    def get(file,field):
        decisions={r['item']:r['Claude_Code']+r['Codex'] for r in load(data,file)}
        assert len(decisions)==len(deck)==92
        assert {r[field]for r in deck}==set(decisions)
        assert all(len(s)==2 and set(s)<=set('YNU')for s in decisions.values())
        return decisions
    a=get('first-five','first')
    b=get('all-eight','later')
    annotations={r['first']:r for r in load(data,'sense-shift')}
    passing={r['first']for r in deck if a[r['first']]+b[r['later']]=='YYYY'}
    assert set(annotations)<=passing
    summary=[]
    for source in ['proposed','same_markers','shuffled','intact']:
        rows=[r for r in deck if r['condition']==source]
        assert len(rows)==23
        z=Counter()
        for r in rows:
            p,t=r['first'],r['later']
            x,y=a[p],b[t]
            z.update(claude5=int(x[0]=='Y'),codex5=int(x[1]=='Y'),both5=int(x=='YY'),
                     claude8=int(y[0]=='Y'),codex8=int(y[1]=='Y'),both8=int(y=='YY'),
                     all_four=int(p in passing),stable=int(p in passing and p not in annotations))
        summary.append(dict(condition=source,n=len(rows),**z))
    save(out/'long-summary.csv',summary)
    print(*summary,sep='\n')

if __name__=='__main__':
    scores(*map(Path,sys.argv[1:]))

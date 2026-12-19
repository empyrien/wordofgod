"""An exact within-block comparison of two standalone prepositions."""
import csv
from collections import Counter
from functools import cache
from fractions import Fraction
from itertools import groupby,product
import json
from math import comb
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from mirrors import HERE, inv

WORDS = {'عند':'A','لدي':'L'}
JOINED = WORDS | {'و'+k:v for k,v in WORDS.items()}
SEED = 'BH01697'


def changes(s):
    return sum(a!=b for a,b in zip(s,s[1:]))


def split_count(n,k):
    if not k:
        return int(not n)
    return comb(n-1,k-1) if n else 0


@cache
def dist(a,b):
    # Positive compositions of each count into the correct number
    # of runs, with either starting symbol possible.
    d=Counter()
    for runs in range(1,a+b+1):
        u,v=(runs+1)//2,runs//2
        ways=split_count(a,u)*split_count(b,v)+split_count(a,v)*split_count(b,u)
        if ways:
            d[runs-1]=ways
    assert sum(d.values())==comb(a+b,a)
    return d


def score(items):
    observed=0
    distribution=Counter({0:1})
    expected=Fraction(0)
    constants,variable=0,0
    for row in items:
        s=row['seq']
        a,b=s.count('A'),s.count('L')
        if not a or not b:
            constants+=1
        x=dist(a,b)
        variable+=len(x)>1
        observed+=changes(s)
        expected+=Fraction(2*a*b,len(s))
        nxt=Counter()
        for k,n in distribution.items():
            for j,m in x.items():
                nxt[k+j]+=n*m
        distribution=nxt
    total=sum(distribution.values())
    assert Fraction(sum(i*n for i,n in distribution.items()),total)==expected
    tail=sum(n for k,n in distribution.items() if k>=observed)
    return {'works':len(items),'constant_blocks':constants,'variable_score':variable,
            'edges':sum(len(r['seq'])-1 for r in items),
            'observed':observed,'conditional_mean':float(expected),
            'upper':tail/total,'exact':str(Fraction(tail,total))}


def attach(ws):
    result=[]
    pending=''
    for word in ws:
        if word=='و':
            pending+='و'
        else:
            result.append(pending+word)
            pending=''
    if pending:
        result.append(pending)
    return result


def blocks(pin,p,ws,gap,joined):
    forms=JOINED if joined else WORDS
    pos=[i for i,w in enumerate(ws) if w in forms]
    if len(pos)<3:
        return
    divs=[0]+[i for i in range(1,len(pos)) if pos[i]-pos[i-1]>gap]+[len(pos)]
    for lo,hi in zip(divs,divs[1:]):
        if hi-lo<3:
            continue
        hits=pos[lo:hi]
        s=''.join(forms[ws[i]] for i in hits)
        starts=[0]+[i for i in range(1,len(s)) if s[i]==s[i-1]]+[len(s)]
        runs=[(a,b) for a,b in zip(starts,starts[1:])]
        frame=''.join(str(int(i>=3 and ws[i-3] in (('كل','وكل') if joined else ('كل',)))) for i in hits)
        contexts=tuple(tuple(ws[max(0,i-3):i+4]) for i in hits)
        yield dict(PIN=pin,p=p,positions=' '.join(str(i+1) for i in hits),seq=s,
                   longest=max(b-a for a,b in runs),frame=frame,
                   six_starts=' '.join(str(hits[a]+1) for a,b in runs if b-a>=6),
                   six_frame=any('111111' in frame[a:b] for a,b in runs),
                   contexts=contexts)


def summary(rows):
    mixed=[r for r in rows if len(set(r['seq']))==2]
    return dict(blocks=len(rows),max_run=max([0]+[r['longest'] for r in rows]),
                at_least_six=sum(r['longest']>=6 for r in rows),
                exact_six=sum(len(r['seq'])==r['longest']==6 for r in rows),
                framed_six=sum(r['six_frame'] for r in rows),
                mixed=len(mixed))


def first(rows):
    return [next(g) for _,g in groupby(rows,lambda r:r['PIN'])]


def unique_contexts(rows):
    seen=set()
    for row in rows:
        if row['contexts'] in seen:
            continue
        seen.add(row['contexts'])
        yield row


def test():
    for n in range(1,12):
        truth={i:Counter() for i in range(n+1)}
        for seq in product('AL',repeat=n):
            truth[seq.count('A')][changes(seq)]+=1
        for k,d in truth.items():
            assert dist(k,n-k)==d
    assert score([{'seq':'ALALAL'}])['upper']==.1
    assert list(blocks('t',1,['عند','لدي','لدي','عند','لدي'],4,False))[0]['longest']==3


def run(folder):
    test()
    scenarios = [(18,False),(12,False),(24,False),(18,True)]
    primary=[]
    bycase={k:[] for k in scenarios}
    for pin,_,b in sorted(inv.records(folder),key=lambda x:x[0]):
        for i,t in enumerate(inv.paragraphs(b),1):
            ws=inv.normalize(t).split()
            if sum(x in JOINED for x in ws)<3:
                continue
            wd=attach(ws)
            for gap,j in scenarios:
                data=list(blocks(pin,i,wd if j else ws,gap,j))
                if (gap,j)==scenarios[0]:
                    primary.extend(data)
                if pin!=SEED:
                    bycase[gap,j].extend(data)
    out={}
    for k,allrows in bycase.items():
        gap,joined=k
        for family in ('BB','BH'):
            rows=[r for r in allrows if r['PIN'].startswith(family)]
            result=summary(rows)
            if k==scenarios[0]:
                result['first']=score(first(rows))
                result['first_mixed']=score(first([r for r in rows if len(set(r['seq']))==2]))
                result['distinct_contexts']=score(list(unique_contexts(first(rows))))
            out[f'{family}-{gap}'+('-joined' if joined else '')]=result
    pair=[out[x+'-18']['first'] for x in ('BB','BH')]
    x,y=sorted(pair,key=lambda a:a['upper'])
    x['holm']=min(1.,2*x['upper'])
    y['holm']=max(x['holm'],y['upper'])
    with (HERE/'particle-blocks.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,[k for k in primary[0] if k!='contexts'],extrasaction='ignore',lineterminator='\n')
        w.writeheader()
        w.writerows(primary)
    (HERE/'particles.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    for family in ('BB','BH'):
        result=out[family+'-18']
        print(family,{k:v for k,v in result.items() if not isinstance(v,dict)})
        print({k:v for k,v in result['first'].items() if k!='exact'})
    assert any(r['PIN']==SEED and r['six_frame'] for r in primary)


if __name__=='__main__':
    run(Path(sys.argv[1]))

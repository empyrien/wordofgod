"""Report all tied paths. Also predict each day, or a page of days.
python3 -B displace.py OUTPUT
"""
from collections import defaultdict
from itertools import product,combinations_with_replacement
from pathlib import Path
import sys
import numpy as np
from daily import TERMINAL as N, evidence, comparisons, ocean, best, write, fold

DAYS=np.arange(1,N+1)
STEPS=range(1,N+2)


def programs(signs):
    if not signs:
        slots=np.array([[]],int)
    else:
        slots=np.array(list(combinations_with_replacement(STEPS,len(signs))),int)
    paths=DAYS[None,:].repeat(len(slots),axis=0)
    for j,sign in enumerate(signs):
        paths+=sign*(DAYS>=slots[:,j,None])
    return slots,paths


def scores(target,labels,paths):
    seq=np.array([target.get(i,'?') or '?' for i in range(-3,N+4)])
    truth=np.array([labels.get(i,'') or '' for i in DAYS])
    return (seq[paths+3]==truth).astype(np.int8)


def choices(slot,indices):
    # Lossless run-length encoding. E.g. 27+67..70 means four tied paths.
    pairs=defaultdict(list)
    for i in np.flatnonzero(indices):
        *first,last=slot[i]
        pairs[str(first[0])+'+' if first else ''].append(last)
    strings=[]
    for prefix,values in pairs.items():
        start=prior=values[0]
        for v in values[1:]+[N+3]:
            if v!=prior+1:
                strings.append(prefix+str(start)+('..'+str(prior) if prior>start else ''))
                start=v
            prior=v
    return ' '.join(strings)


def checks(ref,reader,rows,judges,x,y):
    ids=defaultdict(list)
    for i in DAYS:
        ids[rows[i-1]['image']].append(i)
    deleted=[('day',str(i),[i]) for i in DAYS]
    deleted.extend(('page',k,s) for k,s in ids.items())
    for a in range(1,N+1,19):
        deleted.append(('month',str(1+a//19),list(range(a,min(N+1,a+19)))))
    slot,path=programs((1,1))
    hit=scores(y,x,path)
    total=hit.sum(axis=1)
    hist,tied=best(x,y,2)
    assert max(hist)==total.max()
    assert list(map(tuple,slot[total==total.max()]))==tied
    pool=np.array([bool(x[i]) and len({v[i] for v in judges.values()})==1 for i in DAYS])
    deleted.append(('other_readings','all',DAYS[~pool].tolist()))
    for mode,name,removed in deleted:
        idx=np.array(removed,dtype=int)-1
        s=total-hit[:,idx].sum(axis=1)
        win=s==s.max()
        a=hit[win][:,idx]
        pins=path[win][:,idx]
        yield dict(reader=reader,target=ref,hide=mode,which=name,
                   n=len(idx),left=N-len(idx),fit=s.max(),ties=win.sum(),
                   first_min=slot[win,0].min(),first_max=slot[win,0].max(),
                   next_min=slot[win,1].min(),next_max=slot[win,1].max(),
                   fixed_index=(pins.min(axis=0)==pins.max(axis=0)).sum(),
                   certain=a.min(axis=0).sum(),possible=a.max(axis=0).sum(),
                   default=hit[(slot[:,0]==27)&(slot[:,1]==67)][:,idx].sum(),
                   literal=(scores(y,x,DAYS[None,:])[0,idx]).sum())


def competing(target,reader,judges,x,y):
    agree=np.array([bool(x[i]) and len({v[i] for v in judges.values()})==1 for i in DAYS])
    groups={'all':np.ones(N,bool),'unanimous':agree}
    for n in range(3):
        for signs in product([1,-1],repeat=n):
            desc=''.join('+' if d==1 else '-' for d in signs) or 'literal'
            slots,paths=programs(signs)
            hit=scores(y,x,paths)
            for group,idx in groups.items():
                s=hit[:,idx].sum(axis=1)
                tied=s==s.max()
                yield dict(reader=reader,target=target,group=group,n=idx.sum(),method=desc,
                           tested=len(s),best=s.max(),tied=tied.sum(),steps=choices(slots,tied) if n else '')
    hit=scores(y,x,DAYS[None,:]+np.arange(-3,4)[:,None])
    for group,idx in groups.items():
        for name,sub in [(str(j-3),hit[j]) for j in range(7)]+[('ceiling',hit.max(axis=0))]:
            yield dict(reader=reader,target=target,group=group,n=idx.sum(),method='offset_'+name,
                       tested='',best=sub[idx].sum(),tied='',steps='')


def main(out):
    out.mkdir(exist_ok=True,parents=True)
    words=comparisons()['opening']
    refs={'opening':words,'table':ocean(words)['table']}
    rows,judges=evidence()
    details,tests=[],[]
    for target,y in refs.items():
        for name,x in judges.items():
            tests.extend(competing(target,name,judges,x,y))
            results=list(checks(target,name,rows,judges,x,y))
            details.extend(results)
            for m in ['day','page','month']:
                values=[r for r in results if r['hide']==m]
                assert sum(r['n'] for r in values)==N
                print(target,name,m,*(sum(r[k] for r in values) for k in
                      ('fixed_index','certain','possible','default','literal')))
    for fn,table in [('displace',tests),('omit',details)]:
        write(out/(fn+'.csv'),' '.join(table[0]),table)


if __name__=='__main__':main(Path(sys.argv[1]))

"""Test the change of cadence on preselected Arabic records (another-plan.md).
python3 -B another.py RAW OUTPUT [PRIVATE_NOTES]
"""
from collections import Counter,defaultdict
from pathlib import Path
from math import lcm
import sys
import numpy as np
from springs import fold,read,write
from descriptions import records

CUE={a+b for a in ('','و','ف') for b in ['اخري','الاخري']}
PHRASE=set(map(fold,'تارة مرة تصريف هيئة قميص'.split()))
N=10000
SEED=761934


def dominant(words,k):
    c=Counter(w[-k:] for w in words)
    for s,n in c.items():
        if n>1:return s
    return ''


def profile(ends,i,skip,k):
    before=ends[i-3:i]
    after=ends[i+skip:i+skip+3]
    assert min(len(before),len(after))==3
    x=dominant(before,k)
    y=dominant(after,k)
    return x,y,int(bool(x and y and x!=y))


def measure(row):
    at=list(i for i,(p,*_) in enumerate(row) if i+1==len(row) or row[i+1][0]!=p)
    last=[row[i][2] for i in at]
    rank={row[i][0]:j for j,i in enumerate(at)}
    stats=[]
    for i,(p,t,word) in enumerate(row):
        if word not in CUE:continue
        prev=row[i-1][2] if i else ''
        j=rank[p]
        skip=int(i==at[j])
        room=len(at)-5-skip
        ok=0<=j-3<room
        x,y,a=profile(last,j,skip,1) if ok else ('','','')
        u,v,b=profile(last,j,skip,2) if ok else ('','','')
        stats.append(dict(p=p,i=t,at=i+1,word=word,near=prev if prev in PHRASE else '',
                          narrow=int(prev in PHRASE),rank=j+1,skip=skip,usable=int(ok),choices=max(0,room),
                          old=x,new=y,changed=a,two_old=u,two_new=v,two=b))
    return last,stats


def trial(dataset,group,narrow,k):
    # One shared integer displacement per record. Two possible circular domains
    # (cue ends the paragraph, or does not). The lcm gives uniform shifts in both.
    table=[]
    gen=np.random.default_rng(SEED)
    rows=[]
    dim='changed' if k==1 else 'two'
    n=0
    for h,(ends,sites) in sorted(dataset.items()):
        if not h.startswith(group):continue
        hits=[v for v in sites if v['usable'] and (v['narrow'] or not narrow)]
        if not hits:continue
        n+=len(hits)
        sizes={r['choices'] for r in hits}
        offset=gen.integers(lcm(*sizes),size=N)
        offset[0]=0
        vals=np.zeros(N,dtype=int)
        for skip in {r['skip'] for r in hits}:
            cand=np.array([profile(ends,j,skip,k)[2] for j in range(3,len(ends)-skip-2)])
            for r in hits:
                if r['skip']!=skip:continue
                assert len(cand)==r['choices']
                vals+=cand[(r['rank']-4+offset)%len(cand)]
        assert vals[0]==sum(r[dim] for r in hits)
        table.append(vals/len(hits))
        rows.append((h,len(hits),int(vals[0])))
    r=dict(group=group,narrow=narrow,characters=k,records=len(rows),sites=n,changed=sum(q for _,_,q in rows),
           mean='',null_mean='',exceed='',tail='')
    if rows:
        s=np.mean(table,axis=0)
        exceed=int((s+1e-13>=s[0]).sum())
        r.update(mean=round(float(s[0]),9),null_mean=round(float(s[1:].mean()),9),exceed=exceed,tail=exceed/N)
    return r


def main(raw,out,private=None):
    table={r['pin']:r for r in read(raw/'records.csv')}
    fixture=[(p,j,t) for p,x in enumerate('ابر ابر اثر باء نعم نيم طيم'.split()) for j,t in enumerate(
        (['مرة','اخري',x] if p==3 else [x]),1)]
    q,s=measure(fixture)
    assert (s[0]['old'],s[0]['new'])==('ر','م')
    assert s[0]['changed']==1 and s[0]['narrow']==1 and s[0]['choices']==2
    dataset={}
    hits=[]
    f=private.open('w') if private else None
    for h,row in records(raw):
        if h[:2] not in ('BB','BH') or table[h]['lang']!='ar':continue
        if not any(t in CUE for _,_,t in row):continue
        ends,sites=measure(row)
        for z in sites:
            n=len(hits)+1
            hits.append(dict(index=n,id=h,example=int(h=='BH00076'),**z))
            if f:
                j=z['at']-1
                print(n,h,z['p'],*[t for _,_,t in row[max(j-5,0):j+6]],file=f)
        if h!='BH00076':dataset[h]=(ends,sites)
    if f:f.close()
    summary=[trial(dataset,g,n,k) for g in ['BH','BB'] for n in (0,1) for k in (1,2)]
    out.mkdir(exist_ok=True,parents=True)
    for t,name in [(hits,'another'),(summary,'changes')]:
        write(out/(name+'.csv'),' '.join(t[0]),t)
    for z in summary:print(*z.values())


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))

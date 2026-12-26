"""Stronger comparators for the single-word result. python3 -B rivals.py RAW OUT"""
import math
import csv
import numpy as np
from missing import *


def direct(ps,skip,a,b):
    # A slow independent check. Search without indexed flanks, and do not
    # use the original filter for independent supporting paragraphs.
    ls=Counter();rs=Counter();pos=defaultdict(set);neg=defaultdict(set)
    for p,w in ps:
        if p==skip:continue
        for j,u in enumerate(w):
            l=(j>=2 and w[j-2]==a[0] and w[j-1]==a[1])
            r=(j+2<len(w) and w[j+1]==b[0] and w[j+2]==b[1])
            if l and not r:ls[u]+=1;pos[u].add(p)
            if r and not l:rs[u]+=1;neg[u].add(p)
    supported={z for z in set(ls)&set(rs) if len(pos[z]|neg[z])>1}
    return ls,rs,supported


def again(h,ps,rows):
    totals=Counter(x for _,w in ps for x in w)
    local={p:Counter(w)for p,w in ps}
    seq=dict(ps)
    lhs,rhs,_=build(ps,False)
    checked=0
    results=[]
    for k,row in enumerate(rows):
        p=int(row['p']);j=int(row['j'])-1
        w=seq[p];x=w[j]
        a,b=source(w,j,2,2)
        l=supplies(lhs[a],p,b)
        r=supplies(rhs[b],p,a)
        y,=choose(l,r)
        left,right=l[0],r[0]
        if k==len(rows)//2:
            l2,r2,both=direct(ps,p,a,b)
            assert l2==left and r2==right and both=={y}
            checked+=1
        assert (len(left),len(right))==(int(row['nl']),int(row['nr']))
        assert (y==x)==bool(int(row['correct']))
        assert (mode(left+right)==x)==bool(int(row['pooled']))
        weights={u:(2*left[u]+1)*(2*right[u]+1) for u in left.keys()|right.keys()}
        product=mode(weights)
        ratio=mode({u:t/(totals[u]-local[p][u])for u,t in weights.items()})
        results.append(dict(work=h,p=p,j=j+1,seen=int(row['seen']),reference=int(y==x),
                     pooled=int(row['pooled']),product=int(product==x),adjusted=int(ratio==x)))
    return results,checked


def summarize(rows,work_ids):
    rng=np.random.default_rng(95026)
    for g in ['BH','BB','AB',B]:
        ids=sorted(h for h in work_ids if h.startswith(g))
        for unseen in [0,1]:
            count={h:Counter() for h in ids}
            for r in rows:
                if r['work']in count and not (unseen and r['seen']):
                    c=count[r['work']]
                    c['n']+=1
                    for key in ['reference','pooled','product','adjusted']:
                        c[key]+=r[key]
            m=np.array([[c[k]for k in ('n','reference','pooled','product','adjusted')]for c in count.values()])
            data=m.sum(axis=0)
            est=np.concatenate([m[rng.integers(len(m),size=(250,len(m)))].sum(axis=1) for _ in range(80)])
            for z,rival in enumerate(['pooled','product','adjusted'],2):
                diff=m[:,1]-m[:,z]
                scores=est[est[:,0]>0].astype(float)
                gain=(scores[:,1]-scores[:,z])/scores[:,0]
                a,b=np.percentile(gain,[2.5,97.5])
                win=int((diff>0).sum());loss=int((diff<0).sum());n=win+loss
                p=sum(math.comb(n,k)for k in range(win,n+1))/2**n
                yield dict(group=g,unseen=unseen,rival=rival,works=len(m),n=data[0],reference=data[1],
                         other=data[z],win=win,loss=loss,tie=len(m)-n,upper_tail=round(p,12),
                         lo=round(a,7) if len(m)>1 else '',hi=round(b,7) if len(m)>1 else '')


def main(raw,out):
    groups=defaultdict(list)
    for row in csv.DictReader((out/'missing-locations.csv').open()):groups[row['work']].append(row)
    full=allowed(raw)
    result=[];audited=0
    for h,f,l,ps in primary(raw):
        if h not in groups:continue
        rows,t=again(h,chapters(ps)if h==B else ps,groups[h])
        result.extend(rows);audited+=t
    assert len(result)==sum(map(len,groups.values())) and audited==len(groups)
    print(len(result),'decisions',audited,'whole-work checks')
    write(out/'missing-rivals.csv',result)
    write(out/'missing-interval.csv',list(summarize(result,full)))


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

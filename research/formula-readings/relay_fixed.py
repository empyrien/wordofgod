"""Exactly preserve the word counts. Also test the opportunity offered by fixed markers.
python3 -B relay_fixed.py RAW OUT Ara|Per
"""
from relay import sys,Path,read,write,corpus,setup,m,np,defaultdict,paths,N
import relay_swaps as swaps
from collections import Counter
from functools import cache
from bisect import bisect_right
import random


def exact_step(doc,val,p,w):
    code=val(w);sg=m.sig[w]
    for q in range(p+1,len(doc)):
        for j,u in enumerate(doc[q][:-1]):
            if val(u)==code and m.sig[u]!=sg:return q,j+1


def opportunities(doc):
    space=defaultdict(list);same=defaultdict(list)
    for j,z in enumerate(doc):
        for w in z[:-1]:
            space[m.val[w]].append((j,m.sig[w]))
            same[w].append(j)
    @cache
    def nextp(w,j,equal):
        if equal:
            y=same[w];k=bisect_right(y,j)
            return y[k]if k<len(y)else -1
        y=space[m.val[w]]
        k=bisect_right(y,(j,m.V+1))
        while k<len(y)and y[k][1]==m.sig[w]:k+=1
        return y[k][0]if k<len(y)else -1
    for equal in (False,True):
        available=Counter();total=0
        for x in doc:
            for i in range(len(x)-N+1):
                total+=1
                p=0;k=1
                for w in x[i:i+N-1]:
                    p=nextp(w,p,equal)
                    if p<0:break
                    k+=1
                available[k]+=1
        yield dict(type='same'if equal else 'abjad',targets=total,
              **{f'length{k}':sum(n for t,n in available.items()if t>=k)for k in (2,3,5,8,10,14,18)},
              best=max(available,default=0))


def report(raw,out,lang):
    datasets=corpus(raw,out,lang)
    setup(datasets)
    ref=read(out/('relay-'+lang+'-comparisons.csv'))
    bar=max(float(r['score'])for r in ref[3:]);limit=float(ref[1]['tri'])
    same=int(ref[1]['length18'])>0
    by=defaultdict(list);at={};start=0
    for h,p,ws in datasets['test']:
        at.setdefault(h,start)
        by[h].append(m.TOK[start:start+len(ws)].tolist());start+=len(ws)
    assert start==len(m.TOK)
    ordered=sorted(by,key=lambda h:(-sum(map(len,by[h])),h))
    rows=[];trials=[]
    swaps.step=exact_step
    val=lambda w:m.val[w]
    for k,h in enumerate(ordered):
        doc=by[h]
        group='main'if k<20 else 'extra'
        info=dict(language=lang,work=h,rank=k+1,group=group,
                  words=sum(map(len,doc)),paragraphs=len(doc))
        for result in opportunities(doc):rows.append(dict(**info,**result))
        rng=random.Random(f'271108/{k}')
        opts=[(j,i)for j,w in enumerate(doc)for i in range(len(w)-N+1)]
        if opts:
            p,i=rng.choice(opts)
            target=doc[p][i:i+N]
        for b in (8,4,2,1):
            r=dict(**info,block=b)
            if opts:
                r.update(paragraph_index=p+1,first=i+1,
                         mean_train=round(float(np.mean(m.C[target])),5),
                         mean_value=round(float(np.mean(m.val[target])),5))
                msg=swaps.disorder(target,b)
                tmp,path=swaps.plant(doc,val,msg,rng)
            else:tmp,path=None,'no_phrase'
            if tmp is None:
                r.update(status=path);trials.append(r);continue
            updated=m.TOK.copy()
            updated[at[h]:at[h]+info['words']]=np.concatenate(tmp)
            j=at[h]+np.r_[0,np.cumsum(list(map(len,tmp)))]
            actual=np.array([j[u]+v for u,v in path])
            links=m.links(updated,m.val)
            assert np.array_equal(links[actual[:-1]],actual[1:])
            assert np.array_equal(updated[actual],msg)
            result,win=paths(updated,links)
            tail=np.array_equal(win[10:],actual[10:])
            exact=np.array_equal(win,actual)
            r.update(status='placed',positions=int(exact),tail=int(tail),score=result['score'],tri=result['tri'],
                    passes=int(tail and same and result['score']>bar and result['tri']>limit))
            trials.append(r)
        if k%30==0:print(lang,k+1,flush=True)
    write(out/('relay-'+lang+'-opportunities.csv'),rows)
    write(out/('relay-'+lang+'-swaps.csv'),trials)
    for kind in ('same','abjad'):
        part=[r for r in rows if r['type']==kind]
        print(kind,[(n,sum(r[n]for r in part))for n in ('targets','length5','length10','length14','length18')])
    for stage in ('main','extra'):
        z=[r for r in trials if r['group']==stage and r['block']==8]
        print(stage,len(z),Counter(r['status']for r in z))


if __name__=='__main__':report(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])

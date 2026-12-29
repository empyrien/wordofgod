"""Why did archival order score above an unrestricted shuffle?
python3 -B insertion_order.py RAW /tmp/insert-eval OUT
"""
from insertion_archive import (retrieve,Path,sys,read,write,np,Eval,inputs,
                               positions,pools,draws)
from itertools import product
from collections import Counter


def orientation(d):
    def subsets(x):
        a=np.array([0.])
        for v in x:a=np.r_[a,a+v]
        return a
    l=len(d)//2
    head=subsets(d[:l]);tail=np.sort(subsets(d[l:]))
    # Loss in the observed sum after choosing the subset of volumes to reverse.
    high=int(np.searchsorted(tail,1e-9-head,side='right').sum())
    if len(d)<10:
        assert high==sum(np.dot(d,p)<=1.e-9 for p in product(range(2),repeat=len(d)))
    return high,2**len(d)


def matrices(ev,bank):
    n=len(bank)
    indices=lambda j:[[ev.lookup[w]for w in r[j]]for r in bank]
    x=indices(1);d=indices(2);empty=np.empty((0,n),dtype=int)
    pairs=list(product(range(n),repeat=2))
    _,single=ev.send(x,d,pairs,empty,empty)
    s=single.T.reshape(2,n,n)
    return np.stack([s[0],s[1],s[0]-s[1]])


def test(ev,bank,arm,expected,affected):
    x=matrices(ev,bank)
    n=len(bank)
    names=('longer_text_only','companion','difference')
    z=[t[0]for t in bank]
    mark=np.array([r['short']+'-'+r['long']in affected for r in z])
    v=np.array([r['volume']for r in z])
    c=np.array([int(r['entry'])for r in z])
    i=np.flatnonzero(v[:-1]==v[1:]);j=i+1
    assert np.all(c[j]>c[i])
    real=x[:,i,j].sum(axis=1);rev=x[:,j,i].sum(axis=1)
    assert np.allclose(real,[float(expected[h])for h in ('score','other','contrast')])
    rows=[];gaps=[];steps=[]
    rng=np.random.default_rng(27201 if arm=='short'else 27202)
    keys=[(r['opening'],r['closing'],r['bin'])for r in z]
    specs=[('class',keys),('volume_class',list(zip(v,keys))),('volume',v)]
    for name,labels in specs:
        groups=pools(labels);move=sum(len(g)for g in groups if len(g)>1)
        arr=[]
        for b in range(0,9999,500):
            samples,_=draws(groups,n,rng,min(500,9999-b))
            arr.append(x[:,samples[:,i],samples[:,j]].sum(axis=2))
        scores=np.hstack(arr)
        for k in range(3):
            high=int((scores[k]>=real[k]-1e-9).sum())
            rows.append(dict(arm=arm,condition=name,stream=names[k],sites=n,movable=move,joins=len(i),
                  observed=round(real[k],7),mean=round(scores[k].mean(),7),sd=round(scores[k].std(),7),
                  at_least=high,cases=9999,p=(high+1)/10000))
    d=np.array([(x[:,i[v[i]==vol],j[v[i]==vol]]-x[:,j[v[i]==vol],i[v[i]==vol]]).sum(axis=1)
                 for vol in sorted(set(v))])
    assert np.allclose(d.sum(axis=0),real-rev)
    for k in range(3):
        high,total=orientation(d[:,k])
        rows.append(dict(arm=arm,condition='reverse',stream=names[k],sites=n,movable=n,joins=len(i),
               observed=round(real[k],7),mean=round((real[k]+rev[k])/2,7),sd=round(np.linalg.norm(d[:,k])/2,7),
               at_least=high,cases=total,p=round(high/total,9),reverse=round(rev[k],7),
               forward_wins=int((d[:,k]>1.e-9).sum())))
    for a,b in zip(i,j):
        gaps.append(dict(arm=arm,volume=v[a],entry=c[a],next_entry=c[b],distance=c[b]-c[a],
                         touched=int(mark[a]or mark[b]),x=round(x[0,a,b],8),d=round(x[1,a,b],8)))
    for distance in range(1,11):
        a=np.flatnonzero(v[:-distance]==v[distance:]);b=a+distance
        l,r=np.where((v[:,None]==v[None,:])&(c[None,:]-c[:,None]==distance))
        for key,u,w in [('retained',a,b),('catalogue',l,r)]:
            if not len(u):continue
            steps.append(dict(arm=arm,unit=key,lag=distance,n=len(u),
                      x=round(x[0,u,w].mean(),8),x_back=round(x[0,w,u].mean(),8),
                      d=round(x[1,u,w].mean(),8),d_back=round(x[1,w,u].mean(),8)))
    print(arm,'exact neighbors',sum(int(r['distance']==1)for r in gaps),'median',np.median(c[j]-c[i]),
          'flagged',sum(r['touched']for r in gaps),flush=True)
    return rows,gaps,steps


def run(raw,prog,out):
    orientation(np.array([1.,0.,.25,-.25,-2,.4]))
    census,fit,_=inputs(raw,out)
    affected={r['id']for r in read(out/'apparatus-exposure.csv')
                 if r['test']=='insertion'and r['direct']=='1'}
    observed={r['arm']:r for r in read(out/'insertion-archive.csv')if r['test']=='primary'}
    banks={k:retrieve(raw,positions(census,k)[0])for k in ('short','long')}
    ev=Eval(prog,fit,[q for bank in banks.values()for _,x,d in bank for q in (x,d)])
    allparts=[[],[],[]]
    try:
        for arm,bank in banks.items():
            for whole,part in zip(allparts,test(ev,bank,arm,observed[arm],affected)):
                whole.extend(part)
    finally:ev.close()
    for file,part in zip(('order','gaps','step'),allparts):
        write(out/('insertion-'+file+'.csv'),part)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

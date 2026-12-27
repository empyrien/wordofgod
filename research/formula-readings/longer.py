"""Sensitivity of the all-cuts screen. python3 -B longer.py PRIVATE_FILE OUT"""
from pathlib import Path
import csv
from longrange import (block_shuffle,fit,run_p,window,B,LO,MID,SIDE,ALPHA,
                       np,random,json,sys)


def diagnostics(x,model,rng):
    n=len(x)
    _,topic,order,donors,_=model
    i,j=np.triu_indices(n,LO)
    mask=j-i<=MID
    rows=np.array([x]+[block_shuffle(x,rng)for _ in range(B)])
    s=order[rows[:,i[mask]],rows[:,j[mask]]].sum(1)
    rank=int((s>=s[0]-1e-9).sum())
    rows=np.array([x]+[window(rng.choice(donors),n,rng)for _ in range(B)])
    # A pair contributes to cuts after i and up to and including j.
    z=topic[rows[0,i],rows[:,j]]
    starts=np.r_[0,np.flatnonzero(np.diff(i))+1]
    add=np.add.reduceat(z,starts,axis=1)
    # Group by right endpoint without changing how the score is defined.
    ix=np.argsort(j,kind='stable')
    ends=np.r_[0,np.flatnonzero(np.diff(j[ix]))+1]
    drop=np.add.reduceat(z[:,ix],ends,axis=1)
    terms=np.zeros((B+1,n))
    terms[:,:n-LO]+=add
    terms[:,LO:]-=drop
    sums=terms.cumsum(1)[:,SIDE-1:n-SIDE]
    ranks=(sums>=sums[0]-1e-9).sum(0)
    mid=int(ranks[n//2-SIDE])
    return dict(order=rank,centre=mid,worst=int(max(ranks)),joint=max(rank,int(max(ranks))))


def save(p,records):
    with p.open('w',newline='')as f:
        z=csv.DictWriter(f,list(records[0]),lineterminator='\n')
        z.writeheader();z.writerows(records)


def run(path,out):
    model=fit(json.loads(path.read_text())['bank']['ar'],96)
    donors,bank=model[-2:]
    print('bank',len(donors),len(bank),flush=True)
    r=random.Random(98132)
    cases=[tuple(window(p,96,r)for p in r.sample(bank,2))for rep in range(200)]
    results=[];summary=[]
    for n in [32,64,96]:
        for rep,(a,b)in enumerate(cases,1):
            x=a[:n]
            y=x.copy();r.shuffle(y)
            test=dict(prose=x,words=y,blocks=block_shuffle(x,r),splice=x[:n//2]+b[n//2:n])
            for kind,msg in test.items():
                state=r.getstate()
                d=diagnostics(msg,model,r)
                if rep==1:
                    check=random.Random();check.setstate(state)
                    ref=run_p(msg,model,check)
                    assert ref==d['joint']/(B+1) and check.getstate()==r.getstate()
                results.append(dict(n=n,rep=rep,kind=kind,known=sum(k>=0 for k in msg),**d))
        for kind in test:
            rows=[item for item in results if item['kind']==kind and item['n']==n]
            row=dict(n=n,kind=kind,bank=len(bank),rivals=len(donors),draws=len(rows),
                     **{key:sum(t[key]<=ALPHA*(B+1)for t in rows)for key in d})
            summary.append(row);print(row,flush=True)
        save(out/'sura-longer-trials.csv',results)
        save(out/'sura-longer.csv',summary)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

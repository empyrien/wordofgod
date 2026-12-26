"""Read only qualifying endings, then run paired intact/scrambled checks.
Usage: python3 -B close.py RAW OUT
"""
from reserved import *
from collections import Counter
from math import prod


def check_open(T,V,m,out):
    original=list(csv.DictReader((out/'reserved-open.csv').open()))
    assert len(original)==len(V)
    meta=json.loads((out/'reserved-design.json').read_text())
    assert prepare(T)[2]==meta['digest']
    # Replace all reserved followers. A fresh screen must give exactly
    # the same choice of marker and all the same opening results.
    idx=np.concatenate([a[N:]+1 for _,_,a in V])
    token=T.tok[idx].copy()
    try:
        T.tok[idx]=(token+1)%len(T.words)
        v1,_,new=prepare(T)
        assert new==meta['digest']
        # Fit the score independently after substitution, then compare.
        other=Model(T,T.fold!=2)
        r,_=opening(other,T,v1)
        for old,again in zip(original,r):
            assert old=={k:str(t)for k,t in again.items()}
    finally:T.tok[idx]=token
    winners=[(i,t)for i,t in enumerate(original)if float(t['adj'])<=.05 and int(t['distinct'])>=12]
    blocked=(any(float(t['adj_rev'])<=.05 for t in original) or
              sum(float(t['rev'])<=.05 for t in original)>.1*len(original))
    z=[]
    for i,t in winners:
        c,h,a=V[i]
        avail,p,d=extension(m,T.tok[a[N-1:]+1],T.tok[a[N:]])
        z.append(dict(work=h,admissible=avail,p=p,adjusted=min(1,p*len(winners)),free=d))
    return dict(replaced=len(idx),openings_unchanged=len(r),reverse_blocked=blocked,
                eligible=len(winners),extensions=z)


def simulation(T,m,V):
    rng=np.random.default_rng(92714)
    donor=np.flatnonzero((T.fold[L-1:]==2)&(T.para[L-1:]==T.para[:1-L]))
    for cell in ('BH_word','BH_value','BB_word','BB_value'):
        tests=[v for v in V if v[0]==cell]
        if not tests:continue
        totals=Counter()
        trials=[]
        order=[]
        while len(order)<100:order+=rng.permutation(len(tests)).tolist()
        for slot in order[:100]:
            _,h,a=tests[slot]
            q=rng.choice(donor)
            while T.fam[q]==T.fam[a[0]]:q=rng.choice(donor)
            k=T.tok[q:q+L].copy()
            assert T.para[q]==T.para[q+L-1]
            # This replacement is position invariant by construction.
            # No predictor or marker is recomputed on follower content.
            for tag,y in [('intact',k),('scrambled',rng.permutation(k))]:
                trial=Counter()
                r,u=screen(m,y[:N],T.tok[a[:N]],rng,DRAWS)
                f,g=pval(r)
                eligible=u>=12
                p0=bool(eligible and f<=.05)
                p1=bool(eligible and f*len(V)<=.05)
                assert not (p1 and g*len(V)<=.05)
                size,p,d=extension(m,y[N-1:],T.tok[a[N:]])
                trial.update({tag+'_'+key:int(b)for key,b in [
                    ('trial',True),('local',p0),('corrected',p1),('held',p<=.05),
                    ('both_local',p0 and p<=.05),('both',p1 and p<=.05),('both_free',p1 and d<=.05),
                    ('few_orders',size<20),('repeats',not eligible)]})
                totals.update(trial)
                trials.append(dict(cell=cell,destination=h,arm=tag,distinct=u,nominal=float(f),
                    adjusted=min(1,float(f)*len(V)),continuation=p,possible=size,free=d,
                    passed=int(p1 and p<=.05)))
        yield dict(cell=cell,works=len(tests),**totals),trials


def main(raw,out):
    T=s.load(primary(raw),value)
    V,_,_=prepare(T)
    m=Model(T,T.fold!=2)
    checks=check_open(T,V,m,out)
    print(checks,flush=True)
    (out/'reserved-check.json').write_text(json.dumps(checks,indent=2,sort_keys=True)+'\n')
    agg=[];details=[]
    for summary,rows in simulation(T,m,V):
        agg.append(summary)
        details.extend(rows)
        print(summary,flush=True)
    write(out,'reserved-controls',agg)
    write(out,'reserved-trials',details)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

"""Replay bound.run with a permanent case record and location checks.
python3 -B bound_score.py RAW OUT
Requires the 253-family selection from bound_count.py. Do not score
the natural passages unless BOTH recovery and specificity pass.
"""
from bound_count import library, b, primary, write, sys, Path, Counter
import random
import numpy as np


def select(fr):
    best={}
    for book,ids in zip(library(),b.VOL):
        for w in ids:
            f,l,h=b.R[w]
            key=[x for x in ids if b.R[x][1]==l and b.R[x][0]!=f]
            if not key or l not in ('ar','fa'):continue
            n=len(b.readout(h,key,fr))
            if n>=b.W:
                t=(n,w,key)
                if f not in best or t>best[f][0]:best[f]=(t,book)
    return sorted(best.values(),reverse=True)[:b.MAXH]


def examples(H,fr,py):
    cases=[]
    for (n,w,key),book in py.sample(H,b.PLANTS):
        f,l,h=b.R[w]
        at,m=b.readout(h,key,fr),min(n,b.PLEN)
        d,u,pno,p=py.choice([(b.R[x][0],x,t,p) for x in b.R for t,p in enumerate(b.R[x][2],1)
            if len(p)>=m and b.R[x][1]==l and b.R[x][0]!=f and x not in key])
        i,j=py.randrange(len(p)-m+1),py.randrange(n-m+1)
        for tag,ws in [('prose',p[i:i+m]),('jumble',py.sample(p[i:i+m],m))]:
            g=[list(q) for q in h]
            for (a,z),x in zip(at[j:j+m],ws):g[a][z]=x
            cases.append((tag,w,g,key,{f,d},at[j:j+m],book,u,pno,i+1))
    return cases


def retained(placed,observed):
    # A qualifying location has all 20 positions in the block of planted
    # sites. Loss of a word inside is reported as a skipped site. Also
    # require a 20-position unbroken run to claim literal recovery.
    m={pair:k for k,pair in enumerate(placed)}
    span=best=0
    for i,x in enumerate(observed):
        if x not in m:span=0
        else:
            span=span+1 if i>0 and observed[i-1] in m and m[observed[i-1]]+1==m[x] else 1
        best=max(best,span)
    return sum(x in m for x in observed),best


def assess(cases,fr,cut,rng,py):
    assert b.ALPHA/cut>=200
    assert 21/(b.PERMS+1)>cut
    positions=[b.readout(h,key,fr) for _,_,h,key,*rest in cases]
    S=[[h[i][j] for i,j in positions[k]] for k,(_,_,h,*rest) in enumerate(cases)]
    hit=b.copied(S)
    rows=[]
    for k,(tag,w,h,key,ex,at,book,u,pno,first) in enumerate(cases):
        v=S[k]
        kept,longest=retained(at,positions[k])
        obs=dict(kind=tag,work=w,volume=book,language=b.R[w][1],donor=u,
            paragraph_index=pno,first=first,introduced=len(at),present=kept,
            longest_run=longest,readout=len(v),pass_words=0,pass_volumes=0,exact=0)
        rows.append(obs)
        if len(v)<b.W:continue
        M=b.lift(v,ex,hit,k)
        p,z=b.jumble(M,rng,b.PERMS)
        acc=np.pad(np.diag(M,k=1),(1,0)).cumsum()
        scores=acc[b.W-1:]-acc[:1-b.W]
        start=int(scores.argmax())
        n,run=retained(at,positions[k][start:start+b.W])
        obs.update(pass_words=int(p<=cut),z=round(float(z),7),best_at=start+1,
            best_matches=n,exact=int(run==b.W),estimate=round(float(p),8))
        if p<=cut:
            obs['pass_volumes']=int(b.volume_ok(w,h,key,fr,ex,z,rng,py))
        if (k+1)%10==0:print(k+1,Counter(r['kind'] for r in rows if r['pass_volumes']),flush=True)
    return rows


def main(raw,out):
    b.selftest()
    b.load(lambda:primary(raw),library())
    rng,py=np.random.default_rng(b.SEED),random.Random(b.SEED)
    print('Loaded',len(b.R),flush=True)
    for fr,required in zip(b.FRAMES,(32,253)):
        H=select(fr)
        print('Hosts',fr,len(H),flush=True)
        assert len(H)==required
        if len(H)>=b.MINFAM:break
    assert len(H)>=b.MINFAM
    cut=b.ALPHA/len(H)
    cases=examples(H,fr,py)
    rows=assess(cases,fr,cut,rng,py)
    write(out/'bound-check.csv',rows)
    got=Counter(r['kind'] for r in rows if r['pass_volumes'])
    usable=sum(r['pass_volumes'] and r['exact'] and r['kind']=='prose' for r in rows)
    print(got,'exact and significant prose',usable,flush=True)
    if got['prose']<b.NEED or got['jumble']>b.LEAK or usable<b.NEED:
        print('UNFIT')
        return
    natural=[('real',w,b.R[w][2],key,{b.R[w][0]},[],book,'','','') for (_,w,key),book in H]
    rows=assess(natural,fr,cut,rng,py)
    write(out/'bound-cases.csv',rows)
    print('Qualified',sum(r['pass_volumes'] for r in rows))


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

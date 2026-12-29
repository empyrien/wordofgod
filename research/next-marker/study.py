"""Audit Claude Code's selector. Usage: study.py RAW OUT [index|exact]
Use a fresh Python process per run. No names or lines in the public files.
"""
from pathlib import Path
import sys,json
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
import selector as s

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'nineteen-rivers'))
from test_roles import primary
from equals import value


def packed(T,f,x,y):
    v=len(T.words)
    return (f.astype(np.int64)*v+x)*v+y


def add_exact(T):
    assert (int(T.fam.max())+1)*len(T.words)**2<2**63-1
    p=np.nonzero(T.same)[0]
    code=packed(T,T.fam[p],T.tok[p],T.tok[p+1])
    code.sort()
    T.ordered=code


def precise(T,M,x,y,f,gap,lim=0):
    """27-bit occupancy is an upper bound on the truncated count.
    Resolve every possible false suppression against the exact table.
    """
    ok=(np.asarray(gap)>=s.GAP)&(T.seen[s.key(f,x,y)]<=lim)
    take=np.flatnonzero((np.asarray(gap)>=s.GAP)&~ok)
    if len(take):
        q=packed(T,f[take],x[take],y[take])
        i=np.searchsorted(T.ordered,q)
        ok[take]=T.ordered[np.minimum(i+lim,len(T.ordered)-1)]!=q
        if lim:ok[take[i+lim>=len(T.ordered)]]=True
    return M[T.rid[x],T.rid[y]].astype(int)*ok,ok


def study(raw,out,mode='index'):
    assert mode in ('index','exact')
    out.mkdir(exist_ok=True,parents=True)
    jobs=[];policy=[];stats={};tau=[];plants=[]
    init,simulate,learning,grade,hide=s.load,s.run,s.learn,s.score,s.plant
    if mode=='exact':s.credit=precise
    def load(doc,abj):
        T=init(doc,abj)
        stats.update(tokens=len(T.tok),works=len(T.names),words=len(T.words),
                     families=int(T.fam.max())+1,empty=T.words.count(''))
        for name,i in s.AUTH.items():
            stats[name]=[int(((T.auth==i)&(T.fold==k)).sum()) for k in range(3)]
        if mode=='exact':add_exact(T)
        return T
    def plant(T,share,rng):
        a,h=hide(T,share,rng)
        plants.append(dict(share=share,hosts=len(h),words=len(a[0])))
        return a,h
    def learn(*a):
        c,q=learning(*a)
        policy.append([c.tolist(),q.tolist()])
        return c,q
    def score(T,G,N,y,pol,t):
        if y is N.y:tau.append(float(t))
        return grade(T,G,N,y,pol,t)
    def run(T,G,auth,vals,patch,f,rng):
        ix=len(jobs)%14
        tag=list(s.AUTH)[auth] if ix<6 else 'NULL'+str((ix-6)//2) if ix<12 else ('PLANT100','PLANT40')[ix-12]
        prior=len(tau)
        a=simulate(T,G,auth,vals,patch,f,rng)
        exact_lines=set();n=0
        if not tag.startswith(('NULL','PLANT')):
            for p in a.at:
                assert np.all(T.work[p]==T.work[p[0]])
                # p points to the word immediately following each trigger.
                x=p[:-1];y=p[1:]
                if np.all(s.credit(T,G.S,T.tok[x],T.tok[y],T.fam[x],y-x)[1]):
                    n+=1
                    exact_lines.add(int(T.fam[p[0]]))
        r=dict(fold=f,author=tag,values=tuple(map(int,vals)),links=int(a.links),
               p=float(a.p),z=float(a.z),hits=int(a.hits),null=float(a.null),
               stretches=len(a.at),complete=n,complete_families=len(exact_lines))
        if len(tau)>prior:
            r.update(threshold=tau[-1],baseline=policy[-1][0][0],policy=policy[-1][1])
        jobs.append(r)
        return a
    s.load=load;s.plant=plant;s.run=run;s.learn=learn;s.score=score
    log=StringIO()
    with redirect_stdout(log):s.main(primary(raw),value)
    assert len(jobs)==42
    text=log.getvalue().split('stretches BH+BB')[0]
    # Original program prints candidate lines only after an internal threshold.
    # Keep the counters and discard all lexical output until every gate passes.
    (out/(mode+'.json')).write_text(json.dumps(dict(stats=stats,plants=plants,jobs=jobs),
                                    indent=2,sort_keys=True)+'\n')
    print(text.strip())


if __name__=='__main__':study(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])

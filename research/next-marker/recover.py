"""Re-run exactly, instrumenting only the injected examples.
python3 -B recover.py RAW OUT
"""
from study import s,primary,value,json,Path,sys,np,precise,add_exact,redirect_stdout,StringIO
from itertools import groupby
from collections import Counter
import csv


def test_member():
    # All seven small words and three families, including many false positives
    # forced deliberately by replacing every occupancy bucket with 2.
    T=s.NS(words=list('abcdefg'),tok=np.array([1,2,1,2,4,1,2,3]),
        fam=np.array([0,0,0,0,0,1,1,2]),same=np.array([True,True,True,True,False,True,False,False]))
    add_exact(T)
    T.seen=np.broadcast_to(np.int8(2),1<<s.BITS);T.rid=np.arange(7)
    f,x,y=np.indices((3,7,7)).reshape(3,-1)
    for lim in [0,1]:
        comp=np.array([sum(T.same & (T.fam==i)&(T.tok==j)&(np.roll(T.tok,-1)==k))<=lim
                      for i,j,k in zip(f,x,y)])
        ok=precise(T,np.ones((7,7)),x,y,f,19,lim)[1]
        assert np.array_equal(comp,ok)
    print('294 exact membership queries passed')


def diagnose(T,G,patch,f,prev):
    N=s.nodes(T,s.GROUNDED,(T.auth==0)&(T.fold==f),patch)
    freq,final=(np.bincount(t,minlength=len(T.words)) for t in (T.tok,T.tok[~T.same]))
    needs=(freq>=200)&(4*final<freq*(~T.same).mean())
    state=np.where(needs,1,np.where([w[:2]==s.AL for w in T.words],2,3))
    donor=np.flatnonzero((T.auth==2)&(T.fold==f)&~np.isin(T.abj[T.tok],s.GROUNDED))
    pos,w=patch
    here=T.fold[pos]==f
    pos,w=pos[here],w[here]
    donor=donor[:len(w)]
    assert np.array_equal(T.tok[donor],w)
    addresses=np.searchsorted(N.p,pos-1)
    assert np.array_equal(N.p[addresses]+1,pos)
    assert np.array_equal(N.y[addresses],w)
    decisions={'true':state[N.y],'learned':np.array(prev['policy'])[G.cls[T.rid[N.y]]],
               'baseline':np.full(N.n,prev['baseline'])}
    nxt={k:N.succ[np.arange(N.n),x] for k,x in decisions.items()}
    starts={N.wk[i]:i for i in N.first}
    for wk,g in groupby(range(len(pos)),key=lambda n:T.work[pos[n]]):
        sub=list(g);u=addresses[sub];t=donor[sub]
        n=len(u)
        r=dict(fold=f,length=n,offset=u[0]-starts[wk],links=n-1,
               markers=int(N.wk.searchsorted(wk,'right')-N.wk.searchsorted(wk)),
               threshold=prev['threshold'])
        for k,ix in enumerate(s.GROUNDED):
            r['to'+str(ix)]=sum(decisions['true'][u[:-1]]==k)
        def walk(i,rule):
            path=[]
            while i>=0:
                path.append(i);i=nxt[rule][i]
            return path
        assert walk(u[0],'true')==list(u)
        for rule in decisions:
            good=nxt[rule][u[:-1]]==u[1:]
            prefix=next((i for i,ok in enumerate(good) if not ok),len(good))+1
            r[rule+'_correct']=int(good.sum())
            r[rule+'_first']=int(len(good)>0 and good[0])
            r[rule+'_prefix']=prefix
            steps=walk(starts[wk],rule)
            loc={a:i for i,a in enumerate(steps)}
            r[rule+'_reach']=sum(a in loc for a in u)
            r[rule+'_17_start']=int(prefix>=17)
            r[rule+'_17_any']=0
            r[rule+'_17_grid']=0
            for i in range(n-16):
                if u[i] in loc:
                    at=loc[u[i]]
                    if steps[at:at+17]==list(u[i:i+17]):
                        r[rule+'_17_any']+=1
                        r[rule+'_17_grid']+=int(at%8==0)
        a,b=N.y[u[:-1]],N.y[u[1:]]
        dist=np.diff(N.p[u])
        z,ok=precise(T,G.S,a,b,N.f[u[:-1]],dist)
        unseen=precise(T,G.S,a,b,N.f[u[:-1]],s.GAP)[1]
        full=G.S[T.rid[a],T.rid[b]].astype(int)
        donor_link=(np.diff(t)==1)&(T.para[t[:-1]]==T.para[t[1:]])
        r.update(far=sum(dist>=19),unseen=unseen.sum(),eligible=ok.sum(),
                 unbroken=donor_link.sum(),opportunities=max(0,n-16))
        for tag,shift in [('any_',1),('grid_',8)]:
            totals=Counter()
            for i in range(0,n-16,shift):
                half=lambda x:min(sum(x[i:i+8]),sum(x[i+8:i+16]))>=prev['threshold']
                for key,bit in [
                    ('lines',True),('donor',all(donor_link[i:i+16])),('gap',all(dist[i:i+16]>=19)),
                    ('unseen',all(unseen[i:i+16])),('eligible',all(ok[i:i+16])),
                    ('raw',half(full)),('filtered',half(z)),
                    ('complete',all(ok[i:i+16]) and half(z))]:
                    totals[key]+=int(bit)
            for key in ('lines','donor','gap','unseen','eligible','raw','filtered','complete'):
                r[tag+key]=totals[key]
        yield r


def run(raw,out):
    m=json.loads((out/'exact.json').read_text())
    init,simulate,learn,score=s.load,s.run,s.learn,s.score
    s.credit=precise
    count=[];last={};stats=[]
    def build(d,v):
        T=init(d,v)
        add_exact(T)
        return T
    def learning(*a):
        r=learn(*a);last['policy']=r[1].tolist();last['baseline']=int(r[0][0])
        return r
    def grade(t,g,n,y,pol,tau):
        if y is n.y:last['threshold']=float(tau)
        return score(t,g,n,y,pol,tau)
    def examine(T,G,auth,vals,patch,f,rng):
        prev=m['jobs'][len(count)]
        count.append(1)
        ans=simulate(T,G,auth,vals,patch,f,rng)
        for key in ('threshold','policy','baseline'):
            if key in prev:assert last[key]==prev[key],(prev['author'],key)
        assert (prev['fold'],prev['links'],prev['p'])==(f,ans.links,ans.p)
        if prev['author'].startswith('PLANT'):
            for z in diagnose(T,G,patch,f,prev):
                stats.append(dict(arm=prev['author'],**z))
        return ans
    s.load=build;s.run=examine;s.learn=learning;s.score=grade
    with redirect_stdout(StringIO()):s.main(primary(raw),value)
    assert len(count)==42
    with (out/'recovery.csv').open('w')as g:
        c=csv.DictWriter(g,fieldnames=stats[0].keys(),lineterminator='\n')
        c.writeheader();c.writerows(stats)
    for name in ('PLANT100','PLANT40'):
        rows=[r for r in stats if r['arm']==name]
        v={k:sum(int(r[k])for r in rows) for k in rows[0] if k not in ('arm','threshold','fold')}
        print(name,len(rows),sum(int(r['length']>=17)for r in rows),v)


if __name__=='__main__':
    test_member()
    if len(sys.argv)>1:run(*map(Path,sys.argv[1:]))

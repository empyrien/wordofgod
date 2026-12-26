"""Assign the same 28 historical weights to randomly permuted base letters.
c++ -O3 -std=c++17 numbering.cpp -o /tmp/numberings
python3 -B numbering.py RAW OUT /tmp/numberings
"""
from reserved import *
from equals import WEIGHTS,fold
import subprocess

A='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
TRIALS=1000
COLUMN={WEIGHTS[k]:i for i,k in enumerate(A)}


def vectors(text):
    vec=np.zeros((len(text),28),np.int32)
    for j,t in enumerate(text):
        for c in fold(t):vec[j,COLUMN[WEIGHTS[c]]]+=1
    return vec


def many(exe,t,same,vals):
    trials,v=vals.shape
    args=[np.array([len(t),v,trials,GAP,L]),t,same,vals]
    data=b''.join(a.astype(np.int32).tobytes()for a in args)
    out=subprocess.run([str(exe.resolve())],input=data,stdout=subprocess.PIPE,check=True)
    r=np.frombuffer(out.stdout,dtype=np.int32).reshape(trials,L)
    for i in (0,1,100,999):
        py=choose(t,same,vals[i],'value')
        assert np.all(r[i]==-1)if py is None else np.array_equal(py,r[i])
    return r


def measure(m,y,x):
    # Difference in log evidence is antisymmetric. Within one exchange class
    # its exact mean is zero. Across two, all pairs are equally probable.
    r=m.ev(np.repeat(y,N),np.tile(y,N)).reshape(N,N)
    u=r-r.T
    raw=np.diagonal(u,1).sum()
    group=defaultdict(list)
    k=[(j//BLOCK,b)for j,b in enumerate(x)]
    for j,code in enumerate(k):group[code].append(j)
    avg=0.
    for a,b in zip(k,k[1:]):
        if a!=b:avg+=u[np.ix_(group[a],group[b])].mean()
    return raw,raw-avg


def verify(m,T,a):
    # Exact small control group, with both same-bin pairs and different bins.
    y=T.tok[a[:N]+1]
    mark=np.arange(N)
    mark[0:3]=0;mark[4:8]=4;mark[15:]=15
    raw,z=measure(m,y,mark)
    order=[]
    for h,i,j,k in itertools.product(itertools.permutations(range(3)),
              itertools.permutations([4,5]),itertools.permutations([6,7]),itertools.permutations([15,16])):
        order.append(h+(3,)+i+j+tuple(range(8,15))+k)
    q=y[np.array(order)]
    d=(m.ev(q[:,:-1],q[:,1:])-m.ev(q[:,1:],q[:,:-1])).sum(1)
    assert np.isclose(raw,d[0]) and np.isclose(z,raw-d.mean())


def main(raw,out,exe):
    rng=np.random.default_rng(314169)
    T=s.load(primary(raw),value)
    m=Model(T,T.fold!=2)
    test=[(h,a)for cell,h,a in prepare(T)[0]if cell=='BH_value']
    assert len(test)==143
    allv=vectors(T.words)
    assigned=np.array([WEIGHTS[t]for t in A],dtype=np.int32)
    assert np.array_equal(allv@assigned,T.abj)
    tables=np.vstack([assigned,rng.permuted(np.broadcast_to(assigned,(TRIALS-1,28)),axis=1)])
    assert len(np.unique(tables,axis=0))==TRIALS
    live=np.zeros(TRIALS,dtype=np.int64)
    equal=live.copy()
    ord_score=np.zeros((TRIALS,2))
    for k,(h,a) in enumerate(test):
        if k<5:verify(m,T,a)
        lo,hi=np.searchsorted(T.work,[T.work[a[0]],T.work[a[0]]+1])
        ids,t=np.unique(T.tok[lo:hi],return_inverse=True)
        weights=tables@np.ascontiguousarray(allv[ids].T)
        r=many(exe,t,T.same[lo:hi],weights)
        assert np.array_equal(r[0]+lo,a)
        live+=r[:,0]>=0
        equal+=np.all(r[:,:N]==r[0,:N],axis=1)
        routes,reuse=np.unique(r[:,:N],axis=0,return_inverse=True)
        local=np.zeros((len(routes),2))
        for j,b in enumerate(routes):
            if b[0]>=0:
                p=b+lo
                local[j]=measure(m,T.tok[p+1],T.tok[p])
        ord_score+=local[reuse]
    stats=[]
    for j in range(TRIALS):
        stats.append(dict(table=j,fit=int(live[j]),unchanged=int(equal[j]),
                 directional=float(ord_score[j,0]),centered=float(ord_score[j,1])))
    write(out,'specific-tables',stats)
    desc=dict(works=len(test),assignments=TRIALS,raw_p=float(pval(ord_score[:,0])),
         centered_p=float(pval(ord_score[:,1])),mean_fit=float(live[1:].mean()),
         mean_unchanged=float(equal[1:].mean()),whole_panel_ties=int(np.sum(equal[1:]==len(test))),
         Python_matches=4*len(test))
    print(desc,flush=True)
    (out/'specific-table.json').write_text(json.dumps(desc,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

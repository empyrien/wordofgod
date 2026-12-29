"""Short uninterrupted distances within the registered INBA selection.
python3 -B local.py RAW OUT opening
python3 -B local.py RAW OUT check
"""
from audit import t,np,inputs,save,value,Path,json,sys,Counter
from itertools import permutations,product
from hashlib import sha256

L=17
N=49999
TOL=1.e-9


class Captured(Exception):pass


class Capture:
    def design(self,*a):pass
    def capture(self,lang,V,H,lm,held):
        if lang=='ar' and V==90:
            self.items=H,lm,held
            raise Captured()


def material(raw):
    names,books,train,_=inputs(raw,False)
    a=Capture()
    try:t.run(books,train,value,audit=a)
    except Captured:pass
    H,lm,held=a.items
    assert all(len(x)==len(y) for x,y in zip(H,books))
    groups=[]
    for name,book,row in zip(names,books,H):
        current=None
        for tablet,h in zip(book,row):
            if h is None:
                current=None
                continue
            if not h:continue
            word,i,j=h[0]
            g=[t.fold(x) for _,p in tablet[-1] for x in p if x]
            assert g[i-1] in t.PREP and g[i]==word
            if current is None or prev+i<t.GAP:
                current=[]
                groups.append(current)
            current.append((name,tablet[0],g[i-1],word,i))
            prev=j
    hist=Counter(map(len,groups))
    assert max(hist)==30 and sum(len(g)-1 for g in groups)==1276
    assert Counter(x[2] for g in groups for x in g)=={'في':1038,'من':1037}
    return lm,[g for g in groups if len(g)>=25],hist,[p for p in held if len(p)>=25]


def permute(m,rng=None):
    n=len(m)
    blocks=[np.flatnonzero(np.array(m)==z) for z in sorted(set(m))]
    if rng is not None:
        a=np.tile(np.arange(n),(N+1,1))
        for b in blocks:a[1:,b]=rng.permuted(a[1:,b],axis=1)
    else:
        choices=[list(permutations(b)) for b in blocks]
        count=np.prod(list(map(len,choices)))
        a=np.tile(np.arange(n),(count,1))
        for i,cb in enumerate(product(*choices)):
            for b,q in zip(blocks,cb):a[i,b]=q
    assert np.all(a[0]==np.arange(n))
    assert all(np.isin(a[:,b],b).all() for b in blocks)
    return a


def prefix(lm,m,w,rng,ntests):
    assert len(w)==len(m) and len(m)>=L
    mat=np.array([[lm(x,y) for y in w] for x in w])
    ids=np.unique(w,return_inverse=True)[1]
    p=permute(m,rng)
    x,y=p[:,:-1],p[:,1:]
    forward=mat[x,y]
    backward=mat[y,x]
    pairs=ids[x]*len(w)+ids[y]
    scores=[];other=[]
    unique=[]
    for i in range(len(w)-L+1):
        j=i+L-1
        f=forward[:,i:j].sum(1)
        b=backward[:,i:j].sum(1)
        distinct=1+np.count_nonzero(np.diff(np.sort(pairs[:,i:j],axis=1),axis=1),axis=1)
        eligible=distinct>=12
        scores.append(np.where(eligible,f-np.maximum(0,b),-np.inf))
        other.append(np.where(eligible,b-np.maximum(0,f),-np.inf))
        unique.append(int(distinct[0]))
    def test(columns):
        top=np.max(columns,axis=0)
        def tail(score):return np.mean(top>=score-TOL)
        return tail(top[0]),tail(columns[-1][0])
    p1,last=test(scores)
    p2,_=test(other)
    ok=bool(ntests*last<=.05 and ntests*p2>.05)
    return dict(maximum_p=p1,terminal_p=last,reverse_p=p2,go=ok,distinct=unique,
                best_start=1+int(np.argmax([a[0] for a in scores])) if max(unique)>=12 else None)


def extension(lm,m,w):
    assert len(m)==8 and len(w)==9
    p=permute(m)+1
    q=np.column_stack([np.zeros(len(p),dtype=int),p])
    mat=np.array([[lm(x,y) for y in w] for x in w])
    a,b=q[:,:-1],q[:,1:]
    z=mat[a,b].sum(1)-np.maximum(0,mat[b,a].sum(1))
    return dict(orders=len(p),p=np.mean(z>=z[0]-TOL))


def views(group):
    return [r[2] for r in group],[r[3] for r in group]


def opening(lm,groups,hist):
    rows=[]
    rng=np.random.default_rng(99451)
    for g in groups:
        m,w=views(g[:-8])
        r=prefix(lm,m,w,rng,len(groups))
        rows.append(dict(volume=g[0][0],size=len(g),**r))
    return dict(lengths=sorted(hist.items()),n=len(groups),draws=N,rows=rows,
                lock=sha256(repr([[(r[0],r[1],r[4]) for r in g] for g in groups]).encode()).hexdigest())


def controls(lm,groups,donors):
    entries=[]
    rng=np.random.default_rng(22421)
    if not donors or not groups:return []
    for n in range(100):
        p=donors[rng.integers(len(donors))]
        s=rng.integers(len(p)-25+1)
        d=p[s:s+25]
        i=n%len(groups)
        m,w=views(groups[i])
        seed=int(rng.integers(1<<40))
        trials=[]
        for words in (d,rng.permutation(d).tolist()):
            u=w[:-25]+words
            rng2=np.random.default_rng(seed)
            r=prefix(lm,m[:-8],u[:-8],rng2,len(groups))
            eight=extension(lm,m[-8:],u[-9:])
            trials.append(dict(**r,check=eight,passed=bool(r['go'] and eight['p']<=.05)))
        entries.append(dict(i=n+1,host=i+1,intact=trials[0],scrambled=trials[1]))
    return entries


def test(raw,out,mode):
    lm,groups,hist,donors=material(raw)
    r=opening(lm,groups,hist)
    lock=out/'local-open.json'
    if mode=='opening':
        save(lock,r)
        print(hist,len(groups),len(donors),sum(u['go'] for u in r['rows']))
        return
    assert mode=='check' and json.loads(lock.read_text())==json.loads(json.dumps(r))
    accepted=[i for i,u in enumerate(r['rows']) if u['go']]
    endings=[]
    for i in accepted:
        m,w=views(groups[i])
        z=extension(lm,m[-8:],w[-9:])
        endings.append(dict(host=i+1,**z,passed=bool(z['p']*len(accepted)<=.05)))
    c=controls(lm,groups,donors)
    save(out/'local-check.json',dict(donors=len(donors),extensions=endings,controls=c))
    print(len(endings),len(c),[(k,sum(r[k]['go'] for r in c),sum(r[k]['passed'] for r in c))
            for k in ('intact','scrambled')])


if __name__=='__main__':test(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])

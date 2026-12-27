"""An ink-free reader with a geometric prior and a marginal score for line order.
python3 -B ribbon.py RAW OUT pilot
"""
from material import *
from itertools import product

class Join:
    """Predict an unspaced Arabic character using at most its three predecessors.
    At an artificial line boundary divide out the fragment's probability alone.
    """
    def __init__(self,paras):
        self.ids={x:i for i,x in enumerate(LETTERS)}
        d=len(self.ids);self.d=d
        stream=[];index=np.zeros(0)
        # Use a sentinel that is never counted, to prevent cross-paragraph joins.
        for s in paras:stream.extend(self.ids[y] for y in norm(s));stream.append(d)
        x=np.array(stream,dtype=np.int64)
        self.length=len(x)-int((x==d).sum())
        accum=x
        self.logs=[None]
        for r,alpha in enumerate([1,48,24,12],1):
            if r>1:accum=accum[:-1]*d+x[r-1:]
            if r==1:valid=x!=d
            else:valid=valid[:-1]&(x[r-1:]!=d)
            tally=np.bincount(accum[valid],minlength=d**r).reshape(-1,d)
            prior=1/d if r==1 else np.tile(prob,(d,1))
            prob=(tally+alpha*prior)/(tally.sum(axis=1,keepdims=True)+alpha)
            assert np.allclose(prob.sum(axis=1),1)
            self.logs.append(np.log(prob.ravel()))
    def matrix(self,left,right):
        """Rows are preceding suffixes. Columns are following prefixes."""
        d=self.d
        h=np.array([[self.ids[t]for t in a[-3:]]for a in left])
        t=np.array([[self.ids[a]for a in b[:3]]for b in right])
        x=np.zeros((len(h),len(t)))
        for j in range(t.shape[1]):
            take=min(3-j,h.shape[1])
            # History from h plus first j letters of t.
            a=h[:,-take:]@(d**np.arange(take-1,-1,-1))
            b=t[:,:j+1]@(d**np.arange(j,-1,-1))
            joined=a[:,None]*d**(j+1)+b[None,:]
            x+=self.logs[take+j+1][joined]-self.logs[j+1][b][None,:]
        return np.exp(.75*np.clip(x,-6,6))

    def table(self,banks):
        def unique(data):
            keep={a:i for i,a in enumerate(sorted(set(data),key=lambda a:(len(a),a)))}
            sel=np.array([keep[z]for z in data])
            return list(keep),sel
        suffix,p=unique([x[-3:]for v in banks for x in v])
        prefix,q=unique([x[:3]for v in banks for x in v])
        block=np.empty((len(suffix),len(prefix)))
        for m,n in product(range(1,4),repeat=2):
            a=[i for i,x in enumerate(suffix)if len(x)==m]
            b=[i for i,x in enumerate(prefix)if len(x)==n]
            if a and b:block[np.ix_(a,b)]=self.matrix([suffix[i]for i in a],[prefix[i]for i in b])
        # All members of a bank have the same number of alternatives, including zero-mass padding.
        r=len(banks[0]);assert all(len(x)==r for x in banks)
        return block[p[:,None],q[None,:]].reshape(17,r,17,r).transpose(0,2,1,3).copy()

def propose(s,side,given=0):
    """Enumerate 15 starts around a center at 27 or 72 percent of the line."""
    center=[.27,.72,.5][side]*len(s)
    sd=.042*len(s)
    # Pooled pilot histogram with a pseudocount for each width.
    counts=[0,11,17,19,16,6,4,1,1,2]
    res=[]
    for n in ([given]if given else range(1,10)):
        mid=round(center-n/2)
        for x in range(mid-7,mid+8):
            ok=0<=x<=len(s)-n
            q=(1 if given else counts[n])*np.exp(-.5*((x+n/2-center)/sd)**2)
            res.append((x,x+n,s[x:x+n],q)if ok else (0,1,s[:1],0.))
    return res

def prep(model,lines,side,given=None):
    proposals=[propose(s,side,given[i]if given else 0)for i,s in enumerate(lines)]
    spans=[[(x,y)for x,y,z,q in a]for a in proposals]
    priors=np.array([[q for x,y,z,q in a]for a in proposals])
    priors/=priors.sum(1)[:,None]
    banks=[[z for x,y,z,q in a]for a in proposals]
    edges=model.table(banks)
    return spans,priors,edges

def evidence(priors,edges,order):
    """Log marginal likelihood ratio for every complete permutation.
    Grouping by ordered pair of rows lets controls share matrix multiplies.
    """
    active=priors[order[:,0]]
    score=np.zeros(len(order))
    for a,b in zip(order.T,order.T[1:]):
        u=a*17+b;idx=np.argsort(u,kind='stable');v=u[idx]
        result=np.empty_like(active)
        for g in np.split(idx,np.flatnonzero(v[1:]!=v[:-1])+1):
            i=g[0]
            result[g]=(active[g]@edges[a[i],b[i]])*priors[b[i]]
        s=result.sum(1)
        score+=np.log(s);active=result/s[:,None]
    return score

def choose(spans,priors,edges):
    """Posterior mode for each individual span; the goal is number of exact spans."""
    def picks(prob):return [s[int(np.argmax(w))]for w,s in zip(prob,spans)]
    f=np.empty_like(priors);f[0]=priors[0];s=0.
    for i in range(1,17):
        g=(f[i-1]@edges[i-1,i])*priors[i]
        s+=np.log(g.sum());f[i]=g/g.sum()
    rev=np.ones_like(priors)
    for i in range(15,-1,-1):
        g=edges[i,i+1]@(priors[i+1]*rev[i+1])
        rev[i]=g/g.sum()
    return picks(priors),picks(f*rev),s

def ranked(scores,phase,canvas,side,reader):
    for code,z in [('all',scores[:N+1]),('blocks',np.r_[scores[0],scores[N+1:]])]:
        assert len(z)==N+1
        yield dict(phase=phase,canvas=canvas,side=side,model=reader,control=code,
            observed=round(z[0],8),null_mean=round(np.mean(z[1:]),8),
            rank=1+int(np.count_nonzero(z[1:]>=z[0]-1.e-9)),of=N+1)

def tests():
    assert norm('إِلَى الْحَيَاة')=='اليالحياه'
    m=Join(['يقول الله ربك']*20+['قل هو الله احد'])
    assert m.length==20*11+11
    x=m.matrix(['ق','ل'],['و','ي'])
    assert x[0,0]>x[1,0]
    assert m.matrix(['قل'],['هو'])[0,0]>1
    rng=np.random.default_rng(2716)
    a=rng.random((17,3));a/=a.sum(1)[:,None]
    t=rng.random((17,17,3,3))
    ords=orders(77)[:12];v=evidence(a,t,ords)
    for j,r in enumerate(ords):
        u=a[r[0]]
        for k,l in zip(r,r[1:]):u=(u@t[k,l])*a[l]
        assert abs(np.log(u.sum())-v[j])<1.e-9
    assert np.max(np.abs(evidence(a,np.ones_like(t),ords)))<1.e-9
    print('join and permutation tests passed')

def run(raw,out,part,quick=False):
    tests();out.mkdir(exist_ok=True)
    pages,gold,checks=material(part)
    save(out/f'{part}-agreement.csv',checks)
    model=Join(ab(raw));print(model.length,'training characters',flush=True)
    positions=[];ranks=[];totals=defaultdict(list)
    for n,lines in pages.items():
        ords=orders(n)
        if quick:ords=ords[:4]
        for side,label in enumerate([*SIDES,'center']):
            for aid in ([False]if side==2 else [False,True]):
                lengths=None
                if aid:
                    lengths=[max(1,h[side][1]-h[side][0])for h in gold[n]]
                args=prep(model,lines,side,lengths)
                mode='length' if aid else 'plain'
                before,after,s=choose(*args)
                scores=evidence(*args[1:],ords)
                assert abs(scores[0]-s)<1e-9
                del args
                if side!=2:
                    for code,pred in [('geometry',before),('joins',after)]:
                        positions.append(report(n,part,mode+'-'+code,side,lines,gold[n],pred))
                    print(n,label,mode,*(r['exact']for r in positions[-2:]),
                          *(r['f1'] for r in positions[-2:]),flush=True)
                if not quick:
                    group=label if side==2 else 'both'
                    totals[mode,group].append(scores)
                    ranks.extend(ranked(scores,part,n,label,mode))
    save(out/f'{part}-positions.csv',positions)
    if not quick:
        for (mode,group),v in sorted(totals.items()):
            ranks.extend(ranked(np.sum(v,axis=0),part,'pooled',group,mode))
        save(out/f'{part}-order.csv',ranks)
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],len(sys.argv)>4 and sys.argv[4]=='quick')

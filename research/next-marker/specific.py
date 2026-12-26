"""Local offsets, score partitions and paired spelling controls.
python3 -B specific.py RAW OUT
"""
from conjunction import swaps
from reserved import *


def delta(m,t):
    return m.ev(t[:-1],t[1:]).sum()-m.ev(t[1:],t[:-1]).sum()


def flip(x,rng,twosided=False):
    z=np.asarray(x,dtype=float)
    count=0
    for n in [1000]*99+[999]:
        u=(((2*rng.integers(2,size=(n,len(z)),dtype=np.int8)-1)*z).sum(1))
        count+=int(((abs(u) if twosided else u)>=(abs(z.sum())if twosided else z.sum())-TOL).sum())
    return (1+count)/1e5


def pieces(m,y,p,mark):
    u=y[p]
    a,b=m.ev(np.repeat(y,len(y)),np.tile(y,len(y))).reshape(len(y),-1),None
    f=a[p[:,:-1],p[:,1:]]
    g=a[p[:,1:],p[:,:-1]]
    q=f-g*(g.sum(1)>0)[:,None]
    inside=mark[1:]==mark[:-1]
    z=np.column_stack([q.sum(1),q[:,inside].sum(1),q[:,~inside].sum(1),(g.sum(1)>0)])
    assert np.max(abs(z[:,0]-z[:,1]-z[:,2]))<1e-7
    return z


def true_prose(T,w):
    lo,hi=np.searchsorted(T.work,[w,w+1])
    p=np.flatnonzero(T.para[lo:hi-N+1]==T.para[lo+N-1:hi])
    return None if not len(p)else T.tok[lo+p[0]:lo+p[0]+N]


def breakdown(m,T,V,out):
    rng=np.random.default_rng(7259)
    panel=[];signals=defaultdict(list);sums=np.zeros((10000,4))
    for cell,h,a in V:
        if cell!='BH_value':continue
        p=a[:N]
        mark=T.tok[p]
        o=orders(mark,rng,9999)
        z=pieces(m,T.tok[p+1],o,mark)
        sums+=z
        diff=z[0]-z[1:].mean(0)
        prose=true_prose(T,T.work[p[0]])
        r=''
        if prose is not None:
            allq=np.r_[np.arange(N)[None,:],rng.permuted(np.broadcast_to(np.arange(N),(9999,N)),axis=1)]
            e=scores(m,prose,allq)[:,0]
            r=float(e[0]-e[1:].mean())
        panel.append(dict(work=h,number=int(T.abj[mark[0]]),same_links=int(np.sum(mark[:-1]==mark[1:])),
              excess=float(diff[0]),same=float(diff[1]),other=float(diff[2]),prose=r))
    p=[r for r in panel if r['prose']!='']
    total=lambda col:sum(r[col]for r in panel)
    result=dict(n=len(panel),total=total('excess'),one_spelling=total('same'),mixed=total('other'),
             same_links=total('same_links'),prose_works=len(p),
             gain_per_link=total('excess')/len(panel)/16,common_sample_per_link=sum(r['excess']for r in p)/len(p)/16,
             natural_per_link=sum(r['prose']for r in p)/len(p)/16,reverse_positive=int(sums[0,3]),
             top5=sum(sorted((r['excess']for r in panel),reverse=True)[:5]),
             six=sum(r['excess']for r in panel if r['number']==6),
             p_same=float(pval(sums[:,1])),p_mixed=float(pval(sums[:,2])))
    write(out,'specific-parts',panel)
    print(result,flush=True)
    return result


def contrast(T,out):
    rows=[];pairs=[];rng=np.random.default_rng(170)
    for f in [0,1]:
        model=Model(T,T.fold!=f)
        v,_,_=prepare(T,f)
        for cell,h,a in v:
            if not cell.startswith('BH_'):continue
            def lift(p):
                z,_=screen(model,T.tok[p[:N]+1],T.tok[p[:N]],rng,9999)
                return float(z[0,0]-z[1:,0].mean())
            g=lift(a)
            rows.append((f,cell,h,g))
            if cell=='BH_value':
                lo,hi=np.searchsorted(T.work,[T.work[a[0]],T.work[a[0]]+1])
                b=choose(T.tok[lo:hi],T.same[lo:hi],T.abj,'word')
                if b is None:continue
                same=np.array_equal(a[:N],(lo+b)[:N])
                q=g if same else lift(lo+b)
                pairs.append(dict(work=h,fold=f,same=int(same),number=g,word=q,difference=g-q))
    x=[r['difference']for r in pairs]
    summed=np.zeros(100000)
    n=sum(c=='BH_value' for _,c,_,_ in rows)
    for f in [0,1]:
        sub=sorted([(c,h,g)for k,c,h,g in rows if k==f])
        vals=np.array([g for c,h,g in sub]);k=sum(c=='BH_value'for c,h,g in sub)
        assert all(c=='BH_value' for c,h,g in sub[:k])
        weight=np.array([1/n]*k+[-1/(len(rows)-n)]*(len(sub)-k))
        summed[0]+=(vals*weight).sum()
        for j in range(1,100000,1000):
            end=min(100000,j+1000)
            stage=rng.permuted(np.broadcast_to(vals,(end-j,len(vals))),axis=1)
            summed[j:end]+=(stage*weight).sum(1)
    write(out,'specific-pairs',pairs)
    return dict(paired=len(pairs),identical=sum(q['same']for q in pairs),mean=float(np.mean(x)),
          p_paired=flip(x,rng,True),n_num=n,n_word=len(rows)-n,arm_diff=float(summed[0]),
          p_arms=float((np.abs(summed)>=abs(summed[0])-TOL).mean()))


def position(T,out):
    rng=np.random.default_rng(8251)
    details=[]
    for fold in [2,0,1]:
        model=Model(T,T.fold!=fold)
        v,_,_=prepare(T,fold)
        test=[(h,a)for cell,h,a in v if cell=='BH_value']
        for phase in ('open','eight'):
            totals=np.zeros((18,2000))
            count=0;raw=[]
            for h,p in test:
                a=p[:N]if phase=='open'else p[N-1:]
                if a[-1]+18>=len(T.work)or T.work[a[-1]+18]!=T.work[a[0]]:continue
                o=swaps(T.tok[a],6 if phase=='open'else 8,int(phase=='eight'),rng,1999)
                raw.append(delta(model,T.tok[a+1]))
                for j in range(18):
                    totals[j]+=scores(model,T.tok[a+j+1],o)[:,0]
                count+=1
            effects=totals[:,0]-totals[:,1:].mean(1)
            sign=flip(raw,rng)
            for k,t in enumerate(totals):
                details.append(dict(fold=fold,part=phase,n=count,omitted=len(test)-count,offset=k+1,
                    diff=round(float(effects[k]),7),rank=1+int((effects>effects[k]+TOL).sum()),
                    tail=float(pval(t)),raw_direction=float(sum(raw))if k==0 else '',
                    p_sign=sign if k==0 else ''))
    write(out,'specific-offsets',details)
    print([r for r in details if r['offset']==1],flush=True)


def main(raw,out):
    T=s.load(primary(raw),value)
    model=Model(T,T.fold!=2)
    data=breakdown(model,T,prepare(T)[0],out)
    data.update(contrast(T,out))
    print('arms',data['p_paired'],data['p_arms'],flush=True)
    (out/'specific-tests.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    position(T,out)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

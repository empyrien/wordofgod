"""Analyze the last eight, concentration of work effects and matched offsets.
python3 -B conjunction.py RAW OUT
"""
from replicate import *
from reserved import BLOCK


def unexamined(T,out):
    prior=list(csv.DictReader((out/'reserved-deviations.csv').open()))
    rows=[];pooled=defaultdict(list)
    for fold in (0,1):
        v,_,_=prepare(T,fold)
        test=[(h,a)for cell,h,a in v if cell=='BH_value']
        assert [h for h,a in test]==[r['work']for r in prior if r['panel']=='fold'+str(fold)]
        model=Model(T,T.fold!=fold)
        rng=np.random.default_rng(8810+fold)
        s1=np.zeros((D+1,2));s2=s1.copy();n=0
        for _,a in test:
            r,orders_n=draws8(model,T,a,rng)
            if T.abj[T.tok[a[0]]]==6:s1+=r;n+=1
            else:s2+=r
        for k,z,t in [('all',s1+s2,len(test)),('six',s1,n),('other',s2,len(test)-n)]:
            rows.append(summarize('fold%d_%s'%(fold,k),z,t))
            pooled[k].append((z,t))
    for k,ls in pooled.items():
        rows.append(summarize('combined_'+k,sum(x for x,t in ls),sum(t for x,t in ls)))
    write(out,'conjunction-eight',rows)
    print('Second extension',rows[-3],flush=True)


def swaps(m,block,offset,rng,d):
    # offset 1 fixes the context that precedes an eight-word extension.
    n=len(m)
    q=np.broadcast_to(np.arange(n,dtype=np.int16),(d+1,n)).copy()
    parts=defaultdict(list)
    for j in range(offset,n):parts[(j-offset)//block,m[j]].append(j)
    for ix in parts.values():
        if len(ix)>1:q[1:,ix]=rng.permuted(np.broadcast_to(np.array(ix),(d,len(ix))),axis=1)
    assert (m[q]==m).all() and (not offset or (q[:,0]==0).all())
    return q


def stats(z,k):
    n=len(z)
    obs=z[0]
    avg=z[1:].mean()
    sd=z[1:].std()
    return dict(works=k,observed=round(float(obs),7),null_mean=round(float(avg),7),
         deviation=round(float(obs-avg),7),sd=round(float(sd),7),p=round(float(pval(z)),7))


def diagnose(T,out,d=9999):
    rng=np.random.default_rng(810047)
    comp=[];detail=[];agg=[]
    edges=np.r_[0,np.flatnonzero(np.diff(T.work))+1,len(T.work)]
    for fold in (2,0,1):
        model=Model(T,T.fold!=fold)
        v,_,_=prepare(T,fold)
        test=[(h,a)for cell,h,a in v if cell=='BH_value']
        for phase in ('open','eight'):
            count=Counter();total=defaultdict(lambda:np.zeros(d+1))
            data=[]
            for h,p in test:
                limits=slice(None,N) if phase=='open'else slice(N-1,None)
                a=p[limits];markers=T.tok[a];context=int(phase=='eight')
                work=T.work[p[0]]
                lo,hi=edges[work:work+2]
                b=choose(T.tok[lo:hi],T.same[lo:hi],T.abj,'word')
                equal=b is not None and np.array_equal(b[limits]+lo,a)
                pair=swaps(markers,6 if phase=='open'else 8,context,rng,d)
                local=swaps(markers,3,context,rng,d)
                def add(t,z):
                    count[t]+=1;total[t]+=z
                z=scores(model,T.tok[a+1],pair)[:,0]
                near=scores(model,T.tok[a+1],local)[:,0]
                add('base',z);add('local3',near)
                for shift in (-1,2):
                    j=a+shift
                    if j.min()<lo or j.max()>=hi or (T.para[j]!=T.para[a]).any():continue
                    ref=scores(model,T.tok[j],pair)[:,0]
                    lab=str(shift)
                    add('base_for_'+lab,z);add('offset_'+lab,ref);add('difference_'+lab,z-ref)
                r=dict(fold=fold,phase=phase,work=h,value=int(T.abj[markers[0]]),
                       one_marker=int(len(set(markers))==1),equal=int(equal),
                       diff=float(z[0]-z[1:].mean()))
                data.append(r);detail.append(r)
            for code,values in total.items():
                comp.append(dict(fold=fold,phase=phase,comparison=code,
                         excluded=len(test)-count[code],**stats(values,count[code])))
            vals=np.array([r['diff']for r in data])
            def nval(tag):return sum(r[tag] for r in data)
            def s_val(tag):return round(sum(r['diff'] for r in data if r[tag]),6)
            agg.append(dict(fold=fold,phase=phase,n=len(test),above=int((vals>TOL).sum()),
                       below=int((vals< -TOL).sum()),ties=int((abs(vals)<=TOL).sum()),
                       mean_per_step=round(float(vals.mean()/(N-1 if phase=='open'else HELD)),7),
                       biggest=data[int(vals.argmax())]['work'],peak=round(float(vals.max()),7),
                       total=round(float(vals.sum()),7),minus_one=round(float(vals.sum()-vals.max()),7),
                       one_marker=nval('one_marker'),one_marker_total=s_val('one_marker'),
                       equal=nval('equal'),equal_total=s_val('equal')))
    for key,r in [('works',detail),('summary',agg),('offsets',comp)]:
        write(out,'conjunction-'+key,r)


if __name__=='__main__':
    T=s.load(primary(Path(sys.argv[1])),value)
    out=Path(sys.argv[2])
    unexamined(T,out)
    diagnose(T,out)

"""Two fixed confirmatory checks, then diagnose word/value equivalence.
python3 -B replicate.py RAW OUT
"""
from reserved import (s,primary,value,Model,choose,prepare,orders,pval,ALL,scores,screen,
                      write,Path,sys,np,Counter,defaultdict,csv,json,N,HELD,L,TOL)

D=99999


def draws8(model,T,a,rng,d=D):
    # Order zero is always the observation. Remaining rows sample uniformly
    # from the exact group of allowed exchanges of the last eight words.
    markers=T.tok[a[N:]]
    valid=ALL[np.all(markers[ALL]==markers,axis=1)]
    assert np.all(valid[0]==np.arange(HELD))
    p=np.column_stack([np.zeros(len(valid),int),valid+1])
    y=T.tok[a[N-1:]+1]
    z=scores(model,y,p)
    take=np.r_[0,rng.integers(len(valid),size=d)]
    return z[take],len(valid)


def job(T,out,fold):
    v,c,digest=prepare(T,fold)
    test=[(h,a)for cell,h,a in v if cell=='BH_value']
    original=fold==2
    label='eight' if original else 'fold'+str(fold)
    if original:
        meta=json.loads((out/'reserved-design.json').read_text())
        keys=[r['work']for r in csv.DictReader((out/'reserved-open.csv').open()) if r['cell']=='BH_value']
        assert [h for h,_ in test]==keys and digest==meta['digest']and len(test)==143
    model=Model(T,T.fold!=fold)
    rng=np.random.default_rng(73117 if original else 73118+fold)
    combined=np.zeros((D+1,2))
    per=[]
    for h,a in test:
        if original:r,num=draws8(model,T,a,rng)
        else:r,num=screen(model,T.tok[a[:N]+1],T.tok[a[:N]],rng,D)
        combined+=r
        per.append(dict(panel=label,work=h,observed=round(float(r[0,0]),8),
                 center=round(float(np.mean(r[1:,0])),8),sd=round(float(np.std(r[1:,0])),8),
                 available_orders=num if original else '',distinct=num if not original else ''))
    return combined,per,{T.fam[p[0]].item()for _,p in test}


def summarize(panel,a,k):
    p,q=pval(a)
    z=(a[0]-a[1:].mean(0))/a[1:].std(0)
    return dict(test=panel,works=k,observed=round(float(a[0,0]),7),
                null_mean=round(float(a[1:,0].mean()),7),sd=round(float(a[1:,0].std()),7),
                z=round(float(z[0]),6),p=round(float(p),7),rev_z=round(float(z[1]),6),
                rev_p=round(float(q),7))


def bindings(T,out):
    v,_,_=prepare(T)
    edges=np.r_[0,np.flatnonzero(np.diff(T.work))+1,len(T.work)]
    result=[]
    for cell,h,a in v:
        if cell!='BH_value':continue
        work=T.work[a[0]]
        lo,hi=edges[work:work+2]
        assert T.names[work]==h
        b=choose(T.tok[lo:hi],T.same[lo:hi],T.abj,'word')
        m=T.tok[a[:N]]
        value=int(T.abj[m[0]])
        assert (T.abj[m]==value).all()
        freq=Counter(m)
        x,f=freq.most_common(1)[0]
        info=dict(work=h,value=value,proposed=int(value in (5,9,19,95,361)),kinds=len(freq),
                   dominant=T.words[x],dominant_count=f,runs=1+int((np.diff(m)!=0).sum()),
                   same_word_available=int(b is not None),positions_equal='',followers_equal='',
                   overlap='',first_label_equal='',prefix_same='')
        if b is not None:
            r=b[:N]+lo
            info.update(positions_equal=int(np.sum(r==a[:N])),
                 followers_equal=int(np.sum(T.tok[r+1]==T.tok[a[:N]+1])),
                 overlap=len(np.intersect1d(r,a[:N])),first_label_equal=int(T.tok[r[0]]==m[0]),
                 prefix_same=int(T.abj[T.tok[r[0]]]==value))
        result.append(info)
    write(out,'reserved-members',result)
    print('Markers',Counter(x['value']for x in result).most_common(12),flush=True)
    print('One spelling, proposed, paired, identical',
          sum(x['kinds']==1 for x in result),sum(x['proposed']for x in result),
          sum(x['same_word_available']for x in result),sum(x['positions_equal']==N for x in result))


def main(raw,out):
    T=s.load(primary(raw),value)
    x=[];allrows=[];both=np.zeros((D+1,2));n=0
    families=set()
    for fold in (2,0,1):
        r,details,ids=job(T,out,fold)
        assert families.isdisjoint(ids)
        families.update(ids)
        allrows.extend(details)
        if fold!=2:both+=r;n+=len(details)
        summary=summarize(details[0]['panel'],r,len(details))
        print(summary,flush=True);x.append(summary)
    x.append(summarize('combined',both,n))
    print(x[-1],flush=True)
    write(out,'reserved-replication',x)
    write(out,'reserved-deviations',allrows)
    bindings(T,out)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

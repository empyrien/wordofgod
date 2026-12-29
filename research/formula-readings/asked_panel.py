"""Panel comparison without reading the selected words. Originals stay local.
python3 -B asked_panel.py RAW AQDAS_XHTML OUT
"""
from asked_links import (np,sys,Path,Counter,defaultdict,rng,digest,edges,link,strata,markers,
                         direct,gaps,joins,scramble,Model,method,chosen,write,local_checks,SHUFFLES,GAP_BINS)


def block(a,v,groups,sel,pool,label,first=False):
    ix=edges(sel)[0]if first else sel
    obs=link(a,v,ix)
    null=scramble(a,v,ix,rng(label+'.runs'),SHUFFLES)
    draws=markers(rng(label+'.markers'),strata(groups,sel,pool),SHUFFLES)
    sham=joins(a,v,draws,first)
    return np.r_[obs,null],np.r_[obs,sham],draws


def tail(x):
    return (1+int((x[1:]>=x[0]-1e-7).sum()))/len(x)


def vec_summary(g,kind,b):
    outer=lambda i:np.mean([np.mean([q[i]for q in s],axis=0)for s in b.values()],axis=0)
    a=outer(0);z=outer(1)
    assert a[0]==z[0]
    r=dict(panel=g,selection=kind,families=len(b),quotes=sum(map(len,b.values())),
           actual=a[0]/1e6,permuted=a[1:].mean()/1e6,marker=z[1:].mean()/1e6,
           rank_runs=tail(a),rank_marker=tail(z),passed=int(max(tail(a),tail(z))<.05/12))
    print(r,flush=True);return r


def panel(raw,book,out):
    local_checks()
    rows=list(chosen(raw,book,out))
    model=Model(raw);groups=defaultdict(list)
    for t,r,versions in rows:groups[r['panel']].append((t,r,versions))
    cases=[];totals=[];gaps_out=[]
    for g,source in groups.items():
        panels=defaultdict(lambda:defaultdict(list))
        actual=np.zeros(len(GAP_BINS)+1,dtype=np.int64);matched=actual.copy()
        # For a fixed-length report all lengths tie. Break the tie by a hash involving this case.
        for i,(tag,rec,versions)in enumerate(source):
            (qx,qy,ix,_),(zx,zy,jx,_)=versions
            if len(ix)<12:continue
            words=[w for w,n in qy];a,v=model.matrix(words)
            # Cross-check the dense scores directly, including rare words.
            for l,r in zip(ix,ix[1:]):assert model.value(words[l],words[r])==v[a[l],a[r]]
            old=method._groups(qy)
            p=range(len(qy));identity=rec['pin']
            other=min((t for t in source if t[1]['pin']!=identity),
                      key=lambda z:(abs(z[1]['question']-len(qx)),digest([tag,z[0],'else'])))
            wrong=method.extract(other[2][0][0],qy)
            exclude=direct(qx)
            u=[i for i in p if words[i]not in exclude]
            clean=[j for j in ix if words[j]not in exclude]
            row=dict(tag=tag,work=identity,panel=g,n=len(ix),answer=len(qy),runs=len(edges(ix)[0]),
                     direct=len(ix)-len(clean),other=other[0],other_question=other[1]['question'],
                     other_n=len(wrong),other_runs=len(edges(wrong)[0]))
            for typ,sel,pool in [('actual',ix,p),('affixes_removed',clean,u),('first',ix,p),
                                 ('different',wrong,p),('zero',jx,p)]:
                if typ=='zero':
                    aa,vv=model.matrix([w for w,n in zy])if any(w!=z for (w,n),(z,m)in zip(qy,zy))else (a,v)
                    state=method._groups(zy)
                else:aa,vv,state=a,v,old
                res=block(aa,vv,state,sel,pool,tag+'.'+typ,typ=='first')
                panels[typ][identity].append(res[:2])
                ar,ma,draws=res
                row.update({typ+'_score':round(float(ar[0])/1e6,9),
                   typ+'_runs':tail(ar),typ+'_marker':tail(ma)})
                if typ=='actual':
                    actual+=gaps(ix)
                    gap_count=np.bincount(np.searchsorted(GAP_BINS,np.diff(draws,axis=1).ravel()),
                                          minlength=len(actual))
                    matched+=gap_count
                    row['expected_touch']=round(gap_count[0]/SHUFFLES,4)
            cases.append(row)
            if len(cases)%200==0:print('scored',len(cases),flush=True)
        for typ,d in panels.items():totals.append(vec_summary(g,typ,d))
        for j,(x,y)in enumerate(zip(actual,matched)):
            gaps_out.append(dict(panel=g,through=(GAP_BINS+[0])[j],actual=x,expected=y/SHUFFLES))
    assert len(cases)==1500
    write(out/'asked-panel.csv',cases)
    write(out/'asked-summary.csv',totals)
    write(out/'asked-gaps.csv',gaps_out)


if __name__=='__main__':panel(*map(Path,sys.argv[1:]))

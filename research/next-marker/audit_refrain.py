"""Run Claude's scan with extra counts, keeping sample words private.
python3 -B audit_refrain.py RAW OUT
"""
from pathlib import Path
from collections import Counter
import sys,json
from refrain import N,HELD,GAP,DRAWS,PLANTS,L,Model,label,scan,lines,held,np
from study import primary,value,s


def trial(T,M,mode,r,src,auth,limit,rng):
    m=rng.choice(np.unique(r.own[T.auth[r.i[r.w]]==auth]))
    at=r.i[rng.choice(r.w[r.own==m])+np.arange(L)]
    mark=label(T,mode,T.tok[at[0]])
    for _ in range(100000):
        q=rng.choice(src)
        z=T.tok[q:q+L].copy()
        if T.fam[q]!=T.fam[at[0]] and mark not in label(T,mode,z):break
    else:raise ValueError("No eligible positive")
    assert T.para[q]==T.para[q+L-1] and T.fold[q]==T.fold[at[0]]
    assert (np.diff(at)>=GAP).all() and (T.work[at]==m).all()
    old=T.tok[at+1].copy()
    out=Counter()
    try:
        for tag,y in [('intact',z),('scrambled',rng.permutation(z))]:
            T.tok[at+1]=y
            t=scan(T,M,mode,T.work==m)
            hit=[a for a in lines(t,limit) if np.isin(t.i[a:a+N],at).sum()>N/2]
            exact=[a for a in hit if np.array_equal(t.i[a:a+L],at)]
            confirmed=bool(hit) and held(M,t.x[hit[0]+N-1:hit[0]+L],rng)<=.05
            out[tag+'_found']=int(bool(hit))
            out[tag+'_confirm']=int(confirmed)
            out[tag+'_exact']=int(bool(exact))
            out[tag+'_exact_confirm']=int(bool(exact)and hit[0]==exact[0]and confirmed)
    finally:T.tok[at+1]=old
    return out


def run(docs,out,seed=17):
    rng,T=np.random.default_rng(seed),s.load(docs,value)
    models=[Model(T,T.fold!=k)for k in range(3)]
    src=[np.flatnonzero((T.fold[L-1:]==k)&(T.para[L-1:]==T.para[:1-L]))for k in range(3)]
    gain=np.mean([m.ev(T.tok[q],T.tok[q+1]).mean()for m,q in zip(models,src)])
    reports=[]
    for mode in ('word','value'):
        scans=[scan(T,models[k],mode,T.fold==k,DRAWS,rng)for k in range(3)]
        bar=np.zeros((len(T.names),2))
        for r in scans:
            bar[r.id]=np.quantile(r.E,.95,0)
            assert (T.work[r.i[r.w]]==T.work[r.i[r.w+L-1]]).all()
        ids=np.concatenate([r.id for r in scans])
        assert len(np.unique(ids))==len(ids)
        E=np.concatenate([r.E-bar[r.id]for r in scans],1)
        top=E[1:].max(1)
        limit=bar[:,0]+np.sort(top[:,0])[-int(.025*(DRAWS+1))]
        need=1+np.median(limit[ids])/gain
        sel={};report=dict(mode=mode,works=len(ids),lines=sum(len(r.w)for r in scans),
                  model_gain_bits=float(gain/np.log(2)),length_proxy=float(need),controls=DRAWS,
                  routes=sum(len(np.unique(r.g))for r in scans),rates=sel)
        owners=np.array([T.names[k][:2]for k in ids])
        report['by_author']=dict(Counter(owners))
        for z,way in enumerate(['forward','reversed']):
            p=2*(1+(top[:,z]>=E[0,:,z].max()).sum())/(DRAWS+1)
            own=(1+(E[1:,:,z]>=E[0,:,z]).sum(0))/(DRAWS+1)
            sel[way]=dict(p=float(min(1,p)),hits=int((own<=.05).sum()),own=float((own<=.05).mean()))
        for author,code in [('BH',0),('BB',1)]:
            got=Counter()
            for k in np.arange(PLANTS)%3:
                if (T.auth[scans[k].i]==code).any():
                    got.update(trial(T,models[k],mode,scans[k],src[k],code,limit,rng))
                    got['trials']+=1
            report[author]=dict(got)
        found=[]
        for k,r in enumerate(scans):
            for a in lines(r,limit):
                p,y=r.i[a:a+L],r.x[a:a+L]
                new=(T.seen[s.key(T.fam[p[1:N]],y[:N-1],y[1:N])]==0).sum()
                found.append(dict(author=T.names[T.work[p[0]]][:2],novel_lower=int(new),
                                   held=float(held(models[k],y[N-1:],rng))))
        reports.append(report)
        report['candidates']=found
        print(json.dumps(report,sort_keys=True),flush=True)
    for rep in reports:
        for line in rep['candidates']:
            line['bonferroni']=min(1,line['held']*sum(len(q['candidates'])for q in reports))
    (out/'refrain.json').write_text(json.dumps(reports,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':run(primary(Path(sys.argv[1])),Path(sys.argv[2]))

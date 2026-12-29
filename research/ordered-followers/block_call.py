"""Why short pieces still look convincing. python3 -B block_call.py RAW OUT"""
from pair_call import (M,KINDS,permute,write,scan,raw_sets,c,dump,sys,Path,np,csv,choose,PI,N,log2)


def layout(n,size,phase,rng,draws=999):
    front=phase
    end=n-((n-front)%size)
    count=(end-front)//size
    assert count>1
    ids=np.arange(n)
    order=np.tile(ids,(draws+1,1))
    indices=np.argsort(rng.random((draws,count)),axis=1)
    order[1:,front:end]=ids[front:end].reshape(count,size)[indices].reshape(draws,-1)
    edges=np.array([i for i in range(front,end+1,size)if 0<i<n])
    return order,edges


def crossing(src,matrix,edges,dist,verify):
    right=np.unique(np.concatenate([edges+j for j in range(dist)]))
    right=right[(dist<=right)&(right<src.shape[1])]
    score=matrix[src[:,right-dist],src[:,right]].sum(axis=1)
    if verify:
        full=matrix[src[:,:-dist],src[:,dist:]].sum(axis=1)
        assert np.allclose(full-full[0],score-score[0])
    return score


def evaluate(words,lift,skip,rng,verify=False):
    n=len(words)
    scores=[np.array([[max(-4,min(4,log2(fn(a,b))))for b in words]for a in words])for fn in (lift,skip)]
    result={}
    for size in (2,4,8):
        for phase in range(size):
            order,edges=layout(n,size,phase,rng)
            x=crossing(order,scores[0],edges,1,verify)
            y=x+.5*crossing(order,scores[1],edges,2,verify)
            for key,s in [('one',x),('two',y)]:
                result[f'{key}_{size}_{phase}']=int((s[1:]>=s[0]-1e-10).sum())
        for key in ('one','two'):
            values=[result[f'{key}_{size}_{phase}']for phase in range(size)]
            result[f'{key}_{size}']=max(values)
    return result


def cases(host,donor,meta,labels,out):
    previous={v['family']for v in csv.DictReader((out/'call-length-trials.csv').open())}
    it=iter(csv.DictReader((out/'call-join-trials.csv').open()))
    for info,msg,start in choose(host,donor,meta,labels,previous,27421,M):
        rep=info['rep']
        r=np.random.default_rng([27422,rep])
        bad={k:permute(msg,q,r)for k,q in zip(KINDS[3:],(1,2,4,8),strict=True)}
        mask=r.random(N)>=.05
        for cond,keep in [('intact',np.ones(N,dtype=bool)),('loss',mask)]:
            D,target,_=write(host,msg,start,keep,labels)
            samples=[D,c.reorder(D,r),c.relabel(D,r)]
            samples.extend(write(host,m,start,keep,labels)[0]for m in bad.values())
            for k,(kind,F)in enumerate(zip(KINDS,samples,strict=True)):
                original=next(it)
                assert original['work']==info['work']and original['kind']==kind and original['condition']==cond
                yield original,F,target,(msg if not k else bad.get(kind)),[27424,rep,int(cond=='loss'),k]
    assert next(it,None)is None


def run(raw,out):
    fit,host,donor,meta=raw_sets(raw,True)
    labels=c.choose_labels(fit)
    lift,skip=c.assoc(fit,1),c.assoc(fit,2)
    rows=[]
    for original,F,target,plant,seed in cases(host,donor,meta,labels,out):
        rep=int(original['rep'])
        kind=original['kind']
        condition=original['condition']
        s,path=scan(F,PI,lift)
        assert round(s-log2(sum(map(len,F))),7)==float(original['net'])
        if kind=='prose':assert len(set(path)&target)==int(original['reached'])
        inputs=[(condition,[F[i][j]for i,j in path])]
        if condition=='intact' and plant:inputs.append(('source',plant))
        for tag,text in inputs:
            e=evaluate(text,lift,skip,np.random.default_rng(seed),rep==1)
            if tag!='source':
                for j in [0,1]:assert e[f'one_2_{j}']==int(original[f'phase{j}_ge'])
            base=(1 if tag=='source' else int(original['both'] if kind=='prose'else original['detected']))
            rows.append(dict(rep=rep,kind=kind,condition=tag,base=base,**e))
        if rep%5==0 and kind=='eights' and condition=='loss':
            print(rep,flush=True)
            lift.cache_clear();skip.cache_clear()
    dump(out/'call-phase-trials.csv',rows)
    summary=[]
    for cond in ('source','intact','loss'):
        for kind in KINDS:
            group=[z for z in rows if z['condition']==cond and z['kind']==kind]
            if not group:continue
            assert len(group)==M
            base=[z for z in group if z['base']]
            for key in ['one','two']:
                pairs=[z for z in base if z[f'{key}_2']<=24]
                fours=[z for z in pairs if z[f'{key}_4']<=49]
                eights=[z for z in fours if z[f'{key}_8']<=49]
                result=dict(condition=cond,kind=kind,test=key,n=len(group),base=len(base),
                       pair=len(pairs),four=len(fours),eight=len(eights),
                       **{f'ok_{d}_{p}':sum(z[f'{key}_{d}_{p}']<=(24 if d==2 else 49)for z in group)
                         for d in (2,4,8)for p in range(d)})
                summary.append(result)
    dump(out/'call-phase.csv',summary)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

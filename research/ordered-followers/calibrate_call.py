"""Run only the pre-evaluation power checks. python3 -B calibrate_call.py RAW OUT"""
from itertools import permutations
from functools import cache,partial
from collections import Counter
from math import log2
from pathlib import Path
import sys,csv
import numpy as np
from audit import inputs,t,value
import call as c

c.value=cache(value)


def raw_sets(raw, details=False):
    names,books,train,_=inputs(raw,False)
    seen=set()
    data={}
    for label,book in zip(names,books,strict=True):
        full=[]
        for r in book:
            if r is None:continue
            x=[t.fold(k)for p,w in r[3]for k in w if k]
            z=t.shingles(x)
            if r[2]=='ar' and x and not t.dup(z,seen):full.append(x)
            seen.update(z)
        data[label]=full
    # Preserve holes in the list from the original index. audit.py has also inserted
    # extra None rows for page breaks. Recover original indices below.
    import gzip,json
    ref=json.load(gzip.open(Path(__file__).resolve().parents[1]/'tablet-order/sequence/sequence-positions.json.gz'))['books']
    j=names.index('INBA34')
    host=[];k=0;last=None
    for (p,_,_),u in ref[names[j]]:
        if last is not None and p-last>4:
            assert books[j][k]is None
            k+=1
        last=p
        r=books[j][k];k+=1
        if r and r[2]=='ar':
            x=[t.fold(k)for _,w in r[3]for k in w if k]
            assert r[0]==u
            host.append(x if x in data[names[j]] else [])
        else:host.append([])
    assert k==len(books[j])
    fit=[];donor=[];by={};catalogue=[]
    for h,f,lang,ps in train:
        if not h.startswith('BH')or lang!='ar':continue
        x=[t.fold(k)for _,w in ps for k in w if k]
        if not x or t.dup(t.shingles(x),seen):continue
        n=by.setdefault(f,len(by)+1)
        (fit if n%5 else donor).append(x)
        if details and not n%5:catalogue.append((h,f,ps))
    print('fit donor host available',len(fit),len(donor),len(host),sum(map(bool,host)),flush=True)
    if details:return fit,host,donor,catalogue
    return fit,host,donor


def plant(host,msg,pi,t,rng):
    tabs=[list(z) for z in host]
    q=pi[0]
    offsets=[]
    for i,w in enumerate(msg):
        while t<len(tabs) and q not in c.firsts(tabs[t]):t+=1
        if t==len(tabs):break
        j=[c.value(y)for y in tabs[t]].index(q)+1
        present=rng.random()>=.05
        if present:tabs[t][j]=w
        offsets.append((i,t,q,j,present))
        q=pi[c.state(w)];t+=1
    return tabs,offsets


def proof(F,pi,lift,skip,b=199):
    s,route=c.scan(F,pi,lift)
    w=[F[t][v]for t,v in route]
    adj=s-log2(max(1,sum(map(len,F))))
    hits=[-1,-1]
    if adj>=10:
        rg=np.random.default_rng(0)
        hits=[sum(c.scan(fn(F,rg),pi,lift)[0]>=s for _ in range(b))for fn in (c.reorder,c.relabel)]
    rank=sum(c.scan(F,q,lift)[0]>=s for q in permutations(pi))
    blind=sum(c.bits(F,t,v,partial(skip,a),partial(lift,d))
                for (t,v),a,d in zip(route[2:],w,w[1:]))
    return dict(net=round(adj,7),order_ties_or_better=hits[0],label_ties_or_better=hits[1],
         rank_through=rank,blind=round(blind,7),length=len(w),strong=int(adj>=10 and not any(hits)),
         first=int(rank==1),lag=int(blind>=4.3)),set(route)


def dump(path,rows):
    with path.open('w',newline='')as fd:
        w=csv.DictWriter(fd,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)


def run(raw,out):
    fit,host,donor=raw_sets(raw)
    labels=c.choose_labels(fit)
    print('labels',labels,flush=True)
    lift,skip=c.assoc(fit,1),c.assoc(fit,2)
    train=c.table(fit+host,labels)
    maps=[(q,*c.scan(train,q,lift)) for q in permutations(labels)]
    pi=max(maps,key=lambda z:z[1])[0]
    log=[dict(order=' '.join(map(str,q)),score=round(s,7),n=len(route),selected=int(q==pi))
         for q,s,route in maps]
    dump(out/'call-maps.csv',log)
    print('map',pi,flush=True)
    field=[w for tab in donor for w in tab[10:]]
    checkpoint=[];summary=[]
    for n in (16,32,64):
        rg=np.random.default_rng(1)
        for run in range(20):
            i=int(rg.integers(len(field)-n));t=int(rg.integers(max(1,len(host)-2*n)))
            msg=field[i:i+n]
            state=rg.bit_generator.state
            z,marks=plant(host,msg,pi,t,rg)
            check=np.random.default_rng(0);check.bit_generator.state=state
            assert z==c.plant(host,msg,pi,t,.05,check)
            assert check.bit_generator.state==rg.bit_generator.state
            F=c.table(z,labels)
            starts={(pos,j)for i,pos,j,u,present in marks if present}
            for tag,H in [('prose',F),('order',c.reorder(F,rg)),('labels',c.relabel(F,rg))]:
                scores,path=proof(H,pi,lift,skip)
                same=len(starts & path)if tag=='prose'else ''
                checkpoint.append(dict(n=n,rep=run+1,kind=tag,fit=len(marks),set=len(starts),
                        reached=same,located=int(2*same>=n)if tag=='prose'else '',**scores))
        for tag in ('prose','order','labels'):
            a=[r for r in checkpoint if r['n']==n and r['kind']==tag]
            s=dict(n=n,kind=tag,trials=len(a),fit=sum(r['fit']==n for r in a),best=max(r['net']for r in a),
                   net=sum(r['net']>=10 for r in a),**{k:sum(r[k]for r in a)for k in ('strong','first','lag')},
                   located=sum(r['located']for r in a)if tag=='prose'else '',
                   both=sum(r['located']*r['strong']for r in a)if tag=='prose'else '')
            summary.append(s);print(s,flush=True)
        dump(out/'call-trials.csv',checkpoint);dump(out/'call-power.csv',summary)
    win=[n for n in (16,32,64) if all((r['both']>=16 if r['kind']=='prose' else r['strong']<=1)
                                     for r in summary if r['n']==n)]
    print('eligible',win)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

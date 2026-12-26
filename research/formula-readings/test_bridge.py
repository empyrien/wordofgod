"""Evaluate the reference procedure on every eligible position.
python3 -B test_bridge.py RAW OUT
"""
import hashlib
from collections import Counter,defaultdict
from pathlib import Path
import sys
import numpy as np
import four_bridge as trial
from missing import allowed,primary,B,chapters,write


def prelim(index):
    # Avoid calling the expensive function on a position for which no
    # joining middle pair is possible even including the paragraph itself.
    units,places=index
    heads=defaultdict(set)
    tails=defaultdict(set)
    for pair,places_here in places.items():
        if len(places_here)<2:continue
        for p,i in places_here:
            w=units[p]
            if i+5<=len(w):heads[pair].add(w[i+3:i+5])
            if i>=3:tails[pair].add(w[i-3:i-1])
    return heads,tails


def run_one(tag,h,lang,paras):
    index=trial.build([w for _,w in paras])
    units,_=index
    hs,ts=prelim(index)
    stats=Counter()
    cases=[]
    for p,w in enumerate(units):
        pn=paras[p][0]
        for i in range(2,len(w)-5):
            a=hs.get(w[i-2:i])
            b=ts.get(w[i+4:i+6])
            stats['eligible']+=1
            if not a or not b or a.isdisjoint(b):
                if stats['eligible']%499==1:
                    assert not trial.joins(index,p,w[:i],w[i+4:])
                    stats['skip_checks']+=1
                continue
            stats['possible']+=1
            x=w[i:i+4]
            left=w[max(0,i-10):i]
            right=w[i+4:i+14]
            opts=trial.joins(index,p,left,right)
            if not opts:continue
            y=trial.predict(index,p,left,right)
            z=trial.rival(index,p,left,right)
            assert z in opts
            result=dict(split=tag,work=h,lang=lang,p=pn,j=i+1,options=len(opts),
                        feasible=int(x in opts),answer=int(bool(y)),exact=int(y==x),rival=int(z==x),
                        same=int(y==z),prefix=0,lead=0,trail=0,other_work=0,other_family=0)
            if y:
                assert x!=y or not trial.is_known(index,p,x)
                assert y in opts
                result['prefix']=next((k for k in range(4) if x[k]!=y[k]),4)
                first,last=opts[y]
                u,v=min((m,n)for m,c in first for n,d in last if m!=n and min(c,d)>=trial.CREDIT)
                result.update(lead=paras[u][0],trail=paras[v][0])
                assert pn!=result['lead'] and pn!=result['trail'] and u!=v
            cases.append((result,y))
    return dict(split=tag,work=h,lang=lang,**{k:stats[k] for k in ['eligible','possible','skip_checks']}),cases


def annotate(raw,cases):
    wanted=defaultdict(list)
    for row,y in cases:
        if y:wanted[y].append(row)
    if not wanted:return
    starts={y[0] for y in wanted}
    families={}
    encountered=defaultdict(set)
    for h,f,lang,ps in primary(raw):
        families[h]=f
        for p,w in ps:
            for i in range(len(w)-3):
                if w[i] in starts and (u:=tuple(w[i:i+4]))in wanted:
                    encountered[u].add(h)
    for y,rows in wanted.items():
        for r in rows:
            o=encountered[y]-{r['work']}
            r.update(other_work=len(o),other_family=len({families[h]for h in o}-{families[r['work']]}))


KEYS=['offers','answer','exact','feasible','at_least_two','printed_elsewhere','other_exact',
      'single_yes','single_ycorr','single_no','single_ncorr',
      'multi_yes','multi_ycorr','multi_rival','multi_no']


def tab(rows):
    c=Counter()
    for r in rows:
        c['offers']+=1
        c['answer']+=r['answer']
        c['exact']+=r['exact']
        c['feasible']+=r['feasible']
        c['at_least_two']+=int(r['prefix']>=2)
        c['printed_elsewhere']+=int(r['other_work']>0)
        c['other_exact']+=int(bool(r['other_work']) and r['exact'])
        if r['options']==1:
            c['single_yes' if r['answer'] else 'single_no']+=1
            c['single_ycorr' if r['answer'] else 'single_ncorr']+=r['rival']
        elif r['answer']:
            c['multi_yes']+=1
            c['multi_ycorr']+=r['exact']
            c['multi_rival']+=r['rival']
        else:c['multi_no']+=1
    return {k:c[k] for k in KEYS}


def summarize(records,out):
    totals=[]
    for tag in ('dev','test'):
        for group in ('BH','BB','AB','all'):
            rr=[r for r in records if r['split']==tag and (group=='all' or r['work'].startswith(group))]
            terms={k:sum(r[k] for r in rr) for k in ['eligible','possible','skip_checks']+KEYS}
            totals.append(dict(split=tag,group=group,works=len(rr),with_answer=sum(r['answer']>0 for r in rr),**terms))
    write(out/'bridge-summary.csv',totals)
    r=totals[-1]
    print(r)
    rr=[q for q in records if q['split']=='test']
    assert len(rr)==400
    rng=np.random.default_rng(95101)
    t=np.array([[q[k] for k in KEYS] for q in rr])
    k=KEYS.index
    sim=np.concatenate([t[rng.integers(len(rr),size=(200,len(rr)))].sum(axis=1) for _ in range(100)])
    result=[]
    for arm,a,b,c,d in [('multi','multi_ycorr','multi_yes','multi_rival','multi_yes'),
                       ('single','single_ycorr','single_yes','single_ncorr','single_no')]:
        with np.errstate(divide='ignore',invalid='ignore'):
            q=sim[:,k(a)]/sim[:,k(b)]-sim[:,k(c)]/sim[:,k(d)]
        values=q[np.isfinite(q)]
        effect=r[a]/r[b]-r[c]/r[d] if r[b] and r[d] else ''
        known=len(values)>=19500
        l,h=np.percentile(values,[2.5,97.5]) if known else ('','')
        result.append(dict(arm=arm,valid=len(values),ours=r[a],n=r[b],rival=r[c],m=r[d],
                           delta=effect,lower=l,upper=h,passed=int(known and l>0)))
    write(out/'bridge-interval.csv',result)
    print(result)


def run(raw,out):
    trial.self_test()
    ids=sorted(allowed(raw),key=lambda h:hashlib.sha256(h.encode()).digest())
    assert len(ids)==449 and ids[47]==B
    take={h:'dev' if i<49 else 'test' for i,h in enumerate(ids)}
    jobs=[];cases=[]
    for h,f,lang,ps in primary(raw):
        if h not in take:continue
        job,rr=run_one(take[h],h,lang,chapters(ps) if h==B else ps)
        jobs.append(job);cases.extend(rr)
        if len(jobs)%50==0:print(len(jobs),len(cases),flush=True)
    assert len(jobs)==len(ids)
    annotate(raw,cases)
    by=defaultdict(list)
    for r,y in cases:by[r['work']].append(r)
    for j in jobs:j.update(tab(by[j['work']]))
    write(out/'bridge-work.csv',jobs)
    write(out/'bridge-options.csv',[r for r,_ in cases])
    summarize(jobs,out)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

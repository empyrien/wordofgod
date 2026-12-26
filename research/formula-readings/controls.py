"""Calibration on real passages. python3 -B controls.py RAW QURAN OUT parallel|ordered|shuffle|score|synthetic
No passages, just provenance and decisions.
"""
import re,json,random,csv,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from functools import partial
import sys
import numpy as np
from measure import inputs,primary,evaluate,write
import slots
import joins
import slotjoins as j

N=20
MARK=['ذكر','الكاتب','هنا']
SEED=2149


def select(raw,long,skip=()):
    pool={'ar':[],'fa':[]}
    for h,f,l,ps in primary(raw):
        if l not in pool:continue
        if long:
            if sum(len(w) for _,w in ps)>=2000:pool[l].append((h,f,ps))
        else:
            for i,(p,w) in enumerate(ps):
                if len(w)>=80:
                    offset=sum(len(x) for _,x in ps[:i])
                    pool[l].append((h,f,(p,offset,w)))
                    break
    seen=set(skip)
    g=random.Random(SEED)
    for lang,group in pool.items():
        g.shuffle(group)
        n=0
        for h,f,z in group:
            if f not in seen:
                seen.add(f)
                n+=1
                yield lang,h,f,z
                if n==N:break
        assert n==N


def parallel(raw,q,out):
    draw=random.Random(SEED+1)
    donors=list(select(raw,False))
    extra=[]
    key={}
    for i,(l,h,f,(p,a,w)) in enumerate(donors):
        passage=w[7:73]
        nxt=donors[(i//N)*N+(i+1)%N]
        assert nxt[0]==l and nxt[2]!=f and len(passage)==66
        filler=draw.choices(nxt[-1][-1],k=22*24)
        orig=list(range(22));alt=orig.copy();draw.shuffle(alt)
        for k,perm in [('ordered',orig),('shuffled',alt)]:
            s=[]
            for r,m in enumerate(perm):
                s+=['قوله']+passage[3*m:3*m+3]+filler[24*r:24*(r+1)]
            id='M'+k[0].upper()+'%05d'%i
            extra.append((id,id,l,[(1,s)]))
            key[id]=dict(host=id,arm=k,lang=l,base=h,para=p,offset=a+8,perm=perm)
    def corpus():
        yield from inputs(raw,q)
        yield from extra
    st,rows,paths=evaluate(corpus())
    same=set(st['same_path_both'])
    index=defaultdict(list)
    for row in paths:
        if row['mode']=='different':index[row['host']].append(row)
    result=[]
    for h,d in key.items():
        sites=index[h]
        areas=[r for r in sites if r['base']==d['base'] and d['offset']<=r['base_word']<d['offset']+66]
        hits=[r for r in areas if (r['word']-2)%28==0]
        exact=[r for r in hits if r['base_word']==d['offset']+3*d['perm'][(r['word']-2)//28]]
        rec={k:v for k,v in d.items() if k!='perm'}
        rec.update(path_length=len(sites),chosen=sites[0]['base'] if sites else '',
               on_target=len(areas),after_mark=len(hits),in_place=len(exact),
               both=int(h in same),recovered=int(h in same and len(areas)>=8),
               stronger=int(h in same and len(exact)>=8))
        result.append(rec)
    write(out/'parallel-controls.csv',result)
    (out/'parallel-control-stats.json').write_text(json.dumps(st,indent=2)+'\n')
    print(Counter((r['lang'],r['arm'],r['recovered'])for r in result),flush=True)


def synthetic(out):
    hits=Counter()
    for seed in range(1,101):
        verdict,n,f,found=slots.run(slots.synthetic(seed),{'F300'})
        for r in found:hits[r['host']+'|'+r['base']]+=1
    result=dict(total=100,hosts=dict(hits))
    counts={}
    from contextlib import redirect_stdout
    from io import StringIO
    with redirect_stdout(StringIO()):
        for kind,z in [('hidden',[1]),('restate',range(10)),('alternate',range(10))]:
            counts[kind]=[j.run(j.synth(kind,n)) for n in z]
    print(result,counts)
    (out/'synthetic.json').write_text(json.dumps(dict(parallel=result,joins=counts),indent=2)+'\n')

def choose_hosts(raw,arm):
    donors=list(select(raw,True))
    omit={f for _,_,f,_ in donors}
    draw=random.Random(SEED+2)
    hosts=[]
    key={}
    for i,(l,h,f,ps) in enumerate(donors):
        w=[v for p,vv in ps for v in vv][80:2000]
        assert len(w)==1920
        slots=[w[k:k+3] for k in range(0,len(w),3)]
        order=list(range(len(slots)))
        if arm=='shuffle':draw.shuffle(order)
        name='DT%05d'%i
        host=[]
        for k in order:host+=MARK+slots[k]+['و']
        hosts.append((name,f,l,[(1,host)]))
        key[name]=(h,f,l,order,ps)
    def texts():
        for h,f,l,ps in primary(raw):
            if f not in omit:yield h,f,l,ps
        yield from hosts
    return texts,key


def real(raw,out,arm):
    texts,key=choose_hosts(raw,arm)
    holders={}
    first=j.load
    def store(it):
        data=first(it)
        holders['data']=data
        return data
    try:
        j.load=store
        stats,tests=joins.audit(texts())
    finally:j.load=first
    vid,flat,meta=holders.pop('data')
    counts=np.bincount(flat);counts[0]=0
    closer={i for w,i in vid.items() if w in j.CLOSE or
              w[:1]=='و' and counts[vid.get(w[1:],0)]>counts[i]}
    mark=[vid[x] for x in MARK]
    known=np.sort(j.h4([flat[i:len(flat)-3+i] for i in range(4)]))
    seen=set()
    results=[]
    keep={}
    for m in sorted(meta,key=lambda m:m[0]-m[1]):keep.setdefault(m[3],m)
    for a,b,f,_,w,lang in keep.values():
        T=flat[a:b].tolist()
        if b-a<2*j.MINP:continue
        chosen=j.series(T,closer)
        coords=[]
        if w in key:
            # Check that spacing and the induction cue yielded the planned
            # frame, before using triple indices to measure recoverability.
            h,fam,l,order,_=key[w]
            assert len(T)==7*len(order)+1
            for z,k in enumerate(order):
                start=7*z+3
                assert T[start-3:start]==mark
                c=0
                while c<3 and T[start+c] not in closer and T[start+c:start+c+3]!=mark:c+=1
                if c>=2:coords.append((T[start:start+c],k))
            assert [v for v,k in coords]==chosen,w
        pp=[]
        for ix,(x,y) in enumerate(zip(chosen[::2],chosen[1::2])):
            e={(x[-1],y[0]),(y[-1],x[0])}
            q=j.h4(np.array([x[-2:]+y[:2],y[-2:]+x[:2]]).T)
            old=known[np.searchsorted(known,q)%len(known)]==q
            if not(set(x)&set(y) or e&seen or old.any()):
                seen|=e
                if w in key:
                    pp.append(int(len(x)==3 and coords[2*ix][1]+1==coords[2*ix+1][1]))
        if w in key:
            decisions={t['stage']:t for t in tests if t['work']==w}
            assert (1 in decisions)==(len(pp)>=j.MINP)
            n=min(j.CAP,len(pp))
            split=(3*n+4)//5
            if decisions:
                assert decisions[1]['pairs']==split
                if 2 in decisions:assert decisions[2]['pairs']==n-split
            results.append(dict(mode=arm,work=w,origin=h,lang=l,usable=len(chosen),pairs=len(pp),
                consecutive=sum(pp[:n]),early_consecutive=sum(pp[:split]),late_consecutive=sum(pp[split:n]),
                eligible=int(1 in decisions),opening=decisions.get(1,{}).get('passed',0),
                both=decisions.get(2,{}).get('passed',0)))
    assert len(results)==40
    write(out/(arm+'-controls.csv'),results)
    write(out/(arm+'-tests.csv'),tests)
    print(arm,stats['report'],Counter((r['lang'],r['opening'],r['both'])for r in results),flush=True)


def score(raw,out):
    # Inserted hosts supply their vocabulary and shapes but cannot train on themselves.
    texts,key=choose_hosts(raw,'ordered')
    vid,flat,meta=j.load(texts())
    words,cnt=list(vid),np.bincount(flat);cnt[0]=0
    top,ids=set(np.argsort(-cnt)[:200].tolist()),{}
    shape=lambda i,w:i if i in top else w[:1+(w[:2]=='ال')]+w[-1]
    cls=np.array([0]+[1+ids.setdefault(shape(i,w),len(ids)) for i,w in enumerate(words) if i])
    fold=np.full(len(flat),-1,np.int8)
    cases={}
    # Mark all synthetic host positions absent from the training material.
    for a,b,f,g,w,l in meta:
        if w in key:
            h,_,_,_,ps=key[w]
            parts=[[vid.get(x.translate(j.NORM),0) for x in seq[i:i+6]]
                    for p,seq in ps for i in range(0,len(seq)-5,6)]
            parts=[x for x in parts if 0 not in x][:40]
            assert len(parts)==40
            cases[w]=(f,[(x[:3],x[3:]) for x in parts])
            flat[a:b]=0
        else:fold[a:b]=f
    mats=j.matrices(flat,fold,cls,cases)
    draw=np.random.default_rng(SEED+3)
    records=[]
    for arm in ['ordered','permuted']:
        ws={h:m if arm=='ordered' else m[:,draw.permutation(len(m))] for h,m in mats.items()}
        g=np.random.default_rng(73)
        for stage in (1,2):
            current={k:(z[:24,:24]if stage==1 else z[24:,24:]) for k,z in ws.items()}
            passed=j.holm(current,g)
            for h,m in current.items():
                records.append(dict(mode=arm,stage=stage,work=h,origin=key[h][0],
                     lang=key[h][2],statistic=float(np.trace(m)),passed=int(h in passed)))
            ws={h:ws[h] for h in passed}
    print(Counter((r['mode'],r['lang'],r['stage'],r['passed']) for r in records))
    write(out/'direct-score.csv',records)


if __name__=='__main__':
    raw,q,out=map(Path,sys.argv[1:4])
    task=sys.argv[4]
    if task=='synthetic':synthetic(out)
    elif task=='parallel':parallel(raw,q,out)
    elif task=='score':score(raw,out)
    elif task in ('ordered','shuffle'):real(raw,out,task)
    else:raise ValueError(task)

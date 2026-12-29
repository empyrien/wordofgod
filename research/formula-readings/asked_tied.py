"""Prepare each full report, quotation, and 50 matched alternative reports.
python3 -B asked_tied.py RAW AQDAS_XHTML OUT PRIVATE PROGRAM
Build PROGRAM from asked_tied.cpp. Its input, output and rank arrays stay private.
"""
from collections import defaultdict,Counter
from functools import lru_cache
import os,sys,subprocess
from math import log,sqrt
from pathlib import Path
import numpy as np
from asked_links import read,write,method,chosen,Model,digest,rng


def comparisons(v,periods):
    sets=[r[2][0][0]for r in v]
    # Smoothed inverse document frequencies over the available reports.
    freq=Counter(w for x in sets for w in {s for s,n in x})
    tf=[Counter(s for s,n in x)for x in sets]
    n=len(v)
    norms=np.zeros(n);m=np.zeros((n,n))
    lookup=defaultdict(list)
    for i,t in enumerate(tf):
        for w in sorted(t):
            z=t[w]*(1+log((n+1)/(freq[w]+1)))
            lookup[w].append((i,z))
            norms[i]+=z*z
    for w in sorted(lookup):
        ix=np.array([i for i,t in lookup[w]])
        z=np.array([t for i,t in lookup[w]])
        m[np.ix_(ix,ix)]+=np.outer(z,z)
    norm=np.sqrt(norms)
    m=1-m/np.outer(norm,norm)
    def change(z,f):return np.abs(z[:,None]-z[None,:])*f
    m+=change(np.array([log(len({a for t,a in x})+1)for x in sets]),1)
    m+=change(np.array([sum(any(c in 'پچژگ' for c in s)for s,n in x)/len(x)for x in sets]),5)
    pp=np.array([periods[r[1]['pin']] for r in v])
    m+=.25*((pp[:,None]!=pp[None,:])&(pp[:,None]!='')&(pp[None,:]!=''))
    pin=np.array([r[1]['pin']for r in v])
    phrase=np.array([digest([t for t,n in x]) for x in sets])
    m[(pin[:,None]==pin[None,:])|(phrase[:,None]==phrase[None,:])]=np.inf
    near=np.argsort(m,axis=1,kind='stable')[:,:50]
    assert np.isfinite(np.take_along_axis(m,near,axis=1)).all()
    return near,m


@lru_cache(maxsize=250000)
def spell(s):
    forms={s}
    if s[0]in 'وف'and len(s)>=4:forms.add(s[1:])
    forms|={w[2:]for w in forms if w.startswith('ال')}
    forms|={w[:-1]for w in forms if w.endswith(('ك','ي'))}
    return frozenset(w for w in forms if len(w)>=2)


def lexical(x):
    return frozenset(a for s,v in x for a in spell(s))


def dump_input(raw,data,near,private):
    model=Model(raw)
    stems=[lexical(r[2][0][0])for r in data]
    values=[sorted({v for t,v in r[2][0][0]})for r in data]
    decoys=sorted([(u,d)for u in range(21,42)for d in range(1,20)if(u,d)!=(31,10)],
                   key=lambda z:digest([str(z[0]),str(z[1]),'27152']))[:99]
    meta=[]; ordinary=[]
    with (private/'units.bin').open('wb')as f:
        def put(x):np.asarray(x,dtype='<i4').tofile(f)
        put([len(data)]);put(decoys)
        for i,(tag,r,versions)in enumerate(data):
            x,y,ix,_=versions[0];n=len(y);cut=(n*3+4)//5
            words=[w for w,c in y];a,mat=model.matrix(words)
            assert len(a)==n
            atoms=sorted({v for w,v in y})
            ids={v:k for k,v in enumerate(atoms)}
            groups=[ids[v]for w,v in y]
            stat=method._groups(y)
            closed=[int(is_marker or is_particle)for k,is_marker,is_particle in stat]
            follow=[i,*near[i]]
            masked=np.zeros((len(atoms),51),dtype=np.uint8)
            memo=defaultdict(list)
            for j,g in enumerate(groups):memo[g].append(j)
            for g,js in memo.items():
                forms=frozenset(s for j in js for s in spell(words[j]))
                for b,unit in enumerate(follow):masked[g,b]=int(not forms.isdisjoint(stems[unit]))
            sel=set(ix);active=[int(j in sel)for j in range(n)]
            initial={j for j in groups[:cut]}
            support=[int(g not in initial and not masked[g,0])for g in groups]
            meta.append(dict(tag=tag,pin=r['pin'],quote=n,cut=cut,values=len(atoms),
                picks=len(ix),late=sum(j>=cut for j in ix),head_fixed=len(initial),
                matched=int(masked[:,0].sum()),unused=sum(support),
                shared_late=sum(not support[j]for j in ix if j>=cut)))
            for q,kind in [(i,'actual'),(near[i,0],'nearest')]:
                donor=data[q][2][0][0]
                s={t for t,v in donor}
                num=set(values[q])
                h1=[j for j,(t,v)in enumerate(y)if v-31 in num]
                h2=[j for j,(t,v)in enumerate(y)if v+10 in num]
                art=sum(y[j][0].startswith('ال')and y[j][0][2:] in s for j in h1)
                suf=sum((y[j][0]+'ي'in s)or(y[j][0].endswith('ي')and y[j][0][:-1]+'ك'in s)for j in h2)
                ordinary.append(dict(tag=tag,kind=kind,source=data[q][0],words=n,
                                     plus=len(h1),article=art,minus=len(h2),suffix=suf))
            swaps=rng(tag+'.tied-27152').integers(1,51,99)
            put([n,cut,len(atoms),len(mat)]);put(groups);put(closed);put(atoms)
            put(a);put(np.clip(mat,-6000000,6000000));put(active);put(swaps)
            for j in follow:
                put([len(values[j])]);put(values[j])
            masked.tofile(f)
    return meta,ordinary,decoys

def prepare(raw,book,out,private):
    data=sorted([q for q in chosen(raw,book,out)if q[1]['panel']=='BH'],key=lambda q:q[0])
    assert len(data)==1287
    periods={r['PIN']:r['Period'].strip() for r in read(raw/'catalog.csv')}
    near,d= comparisons(data,periods)
    print('reports',len(data),flush=True)
    taglist=[]
    for i,ix in enumerate(near):
        taglist.append(dict(tag=data[i][0],donors=' '.join(data[j][0]for j in ix),
                            distances=' '.join(f'{d[i,j]:.7f}'for j in ix)))
    write(out/'asked-tied-matches.csv',taglist)
    meta,ordinary,decoys=dump_input(raw,data,near,private)
    write(out/'asked-tied-inputs.csv',meta)
    write(out/'asked-tied-affixes.csv',ordinary)
    write(out/'asked-tied-offsets.csv',[dict(id=i,up=u,down=d) for i,(u,d)in enumerate(decoys,1)])
    print('prepared',len(meta),flush=True)


def measure(out,private):
    meta=read(out/'asked-tied-inputs.csv')
    other=read(out/'asked-tied-offsets.csv')
    blind={r['tag'].split('.')[1]for r in read(out/'asked-blind.csv')if r['kind']=='candidate'}
    n=len(meta)
    with (private/'stats.bin').open('rb') as f:
        get=lambda size:np.fromfile(f,dtype='<f8',count=size)
        details=get(n*8).reshape(n,8)
        p=get(n*1000).reshape(n,1000)
        compare=get(n*199).reshape(n,199)
        assert not f.read(1)
    assert np.isfinite(details).all() and (np.nanmax(abs(p.mean(axis=1)))<1e-6)
    info=[]
    for m,z,d in zip(meta,p,details):
        moved,k,total,wanted,joins,value,stdev,support=d
        assert bool(support)==bool(np.isfinite(z[0]))
        info.append(dict(tag=m['tag'],early=int(m['pin']in blind),available=int(support),
                         movable=int(moved),selected=int(k),alternatives=int(total),picked=int(wanted),
                         links=int(joins),score=value,sd=stdev,z=z[0]))
    write(out/'asked-tied-cases.csv',info)
    def across(scores,subset):
        ix=defaultdict(list)
        for i,m in enumerate(meta):
            if subset and m['pin']in blind:continue
            ix[m['pin']].append(i)
        vals=[]
        for pin,pos in sorted(ix.items()):
            s=scores[pos];n=np.isfinite(s).sum(axis=0)
            vals.append(np.where(n,np.nansum(s,axis=0)/np.maximum(n,1),np.nan))
        c=np.array(vals)
        return np.isfinite(scores[[i for v in ix.values()for i in v]]).sum(axis=0),np.isfinite(c).sum(axis=0),np.nanmean(c,axis=0)
    results=[];summary=[]
    for exclude in [False,True]:
        sets=[('classes',p),('reports',compare[:,:100]),
              ('offsets',compare[:,[0,*range(100,199)]])]
        for arm,src in sets:
            usable,counts,result=across(src,exclude)
            bad=(counts<30)|~np.isfinite(result)
            hits=bad|(result>=result[0]-1e-10)
            rate=float(hits.mean())if not bad[0] else 1.
            t=dict(exclude=int(exclude),arm=arm,valid=int(usable[0]),works=int(counts[0]),
                   score=result[0],comparisons=len(result)-1,limiting=int(bad[1:].sum()),
                   tail=rate,passes=int(rate<=.05))
            summary.append(t);print(t,flush=True)
            for j,v in enumerate(result):
                results.append(dict(exclude=int(exclude),arm=arm,trial=j,comparisons=int(usable[j]),
                            works=int(counts[j]),score=v,limited=int(bad[j]),tie_or_better=int(hits[j])))
    write(out/'asked-tied-distribution.csv',results)
    write(out/'asked-tied-summary.csv',summary)


def main(raw,book,out,local,prog,where='all'):
    os.umask(0o077)
    if where in ('all','prepare'):prepare(raw,book,out,local)
    if where in ('all','analyze'):
        subprocess.run([prog.resolve(),local/'units.bin',local/'stats.bin'],check=True)
    if where in ('all','analyze','measure'):measure(out,local)


if __name__=='__main__':main(*map(Path,sys.argv[1:6]),*sys.argv[6:])

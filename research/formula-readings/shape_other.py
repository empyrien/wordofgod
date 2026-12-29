"""Transfer without changing the selector, instrument or stops.
python3 -B shape_other.py .work/collection RAW OUT EMPTY_PRIVATE
"""
import csv,sys,ast,io,json,tarfile,os
from pathlib import Path
from collections import Counter,defaultdict
from contextlib import redirect_stdout
import numpy as np
import bab_seams as b
from unspaced import read,write
from shape_run import positions

N=9999
SEED=27190
KEYS=('target','light','unlike','centre','genuine')


def rawtexts(folder,pins):
    x=set(pins)
    for p in sorted(folder.glob('original-*.tar')):
        with tarfile.open(p)as f:
            for h in f:
                if not h.name.endswith('.txt'):continue
                k=Path(h.name).stem
                if k in x:
                    x.remove(k)
                    yield k,f.extractfile(h).read().decode('utf-8-sig')
    # Missing material remains present in the eligibility log.


def run_frozen(d,ref,where):
    before=Path.cwd()
    where.mkdir()
    logged=io.StringIO()
    try:
        os.chdir(where)
        with redirect_stdout(logged):result=b.run(d,ref)
    finally:
        os.chdir(before)
    return ast.literal_eval(logged.getvalue())if logged.getvalue().strip()else {},result


def order_scores(phrases,bond,rng,n=N):
    """Score row zero in received order. All other rows are independent
    random permutations of consecutive blocks including each last partial block.
    Reuse no boundary across books. Keep the edges between shuffled blocks.
    """
    out=np.zeros(n+1)
    last=prev=None
    for i in range(0,len(phrases),6):
        g=phrases[i:i+6]
        a=np.arange(len(g))
        ix=np.tile(a,(n+1,1))
        rng.permuted(ix[1:],axis=1,out=ix[1:])
        val=np.array([[bond(x[-1],y[0])for y in g]for x in g])
        out+=val[ix[:,:-1],ix[:,1:]].sum(axis=1)
        if last is not None:
            connect=np.array([[bond(x[-1],y[0])for y in g]for x in prev])
            out+=connect[last,ix[:,0]]
        prev=g;last=ix[:,-1]
    obs=sum(bond(x[-1],y[0])for x,y in zip(phrases,phrases[1:]))
    assert abs(out[0]-obs)<1e-8
    return out


def summary(values):
    avg=float(values[1:].mean())
    n=int((values[1:]>=values[0]-1e-9).sum())
    return dict(total=round(float(values[0]),8),mean=round(avg,8),
            gain=round(float(values[0])-avg,8),tail=n,p=(n+1)/len(values))


def reference(words,cursor,choices):
    # Use uninterrupted prose. On exhaustion of the reference, start over
    # before a piece, and put no score on the seam across the boundary.
    sets=[[]]
    for phrase in choices:
        k=len(phrase)
        if cursor+k>len(words):
            sets.append([]);cursor=0
        sets[-1].append(words[cursor:cursor+k])
        cursor+=k
    return [x for x in sets if x],cursor


def pool(booksets,judge,prose):
    tab=[];details=[]
    for panel in ('BH','BB','AB'):
        books=sorted(h for h in booksets if h.startswith(panel))
        for j,key in enumerate(KEYS):
            rng=np.random.default_rng(SEED+j)
            total=np.zeros(N+1)
            ctr=cursor=0
            indiv=[]
            for h in books:
                if key=='genuine':
                    lists,cursor=reference(prose,cursor,booksets[h]['target'])
                else:lists=[booksets[h][key]]
                v=np.zeros(N+1);m=0
                for ps in lists:
                    v+=order_scores(ps,judge,rng)
                    m+=max(0,len(ps)-1)
                details.append(dict(panel=panel,pin=h,arm=key,joins=m,**summary(v)))
                total+=v;ctr+=m
                indiv.append((v[0]-v[1:].mean(),h,v))
            if indiv:
                gain,h,best=max(indiv,key=lambda z:z[:2])
                leave=summary(total-best)
                tab.append(dict(panel=panel,arm=key,works=len(books),joins=ctr,
                         **summary(total),n_positive=sum(y[0]>1e-8 for y in indiv),
                         top=h,top_gain=round(float(gain),8),after_top_p=leave['p']))
    return tab,details

def main(folder,raw,out,priv):
    priv.mkdir(parents=True,exist_ok=True)
    assert not any(priv.iterdir())
    records=read(raw/'records.csv')
    fam={r['pin']:r['family']for r in records}
    exclude={fam[h]for h in ('BH00002','BH00005')}
    best={}
    for r in records:
        k=r['panel'],r['family']
        if k[1]in exclude:continue
        pair=-int(r['words']),r['pin']
        best[k]=min(pair,best.get(k,pair))
    reps={h for n,h in best.values()}
    ref=b.cola(dict(rawtexts(folder,{'BH00005'}))['BH00005'])
    cut=len(ref)*4//5
    judge=b.judge(ref[:cut]);prose=sum(ref[cut:],[])
    logs={};starts=[];booksets={};single=[]
    for h,s in rawtexts(folder,reps):
        d=b.cola(s)
        target=b.select(d)
        why='short'if len(target)<6 else 'pooled_only'if len(target)<30 else 'full'
        count=sum(map(len,target))
        if why=='full'and count>len(prose):why='beyond_control'
        logs[h]=[why,len(d),len(target),count]
        if len(target)<6:continue
        booksets[h]=dict(target=target,light=b.select(d,b.LIGHT),unlike=b.select(d,like=False),
                         centre=b.select(d,alif=False))
        if len(target)<30:continue
        starts.extend(dict(pin=h,**z) for z in positions(d,target))
        p,stop=run_frozen(d,ref,priv/h)
        single.append(dict(pin=h,family=fam[h],pieces=len(target),words=count,
               target=p.get('target',''),genuine=p.get('real prose',''),light=p.get('light twins',''),
               unlike=p.get('unlike twins',''),centre=p.get('wrong centre',''),outcome=stop))
    forms=[]
    for h,y in sorted(fam.items()):
        val=('excluded_family'if y in exclude else 'not_selected'if h not in reps else 'absent')
        tag,k,m,n=logs.get(h,(val,'','',''))
        forms.append(dict(pin=h,family=y,choice=tag,units=k,pieces=m,words=n))
    groups=Counter(r['pin'][:2] for r in single if r['target']!='')
    for r in single:
        k=groups[r['pin'][:2]]
        r['tested']=k
        r['adjusted']=min(1,round(k*r['target'],7))if r['target']!='' else ''
    write(out/'shape-status.csv',forms)
    if single:write(out/'shape-single.csv',sorted(single,key=lambda x:x['pin']))
    if starts:write(out/'shape-other-positions.csv',starts)
    print(groups,Counter((d['pin'][:2],d['choice'])for d in forms),flush=True)
    pooled,by=pool(booksets,judge,prose)
    write(out/'shape-pool.csv',pooled)
    write(out/'shape-by-work.csv',by)
    for z in pooled:print(z['panel'],z['arm'],z['works'],z['p'],z['after_top_p'])


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

"""Original and expanded supply controls, same samples for all three readers."""
import csv,sys,math
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import numpy as np
from maps import read,save
from rebuild import LANG,FAMILIES,SHIFTS
from calibration import SCALE,train_reader
from sequence import build,units
from supply import samples,score

MODELS=['primary','second','sequence']
def compare(raw,tmp):
    v,f,w,b,end,meta=read(raw,tmp)
    data=list(samples(tmp,meta,w,b,500))
    assert len(data)==6000
    z=np.array([r['ids'][:16]for r in data],dtype=np.uint32)
    ok=((np.array([r['mask']for r in data],dtype=np.uint32)[:,None]>>SHIFTS)&1).astype(bool)
    summary=[];allrows=[];tables={}
    for which in MODELS:
        dest=tmp/which
        with (dest/'maxima.csv').open()as g:
            mx=defaultdict(list)
            for row in csv.DictReader(g):
                kind=row['family'];assert int(row['map'])==len(mx[kind])
                mx[kind].append(max(int(row['ar']),int(row['fa']))/(SCALE*math.sqrt(int(row['qualified']))))
        dist={k:np.array(sorted(scores))for k,scores in mx.items()}
        rows=[r.copy()for r in data]
        for lang in LANG:
            if which=='sequence':
                d=build(w,b,meta,f,lang)
                for r,x in zip(rows,units(d(z,ok)),strict=True):r[lang]=int(x)
            else:
                d=lru_cache(maxsize=100000)(train_reader(which,w,b,meta,f,lang))
                for r in rows:r[lang]=score(d,r['ids'],r['mask'])
            del d
        for r in rows:
            r.pop('ids')
            k=r['trial'];kind=r['reference'];a=mx[kind]
            val=max(r[g]for g in LANG)/(SCALE*math.sqrt(r['mask'].bit_count()))
            rank=1+len(a)-int(np.searchsorted(dist[kind],val-1e-12))-int(a[k]>=val-1e-12)
            win=int(val>a[k]+1e-12)
            r.update(score=round(val,10),best_unchanged=round(a[k],10),won=win,rank=rank,
                     passed=int(win and rank/len(a)<=.01 and val>0))
            allrows.append(dict(model=which,**r))
        before=[r for r in rows if r['trial']<=100]
        if which!='sequence':
            with (tmp/which/'supplied.csv').open()as g:
                rr=list(csv.DictReader(g))
                for old,new in zip(rr,before,strict=True):
                    assert old=={k:str(v)for k,v in new.items()}
        tables[which]=rows
        print(which,'finished',flush=True)
    for lang in LANG:
        for kind in FAMILIES:
            for condition in ['prose','stride','shuffle']:
                for prior in [True,False]:
                    ix=[i for i,r in enumerate(data)if r['language']==lang and r['reference']==kind
                        and r['condition']==condition and (r['trial']<=100)==prior]
                    n=len(ix);assert n==(100 if prior else 400)
                    for model in MODELS:
                        rs=[tables[model][j]for j in ix];yes=sum(r['passed']for r in rs)
                        base=[tables['primary'][j]['passed']for j in ix]
                        gains=sum(r['passed']and not x for r,x in zip(rs,base))
                        losses=sum(x and not r['passed']for r,x in zip(rs,base))
                        assert sum(base)+gains-losses==yes
                        summary.append(dict(language=lang,reference=kind,condition=condition,
                               split='same'if prior else 'additional',trials=n,model=model,won=sum(r['won']for r in rs),
                               passed=yes,gained=gains,lost=losses,
                               valid=int(yes>=n*.8 if condition=='prose'else yes<=n*.05)))
    target=tmp/'sequence'
    save(target/'recovery.csv',summary);save(target/'supplied.csv',allrows)
    for r in summary:
        if r['model']=='sequence':print(r['language'],r['reference'],r['condition'],r['split'],r['passed'],r['valid'])
if __name__=='__main__':compare(*map(Path,sys.argv[1:]))

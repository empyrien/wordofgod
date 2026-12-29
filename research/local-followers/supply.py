"""Plant one passage at an eligible location under a control map and change no competing scores."""
import sys,csv,math
from random import Random
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from maps import read,save
from rebuild import LANG,FAMILIES,index
from calibration import starts,paragraphs,train_reader,SCALE

def samples(tmp,meta,w,b,stop=100):
    for lang in LANG:
        src=list(paragraphs(w,b,meta,'test',lang))
        draw=starts(src,47)
        for kind in FAMILIES:
            x,a=index(tmp,kind)
            for k,off,n,h in x[1:stop+1]:
                rng=Random(2708271+10000*LANG.index(lang)+1000*FAMILIES.index(kind)+k)
                works=defaultdict(list)
                for j,t in enumerate(a[off:off+n,0].tolist(),off):works[t].append(j)
                assert len(works)==h
                dest=rng.choice(sorted(works))
                i=rng.choice(works[dest])
                z=draw(rng)
                y=z[:24]if rng.choice([True,False])else z[-24:]
                scramble=y.copy()
                rng.shuffle(scramble)
                for condition,text in (('prose',y),('stride',z[::2]),('shuffle',scramble)):
                    assert len(text)==24
                    yield dict(language=lang,reference=kind,trial=k,condition=condition,
                        work=meta[dest][0],window=i,mask=int(a[i,2]),
                        ids=text,text_sha256=sha256(' '.join(map(str,text)).encode()).hexdigest())

def score(d,x,code):
    return sum(d(x[k],x[k+1])for k in range(15)if code&(1<<(14-k)))

def main(raw,tmp,which):
    v,f,w,b,end,meta=read(raw,tmp)
    dest=tmp/which
    mx=defaultdict(list)
    for z in csv.DictReader((dest/'maxima.csv').open()):
        kind=z['family']
        assert int(z['map'])==len(mx[kind])
        mx[kind].append(max(int(z['ar']),int(z['fa']))/(SCALE*math.sqrt(int(z['qualified']))))
    data=list(samples(tmp,meta,w,b))
    for lang in LANG:
        d=lru_cache(maxsize=100000)(train_reader(which,w,b,meta,f,lang))
        for r in data:r[lang]=score(d,r['ids'],r['mask'])
        del d
    for r in data:
        marks=r.pop('ids')
        assert len(marks)==24
        k=r['trial']
        family=mx[r['reference']]
        total=max(r['ar'],r['fa'])/(SCALE*math.sqrt(r['mask'].bit_count()))
        rank=1+sum(val>=total-1e-12 for j,val in enumerate(family)if j!=k)
        win=int(total>family[k]+1e-12)
        r.update(score=round(total,10),best_unchanged=round(family[k],10),won=win,rank=rank,
                 passed=int(win and rank/len(family)<=.01 and total>0))
    assert len(data)==1200
    out=[]
    for lang in LANG:
        for kind in FAMILIES:
            for setting in ('prose','stride','shuffle'):
                rows=[r for r in data if r['language']==lang and r['reference']==kind and r['condition']==setting]
                assert len(rows)==100
                yes=sum(r['passed']for r in rows)
                out.append(dict(language=lang,reference=kind,condition=setting,trials=len(rows),
                                won=sum(r['won']for r in rows),passed=yes,valid=int(
                                    yes>=80 if setting=='prose'else yes<=5)))
    save(dest/'supplied.csv',data)
    save(dest/'recovery.csv',out)

if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])

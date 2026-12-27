"""Two fixed high-hamza readings. No output strings in the data files.
python3 -B asked_high.py RAW AQDAS_XHTML OUT
"""
import sys
from pathlib import Path
from hashlib import sha256
from statistics import median
from functools import lru_cache
from asked_yield import read,write,method,pair,exchanges


@lru_cache(maxsize=260000)
def alt(t,one):
    return pair(t.replace('ھ','ه').replace('ٴ','ء' if one else ''))


def digest(z):return sha256(' '.join(z).encode()).hexdigest()


def cases(raw,book,out):
    old={(r['panel'],r['pin'],int(r['id'])):r for r in read(out/'asked-yield.csv')}
    for g,h,j,lang,a,b in exchanges(raw,book):
        if g not in ('BH','BH50'):continue
        rec=old[g,h,j]
        versions=[]
        for one in (1,0):
            x=[alt(t[-1],one)for t in a];y=[alt(t[-1],one)for t in b]
            err=sum(not n for w,n in x+y)
            ix=method.extract(x,y) if not err else []
            z=[y[i][0]for i in ix]
            pos=' '.join(b[i][1]for i in ix)
            if not int(rec['invalid']):
                assert not err and pos==rec['positions'] and digest(z)==rec['sha256']
            versions.append((x,y,ix,dict(err=err,n=len(ix),unique=len(set(z)),
                 touch=sum(i+1==k for i,k in zip(ix,ix[1:])),sha256=digest(z),where=pos)))
        i1=set(versions[0][2]);i0=set(versions[1][2])
        s=dict(panel=g,pin=h,id=j,lang=lang,question=len(a),answer=len(b),
               previous=int(not int(rec['invalid'])),kept=len(i0&i1),either=len(i0|i1),
               identical=int(i0==i1),lost=len(i1-i0),gained=len(i0-i1))
        for label,(*_,v)in zip(['one','zero'],versions):
            s.update({label+'_'+k:x for k,x in v.items()})
        yield s,versions,a,b


def run(raw,book,out):
    rows=[r for r,*_ in cases(raw,book,out)]
    write(out/'asked-high.csv',rows)
    totals=[]
    for g in ['BH','BH50']:
        full=[r for r in rows if r['panel']==g]
        for label in ['one','zero']:
            keep=[r for r in full if not r[label+'_err']]
            n=[r[label+'_n']for r in keep]
            good=[r for r in keep if r[label+'_n']>=12]
            r=dict(panel=g,reading=label,pairs=len(full),usable=len(keep),
                  works=len({r['pin']for r in keep}),median=median(n),
                  distinct=median(r[label+'_unique']for r in keep),
                  long=len(good),different=sum(1-r['identical']for r in good),
                  union=sum(r['either']for r in good),common=sum(r['kept']for r in good),
                  unique_readings=len({r[label+'_sha256']for r in good}),
                  previously_valid=sum(r['previous']for r in good))
            print(r);totals.append(r)
    write(out/'asked-high-size.csv',totals)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

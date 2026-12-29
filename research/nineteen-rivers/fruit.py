"""Both directions around every form containing the letters n-t-f.
python3 -B fruit.py RAW COLLECTION OUT [plural]
"""
import sys,re
from pathlib import Path
from collections import Counter,defaultdict
from bisect import bisect_left,bisect_right
from itertools import accumulate,groupby
from springs import fold,read,write
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'partial-inventory'))
from inventory import records,paragraphs,normalize

P={'seed':'نطف','tree':'شجر','fruit':'ثمر','start':'اولظهور','nine':'تسع|نهم|نهماه',
   'month':'شهر|اشهر|شهور|ماه','six':'سته|ستته|شش',
   'complete':'كمل|كمال|تكميل|اكمال|تمام|اتمام|مكمل|اكتمل',
   'mature':'بلوغ|بلغ|بالغ|نضج|رسيد|بالغه|پخت','pick':'چين|جني|اقتطف|قطف',
   'islam':'اسلام','place':'مقامنطف'}


def coords(w):
    s=''.join(w).replace('ة','ه')
    e=list(accumulate(map(len,w),initial=0))
    return {k:sorted(set(bisect_right(e,m.start())-1 for m in re.finditer(p,s)))
            for k,p in P.items()}


def digits(collection,found):
    for h,meta,t in records(collection):
        if h not in found:continue
        dig=[]
        n=0
        for p in paragraphs(t):
            for m in re.finditer(r'\d+',p):
                dig.append(n+len(normalize(p[:m.start()]).split()))
            n+=len(normalize(p).split())
        assert n==found[h][0]
        for r in found[h][1]:
            at=r['word']-1
            r['digit']=' '.join(str(i-at) for i in dig if abs(i-at)<=100)


def main(raw,collection,out,version=None):
    group='fruit'
    if version:
        assert str(version)=='plural'
        P.update(tree='شجا?ر',fruit='ثما?ر',seed='نطا?ف')
        group='plural'
    found={}
    rows=[]
    counts=defaultdict(Counter)
    with (raw/'forms.tsv').open() as f:
        for h,ll in groupby(f,key=lambda s:s[:7]):
            if h[:2] not in ['BB','BH']:continue
            pts=[(int(p),j,fold(x)) for _,p,*ww in (l.split() for l in ll)
                 for j,x in enumerate(ww,1)]
            if not pts:continue
            w=[x for _,_,x in pts]
            g=h[:2]
            counts[g]['works']+=1
            counts[g]['words']+=len(pts)
            if 'نطف' not in ''.join(w):continue
            d=coords(w)
            found[h]=len(pts),[]
            for i in d['seed']:
                rel={k:[z-i for z in u if abs(z-i)<=100] for k,u in d.items()}
                def span(keys,reverse):
                    sets=[rel[k] for k in keys]
                    if not all(sets):return False
                    if reverse is not None:
                        return all(any(0<(-v if reverse else v)<=100 for v in t) for t in sets)
                    # Include windows straddling the seed whose full span is <= 100.
                    return any(all(any(a<=v<=a+100 for v in t) for t in sets)
                               for a in {0,*[b for t in sets for b in t if b<0]})
                detail={}
                for kind,keys in [('pair',['fruit','tree']),('triple',['fruit','tree','start']),('first',['start'])]:
                    for name,reverse in [('after',False),('before',True),('either',None)]:
                        k=kind+'_'+name
                        detail[k]=int(span(keys,reverse))
                        counts[g][k]+=detail[k]
                counts[g]['events']+=1
                r=dict(work=h,word=i+1,at='%d.%d'%pts[i][:2],form=w[i],**detail,
                       **{k:' '.join(map(str,t)) for k,t in rel.items()},digit='')
                rows.append(r);found[h][1].append(r)
            if h=='BB00001':
                j=next(i for i,x in enumerate(pts) if x[:2]==(202,184))
                print('earlier',[(k,[(p,l)for p,l,x in pts[:j]if p>=200 and k in x])
                                  for k in ('نطف','اول','اسلام')])
    digits(collection,found)
    tab=[dict(author=g,**z)for g,z in counts.items()]
    print(tab)
    for name,t in [('rates',tab),('words',rows)]:
        write(out/(group+'-'+name+'.csv'),' '.join(t[0]),t)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

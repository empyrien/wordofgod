"""Search four written forms, counting locations and the numerical expressions near them."""
from collections import Counter,defaultdict
from functools import lru_cache
from expressions import HERE,records,paragraphs,normalize,Path,sys,NUM,numbers,prefixes,SLOTS,json

@lru_cache(maxsize=200000)
def kinds(x):
    ans=set()
    if len(x)<4:return ()
    for tail in range(1+int(x.endswith('ا') and len(x)>=5)):
        stem=x[:-1] if tail else x
        if stem[:-4] not in prefixes or set(stem[-4:])-SLOTS:continue
        for z,(i,a) in enumerate([(1,'ا'),(2,'ا'),(2,'ي'),(0,'ا')]):
            form=stem[-4:]
            if form[i]==a:ans.add((form[:i]+form[i+1:],tail,z))
    return tuple(sorted(ans))

def count(w):
    ind=defaultdict(list)
    for i,x in enumerate(w):
        for r,t,z in kinds(x):
            entries=ind[r,t]
            for j,q in reversed(entries):
                if i-j>6:break
                if q!=z and w[j]!=x:yield j,i,r,t,q,z
            entries.append((i,z))

def near(w,j,i):
    for h in range(max(0,j-10),min(i+11,len(w))):
        n=numbers.get(w[h])
        if h in (i,j) or not n:continue
        if h+1<len(w) and w[h+1] in ('عشر','عشرة','عشره'):continue
        if n==10 and h and w[h-1] in numbers:continue
        yield h+1,n

def trace(f):
    counts=Counter()
    rows=[]
    for k,m,raw in records(f):
        for p,s in enumerate(paragraphs(raw),1):
            w=normalize(s).split()
            for j,i,r,t,q,z in count(w):
                counts[k[:2]+str(q)+str(z)]+=1
                cues=list(near(w,j,i))
                if cues:
                    # Positions are one-based. Nearest nine first, then remaining numbers in order.
                    loc=[(max(j+1-h,0,h-i-1),h) for h,n in cues if n==9]
                    rows.append([k,p,j+1,i+1,r,t,q,z,min(loc)[1] if loc else None,cues])
    return dict(counts=dict(sorted(counts.items())),rows=sorted(rows))
def summary(d):
    for cat in ('BB','BH'):
        for shift in (True,False):
            n=sum(x for tag,x in d['counts'].items() if tag[:2]==cat and ('2' in tag)==shift)
            group=[row for row in d['rows'] if row[0][:2]==cat and (2 in row[6:8])==shift]
            sums=[sum(any(c==a for h,c in r[-1]) for r in group) for a in range(1,11)]
            nine=[r for r in group if r[-2]]
            print(cat,shift,n,len(group),sums,len(set(r[0] for r in nine)))
            print([(r[0],r[1],r[4],r[6:8]) for r in nine][:40])
if __name__=='__main__':
    assert list(count('العالم و العليم'.split()))==[(0,2,'علم',0,0,2)]
    assert (0,1,'فضل',1,2,1) in count('فضيلا فضالا'.split())
    assert not list(count('فضيل س س س س س س فضال'.split()))
    assert list(near('جليل تسعة عشر جلال'.split(),0,3))==[]
    d=trace(Path(sys.argv[1]))
    p=HERE/'pairs.json'
    data=json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n'
    if '--create' in sys.argv:
        with p.open('x') as out:out.write(data)
    else:assert p.read_text()==data
    summary(d)

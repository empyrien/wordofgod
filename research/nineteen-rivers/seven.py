"""Seven literal forms compared to the Summary and the numbered gates.
python3 -B seven.py RAW OUT
No explicit short vowels, no assumed semantic matches.
"""
import sys,re,random
from bisect import bisect_right
from collections import Counter,defaultdict
from pathlib import Path
from functools import lru_cache
from itertools import groupby
from positions import MASTER,UNITS,read,write,root,fold,raw_text

COLUMNS=('opening','closing_1','closing_2','closing_3')
CONJ=('و','ف')
SEED=134277


@lru_cache(maxsize=20000)
def shapes(key):
    x,y,z=key
    return ('ا'+key,x+y+'ا'+z,x+'ا'+y+z,x+y+'ي'+z,'مت'+key,'م'+key,'م'+key)


def summary():
    rows=[]
    for r in read(MASTER):
        words=tuple(fold(r[col]) for col in COLUMNS)
        for variant,index in [('opening',0),('last',3)]:
            key=root(words[index],index==0)
            target=shapes(key)[:4] if key else ('',)*4
            ok=[int(x==y and bool(y)) for x,y in zip(words,target)]
            rows.append(dict(row=int(r['row']),source=variant,base=key,eligible=int(bool(key)),
                        first=ok[0],second=ok[1],third=ok[2],fourth=ok[3],all_four=int(all(ok)),
                        any_order=int(bool(key) and sorted(words)==sorted(target))))
    return rows


@lru_cache(maxsize=250000)
def tokens(t,attached,alif):
    parts=[t]
    if attached and t.startswith(CONJ):parts.append(t[1:])
    for s in parts[:]:
        if s.startswith('ال'):parts.append(s[2:])
    if alif:
        parts.extend(s[:-1] for s in parts[:] if s.endswith('ا'))
    return frozenset(s for s in parts if len(s) in (4,5))


def walk(w):
    """Starting words give all possible bases. Keep only the earliest spread end per start."""
    for alif in (0,1):
        opts=[tokens(t,j==0 or w[j-1] not in CONJ,alif) for j,t in enumerate(w)]
        index=defaultdict(list)
        for j,group in enumerate(opts):
            for t in group:index[t].append(j)
        for j,group in enumerate(opts):
            for t in sorted(group):
                if len(t)==4 and t[0]=='ا':
                    key=t[1:]
                    target=shapes(key)
                    tests=[('first4',target[:4]),('all7',target)]
                elif len(t)==5 and t.startswith('مت'):
                    key=t[2:]
                    target=shapes(key)
                    tests=[('last2shapes',target[4:6]),('last3',target[4:])]
                else:continue
                for name,terms in tests:
                    at=[j]
                    for s in terms[1:]:
                        i=at[-1]+1
                        if i<len(w) and w[i] in CONJ:i+=1
                        if i==len(w) or s not in opts[i]:break
                        at.append(i)
                    if len(at)==len(terms):
                        yield alif,name,key,tuple(at)
                if t==target[0]:
                    at=[j]
                    for s in target[1:]:
                        avail=index.get(s,())
                        z=bisect_right(avail,at[-1])
                        if z==len(avail) or avail[z]-j>=70:break
                        at.append(avail[z])
                    if len(at)==7:yield alif,'seven_in_70',key,tuple(at)


def collect(raw):
    for k,g in groupby((line.split() for line in (raw/'forms.tsv').open() if line.strip()),lambda row:row[0]):
        if not k.startswith(('BH','BB','AB')):continue
        where=[]
        words=[]
        for h,p,*w in g:
            where.extend(f'{p}.{i}' for i in range(1,len(w)+1))
            words.extend(fold(v) for v in w)
        for mode,rule,key,indices in walk(words):
            yield dict(work=k,alif=mode,rule=rule,base=key,
                       locations=' '.join(where[i] for i in indices),width=indices[-1]-indices[0]+1)


def gates(raw,table):
    w=raw_text(raw,'BB00003')
    h=read(UNITS)
    for i,t in enumerate(h):
        if t['eligible']!='True' or i+1==len(h):continue
        assert t['sections']=='1 2 3 4'
        u,g=map(int,re.findall(r'\d+',t['label']))
        a,b=int(t['marker']),int(h[i+1]['marker'])
        row=19*(u-1)+g
        hits=defaultdict(list)
        prev=''
        for p in range(a,b):
            for j,v in enumerate(w.get(p,[]),1):
                s=fold(v)
                for x in tokens(s,prev not in CONJ,0):hits[x].append(f'{p}.{j}')
                prev=s
        yield row,a,b-1,hits


def groups(raw,tab):
    src=list(gates(raw,tab))
    rows=[]
    scores=[]
    for k in ('opening','last'):
        cells=[r['base'] for r in tab if r['source']==k]
        bins=defaultdict(list)
        for row,p,q,hits in src:
            key=cells[row-1]
            unit=(row-1)//19
            cache={}
            for key2 in set(cells[unit*19:unit*19+19]):
                a,b=shapes(key2)[4:6] if key2 else ('','')
                u=int(a in hits)
                v=int(b in hits)
                cache[key2]=(u,v,u*v)
            bins[unit].append((row-1,cache))
            terms=shapes(key) if key else ('',)*7
            slots=[' '.join(hits.get(t,[])) for t in terms[:6]]
            rows.append(dict(source=k,row=row,start=p,end=q,base=key,eligible=int(bool(key)),
                      **{f'grade{t+1}':z for t,z in enumerate(slots)}))
        rng=random.Random(SEED)
        def count(c):
            vals=[cache[c[i]] for u in bins for i,cache in bins[u]]
            return tuple(map(sum,zip(*vals)))
        actual=count(cells)
        sims=[]
        for _ in range(9999):
            alt=cells.copy()
            for j in range(0,361,19):alt[j:j+19]=rng.sample(cells[j:j+19],19)
            sims.append(count(alt))
        for i,name in enumerate(('fifth','sixth_or_seventh','both')):
            n=sum(a[i]>=actual[i] for a in sims)
            scores.append(dict(source=k,rule=name,n=len(src),observed=actual[i],
                     mean=round(sum(a[i] for a in sims)/9999,5),draws=9999,at_least=n,
                     p=(n+1)/10000,adjusted=min(1,3*(n+1)/10000)))
    return rows,scores


def verify():
    t='اوحد وحاد واحد وحيد متوحد موحد موحد'.split()
    assert shapes('وحد')==tuple(t)
    r=list(walk(t))
    assert len(r)==10
    check=lambda w:sum(q[1]=='all7' for q in walk(w))
    assert check(t)==2 and check(t[:-1])==0
    assert check([s+'ا' for s in t])==1
    assert check([t[0]]+['وال'+s for s in t[1:]])==2
    assert check(' و '.join(t).split())==2
    assert check(t[:4]+['من']+t[4:])==0
    assert len([q for q in walk(t[:4]+['من']+t[4:]) if q[1]=='seven_in_70'])==2
    assert not any(q[1]=='seven_in_70' for q in walk(t[:4]+['من']*64+t[4:]))
    assert not check('اوحد و دحاد و واحدو وحيد و متوحد و موحد و موحد'.split())


def main(raw,out):
    verify()
    out.mkdir(exist_ok=True,parents=True)
    rows=summary()
    for k in ('opening','last'):
        print(k,[sum(r[z] for r in rows if r['source']==k)
                 for z in ('eligible','first','second','third','fourth','all_four','any_order')])
    g,s=groups(raw,rows)
    for t in s:print(*t.values(),flush=True)
    events=list(collect(raw))
    c=Counter((r['work'][:2],r['alif'],r['rule']) for r in events)
    counts=[dict(author=h,alif=a,rule=k,total=c[h,a,k],
              works=len({r['work'] for r in events if (r['work'][:2],r['alif'],r['rule'])==(h,a,k)}))
            for h in ('BB','BH','AB') for a in (0,1)
            for k in ('first4','last2shapes','last3','all7','seven_in_70')]
    for name,rs in [('rows',rows),('gates',g),('scores',s),('events',events),('counts',counts)]:
        if rs:write(out/('seven-'+name+'.csv'),' '.join(rs[0]),rs)
    print(c)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

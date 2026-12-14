"""Freeze proposed words using prefixes or sorted numeric hints. No answers emitted."""
import hashlib, json, csv, sys, re
from collections import defaultdict,Counter
from pathlib import Path
from functools import lru_cache
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import records,paragraphs,normalize
exposed=set((HERE/'exposed.txt').read_text().splitlines())
alpha='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
ab={c:(i%9+1)*10**(i//9) for i,c in enumerate(alpha)}
ab.update({'ء':1,'ة':5,'پ':2,'چ':3,'ژ':7,'گ':20,'ؤ':6,'ئ':10})
@lru_cache(None)
def val(w):
    try:return sum(ab[c] for c in w)
    except KeyError:return -1
rows=list(csv.reader((HERE/'names.csv').open(encoding='utf-8')))[1:]
assert len(rows)==361
nouns=defaultdict(list)
keys=set()
series=defaultdict(list)
for i,row in enumerate(rows):
    nouns[val(row[5])].append((i+1,row[5]))
    keys.update([row[4],row[6]])
    if i%19<16:
        for col in range(4,9):
            seq=tuple(r[col] for r in rows[i:i+4])
            if len(set(seq))==4:series[seq[:2],col].append((i+1,seq[2:]))
assert nouns[10]==[(51,'حب'),(163,'ود')]
def pick(lo,hi):
    z=nouns.get(lo,[])
    y=nouns.get(hi,[])
    if lo!=hi and len(z)==len(y)==1:z=sorted(z+y)
    elif lo!=hi or len(z)!=2:return None
    if z[0][1]==z[1][1]:return None
    return [v[0] for v in z],[v[1] for v in z]
def bare(w):
    return w[2:] if w.startswith('ال') and len(w)>2 else ''
def after(w,i):
    if i>=len(w):return None
    if w[i]=='و' and i+1<len(w):return (w[i+1],i+1)
    if w[i].startswith('و') and len(w[i])>1:return (w[i][1:],i)
def frame(w,i,join):
    if i>=len(w):return None
    z=after(w,i) if join else (w[i],i)
    if z and bare(z[0]):return bare(z[0]),z[1]
def digest(t):
    return hashlib.sha256(t.encode()).digest()
def read(f):
    ignore=set();catalogue=[];counts=Counter()
    for pin,_,raw in records(f):
        if pin.startswith('BB') or pin in exposed:
            for p in paragraphs(raw):
                s=normalize(p)
                ignore.add(digest(s))
                if pin.startswith('BH'):
                    for t in s.split():
                        b=bare(t) or (bare(t[1:]) if t.startswith("و") else "")
                        if b:counts[b]+=1
        else:catalogue.append((pin,raw))
    return ignore,sorted(catalogue),counts
def eligible(db,reserve):
    ignore,catalogue,_=db
    seen=set(ignore)
    for pin,raw in catalogue:
        if (pin[-1] in '89')!=reserve:continue
        for n,p in enumerate(paragraphs(raw),1):
            t=normalize(p)
            h=digest(t)
            if not t or n==1 or h in seen:continue
            seen.add(h)
            yield pin,n,t.split()
def predict(w,c):
    prev=None
    for i,t in enumerate(w):
        x=t if t in keys else bare(t)
        if x in keys:
            if prev and prev[1]!=x and i-prev[0]<=12:
                j,y=prev
                gap=abs(val(x)-val(y))
                chosen=pick(gap,gap)
                if chosen:
                    cue=any(re.search('عدد|شماره|حساب|اسم|رقم',tok) for tok in w[max(0,j-12):i+1])
                    yield ['A' if cue else 'A0',i+1,[y,x],gap,*chosen]
            if not prev or prev[1]!=x:prev=(i,x)
            else:prev=(i,x)
        a=bare(t)
        if not a:continue
        for join in (False,True):
            z=frame(w,i+1,join)
            if not z:continue
            b,j=z
            c['joined' if join else 'plain']+=1
            found=set()
            for col in range(4,9):
                o=series.get(((a,b),col),[])
                if len(o)==1:
                    start,pair=o[0]
                    if pair in found:continue
                    found.add(pair)
                    yield ['B',j+1,[a,b],[int(join),col],[start+2,start+3],list(pair)]
            if join:
                hint=sorted([val(a),val(b)])
                chosen=pick(*hint)
                if chosen:
                    yield ['C=' if hint[0]==hint[1] else 'C',i+1,[],hint,*chosen]
def verify_table(f):
    ps=paragraphs(next(records(f,'BB00016'))[2])
    for i,row in enumerate(rows):
        u,g=divmod(i,19)
        n=47+20*u+g
        w=normalize(ps[n-1]).split()
        k=w.index('فوق')
        st=k+2+(w[k+2] in ['ذا','ذي'])
        assert w[k-3:k-1]==['قل','الله'] and w[k+1]=='كل' and w[st+1]=='لن'
        assert row==[str(i+1),str(u+1),str(g+1),str(n),w[k-1],w[st],*[s.removesuffix('ا') for s in w[-3:]]]
def run(f,reserve=False):
    verify_table(f)
    db=read(f);c=Counter()
    out=[];seen=set()
    for pin,n,w in eligible(db,reserve):
        seen.add(pin)
        c['paragraphs']+=1
        for label,*rest in predict(w,c):
            out.append([pin,n,label,*rest])
            c[label]+=1
    c['records']=len(seen)
    return {'counts':dict(c),'predictions':out}
def archive(file,data):
    b=(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
    if file.exists():assert b==file.read_bytes(),file
    else:file.write_bytes(b)
    print(file.name,len(b),hashlib.sha256(b).hexdigest())
if __name__=='__main__':
    d=run(Path(sys.argv[1]))
    print(d['counts'])
    for k in ['A','A0','B','C=','C']:print(k,next((r for r in d['predictions'] if r[2]==k),None))
    archive(HERE/'predictions.json',d)

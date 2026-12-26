"""A selected example, including every variation in joins-plan.md and all-nine.md.
python3 -B nine.py RAW DOCS BASE NEW OUT
"""
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
from material import corpus,agreement,U,table,HERE,Path,sys,store,Counter,scan
from ranking import lexicon,Matrix
from anchors import anchored,make
from stress import files,inv
import json

H='BH00101'


def sequence(order):return ''.join(str(i+1) for i in order)


def full(w):
    starts=['قوله تبارك و تعالي','قوله عز بيانه و جل برهانه','قوله تعالي']
    starts=[x.split() for x in starts]
    prior=0
    for b,t in enumerate(w):
        if not U.STOP.fullmatch(t):continue
        intro=w.index('قوله',prior,b)
        match=[p for p in starts if w[intro:intro+len(p)]==p]
        assert len(match)==1,(intro,w[intro:intro+8])
        a=intro+len(match[0])
        yield max(prior,a-60),a,b
        prior=b+1


def grid(w,regions,df):
    items=Matrix([w[a:b] for l,a,b in regions],df)
    return [items.score(w[l:a]) for l,a,b in regions]


def totals(mat):
    for p in permutations(range(len(mat))):
        g=sum(mat[i][j][0] for i,j in enumerate(p))
        c=sum(mat[i][j][1] for i,j in enumerate(p))
        yield sequence(p),g,c,g+c


def show(mat,label):
    it=totals(mat)
    truth=next(it)
    peak=list(truth)
    win=[[],[truth[0]],[truth[0]],[truth[0]]]
    ahead=[0]*4
    equal=[0,1,1,1]
    for s in it:
        for k in [1,2,3]:
            if s[k]>truth[k]:ahead[k]+=1
            if s[k]==truth[k]:equal[k]+=1
            if s[k]>peak[k]:
                peak[k]=s[k]
                win[k]=[]
            if s[k]==peak[k]:win[k].append(s[0])
    for k,method in enumerate('GCJ',1):
        forced=''.join(x[0] if len(set(x))==1 else '-' for x in zip(*win[k]))
        yield [label,method,truth[k],ahead[k]+1,equal[k],peak[k],len(win[k]),forced,' '.join(win[k])]


def drop_tests(w,orig,df):
    def compare(*key):
        tt=list(totals(grid(w,orig,df)))
        high=max(x[3] for x in tt)
        best=[x[0] for x in tt if x[3]==high]
        return [*key,tt[0][3]-max(x[3] for x in tt[1:]),len(best),' '.join(best)]
    for side,pattern in agreement.RULES.items():
        try:
            for n in range(len(pattern)):
                agreement.RULES[side]=pattern[:n]+pattern[n+1:]
                yield compare(side,n+1,'')
        finally:agreement.RULES[side]=pattern
    rare=set()
    for l,a,b in orig:
        rare.update(w[a:b] if b-a<=120 else w[a:a+80]+w[b-40:b])
    both=rare.intersection(t for l,a,b in orig for t in w[l:a])
    for t in sorted(both):
        value=df[t]
        df[t]=0
        try:yield compare('type',sha256(t.encode()).hexdigest(),f'{value:.12f}')
        finally:df[t]=value


def bounds(order):
    p,g,c,j=order[0]
    lo=max((Fraction(d-c,g-h),o) for o,h,d,v in order if h<g)
    hi=min((Fraction(c-d,h-g),o) for o,h,d,v in order if h>g)
    margin=j-max(v for o,h,d,v in order[1:])
    assert margin>0 and lo[0]<1<hi[0]
    return dict(minimum=str(lo[0]),equal_at_minimum=lo[1],maximum=str(hi[0]),equal_at_maximum=hi[1],margin=margin)


def editions(base,new):
    tar='original-2.tar'
    expected=json.loads((HERE.parent/'long-additions/current/hashes.json').read_text())[tar]
    assert sha256((new/tar).read_bytes()).hexdigest()==expected
    ab=[next(b for f,b in files(folder,tar,flag) if f==H+'.txt') for folder,flag in [(base,False),(new,True)]]
    return dict(same=ab[0]==ab[1],paragraphs=[len(inv.paragraphs(b)) for b in ab],
                hashes=[sha256(b).hexdigest() for b in ab])


def distance(x,y):
    if x==y:return 0
    old=list(range(len(y)+1))
    for k,t in enumerate(x,1):
        row=[k]
        for j,u in enumerate(y):
            row.append(min(old[j]+int(t!=u),row[-1]+1,old[j+1]+1))
        old=row
    return old[-1]


def verify(docs,w,groups):
    z=next(v for n,v in scan.sources(docs) if n==18)
    t=''.join(r[0] for r in z)
    keys={}
    spans=[]
    hits=[]
    for g,regions in groups.items():
        for i,(l,a,b) in enumerate(regions,1):
            body=''.join(w[a:b])
            pre=''.join(w[l:a])[-100:]
            queries=dict(notice=pre,opening=body[:100],ending=body[-100:],after=''.join(w[b:])[:100])
            for kind,q in queries.items():
                if len(q)>=40:keys[g,i,kind]=q
    match=dict(anchored(t,make(keys),keys))
    for (g,i,k),s in sorted(keys.items()):
        li=match.get((g,i,k),[])
        for a,b,d in li or [('','','')]:
            hits.append([g,i,k,len(s),len(li),a,b,d])
    for g,regions in groups.items():
        for i,(l,a,b) in enumerate(regions,1):
            s=''.join(w[a:b])
            left=match.get((g,i,'opening'),[])
            right=match.get((g,i,'ending'),[])
            row=[g,i,l,a,b,b-a,len(s)]
            if len(left)==len(right)==1 and left[0][0]<right[0][1]:
                x,y=left[0][0],right[0][1]
                row+=[x,y,y-x,distance(s,t[x:y])]
            else:row+=['']*4
            spans.append(row)
    return spans,hits


def main(raw,docs,base,new,out):
    seq,_,fam,panels,_,_=corpus(raw)
    df=lexicon(seq,fam)
    w=seq[H]
    orig=[(r.left,r.start,r.stop) for r in panels['transfer'][H]]
    all9=list(full(w))
    assert len(all9)==9 and len(orig)==6
    revised=[r for r in all9 if r[2] in {v[2] for v in orig}]
    assert [a-x for (_,a,b),(_,x,y) in zip(orig,revised)]==[0,0,0,3,0,0]
    groups=dict(selected=orig,invocation=revised,all=all9)
    tables=[]
    matrices=[]
    for label,regions in groups.items():
        mat=grid(w,regions,df)
        matrices.extend([label,i+1,j+1,*scores] for i,row in enumerate(mat) for j,scores in enumerate(row))
        if label=='selected':
            expected=[list(map(int,[r[m] for m in 'GCJ'])) for r in table(HERE/'ranks/matrix.csv') if r['host']==H]
            assert [list(t) for row in mat for t in row]==expected
            order=list(totals(mat))
        tables.extend(show(mat,label))
    interval=bounds(order)
    drops=list(drop_tests(w,orig,df))
    assert len(drops)==86
    spans,hits=verify(docs,w,groups)
    data=dict(weight=interval,editions=editions(base,new),drops=Counter(s for s,_,_,margin,*_ in drops if margin<=0))
    print(data)
    out.mkdir()
    U.write(out,'orders.csv','order G C J',order)
    U.write(out,'scores.csv','set model actual rank equal_actual best n_best forced winners',tables)
    U.write(out,'matrices.csv','set slot body G C J',matrices)
    U.write(out,'drops.csv','side number_or_type_hash type_weight margin n_best winners',drops)
    U.write(out,'regions.csv','set slot left start stop words letters ms_start ms_stop ms_letters global_edits',spans)
    U.write(out,'locations.csv','set slot part letters ties start stop edits',hits)
    store(out/'summary.json',data)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*(Path(p) for p in sys.argv[1:]))

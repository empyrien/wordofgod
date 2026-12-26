"""Concordance with corpora prepared by witness-additions/prepare.py.
python3 -B census.py PREPARED OUT
Positions of words and letters in arrays are zero-based with open upper bounds.
"""
import csv,sys
from bisect import bisect_right,bisect_left
from collections import Counter,defaultdict
from itertools import accumulate
from pathlib import Path

HERE=Path(__file__).resolve().parent
K=25
FIRST={'early':(60,10519),'middle':(10519,21199)}


def read(p,sep=','):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=sep))


def save(p,rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def corpus(prep,tag):
    with (prep/(tag+'.tsv')).open(encoding='ascii') as f:
        for line in f:
            k,fam,s=line.rstrip('\n').split('\t')
            yield k,s.split()


def text84(prep):
    words=next(w for k,w in corpus(prep,'witnesses') if k=='84')
    c=read(prep/'coordinates.tsv','\t')
    refs=[(int(r['word_offset']),int(r['page'])) for r in c if r['witness']=='84']
    assert len(words)==85492 and len(refs)==8596
    return words,refs


def arrays(words):
    return ''.join(words),list(accumulate(map(len,words),initial=0))


def align(a,b):
    """Minimum Levenshtein distance of a to any substring of b, earliest end.
    Bit-parallel version of the edit matrix with distance(0,j)=0.
    """
    n=len(a)
    match=defaultdict(int)
    for i,c in enumerate(a):match[c]|=1<<i
    inc=(1<<n)-1
    dec=0
    high=1<<(n-1)
    cost=best=n
    at=0
    for j,c in enumerate(b,1):
        use=match[c]
        x=use|dec
        d=(((use&inc)+inc)^inc)|use
        plus=dec|~(d|inc)
        minus=d&inc
        if plus&high:cost+=1
        if minus&high:cost-=1
        plus<<=1
        minus<<=1
        inc=minus|~(x|plus)
        dec=x&plus
        if cost<best:
            best=cost
            at=j
    return best,at


def union(spans):
    result=[]
    for a,b in sorted(spans):
        if b<=a:continue
        if not result or a>result[-1][1]:result.append((a,b))
        elif b>result[-1][1]:result[-1]=(result[-1][0],b)
    return result


def coverage(blocks,cut=K):
    return sum(j-i for i,j in union((x,x+z) for x,y,z in blocks if z>=cut))


def unaligned(cum,spans):
    prev=0
    gaps=[]
    for a,b in union(spans)+[(cum[-1],cum[-1])]:
        i,j=bisect_left(cum,prev),bisect_right(cum,a)-1
        if i<j:gaps.append((j-i,i,j))
        prev=b
    return max(gaps,default=(0,0,0))


def anchor_index(parts):
    d=defaultdict(list)
    for u,a in parts.items():
        for i in range(len(a)-K+1):
            d[a[i:i+K]].append((u,i))
    return d


def compare(parts,index,b,skip=None):
    """Maximal matching substrings, with no coverage from inter-word spaces."""
    found=defaultdict(list)
    for y in range(len(b)-K+1):
        anchors=index.get(b[y:y+K])
        if anchors:
            for u,x in anchors:
                if u==skip:continue
                a=parts[u]
                if x and y and a[x-1]==b[y-1]:continue
                z=K
                while x+z<len(a) and y+z<len(b) and a[x+z]==b[y+z]:
                    z+=1
                found[u].append((x,y,z))
    return found

def local(n,m,blocks):
    """One window around an inferred start. Top by 40, then 25, then earliest.
    Clip every hit to the window. Retain a runner-up with disjoint evidence.
    """
    centers={max(0,min(m-2*n,y-x-n//2)) for x,y,z in blocks}
    options=[]
    for start in sorted(centers):
        end=min(m,start+2*n)
        hits=[]
        for x,y,z in blocks:
            a,b=max(start,y),min(end,y+z)
            if b-a>=K:hits.append((x+a-y,a,b-a))
        if not hits:continue
        longest=max(z for x,y,z in hits)
        options.append((coverage(hits,40),coverage(hits),longest,-start,end,hits))
    best=max(options)
    def separate(v):
        return v[4]<=-best[3] or -v[3]>=best[4]
    return [best]+sorted((v for v in options if separate(v)),reverse=True)[:1]


def quant(n,k25,k40):
    return k25>=80 and (5*k40>=3*n or 5*k25>=4*n)


def search(prep):
    words,refs=text84(prep)
    slices={r['unit']:(int(r['start']),int(r['end'])) for r in read(HERE/'boundaries.csv')}
    accum={}
    query={}
    for u,(a,b) in slices.items():
        query[u],accum[u]=arrays(words[a:b])
    ix=anchor_index(query)
    top=defaultdict(list)
    exposed=defaultdict(list)
    others=defaultdict(list)

    def process(label,k,w,base=0):
        b,cum=arrays(w)
        assert b
        for u,hits in compare(query,ix,b,k if label=='same' else None).items():
            n=len(query[u])
            reach=[(x,x+z) for x,y,z in hits]
            if label=='PI':exposed[u].extend(reach)
            if label in ('PI','companion'):others[u].extend(reach)
            for k40,k25,maxrun,ns,end,local_hits in local(n,len(b),hits):
                s=-ns
                key=(k40,k25,maxrun)
                out=top[u,label]
                if len(out)>=2 and key<=out[1][0]:continue
                pos=max(local_hits,key=lambda z:z[2])
                word=base+bisect_right(cum,pos[1])-1
                page=refs[bisect_right(refs,(word,100000))-1][1] if label in FIRST or label=='same' else ''
                row=dict(unit=u,source=label,id=k,anchor_word=word,page=page,anchor_in_query=pos[0],
                       letters=n,local25=k25,local40=k40,local80=coverage(local_hits,80),
                       longest=maxrun,full25=coverage(hits),full40=coverage(hits,40),full80=coverage(hits,80),
                       substantial=int(quant(n,k25,k40)),window_start=s,window_stop=end)
                out.append((key,row,b[s:end]))
                out.sort(key=lambda v:v[0],reverse=True)
                del out[2:]

    for k,(a,b) in FIRST.items():process(k,'84',words[a:b],a)
    for k,(a,b) in slices.items():process('same',k,words[a:b],a)
    for label,source in [('PI','records'),('companion','witnesses')]:
        for k,w in corpus(prep,source):
            if label=='companion' and k=='84':continue
            process(label,k,w)
        print(label,'compared',flush=True)
    result=[]
    detail=[]
    for u,(a,b) in slices.items():
        n=len(query[u])
        row=dict(unit=u,start=a,end=b,words=b-a,letters=n)
        for label in ['PI','companion','early','middle','same']:
            options=top[u,label]
            for rank,(_,d,t) in enumerate(options,1):
                cost,stop=align(query[u],t)
                d.update(rank=rank,distance=cost,similarity=round(1-cost/n,6),
                         alignment_end=stop+d['window_start'])
                detail.append(d)
            z=options[0][1] if options else {}
            row[label+'_match']=z.get('id','')
            row[label+'_anchor']=z.get('anchor_word','')
            row[label+'_pct40']=round(100*z.get('local40',0)/n,2)
            row[label+'_pctedit']=round(100*z.get('similarity',0),2)
            row[label+'_strong']=sum(q['substantial'] for _,q,_ in options)
        for tag,spans in [('pi',exposed[u]),('all',others[u])]:
            g,i,j=unaligned(accum[u],spans)
            row[tag+'_coverage']=round(sum(y-x for x,y in union(spans))/n,6)
            row[tag+'_gap']=g
            row[tag+'_from']=a+i if g else ''
            row[tag+'_to']=a+j if g else ''
        row['check']=int(b-a>=60 and (not row['PI_strong'] or row['pi_gap']>=60))
        result.append(row)
    return result,detail


def verify():
    import random
    rng=random.Random(68942)
    def make(n):return ''.join(rng.choices('abc',k=n))
    for _ in range(100):
        a,b=make(rng.randrange(1,81)),make(rng.randrange(1,128))
        d=[0]*(len(b)+1)
        for i,c in enumerate(a,1):
            r=[i]
            for j,e in enumerate(b,1):
                r.append(min(r[-1]+1,d[j]+1,d[j-1]+int(c!=e)))
            d=r
        assert align(a,b)==(min(d),d.index(min(d)))
    x=make(110)
    b=make(77)+x[:56]+make(3)+x[56:]+make(1000)+x
    q={'a':x}
    got=compare(q,anchor_index(q),b)['a']
    h=local(len(x),len(b),got)
    assert h[0][:3]==(110,110,110) and h[1][0]>=110
    assert coverage(got,80)==110
    assert unaligned([0,2,4,6,8],[(0,2),(6,7)])==(2,1,3)
    print('Synthetic distance and overlap tests passed',flush=True)


def main(prep,out):
    verify()
    rows,details=search(prep)
    save(out/'inventory.csv',rows)
    save(out/'alignments.csv',details)
    print('bodies',len(rows),'words',sum(q['words'] for q in rows))
    for tag in ('PI','companion','early','middle','same'):
        print(tag,Counter(q[tag+'_strong'] for q in rows))
    print('Check',[r['unit'] for r in rows if r['check']])


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

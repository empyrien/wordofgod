"""Every maximal exact 25+ letter shared interval with Princeton 7 item 1.
python3 -B quotation_map.py RAW PREP OLDER_TSV OUT [QURAN_JSON]
Intervals in Python are half-open. Published intervals are one-based inclusive.
"""
from six_prophets import Path,sys,all_books,write,fold,raw_text,ID,accumulate
from six_prophets import bisect_left,bisect_right,defaultdict,Counter

MIN=25
TILE=12
SEEN=range(148,159)


def index(s):
    d=defaultdict(list)
    for x in range(0,len(s)-TILE+1,TILE):
        d[s[x:x+TILE]].append(x)
    return d


def hits(s,t,d):
    # Each 25-letter match contains a complete 12-letter tile on this grid.
    # Record only the leftmost complete tile of a given diagonal alignment.
    for y in range(len(t)-TILE+1):
        q=t[y:y+TILE]
        if q not in d:continue
        for x in d[q]:
            if x>=TILE and y>=TILE and s[x-TILE:x]==t[y-TILE:y]:continue
            a=x;b=y
            while a and b and s[a-1]==t[b-1]:a-=1;b-=1
            e=x+TILE
            while e<len(s) and b+e-a<len(t) and s[e]==t[b+e-a]:e+=1
            if e-a>=MIN:yield a,b,e-a


def reference(edge,q):
    return bisect_right(edge,q)-1


def source(raw):
    paras=raw_text(raw,ID)
    w=[];pos=[]
    for i,v in sorted(paras.items()):
        for j,t in enumerate(v,1):
            word=fold(t).replace('ة','ه')
            if word:w.append(word);pos.append((i,j))
    edge=list(accumulate(map(len,w),initial=0))
    return ''.join(w),edge,pos


def qualifying(records):
    # Keep all matches at both ends of a qualifying join.
    found=set();pairs=[]
    for i,(a,b,n) in enumerate(records):
        if n>=50:found.add(i);pairs.append((a,a+n))
        for j in range(i+1,len(records)):
            x,y,u=records[j]
            if x>a+n+150:break
            if a+n<=x and b+n<=y<=b+n+150:
                found.update([i,j]);pairs.append((a,x+u))
    last=-200;count=0
    for lo,hi in sorted(set(pairs),key=lambda z:z[1]):
        if lo>=last+200:
            count+=1
            last=hi
    return found,count


def assess(raw,prep,old,out,qr=Path('.work/quran.json')):
    s,edge,pos=source(raw)
    d=index(s);summary=[];detail=[]
    def mark(a,n):
        return (pos[reference(edge,a)],pos[reference(edge,a+n-1)])
    for base,w,ref in all_books(raw,prep,old,qr):
        h=base['work']
        t=''.join(w).replace('ة','ه')
        if h==ID:
            assert s==t
            continue
        r=sorted(hits(s,t,d))
        if not r:continue
        edge2=list(accumulate(map(len,w),initial=0))
        by=defaultdict(list)
        for a,b,n in r:
            p,q=mark(a,n)
            by['seen' if p[0]<=max(SEEN) and q[0]>=min(SEEN) else 'outside'].append((a,b,n))
        for subset,rows in sorted(by.items()):
            info=dict(work=h,author=base['author'],family=base['family'],part=subset)
            ok,count=qualifying(rows)
            all_letters=set()
            covered=set()
            for i,(a,b,n) in enumerate(rows):
                p,q=mark(a,n)
                all_letters.update(range(a,a+n))
                if i in ok:covered.update(range(a,a+n))
                j=reference(edge2,b);k=reference(edge2,b+n-1)
                detail.append(dict(**info,pstart='%d.%d'%p,pend='%d.%d'%q,
                              start=ref(j),end=ref(k),pa=a+1,pb=b+1,n=n,joined=int(i in ok)))
            npara=lambda col:len({pos[reference(edge,a)][0]for a in col})
            summary.append(dict(**info,events=count,paragraphs=npara(covered),
                shared=len(covered),longest=max(n for a,b,n in rows),
                all_paragraphs=npara(all_letters),all_letters=len(all_letters),matches=len(rows)))
    summary.sort(key=lambda z:(z['part'],-z['events'],-z['shared'],-z['longest'],z['work']))
    for tag,data in [('works',summary),('spans',detail)]:
        write(out/('quotation-'+tag+'.csv'),' '.join(data[0]),data)
        print(tag,len(data))
    print('length',len(s),'events',Counter((z['part'],z['author'])for z in summary if z['events']))


def test():
    import random
    gen=random.Random(26)
    for k in range(120):
        S=''.join(gen.choices('ابجد',k=160))
        t='ث'*k+S[k:k+24+k%14]+'ه'*5+S[:50]+S[:50]
        expected=set()
        for x in range(len(S)-MIN+1):
            j=t.find(S[x:x+MIN])
            while j>=0:
                if not x or not j or S[x-1]!=t[j-1]:
                    n=MIN
                    while x+n<len(S) and j+n<len(t) and S[x+n]==t[j+n]:n+=1
                    expected.add((x,j,n))
                j=t.find(S[x:x+MIN],j+1)
        observed=list(hits(S,t,index(S)))
        assert len(observed)==len(expected) and set(observed)==expected
    assert qualifying([(0,4,25),(30,42,25),(255,178,57)])[1]==2
    assert qualifying([(0,4,25),(30,42,25),(254,178,57)])[1]==1
    assert qualifying([(0,99,25),(30,42,25)])[1]==0
    assert qualifying([(0,99,25),(30,275,25)])[1]==0
    print('120 seeded comparisons and four interval boundaries passed')


if __name__=='__main__':
    test()
    if len(sys.argv)>1:assess(*map(Path,sys.argv[1:]))

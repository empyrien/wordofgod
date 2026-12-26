"""Look around the preselected loci, without choosing a site by its interior.
python3 -B outside.py RAW PREP OLDER OUT QURAN
"""
from forecast import cases,read,save,C,Path,sys,SRC,Counter,re
from short_promise import all_books
from itertools import accumulate
from bisect import bisect_left,bisect_right
sys.path.insert(0,str(C))
from part_one import distance


def offsets(a,s):
    i=s.find(a)
    while i>=0:
        yield i
        i=s.find(a,i+1)


def near(t,s):
    # All windows of length 8 within two substitutions. At least one
    # of 3 disjoint pieces of sizes 3,3,2 must match verbatim.
    out={}
    for i,j in [(0,3),(3,6),(6,8)]:
        for k in offsets(t[i:j],s):
            p=k-i
            if p<0 or p+8>len(s) or p in out:continue
            cost=sum(c!=d for c,d in zip(t,s[p:p+8]))
            if cost<=2:out[p]=cost
    return out


def check(a,b):
    assert len(a)==len(b)==8
    return sum(x!=y for x,y in zip(a,b))


def find(r,s,wide):
    left,right=r['left'],r['right']
    if wide:
        l=near(left[-8:],s);q=near(right[:8],s)
        starts={i+8:n for i,n in l.items()}
    else:
        if left not in s or right not in s:return
        starts={i+12:0 for i in offsets(left,s)}
        q={i:0 for i in offsets(right,s)}
    ends=sorted(q)
    for p,c in sorted(starts.items()):
        for j in ends[bisect_left(ends,p):bisect_right(ends,p+100)]:
            yield p,j,c,q[j]

def run(raw,prep,older,out,q):
    records,skip=cases(prep)
    prev=read(SRC/'outside-predictions.csv')
    assert list(records)==[x['unit'] for x in prev]
    pins={r['PIN']:r['Manuscripts']for r in read(raw/'catalog.csv')}
    links={u:set(str(int(k)) for k in re.findall(r'INBA(\d+)',pins[r['pin']]))
           for u,r in records.items()}
    counts=Counter()
    hits=[]
    for base,w,ref in all_books(raw,prep,older,q):
        a,h=base['author'],base['work']
        if a=='MS' and h=='84':continue
        counts[a]+=len(w)
        s=''.join(w)
        coords=None
        for u,r in records.items():
            known=int(a=='MS' and h in links[u])
            for broad in range(1+known):
                for lo,hi,x,y in find(r,s,broad):
                    if coords is None:coords=list(accumulate(map(len,w),initial=0))
                    idx=bisect_right(coords,lo)-1
                    start=ref(idx)
                    k=s[lo:hi]
                    label=next((tag for tag in ('pair','single') if k==r[tag]),'other')
                    hits.append(dict(unit=u,book=h,author=a,pin=r['pin'],same_pin=int(h==r['pin']),
                        listed=known,broad=broad,left_cost=x,right_cost=y,loc=start,word=idx+1,
                        letter=lo,span=hi-lo,choice=label,
                        to_pair=distance(k,r['pair']),to_single=distance(k,r['single'])))
    save(out/'outside-sites.csv',sorted(hits,key=lambda r:(r['unit'],r['author'],r['book'],
                       r['broad'],r['letter'],r['span'])))
    print(len(hits),counts,Counter((x['author'],x['broad'],x['choice']) for x in hits))

def test():
    import random
    z=random.Random(7747)
    for i in range(100):
        s=''.join(z.choices('acgt',k=103))
        t=''.join(z.choices('acgt',k=8))
        assert near(t,s)=={i:check(t,s[i:i+8]) for i in range(len(s)-7) if check(t,s[i:i+8])<=2}


if __name__=='__main__':
    test()
    run(*map(Path,sys.argv[1:]))

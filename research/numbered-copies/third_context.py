"""Test expansion of a shared paragraph and locate both ends in other collections.
python3 -B third_context.py RAW PREP OLDER_TSV OUT QURAN_JSON [PINNED NEWER]
Locations are one-based work words, with zero-based letter starts within words.
"""
import sys
from pathlib import Path
from itertools import accumulate
from bisect import bisect_right
import hashlib,tarfile
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'nineteen-rivers'))
from short_promise import all_books,fold
from census import save,align
WHOLE='BH07617'
FIRST,SECOND,END='BH10901','BH10839','BH11422'


def letters(w):
    return ''.join(w).replace('ة','ه')


def coverage(u,v,k=12):
    """Most aligned letters in increasing disjoint runs each at least k.
    Element j of the return gives optimum through the first j letters of v.
    """
    n=len(v)
    score=[[0]*(n+1) for i in range(len(u)+1)]
    prev=[0]*(n+1)
    for i,a in enumerate(u,1):
        stretch=[0]*(n+1)
        for j,b in enumerate(v,1):
            if a==b:stretch[j]=prev[j-1]+1
            best=max(score[i-1][j],score[i][j-1])
            for h in range(k,stretch[j]+1):
                best=max(best,score[i-h][j-h]+h)
            score[i][j]=best
        prev=stretch
    return score[-1]


def compare(out,ref,prior):
    cases=[]
    for name,seq in [('long',ref[SECOND]),('short',ref[SECOND][:-1])]:
        a,b=letters(ref[FIRST]),letters(seq)
        for x,y,order in [(a,b,'12'),(b,a,'21')]:
            u,v=coverage(x,prior),coverage(y[::-1],prior[::-1])[::-1]
            # Give each order its best split, even if the split falls inside a word.
            z=[min(i*len(y),j*len(x)) for i,j in zip(u,v)]
            p=z.index(max(z))
            cases.append(dict(ending=name,order=order,prefix=len(prior),
                 boundary=p,size1=len(x),size2=len(y),any1=max(u),any2=max(v),
                 matched1=u[p],matched2=v[p],fraction='%.5f'%(z[p]/(len(x)*len(y))),
                 passed=int(5*z[p]>=3*len(x)*len(y))))
    save(out/'context-orders.csv',cases)


def locations(u,v):
    a=v.find(u)
    while a!=-1:
        yield a
        a=v.find(u,a+1)


def verify(*shelves):
    for d in shelves:
        with tarfile.open(d/'original-b.tar') as f:
            raw=f.extractfile('original_texts - copy/BH07617.txt').read()
        assert hashlib.sha256(raw).hexdigest()=='7ea3a598b81b21ff8fc0ca3c3a9fc53eea5cd6c79776511c04b3f3feeadaafa6'
        print('Raw file verified')


def check(raw,prep,older,out,q,*shelves):
    verify(*shelves)
    assert coverage('abc12def','abbabc34def',3)[-1]==6
    assert coverage('abcabc','abc',3)[-1]==3
    ref=defaultdict(list)
    for l in (raw/'forms.tsv').open():
        if l[:7] in (WHOLE,END,FIRST,SECOND):
            k,p,*w=l.split()
            ref[k].extend(fold(x) for x in w)
            if k==WHOLE and p=='4':last=[fold(x) for x in w]
    w=ref[END]
    assert w==last and len(w)==26 and ref[SECOND][-1]=='القدير'
    prior=letters(ref[WHOLE][:-len(w)])
    compare(out,ref,prior)
    labels={'testimony':letters(w),'head':letters(w[:7]),'tail':letters(w[-7:]),
             'preceding':prior,'ending':letters(ref[WHOLE][-len(w)-7:-len(w)]),
             'seam':letters(ref[WHOLE][-len(w)-7:-len(w)+7])}
    data=[]
    body=[]
    counts=defaultdict(Counter)
    for base,t,loc in all_books(raw,prep,older,q):
        info={k:base[k] for k in ['author','work','family']}
        a,h=base['author'],base['work']
        stats=counts[a]
        stats.update(works=1,words=len(t))
        s=letters(t)
        if h in ref:assert s==letters(ref[h])
        if a=='MS' and h in ('84','19','32'):
            starts=list(accumulate(map(len,t),initial=0))
            for k,target in [('testimony',labels['testimony']),('preceding',prior),
                             ('both',prior+labels['testimony'])]:
                cost,end=align(target,s)
                pos=bisect_right(starts,end-1)-1
                body.append(dict(work=h,kind=k,size=len(target),edits=cost,
                            last_word=pos+1,end_at=loc(pos)))
        for name,target in labels.items():
            if target not in s:continue
            starts=list(accumulate(map(len,t),initial=0))
            for at in locations(target,s):
                stats[name]+=1
                p=bisect_right(starts,at)-1
                j=bisect_right(starts,at+len(target)-1)-1
                data.append(dict(**info,kind=name,start=p+1,word=loc(p),char=at-starts[p],
                      end=j+1,last=loc(j),boundary=int(at==starts[p] and at+len(target)==starts[j+1])))
    save(out/'context-lines.csv',data)
    save(out/'context-near.csv',body)
    save(out/'context-counts.csv',[dict(author=a,**{k:v[k] for k in ['works','words',*labels]})
            for a,v in sorted(counts.items())])
    print(len(data),'matches')


if __name__=='__main__':check(*map(Path,sys.argv[1:]))

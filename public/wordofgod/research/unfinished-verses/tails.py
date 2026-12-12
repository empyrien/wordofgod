"""Preceding four source words locate a broken verse. No lookahead for the forecast."""
import sys,json
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'quotation-windows'))
from windows import GROUP,tokens,sk,quran,records,paragraphs

def dev(k):
    g=GROUP[k]
    return g.startswith('BB') or sha256(('verse-tail/'+g).encode()).digest()[0]<128

def works(f,discovery):
    for k,m,raw in records(f):
        if dev(k)!=discovery:continue
        nested=[tokens(s) for s in paragraphs(raw)]
        yield k,[w for p in nested for w in p],[i for i,p in enumerate(nested,1) for _ in p]

def words(q):
    idx={}
    for ref,src in q.items():
        a=list(map(sk,src))
        for j in range(4,len(src)+1):
            key=tuple(a[j-4:j])
            idx[key]=None if key in idx else (ref,j)
    return idx,Counter(w for s in q.values() for w in s)

def choose(s,known,count):
    used=set(known)
    slots=[]
    for j,w in enumerate(s):
        if w not in used and len(w)>=4:
            slots.append(j)
            used.add(w)
    slots=sorted(slots,key=lambda j:(count[s[j]],j))[:2]
    return [s[j] for j in sorted(slots)]

def locate(k,w,p,q,idx,count):
    a=list(map(sk,w))
    for i in range(4,len(a)):
        hit=idx.get(tuple(a[i-4:i]))
        if not hit:continue
        ref,j=hit
        src=q[ref]
        if j>=len(src) or a[i]==sk(src[j]):continue
        n=4
        while i>n and j>n and a[i-n-1]==sk(src[j-n-1]):n+=1
        tag=int(w[i]=='الخ' or w[i:i+2] in [['الي','اخر'],['تا','اخر'],['الي','اخره'],['الي','اخرها'],['الي','قوله']] or w[i:i+3]==['الي','ان','قال'])
        pair=choose(src[j:],src[j-n:j],count)
        yield [k,i,p[i-1],*ref,j,n,tag,pair]

def outcomes(row,w,q):
    k,i,para,s,v,j,n,tag,pair=row
    after=w[i+8:i+56]
    before=w[max(0,i-n-56):max(0,i-n-8)]
    src=q[s,v]
    bigrams=set(zip(src,src[1:]))
    isolated=[word for u,word in enumerate(after,i+8)
              if (w[u-1],word) not in bigrams and (u+1==len(w) or (word,w[u+1]) not in bigrams)]
    return [int(ordered(pair,after)),int(ordered(pair[::-1],after)),int(ordered(pair,before)),
            int(ordered(pair,isolated)),int(ordered(pair[::-1],isolated)),int(len(before)==len(after)==48)]

def ordered(pair,s):
    return len(pair)==2 and pair[0] in s and pair[1] in s[s.index(pair[0])+1:]

def run(f,q,discovery):
    idx,count=words(q)
    data=[];nt=0
    for k,w,p in works(f,discovery):
        nt+=1
        for row in locate(k,w,p,q,idx,count):
            if discovery:row.append(outcomes(row,w,q))
            data.append(row)
    return dict(records=nt,locations=sorted(data))

def selftest():
    q={(1,1):'ابجد هوز حطي كلمن سعفص قرشت ثخذ ضظغ'.split()}
    w=q[1,1][:4]+['الخ']*10+['سعفص','س','قرشت']+['ت']*48
    row,=locate('TEST',w,[1]*len(w),q,*words(q))
    assert row[7]==1 and row[8]==['سعفص','قرشت']
    assert outcomes(row,w,q)==[1,0,0,1,0,0]
    w[14:]=q[1,1][4:]
    assert outcomes(row,w,q)==[1,0,0,0,0,0]
    w[14:]=['قرشت','س','سعفص']
    assert outcomes(row,w,q)==[0,1,0,0,1,0]
    assert not list(locate('TEST',q[1,1],[1]*8,q,*words(q)))

if __name__=='__main__':
    selftest()
    discovery=sys.argv[3]=='development'
    assert discovery or sys.argv[3]=='forecast'
    r=run(Path(sys.argv[1]),quran(sys.argv[2]),discovery)
    loc=r['locations']
    print(r['records'],len(loc),sum(len(x[8])==2 for x in loc),sum(x[7] for x in loc))
    if discovery:
        print(list(map(sum,zip(*(x[-1] for x in loc if len(x[8])==2)))))
        for x in loc:
            if x[-1][3] or x[7]:print(x)
    path=HERE/(sys.argv[3]+'.json')
    if '--create' in sys.argv:
        with path.open('x') as h:h.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
    else:assert json.loads(path.read_text())==r

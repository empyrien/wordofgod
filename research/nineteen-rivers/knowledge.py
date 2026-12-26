"""Six orders of three related spellings.
python3 -B knowledge.py RAW OUT quran.json jawshan1.html jawshan2.html
"""
from motion import forms,tags,pairs,fold,read,write,Counter,defaultdict,lru_cache,Path,sys,itertools,re,site
from echo import sequence
from html import unescape
from bisect import bisect_left,bisect_right
import json

ORDERS=[''.join(s) for s in itertools.permutations('43B')]
K='علم'
AUTHORS=('BB','BH','AB','Q','J1','J2')
SPAN=12


@lru_cache(300000)
def mark(t,strict):
    kinds={(v,'B') for v in forms(t,strict) if len(v)==3}
    kinds.update((base,'4' if side=='down' else '3') for n,side,base in tags(t,strict) if n=='9')
    return sorted(kinds)


def triples(w,strict):
    ix=defaultdict(list)
    for i,t in enumerate(w):
        for tag in mark(t,strict):ix[tag].append(i)
    for (key,middle),at in ix.items():
        for a,b in itertools.permutations(x for x in '43B' if x!=middle):
            x,y=ix.get((key,a)),ix.get((key,b))
            if not x or not y:continue
            for j in at:
                for i in x[bisect_left(x,j-SPAN):bisect_left(x,j)]:
                    for k in y[bisect_right(y,j):bisect_right(y,j+SPAN)]:
                        yield key,a+middle+b,i,j,k


def groups(s,alt):
    bare=lambda x:unescape(re.sub(r'<[^>]*>',' ',x))
    if alt:
        seq=re.split(r'\(\s*(\d+)\s*\)',bare(s))[1:]
        parts=zip(seq[::2],seq[1::2])
    else:
        parts=re.findall(r'<span class="ayah-num">(\d+)</span>(.*?)(?:<br[^>]*>|</p>)',s,re.S)
    for j,(n,v) in enumerate(parts,1):
        assert int(n)==j
        base=' '.join(filter(None,map(fold,bare(v).split()))).split('سبحانك يا لا اله',1)[0]
        yield j,base.split()
    assert j==100


def units(raw,quran,first,second):
    meta={r['pin']:r for r in read(raw/'records.csv')}
    for h,blocks in sequence(raw):
        row=meta[h]
        for p,w in blocks:
            if w:yield h[:2],h,row['family'],row['lang'],p,list(map(fold,w))
    for chapter in json.loads(quran.read_text()):
        h='Q'+str(chapter['id'])
        for v in chapter['verses']:
            yield 'Q',h,h,'ar',v['id'],list(filter(None,map(fold,v['text'].split())))
    for alt,f in enumerate([first,second]):
        tag='J'+str(alt+1)
        for p,w in groups(f.read_text(),alt):yield tag,tag,tag+str(p),'ar',p,w


def run(raw,out,quran,first,second):
    found=[]
    detail=[]
    controls=[]
    links=[]
    size=defaultdict(Counter)
    for a,h,f,lang,p,w in units(raw,quran,first,second):
        size[a][h]+=len(w)
        head=dict(author=a,work=h,family=f,language=lang,paragraph=p)
        for strict in (1,0):
            for base,order,i,j,k in triples(w,strict):
                found.append(dict(**head,strict=strict,base=base,order=order,first=i+1,
                             mid=j+1,last=k+1,distinct=int(len({w[i],w[j],w[k]})==3)))
            if a in AUTHORS[3:]:
                for label,r in site(h,f,p,w,strict):
                    controls.append((a,strict,label,r))
            for i,j,n,d,b in pairs(w,strict):
                if n=='400':
                    near=w[j+1:j+13]
                    detail.append(dict(**head,strict=strict,direction=d,first=i+1,last=j+1,base=b,
                          bare=int(b in near),with_t=int('ت'+b in near),
                          contains=sum(b in s for s in near),available=len(near)))
                if n!='9':continue
                before=w[max(0,i-12):i]
                after=w[j+1:j+13]
                links.append(dict(**head,strict=strict,direction=d,first=i+1,last=j+1,base=b,
                      prior=int('ال'+b in before),later=int('ال'+b in after),
                      extended_prior=int(any(b in forms(t,strict) for t in before)),
                      extended_later=int(any(b in forms(t,strict) for t in after))))
    counts=[]
    for a in AUTHORS:
        print(a,len(size[a]),sum(size[a].values()))
        for strict in (1,0):
            for base in ('knowledge','other'):
                for order in ORDERS:
                    r=[s for s in found if s['author']==a and s['strict']==strict and s['order']==order
                                       and (s['base']==K)==(base=='knowledge')]
                    counts.append(dict(author=a,strict=strict,base=base,order=order,n=len(r),
                         families=len({s['family'] for s in r}),outside=len({s['family'] for s in r
                                                               if s['family']!='BH07152'}),
                         distinct=sum(s['distinct'] for s in r)))
    control=[]
    for a in AUTHORS[3:]:
        for strict in (1,0):
            q=[r for alpha,l,t,r in controls if alpha==a and l==strict and t=='pairs']
            z=[r for alpha,l,t,r in controls if alpha==a and l==strict and t=='double']
            control.append(dict(author=a,words=sum(size[a].values()),strict=strict,
                        n400=sum(r['delta']=='400' for r in q),n9=sum(r['delta']=='9' for r in q),
                        knowledge=sum(r['delta']=='9' and r['base']==K for r in q),both=len(z)))
    for name,rs in [('all',found),('counts',counts),('before',links),('verbs',detail),('comparison',control)]:
        print(name,len(rs))
        write(out/f'knowledge-{name}.csv',' '.join(rs[0]),rs)


def verify():
    sample=['العليم','العالم','العلم']
    assert [r[:2] for r in triples(sample,1)]==[(K,'43B')]
    for order in ORDERS:
        v=[sample['43B'.index(i)] for i in order]
        assert [r[:2] for r in triples(v,1)]==[(K,order)]
    assert not list(triples(['و'+sample[0],*sample[1:]],1))
    assert list(triples(['و'+sample[0],*sample[1:]],0))
    for g in (11,12):
        assert bool(list(triples([sample[0]]+['قد']*g+sample[1:],1)))==(g==11)


if __name__=='__main__':
    verify()
    run(*map(Path,sys.argv[1:]))

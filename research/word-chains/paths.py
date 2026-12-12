"""Search for linked clauses and reversing word orders, preserving exact positions."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
from bisect import bisect_right,bisect_left
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'quotation-windows'))
from windows import GROUP,normalize,records,paragraphs

def develop(k):
    g=GROUP[k]
    return g.startswith('BB') or g==GROUP['BH00047'] or sha256(('chain/'+g).encode()).digest()[0]<128

def corpus(f,dev):
    for k,m,raw in records(f):
        if develop(k)!=dev:continue
        w=[];ps=[]
        for i,p in enumerate(paragraphs(raw),1):
            t=normalize(p).split()
            w.extend(t);ps.extend([i]*len(t))
        yield k,w,ps

def variants(w):
    return [w,[v[1:] if v.startswith('و') and len(v)>=4 else v for v in w]]

def streams(w,n,minimum):
    # First remove markers that cannot make the minimum number of links.
    by={}
    for i in range(1,len(w)-n):
        key=w[i] if n==1 else tuple(w[i:i+n])
        if key in by:
            val=by[key]
            if type(val)==int:by[key]=[val,i]
            else:val.append(i)
        else:by[key]=i
    for t in by.values():
        if type(t)==list and len(t)>=minimum:yield t

def linked(w,n,inds,flip):
    A,B=(n,-1) if flip else (-1,n)
    run=[]
    for i in inds:
        if run:
            j=run[-1]
            # Require disjoint marker groups and do not count the same pivot twice.
            if i-j>60 or i-j<n+2 or i+A-(j+B)<2 or w[j+B]!=w[i+A]:
                if len(run)>1:yield run
                run=[]
        run.append(i)
    if len(run)>1:yield run

def terms(w,n,run,flip):
    A,B=(n,-1) if flip else (-1,n)
    return [w[run[0]+A]]+[w[z+B] for z in run]

def revs(w,stats):
    index=defaultdict(list)
    for i,x in enumerate(w):
        if len(x)>=4:index[x].append(i)
    def extend(a,b,path,used):
        more=False
        for i in range(a-1,max(-1,a-6),-1):
            v=w[i]
            if len(v)<4 or v in used:continue
            js=index[v]
            for z in range(bisect_right(js,b),bisect_right(js,b+5)):
                j=js[z];more=True
                yield from extend(i,j,path+[(i,j)],used|{v})
        if not more and len(path)>=5:yield path
    for v,L in index.items():
        for x,i in enumerate(L):
            for y in range(x+1,bisect_right(L,i+60)):
                stats['centers']+=1
                j=L[y]
                yield from extend(i,j,[(i,j)],{v})

def scan(f,dev):
    stats=Counter();chains=[];rev=[]
    for k,w,p in corpus(f,dev):
        stats['records']+=1;stats['words']+=len(w)
        for mode,t in enumerate(variants(w)):
            for n in range(1,5):
                for positions in streams(t,n,4):
                    stats['streams']+=1
                    stats['marker_starts']+=len(positions)
                    for flip in [0,1]:
                        for r in linked(t,n,positions,flip):
                            if len(r)<4:continue
                            v=terms(t,n,r,flip)
                            stats['four_plus']+=1
                            if len(set(v))>=5:
                                chains.append([k,p[r[0]],mode,n,flip,[x+1 for x in r],t[r[0]:r[0]+n],v])
            for path in revs(t,stats):
                rev.append([k,p[path[0][0]],mode,[[i+1,j+1] for i,j in path],[t[i] for i,j in path]])
    return dict(stats=dict(stats),chains=sorted(chains),reversals=sorted(rev))

def test():
    w='floor across river free river across flank jump flank across bird now bird across tree'.split()
    assert list(linked(w,1,[1,5,9,13],0))==[[1,5,9,13]]
    assert terms(w,1,[1,5,9,13],0)==['floor','river','flank','bird','tree']
    assert not list(linked('a x b x c x d x e'.split(),1,[1,3,5,7],0))
    assert not list(linked('a x b b x c'.split(),1,[1,4],0))
    assert list(linked('a x b d b x a b'.split(),1,[1,5],1))
    w='zero first second third fourth last last fourth third second first zero'.split()
    assert max(map(len,revs(w,Counter())))==6
    assert not list(revs(['same']*50,Counter()))
    assert not list(revs(w[:6]+['x']*61+w[6:],Counter()))

if __name__=='__main__':
    test()
    assert sys.argv[2] in ('development','remaining')
    res=scan(Path(sys.argv[1]),sys.argv[2]=='development')
    print(res['stats'])
    for key,z in [('chains',5),('reversals',3)]:
        print(key,len(res[key]),Counter(len(a[z]) for a in res[key]).most_common(18))
        used=set()
        for a in sorted(res[key],key=lambda x:-len(x[z])):
            if a[0] in used:continue
            print(str(a)[:305]);used.add(a[0])
            if len(used)==7:break
    path=HERE/(sys.argv[2]+'.json')
    if '--create' in sys.argv:
        with path.open('x') as h:h.write(json.dumps(res,ensure_ascii=False,separators=(',',':'))+'\n')
    else:assert res==json.loads(path.read_text())

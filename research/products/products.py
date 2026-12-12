"""Local Cartesian products and full non-reflexive pair sets over words."""
from pathlib import Path
from collections import Counter, defaultdict, deque
from itertools import product
import sys, json, hashlib, argparse
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'attestations'))
from quotations import normalize, load

def save(name,data,write):
    raw=(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=1)+'\n').encode()
    p=HERE/name
    if write:p.write_bytes(raw)
    if raw!=p.read_bytes():raise ValueError(name+' differs')
    print(name,len(raw),hashlib.sha256(raw).hexdigest())

def cliques(g,a,c,d):
    if not c and not d and len(a)>=3:yield frozenset(a)
    while c and len(a)+len(c)>=3:
        v=min(c);c.remove(v)
        yield from cliques(g,a|{v},c&g[v],d&g[v])
        d.add(v)

def groups(g):
    pool={x for x in g if len(g[x]-{x})>=2}
    mutual={x:{y for y in g[x]&pool if x!=y and x in g[y]}for x in pool}
    for a in cliques(mutual,set(),{x for x in pool if len(mutual[x])>=2},set()):
        if not all(x in g[x]for x in a):yield 'apart',a,a
    g={x:frozenset(t)for x,t in g.items()if len(t)>=3}
    if len(g)<3:return
    common=set()
    for t in g.values():
        if t in common:continue
        common.update([u&t for u in common if len(u&t)>=3])
        common.add(t)
    for b in common:
        a=frozenset(x for x,t in g.items()if b<=t)
        if len(a)>=3:yield 'full',a,b

def cover(positions,kind,a,b):
    need=len(a)*len(b)-(len(a)if kind=='apart'else 0)
    q=deque()
    count=Counter()
    best=(10**10,None,None)
    for i,x,y in positions:
        if x not in a or y not in b or (kind=='apart'and x==y):continue
        count[x,y]+=1;q.append((i,(x,y)))
        while len(count)==need:
            j,p=q.popleft()
            best=min(best,(i-j,j,i))
            count[p]-=1
            if not count[p]:del count[p]
    return best

def blocks(t,keep):
    freq=Counter(t)
    ok={s for s,c in freq.items()if c>=2 and len(s)>=2}
    for gap in (1,2):
        by=defaultdict(list)
        for j,x in enumerate(t[:-gap]):
            if x not in ok or t[j+gap]not in ok:continue
            link=t[j+1]if gap==2 else ''
            by[link].append((j,x,t[j+gap]))
        for link,pos in by.items():
            if len(pos)<6:continue
            g=defaultdict(set)
            for j,x,y in pos:g[x].add(y)
            for kind,a,b in groups(g):
                span,l,r=cover(pos,kind,a,b)
                assert l is not None
                k=(kind,link,tuple(sorted(a)),tuple(sorted(b)))
                loc=[span+gap+1,keep+l+1,keep+r+gap+1]
                yield k,loc

def stripped(t):
    return [s[1:]if s.startswith('و')and len(s)>2 else s for s in t]

def main(folder):
    docs,words,windows=Counter(),Counter(),Counter()
    rows=[]
    for k,ps in load(folder):
        if k[:2]not in ('BB','BH'):continue
        t=normalize(' '.join(ps)).split()
        docs[k[:2]]+=1;words[k[:2]]+=len(t)
        for mode,seq in [('plain',t),('waw',stripped(t))]:
            best={}
            for j in range(0,len(t),384):
                windows[mode]+=1
                for q,loc in blocks(seq[j:j+768],j):
                    if q not in best or loc<best[q]:best[q]=loc
                if j+768>=len(t):break
            for key,(span,first,last) in best.items():
                kind,link,a,b=key
                n=len(a)*len(b)-(len(a)if kind=='apart'else 0)
                rows.append([k,mode,kind,n,span,first,last,link,' '.join(a),' '.join(b)])
    return dict(documents=docs,words=words,windows=windows,rows=sorted(rows))

def checks():
    g=dict(a=set('abc'),b=set('abcde'),c=set('abcde'),d=set('bcde'))
    assert set(groups(g))=={('full',frozenset(a),frozenset(b))for a,b in [('abc','abc'),('bcd','bcde')]}
    g['a'].remove('a')
    assert ('apart',frozenset('abc'),frozenset('abc'))in set(groups(g))
    u='aa bb cc'.split()
    t=['zz']+[w for x,y in product(u,repeat=2)for w in (x,'في',y,'zz')]
    assert (('full','في',tuple(u),tuple(u)),[35,2,36])in list(blocks(t,0))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    checks()
    data=main(args.folder)
    save('products.json',data,args.write)
    print(data['windows'],len(data['rows']))

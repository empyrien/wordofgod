"""Locate unique five-word passages. Count disjoint blocks in common order."""
from collections import defaultdict
import sys,json
from pathlib import Path
from sources import HERE,records,paragraphs,normalize,pieces

def chain(pairs):
    chains=[[]]
    for x in sorted(pairs):
        a,b,c=x
        chains.append(max((q for q in chains if not q or
            (q[-1][0]+5<=a and (q[-1][1]<b or (q[-1][1]==b and q[-1][2]+5<=c)))),key=len)+[x])
    return max(chains,key=len)

def analyze(f):
    a=paragraphs(next(records(f,'BB00003'))[2])
    b=[normalize(p).split() for p in paragraphs(next(records(f,'BB00373'))[2])]
    keys={tuple(t[i:i+5]):defaultdict(list) for t in b for i in range(len(t)-4)}
    for i,g,w in pieces(a):
        for j in range(len(w)-4):
            k=tuple(w[j:j+5])
            if k in keys:keys[k][g].append((i,j+1))
    out=[]
    cut=b[5].index('تستعدون')+1
    for r,t in enumerate(b,1):
        hits=defaultdict(list)
        for i in range(len(t)-4):
            d=keys[tuple(t[i:i+5])]
            if len(d)!=1:continue
            g,positions=next(iter(d.items()))
            for j,k in positions:hits[g].append([i+1,j,k])
        for g,pairs in sorted(hits.items()):
            coverage=sorted({k for i,j,l in pairs for k in range(i,i+5)})
            out.append(dict(paragraph=r,gate=g,length=len(t),covered=coverage,chain=chain(pairs),matches=pairs))
    return dict(break_after=cut,rows=out)
if __name__=='__main__':
    assert len(chain([[1,3,1],[3,3,2],[6,3,7],[11,3,6],[11,4,1]]))==3
    d=analyze(Path(sys.argv[1]))
    p=HERE/'joins.json'
    if '--create' in sys.argv:
        with p.open('x') as out:out.write(json.dumps(d,separators=(',',':'))+'\n')
    else:assert d==json.loads(p.read_text())
    print(d['break_after'])
    for r in d['rows']:
        print(r['paragraph'],r['gate'],r['length'],len(r['covered']),len(r['chain']),r['covered'] if r['paragraph']==6 else '')

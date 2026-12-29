"""Enumerate longer quotation chains after every title, including the rest of the host.
python3 -B four.py PREPARED OFFICIAL_XHTML HIDDEN
"""
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
import sys

from gather_sites import read,write
from titles import source,rows,TITLE
from parts import exhaustive


def candidates(queries,text):
    # For each saying keep the best whole-body occurrence and every locus
    # suggested by a distinctive exact 24-letter phrase.
    k=24
    exact=defaultdict(list)
    for item,body in queries.items():
        for i in range(len(body)-k+1):
            exact[body[i:i+k]].append((item,i))
    index={s:h for s,h in exact.items() if len(set(x[0] for x in h))==1}
    hits=defaultdict(list)
    for j in range(len(text)-k+1):
        for item,i in index.get(text[j:j+k],[]):
            hits[item].append((j-i,j))
    for item,body in queries.items():
        dist,end=exhaustive(body,text)
        groups=[]
        for start,j in sorted(hits[item]):
            if not groups or start-groups[-1][-1][0]>8:
                groups.append([])
            groups[-1].append((start,j))
        found=False
        for group in groups:
            origin=group[len(group)//2][0]
            close=5*dist<=len(body) and abs(origin+len(body)-end)<=dist+8
            yield item,min(j for _,j in group),len(group),dist,int(close)
            found |= close
        if 5*dist<=len(body) and not found:
            yield item,max(0,end-len(body)),0,dist,1


def main(raw,xhtml,hidden):
    query,_=source(raw,xhtml)
    owners=defaultdict(list)
    for r in read(hidden/'references.csv'):
        owners[r['pin']].append(r)
    results=[]
    for pin,_,s,ix,place in rows(raw):
        if pin not in owners:continue
        occ=list(TITLE.finditer(s))
        assert len(occ)==len(owners[pin])
        for r,m in zip(owners[pin],occ):
            base=m.end()
            assert ix[int(r['word'])]<=m.start()<ix[int(r['word'])+1]
            for item,pos,support,dist,near in sorted(candidates(query,s[base:]),key=lambda v:v[1]):
                j=bisect_right(ix,base+pos)-1
                n,num=place[j]
                results.append(dict(ref=r['ref'],pin=pin,item=item,paragraph=n,within=num,word=j,
                              in_first_window=int(j<int(r['right'])),support=support,
                              letters=len(query[item]),best_after_title=dist,near_best=near))
    write(hidden/'extended.csv',' '.join(results[0]),results)
    print('Locations',len(results),'titles',len(set(r['ref'] for r in results)))
    for r in results:
        if not r['in_first_window']:print(r['ref'],r['item'],r['paragraph'],r['support'],r['near_best'])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))

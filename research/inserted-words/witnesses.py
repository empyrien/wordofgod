"""Lookup only. No editorial changes. python3 -B witnesses.py RAW VOLUME NEW_DIR"""
from collections import defaultdict
from pathlib import Path
import csv
import sys

from cards import load, address, gaps, key, rows, indices, digest, dump, HERE
sys.path.insert(0,str(HERE.parent/'number-readings'))
from library import volume, inv


def corpus(raw,library):
    with (raw/'records.csv').open(encoding='utf8') as f:
        family = {r['pin']:r['family'] for r in csv.DictReader(f)}
    ix = {}
    with (raw/'forms-index.tsv').open(encoding='utf8') as f:
        for s in f:
            i,_,w=s.strip().split('\t')
            ix[i]=w
    with (raw/'records.tsv').open(encoding='utf8') as f:
        for s in f:
            fields = s.split()
            pin = fields[0]
            n = int(fields[4])
            stops = [0]+list(map(int,fields[5:n+5]))
            words = tuple(ix[i] for i in fields[n+6:])
            for j,(a,b) in enumerate(zip(stops,stops[1:]),1):
                yield 'PI',pin,j,family[pin],'-',words[a:b]
    for aid,(work,j,w) in volume(library):
        yield 'BRL',work,j,work,aid,tuple(inv.normalize(' '.join(w)).split())


def requests(paths,clean):
    plans = {address(r):r for r in paths}
    for phase,end in [('opening',3),('next',6)]:
        for vote in rows(HERE/phase/'votes.tsv'):
            if vote['kind'] not in ('inserts','reverse'):
                continue
            tag = vote['path']
            r = plans[tag]
            b = clean[key(r)]
            g = gaps(r)[:end]
            cs = g[-3:]
            if vote['kind']=='reverse':
                cs=cs[::-1]
            parts = [tuple(b[x:x+n]) for x,n in cs]
            prefix=(phase,tag,vote['kind'],vote['card'],vote['marks'])
            yield prefix,'full',sum(parts,())
            for j,(p,q) in enumerate(zip(parts,parts[1:]),1):
                yield prefix,'pair'+str(j),p[-1:]+q[:1]
                yield prefix,'join'+str(j),p[-2:]+q[:2]
            if vote['kind']!='inserts':
                continue
            a = clean[(r['ref'],int(r['rp']))]
            i,j=int(r['ri'])-1,int(r['ti'])-1
            k=sum(g[-1])+2
            n=k-j-sum(length for start,length in g)
            assert n>=9 and k<=len(b)
            yield prefix,'ref',tuple(a[i:i+n])
            yield prefix,'target',tuple(b[j:k])


def distance(a,b):
    """0, 1, or 2 for more than one token. Allow insert/delete/substitute only."""
    if a==b:
        return 0
    if abs(len(a)-len(b))>1:
        return 2
    i=next((k for k,(u,v) in enumerate(zip(a,b)) if u!=v),min(len(a),len(b)))
    if len(a)==len(b):
        return 1 if a[i+1:]==b[i+1:] else 2
    if len(a)>len(b):
        a,b=b,a
    return 1 if a[i:]==b[i+1:] else 2


def lookup(qs,cor):
    # A single edit cannot erase both disjoint trigrams. At least one must
    # remain, at its original offset or displaced by one.
    anchors, exact = defaultdict(list),defaultdict(set)
    for _,role,q in qs:
        if role in ('ref','target'):
            for offset in (0,len(q)-3):
                anchors[q[offset:offset+3]].append((offset,q))
        else:
            exact[q[:2]].add(q)
    ans = defaultdict(set)
    for source,pin,j,fam,aid,w in cor:
        tested=set()
        for i in range(len(w)-1):
            k=w[i:i+2]
            for q in exact.get(k,()):
                if w[i:i+len(q)]==q:
                    ans[q,source,0].add((pin,j,i+1,len(q),fam,aid))
            for off,q in anchors.get(w[i:i+3],()):
                for u in range(max(0,i-off-1),i-off+2):
                    if (q,u) in tested:
                        continue
                    tested.add((q,u))
                    for size in range(len(q)-1,len(q)+2):
                        if u+size<=len(w):
                            d=distance(q,w[u:u+size])
                            if d<2:
                                ans[q,source,d].add((pin,j,u+1,size,fam,aid))
    return ans


def main(raw,library,out):
    paths=rows(HERE/'scan/paths.tsv')
    _,clean=load(raw,paths)
    qs=list(requests(paths,clean))
    ans=lookup(qs,corpus(raw,library))
    small, windows = [],[]
    for p,role,q in qs:
        sha=digest(' '.join(q))
        for src in ('PI','BRL'):
            hits=ans[q,src,0]
            place=sorted(hits)
            example='/'.join(map(str,place[0][:3])) if hits else '-'
            small.append([*p,role,src,len(q),sha,len(hits),len({h[0] for h in hits}),
                          len({h[4] for h in hits}),example])
            if role not in ('ref','target'):
                continue
            # Do not list trivial ±1 end cuts that overlap a perfect match.
            for d in (0,1):
                for hit in sorted(ans[q,src,d]):
                    pin,j,start,n,_,_=hit
                    if d and any(pin==a and j==b and abs(start-c)<=1 for a,b,c,*_ in hits):
                        continue
                    windows.append([p[0],p[1],role,src,d,*hit])
    out.mkdir()
    dump(out/'counts.tsv','phase path kind card marks role source length normalized occurrences works families first',small)
    dump(out/'windows.tsv','phase path role source edits pin paragraph start size family brl_id',windows)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:4]))

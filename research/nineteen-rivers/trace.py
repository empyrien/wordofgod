"""Look for ordered four-name passages outside their source lists.
python3 -B trace.py RAW OUTPUT [PRIVATE]
"""
from collections import defaultdict,Counter
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
import sys
from daily import evidence,comparisons,ocean,TERMINAL,fold,read,write,fitted
from descriptions import records

ATTACH=('', 'و','ف','ال','وال','فال')
L=4


def indexes():
    _,readings=evidence()
    op=comparisons()['opening']
    refs={'summary':op,'headings':ocean(op)['table']}
    lists={**refs,**readings}
    routes=defaultdict(list)
    for name,v in lists.items():
        for i in range(1,(86 if name in refs else TERMINAL)-L+2):
            run=tuple(v[j] for j in range(i,i+L))
            if not all(run):continue
            if name in refs:
                idx=list(range(i,i+L))
            else:
                idx=[fitted(j) for j in range(i,i+L)]
            routes[run].append((name,i,idx))
    return lists,routes


def trace(words,positions,seq,start,gap):
    got=[start]
    for term in seq[1:]:
        ps=positions[term]
        k=bisect_right(ps,got[-1])
        if k==len(ps):return
        j=ps[k]
        if gap==0:
            if j>got[-1]+2 or (j==got[-1]+2 and words[j-1]!='الله'):return
        elif j-got[-1]>gap+1:return
        got.append(j)
    return got


def main(raw,out,private=None):
    out.mkdir(exist_ok=True,parents=True)
    refs,routes=indexes()
    vocab={name for q in routes for name in q}
    aliases=defaultdict(set)
    for term in vocab:
        for pre in ATTACH:aliases[pre+term].add(term)
    index=defaultdict(list)
    route_rows=[]
    for no,(q,spots) in enumerate(routes.items(),1):
        tags={k for k,i,I in spots}
        root={'summary','headings'}
        typ='unchanged' if root|{'lead'}<=tags else 'other'
        for name,i,ix in spots:
            extra=[j for j in range(ix[0],ix[-1]+1) if j not in ix]
            # A differing entry in any one of the three main readings, or
            # traversal of either gap. Disagreements in the additional
            # readings are recorded separately as sensitivity.
            hinge=any(ix[0]<=n<=ix[-1] for n in (27,69,70))
            route_rows.append(dict(pattern=no,source=name,first=i,last=i+L-1,
                low=ix[0],high=ix[-1],omitted=' '.join(map(str,extra)),hinge=int(hinge),
                label=typ,**{f'w{j}':v for j,v in enumerate(q,1)}))
        index[q[0]].append((no,q,typ))
    write(out/'routes.csv',' '.join(route_rows[0]),route_rows)
    meta={r['pin']:r['family'] for r in read(raw/'records.csv')}
    groups=Counter()
    found=[]
    f=private.open('w') if private else None
    for h,entries in records(raw):
        if h[:2] not in {'BB','BH'}:continue
        groups[h[:2]]+=1
        words=[s for p,t,s in entries]
        pos=defaultdict(list)
        for j,w in enumerate(words):
            for term in aliases.get(w,[]):pos[term].append(j)
        for a in sorted(index.keys() & pos.keys()):
            for no,q,typ in index[a]:
                if any(t not in pos for t in q):continue
                for start in pos[a]:
                    for gap in (0,40):
                        match=trace(words,pos,q,start,gap)
                        if not match:continue
                        mark=[f'{entries[t][0]}.{entries[t][1]}' for t in match]
                        included=[j for j in range(start,match[-1]+1) if j not in match and words[j] in aliases]
                        other=' '.join(f'{entries[j][0]}.{entries[j][1]}' for j in included)
                        alternatives={t for j in included for t in aliases[words[j]]}
                        # If a run proceeds past an absent name, was it actually
                        # absent in the source prose? Locate both disputed names.
                        competing=' '.join(str(j) for j in (27,68,69,70,71) if refs['summary'][j] in alternatives)
                        found.append(dict(id=h,family=meta[h],pattern=no,label=typ,gap=gap,
                            size=match[-1]-start+1,at=' '.join(mark),also=other,competing=competing))
                        if f:print(h,no,mark,gap,' '.join(words[max(0,start-3):match[-1]+4]),file=f)
    if f:f.close()
    write(out/'trace.csv','id family pattern label gap size at also competing',found)
    print('works',groups,'patterns',len(routes),'paths',len(route_rows))
    totals=Counter()
    for width in (0,40):
        for kind in ['unchanged','other']:
            k={(r['family'],r['pattern']) for r in found if r['gap']==width and r['label']==kind}
            totals[width,kind]=len(k)
    print('family patterns',totals,Counter(r['id'] for r in found).most_common(12))


def test():
    q=('ا','ب','ج','د')
    for n in (0,1,2,40,41):
        words=['ا']+['الله']*n+['ب','ج','د']
        pos={t:[words.index(t)] for t in q}
        assert bool(trace(words,pos,q,0,0))==(n<2)
        assert bool(trace(words,pos,q,0,40))==(n<=40)


if __name__=='__main__':
    test()
    main(*map(Path,sys.argv[1:]))

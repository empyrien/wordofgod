"""Require every constituent four-word window to occur exactly twice in the entire pool."""
from interleave import *


def run(folder,q,write):
    code={}
    def pack(stream):
        v=array('I',(code.setdefault(t,len(code)) for t in stream))
        assert v.itemsize==4
        return v.tobytes()
    source=pack(t for w in q.values() for t in w)
    avoid={source[i:i+16] for i in range(0,len(source)-15,4)}
    U={str(n):pack(w) for n,w,p in qa(folder)}
    fam={}
    for author in ('BB','BH'):
        for pin,meta,raw in records(folder,author):
            if pin=='BB00002':continue
            s=pack(t for line in paragraphs(raw) for t in tokens(line))
            parts={pin+'.'+str(j//3600+1):s[j:j+3600] for j in range(0,len(s),3600)}
            U.update(parts)
            fam.update({k:GROUP[pin] for k in parts})
    count=Counter()
    for x in U.values():
        count.update(x[i:i+16] for i in range(0,len(x)-15,4))
    twice={g for g,v in count.items() if v==2 and g not in avoid}
    del count
    starts={}
    pairs=defaultdict(list)
    for unit,s in U.items():
        for i in range(0,len(s)-23,4):
            if s[i:i+16] in twice and s[i+4:i+20] in twice and s[i+8:i+24] in twice:
                g=s[i:i+24]
                if g in starts:
                    first,j=starts.pop(g)
                    if unit!=first:pairs[first,unit].append((j,i//4+1))
                else:starts[g]=(unit,i//4+1)
    bins={g:[] for g in ('QA','BB-within','BH-within','BB-across','BH-across')}
    links=combine(pairs,6)
    # Prune cross-author and cross-population links before generating triples.
    def kind(k):return 'QA' if k.isdigit() else k[:2]
    for unit,r in links.items():
        for k in list(r):
            if kind(unit)!=kind(k):del r[k]
    for row in score_links(links,None):
        n=row['unit']
        allkeys=[n]+row['others']
        if kind(n)=='QA':bins['QA'].append(row)
        elif len({k.split('.')[0] for k in allkeys})==1:bins[kind(n)+'-within'].append(row)
        elif len({fam[k] for k in allkeys})==3:bins[kind(n)+'-across'].append(row)
    results={g:summarize(t) for g,t in bins.items()}
    results['QA']['focus']=[r for r in bins['QA'] if r['unit']=='101' and r['others']==['17','96']]
    for k,r in results.items():print(k,r['counts'],r['runs'])
    save('rarity.json',results,write)


if __name__=='__main__':
    run(*cli())

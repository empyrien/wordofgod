"""Audit the alternations fixed in alternation.md. Positions are one-based in each unit."""
from double import *
from array import array


def matches(units,exclude,d):
    # Exact byte keys, no hash truncation. A negative value marks a third occurrence.
    index={}
    names=list(units)
    assert max(map(len,units.values()))<4*65536
    for a,name in enumerate(names):
        x=units[name]
        for i in range(len(x)//4-d+1):
            g=x[4*i:4*(i+d)]
            pos=(a<<16)+i
            old=index.get(g)
            if old is None:index[g]=pos
            elif isinstance(old,int) and old>=0 and old>>16!=a:index[g]=(old,pos)
            elif old!=-1:index[g]=-1
    bypair=defaultdict(list)
    for g,t in index.items():
        if not isinstance(t,tuple) or g in exclude:continue
        a,b=t
        bypair[names[a>>16],names[b>>16]].append((a%65536+1,b%65536+1))
    return combine(bypair,d)


def combine(bypair,d):
    links=defaultdict(dict)
    for (a,b),result in bypair.items():
        seg=[]
        for i,j in sorted(result):
            if seg and seg[-1][0]-seg[-1][1]==i-j and seg[-1][0]+seg[-1][2]>=i:
                seg[-1][2]=i+d-seg[-1][0]
            else:seg.append([i,j,d])
        if len(seg)>=2:
            links[a][b]=seg
            links[b][a]=sorted([j,i,k] for i,j,k in seg)
    return links


def triples(units,fam,exclude,d):
    return score_links(matches(units,exclude,d),fam)


def score_links(links,fam):
    for n,sources in links.items():
        for a,b in combinations(sorted(sources),2):
            if fam and len({fam[n],fam[a],fam[b]})!=3:continue
            spans=sorted([i,j,k,s] for s in (a,b) for i,j,k in sources[s])
            bad=sum(i+k>p for (i,j,k,s),(p,q,h,t) in zip(spans,spans[1:]))
            crossed=sum(j+k>q for s in (a,b) for (i,j,k),(p,q,h) in zip(sources[s],sources[s][1:]))
            runs=sum(1 for k,g in groupby(spans,key=lambda t:t[-1]))
            size=[len({l for i,j,k in sources[s] for l in range(i,i+k)}) for s in (a,b)]
            yield dict(unit=n,others=[a,b],spans=spans,coverage=size,runs=runs,overlaps=bad,conflicts=crossed)


def summarize(gen):
    freq=Counter()
    totals=Counter()
    top=defaultdict(list)
    def rank(r):
        return (-r['runs'],-min(r['coverage']),-sum(r['coverage']),r['unit'],r['others'])
    def add(group,t):
        top[group].append(t)
        top[group].sort(key=rank)
        del top[group][10:]
    for t in gen:
        totals['tested']+=1
        flag=t['runs']>=8 and min(t['coverage'])>=40
        add('any',t)
        if t['overlaps']:totals['overlaps']+=1
        if t['conflicts']:totals['conflicts']+=1
        if flag:totals['flags_before_order']+=1
        if t['conflicts'] or t['overlaps']:continue
        totals['ordered']+=1
        freq[str(t['runs'])]+=1
        if flag:
            totals['flags']+=1
            add('flags',t)
        add('ordered',t)
    return dict(counts=totals,runs=freq,top=top)


def run(folder,q,write):
    code={}
    def pack(w):
        a=array('I',(code.setdefault(t,len(code)) for t in w))
        assert a.itemsize==4
        return a.tobytes()
    src=pack(t for v in q.values() for t in v)
    def exclude(d):
        return {src[i:i+4*d] for i in range(0,len(src)-4*d+1,4)}
    Q={str(n):pack(w) for n,w,p in qa(folder)}
    output={}
    for d in (5,6,7):
        rows=list(triples(Q,None,exclude(d),d))
        r=summarize(rows)
        r['focus']=[t for t in rows if t['unit']=='101' and t['others']==['17','96']]
        r['units']=len(Q)
        output['QA'+str(d)]=r
    d=6
    skip=exclude(d)
    for author in ('BB','BH'):
        U={}
        families={}
        within=[]
        eligible=0
        for pin,metadata,raw in records(folder,author):
            if pin=='BB00002':continue
            s=pack(t for line in paragraphs(raw) for t in tokens(line))
            parts={pin+'.'+str(j//3600+1):s[j:j+3600] for j in range(0,len(s),3600)}
            U.update(parts)
            families.update({k:GROUP[pin] for k in parts})
            if len(parts)>=3:
                eligible+=1
                within.extend(triples(parts,None,skip,d))
        output[author+'-within']=dict(works=eligible,**summarize(within))
        output[author+'-across']=dict(units=len(U),**summarize(triples(U,families,skip,d)))
    for k,r in output.items():print(k,r['counts'],r['runs'])
    save('alternations.json',output,write)


if __name__=='__main__':
    run(*cli())

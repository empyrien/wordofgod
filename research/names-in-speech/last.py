"""Where do selected sequences stop?
python3 -B last.py RAW DATA
Column lengths, scores and end positions use the same search as route.py.
"""
from collections import Counter,defaultdict
import random,sys
from pathlib import Path
from math import prod
from diagnose import route,data,write,trace
from panel import corpus,read

RUNS=99999


def profile(raw,parts,lex,m):
    wanted={p.ref['work'] for p in parts}
    lengths={(h,k):len(w) for h,_,_,a,p in corpus(raw,('BH','BB','AB')) if h in wanted for k,w in zip(a,p)}
    pos=list(range(route.ROWS))
    for q in parts:
        u=q.ref
        q.edge=lengths[u['work'],q.original]
        q.boundary=u['words'][1]==q.edge
        q.size=u['words'][1]-u['words'][0]
        q.last=q.at[-1]+1==q.edge
        q.lang=u['lang']
        q.sig=q.speech,q.lang,len(q.names)
        q.bits,end=route.route(q.names,q.disc,m[q.half][2],pos,lex)
        p=trace(end)
        q.order=len(p)
        q.finish=0 if not p else q.at[p[-1][1]]+1
        q.at_end=q.finish==q.edge
        q.direct=0
        q.direct_end=0
        # All four consecutive recognized slots, allowing alternative assignments.
        for j in range(len(q.names)-3):
            f=q.names[j:j+4]
            if any(a*lex.V+b in lex.blocked for a,b in zip(f,f[1:])):continue
            prev=lex.rows_of[f[0]]
            for z in f[1:]:
                prev=[s for s in lex.rows_of[z] if any(1<=s-r<=route.STEP for r in prev)]
            if prev:
                q.direct+=1
                q.direct_end+=int(q.at[j+3]+1==q.edge)


def compare(parts):
    for group in ['speech','other','all']:
        for lang in ['ar','fa','both']:
            for bound in [True,False]:
                ps=[q for q in parts if (group=='all' or q.speech==(group=='speech'))
                    and (lang=='both' or q.lang==lang) and q.boundary==bound]
                for route_len in ['any','none','2','3','4+']:
                    qs=[q for q in ps if route_len=='any' or
                        route_len=='none' and q.order==0 or
                        route_len=='4+' and q.order>=4 or
                        route_len==str(q.order)]
                    if not qs:continue
                    yield dict(group=group,language=lang,piece_end='paragraph' if bound else 'call',
                         order=route_len,n=len(qs),name_at_edge=sum(q.last for q in qs),
                         route_at_edge=sum(q.at_end for q in qs),
                         successive_four=sum(q.direct for q in qs),successive_at_edge=sum(q.direct_end for q in qs))


def options(q,lex,m,pos):
    # All paths with >=4 members. The tie convention selects the earliest end.
    best=0.
    ending=-1
    worth=m[q.half][2]
    def walk(i,r,k,b):
        nonlocal best,ending
        score=b-2*(len(q.names)-i-1)
        if k>=4 and (score>best or score==best>0 and i<ending):
            best,ending=score,i
        for j in range(i+1,min(len(q.names),i+route.LOOK+1)):
            if q.names[i]*lex.V+q.names[j] in lex.blocked:continue
            for s in lex.rows_of[q.names[j]]:
                d=pos[s]-pos[r]
                if 0<d<=route.STEP:walk(j,s,k+1,b+worth[s]-q.disc[j]-d-2*(j-i-1))
    for j,f in enumerate(q.names[:-3]):
        for r in lex.rows_of[f]:walk(j,r,1,-2*j)
    return best,ending


def main(raw,out):
    lex,parts,m=data(raw)
    profile(raw,parts,lex,m)
    table=list(compare(parts))
    write(out/'ends.csv',' '.join(table[0]),table)
    chosen=[q for q in parts if q.order>=4]
    assert len(chosen)==9 and all(q.at_end for q in chosen)
    refs={(r['id'],int(r['paragraph'])):float(r['score']) for r in read(out/'BH-four.csv') if r['test']=='actual'}
    rows=[]
    groups=[]
    for q in chosen:
        b,j=options(q,lex,m,list(range(route.ROWS)))
        assert j==len(q.names)-1 and abs(b-refs[q.ref['work'],q.original])<=1e-6
        peers=[x for x in parts if x.boundary and x.sig==q.sig and x.family!=q.family]
        near=sorted(peers,key=lambda x:(abs(x.size-q.size),x.no))[:50]
        groups.append(peers)
        rows.append(dict(id=q.ref['work'],paragraph=q.original,words=q.size,names=len(q.names),n=len(peers),
                      ending=sum(x.last for x in peers),near=len(near),near_ending=sum(x.last for x in near),
                      transfers=0,transfers_at_end=0))

    touched=sorted({r//19*19 for q in chosen for a in q.names for r in lex.rows_of[a]})
    rng=random.Random(982261)
    endings=Counter()
    dims=Counter()
    for i in range(RUNS):
        # Other nineteen-row blocks cannot enter the nine tests and need no draw.
        dest=list(range(route.ROWS))
        for s in touched:dest[s:s+19]=rng.sample(dest[s:s+19],19)
        n=hits=0
        for q,row in zip(chosen,rows):
            _,j=options(q,lex,m,dest)
            if j>=0:
                n+=1
                row['transfers']+=1
                if q.at[j]+1==q.edge:
                    hits+=1
                    row['transfers_at_end']+=1
        endings[n,hits]+=1
    # Matched passages have to come from distinct families.
    for i in range(RUNS):
        while True:
            sim=[rng.choice(pool) for pool in groups]
            if len({x.family for x in sim})==len(chosen):break
        dims[sum(x.last for x in sim)]+=1
    trials=[dict(test='lists',eligible=n,last=e,count=z) for (n,e),z in sorted(endings.items())]
    trials+=[dict(test='matched',eligible=len(chosen),last=e,count=z) for e,z in sorted(dims.items())]
    for name,v in [('end-matches',rows),('end-draws',trials)]:
        write(out/(name+'.csv'),' '.join(v[0]),v)
    print(len(chosen),sum(z['transfers'] for z in rows),sum(z['transfers_at_end'] for z in rows))
    print(dims[9],RUNS,prod(x['ending']/x['n'] for x in rows),prod(x['near_ending']/x['near'] for x in rows))


if __name__=='__main__':main(*map(Path,sys.argv[1:]))

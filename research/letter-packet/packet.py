"""Locate the eight fixed units, one printed control and part-matches.
python3 -B packet.py PREPARED DOCS FURTHER NEW_OUTPUT
"""
from pathlib import Path
from bisect import bisect_right
from itertools import accumulate
from collections import defaultdict
import csv
import sys
import json
import random

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'return-of-titles'))
from further import extra, scan, U
from forecast import read

HOST = 'BH00027'
UNITS = [(29,33),(35,41),(43,47),(50,53),(56,59),(96,98),(100,102),(104,106),(67,72)]
K = 7


def prepare(raw):
    lines = {int(n):[p for t in w if (p:=U.letters(t))]
             for line in (raw/'forms.tsv').open() if line.startswith(HOST+'\t')
             for _,n,*w in [line.split()]}
    assert list(lines)==list(range(1,119))
    full=''.join(''.join(w) for w in lines.values())
    assert len(full)==28331
    result=[]
    for n,m in UNITS:
        w=[v for i in range(n,m+1) for v in lines[i]]
        if n==43:
            assert lines[n][-1]=='هو'
            w=w[len(lines[n])-1:]
        if w[-1]=='انتهي':
            w.pop()
        q=''.join(w)
        assert full.count(q)==1
        result.append((n,m,len(w),q,full.index(q)))
    return full,result


def index(queries):
    keys=defaultdict(set)
    for j,q in enumerate(queries):
        for i in range(len(q)-K+1):
            keys[q[i:i+K]].add(j)
    return keys


def locate(queries,keys,text):
    """For edit budget d at least n-K+1-K*d target K-grams must match.
    An edit disrupts at most K. Each surviving occurrence has a distinct
    source start. Every interval of length <= n+d fits in a window of
    twice that length, stepped by n+d. This filter may overcount.
    """
    counts=defaultdict(int)
    lengths=[len(q)+12*len(q)//100 for q in queries]
    for i in range(len(text)-K+1):
        for j in keys.get(text[i:i+K],()):
            b=i//lengths[j]
            counts[j,b]+=1
            if b:
                counts[j,b-1]+=1
    for (j,b),num in sorted(counts.items()):
        q=queries[j]
        d=len(q)*12//100
        at_least=len(q)-K+1-K*d
        assert at_least>0
        if num<at_least:
            continue
        a=b*lengths[j]
        window=text[a:a+2*lengths[j]]
        cost,stop=U.least(q,window)
        if cost<=d:
            rc,width=U.least(q[::-1],window[:stop][::-1])
            assert rc==cost and width>=len(q)-d
            yield j,a+stop-width,a+stop,cost


def collapse(candidates):
    # One best location per overlapping neighbourhood. Presence, not frequency.
    kept=[]
    for j,a,b,d in sorted(set(candidates), key=lambda r:(r[3],r[0],r[1],r[2])):
        if not any(j==k and min(b,y)-max(a,x)>=.5*min(b-a,y-x) for k,x,y,e in kept):
            kept.append((j,a,b,d))
    return sorted(kept)


def controls():
    U.tests()
    rng=random.Random(42027)
    total=0
    for n in [240,495,1183]:
        q=''.join(rng.choices('abcdefghijklmnop',k=n))
        d=n*12//100
        for m in [0,n-3,n+1,n+d-1,n+d+4]:
            for example in [q,q[:n//2]+'#'*d+q[n//2:],q[:n//2]+q[n//2+d:],
                            ''.join('#' if i in range(0,d*8,8) else c for i,c in enumerate(q)),
                            q[2:]+q[:2],q.replace('e','#'),'#'*n,q[:-d-1]+'#'*(d+1)]:
                s='!'*m+example+'!'*20
                out=collapse(locate([q],index([q]),s))
                cost,b=U.least(q,s)
                assert bool(out)==(cost<=d) and (not out or cost==min(e for j,a,b,e in out))
                total+=1
    return total


def main(raw,docs,more,out):
    assert __debug__
    count=controls()
    full,items=prepare(raw)
    queries=[r[3] for r in items]
    keys=index(queries)
    partial=defaultdict(list)
    for j,q in enumerate(queries):
        for i in range(len(q)-23):
            partial[q[i:i+24]].append((j,i))
    out.mkdir()
    U.write(out,'units.csv','unit first last words letters source_start',
         [[i+1,a,b,k,len(q),off] for i,(a,b,k,q,off) in enumerate(items)])
    matches=[]
    subset=[]
    tallies=defaultdict(int)

    def compare(source,text,ref=None):
        tallies['volumes' if ref else 'other_records']+=1
        hits=collapse(locate(queries,keys,text))
        for j,a,b,d in hits:
            q=queries[j]
            position=items[j][-1]
            left,right=full[max(0,position-140):position],full[position+len(q):position+len(q)+140]
            L=U.extends(left,text[max(0,a-140):a])
            R=U.extends(right,text[b:b+140])
            runs=list(U.index_runs(q,24)(text[a:b]))
            matches.append([j+1,source,a,b,d,U.chain(runs),int(L),int(R),
                            ref(a) if ref else '',ref(b-1) if ref else ''])
        # Partial echoes. A maximum chain anywhere in a work can cross gaps.
        details=defaultdict(list)
        for k in range(len(text)-23):
            for j,i in partial.get(text[k:k+24],()):
                if i and k and queries[j][i-1]==text[k-1]:
                    continue
                q=queries[j]
                w=24
                while i+w<len(q) and k+w<len(text) and q[i+w]==text[k+w]:
                    w+=1
                details[j].append((i,k,w))
        for j,runs in details.items():
            n=len(queries[j])
            # Upper bound avoids long quadratic work on weak echoes.
            if sum(w for _,_,w in runs)<n*.2:
                continue
            amount=U.chain(runs)
            if amount*5<n:continue
            i,k,w=max(runs,key=lambda r:r[2])
            subset.append([j+1,source,amount,n,w,i,k,ref(k) if ref else ''])

    for lib in (scan.sources(docs),extra(more)):
        for v,words in lib:
            if v==42:continue
            end=list(accumulate(len(t) for t,p,l in words))
            compare(str(v),''.join(t for t,p,l in words),lambda j:words[bisect_right(end,j)][1])
    assert tallies['volumes']==48
    print('Copies',matches,flush=True)
    for pin,w in read(raw):
        if pin!=HOST:
            compare(pin,''.join(w))
    assert tallies['other_records']==23211
    U.write(out,'locations.csv','unit source start stop edits exact_chain prior following page_start page_end',matches)
    U.write(out,'partial.csv','unit source exact_chain total longest start in_copy page',subset)
    (out/'checks.json').write_text(json.dumps(dict(tallies,artificial=count),indent=2)+'\n')
    print('raw',len(matches),'partial',len(subset),flush=True)


if __name__=='__main__':
    if not __debug__:raise ValueError('Run without -O')
    main(*(Path(f) for f in sys.argv[1:]))

"""Issue masked panels. Never show the two stages to the same reader."""
from bisect import bisect_right
from collections import defaultdict,Counter
from hashlib import sha256
from pathlib import Path
from random import Random
from maps import read,save
from rebuild import FAMILIES,index
import sys,csv

TASK="""Evaluate the {count} anonymous passages below in their original Arabic script. They may be Arabic, Persian, or mixed. Each has {n} normalized words without most diacritics. Do they make continuous sense in exactly this order? A clipped beginning or end is allowed, including an unfinished final clause. Require an intelligible, grammatically plausible thought spanning the whole passage. Do not repair spelling, rearrange words, add missing words inside, or accept an unrelated list of phrases. Do not name a source. Judge each line independently. Do not use tools or outside sources.
Respond with exactly one line per item and nothing else. Use the ID, a single space, then Y (a defensible connected reading), U (genuinely uncertain) or N (a break), a space, and at most 24 English words giving either a concrete literal sense or the specific obstacle. No Markdown or punctuation around the ID or verdict.
"""
def digest(x):return sha256(x.encode()).hexdigest()

def positions(works,home,ends,avoid,n,rng):
    for p,g,k,l,s,t in works:
        if t-s<n:continue
        valid=[];a=s
        for b in ends[bisect_right(ends,s):bisect_right(ends,t)]:
            for i in range(a,b-n+1):
                if not any(i<=x<i+n for x in avoid):valid.append(i)
            a=b
        if valid:
            start=rng.choice(valid)
            return p,list(range(start,start+n))
    raise ValueError(home)

def prepare(raw,tmp,out,scorer='primary'):
    folder=tmp if scorer=='primary' else tmp/scorer
    new=scorer=='sequence'
    assert scorer in ('sequence','primary')
    v,f,w,b,end,d=read(raw,tmp)
    data={k:index(tmp,k)[1]for k in FAMILIES}
    leaders=list(csv.DictReader((tmp/scorer/'selected.csv').open()))
    runs=[]
    for j,r in enumerate(leaders):
        family=r['family']
        z=data[family][int(r['i'])]
        key=r['work']
        assert key==d[int(z[0])][0]
        q=(z[3:].astype('i8')+1).tolist()
        rank=int(r['map'])or int(r['rank'])
        kind=family if int(r['map'])else 'selected'
        runs.append((rank,kind,key,q))
        if kind!='selected':continue
        seed=int(digest(('local-27-sequence-' if new else 'local-27-')+key),16)
        rng=Random(seed)
        shuffle=q[:16];extra=q[16:]
        rng.shuffle(shuffle);rng.shuffle(extra)
        runs.append((rank,'shuffle',key,shuffle+extra))
        s,t=d[int(z[0])][-2:]
        match=[r2 for r2 in d if r2[1]=='BH'and r2[3]==r['catalogue']]
        match.sort(key=lambda x:(x[0]!=key,abs(x[5]-x[4]-(t-s)),x[0]))
        p,span=positions(match,key,b,set(q),47,rng)
        runs.append((rank,'stride',p,span[::2]))
        p,other=positions(match,key,b,set(q+span),24,rng)
        runs.append((rank,'intact',p,other))
    assert len(runs)==30
    record=[dict(group=r,condition=k,work=p,global_indices=' '.join(str(i+1)for i in pos))
            for r,k,p,pos in runs]
    for n in (16,24):
        rng=Random((728379 if new else 710761)+n)
        decks=[[]for _ in range(6)]
        for rank in range(1,6):
            ids=[j for j,item in enumerate(runs)if item[0]==rank]
            assert len(ids)==6
            rng.shuffle(ids)
            for deck,j in zip(decks,ids):deck.append(j)
        used={};counts=[]
        for y,deck in enumerate(decks,1):
            rng.shuffle(deck)
            lines=[]
            for j in deck:
                src=' '.join(f[w[i]]for i in runs[j][3][:n])
                token=used.get(src)
                if token is None:
                    token=('Q' if new else 'P')+f'{n}{y}{len(lines)+1}'
                    used[src]=token
                    lines.append(token+' '+src)
                record[j]['t'+str(n)]=token
                record[j]['sha'+str(n)]=digest(src)
            counts.append(len(lines))
            target=folder/f'panel-{n}-{y}.txt'
            target.write_text(TASK.format(n=n,count=len(lines))+'\n'+'\n'.join(lines)+'\n')
        print('stage',n,counts,len(used),flush=True)
        assert min(counts)>=3
    save(out/'cards.csv',record)

if __name__=='__main__':prepare(*map(Path,sys.argv[1:4]),*sys.argv[4:])

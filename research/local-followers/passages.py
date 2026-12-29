"""Trace the five selected readings. python3 -B passages.py RAW OUT [--read]"""
from pathlib import Path
from collections import Counter,defaultdict
from bisect import bisect_right
from hashlib import sha256
import sys,csv
from scope import assemble,alphabet,save,mask
from stream import records

def main(raw,out):
    meta,w,b=assemble(raw)
    v,f=alphabet(raw)
    rare,_=mask(w,b)
    chosen={}
    sites=[]
    candidates=defaultdict(set)
    loc={p:(s,t)for p,g,k,l,s,t in meta if g=='BH'}
    leaders=list(csv.DictReader((out/'primary'/'selected.csv').open()))
    for r in csv.DictReader((out/'cards.csv').open()):
        if r['condition']!='selected':continue
        p=r['work'];s,t=loc[p]
        j=int(r['group'])
        lead=leaders[j-1]
        assert lead['work']==p
        pos=[int(i)-1 for i in r['global_indices'].split()]
        assert s<min(pos)<max(pos)<t
        val=int(lead['number'])
        assert all(v[w[i-1]]==val for i in pos)
        assert [i+1 for i in range(pos[0]-1,pos[-1])if v[w[i]]==val]==pos
        plain=w[pos].tolist()
        for n in [16,24]:
            text=' '.join(f[q]for q in plain[:n])
            assert sha256(text.encode()).hexdigest()==r['sha'+str(n)]
        if '--read' in sys.argv:print(j,p,val,' '.join(f[q]for q in plain[:16]),'|',' '.join(f[q]for q in plain[16:]))
        chosen[p]=(pos,plain,j)
        for i in range(23):
            candidates[tuple(plain[i:i+2])].add((p,i))
        for i,h in enumerate(pos):
            g=h-1
            assert bisect_right(b,g)==bisect_right(b,h)
            q=None if i==0 else pos[i-1]-1
            sites.append(dict(work=p,slot=i+1,marker=g-s+1,word=h-s+1,number=val,
                marker_type=int(w[g]),word_type=int(w[h]),outside=int(rare[g]),
                prior_gap=''if q is None else g-q,
                scored=int(0<i<16 and g-q>=30 and w[q]!=w[g])))
    assert len(chosen)==5
    # Include all BB and BH paragraphs, even duplicate witnesses, in the overlap check.
    longest=defaultdict(lambda:1)
    counts=Counter()
    for pin,k,l,ends,x in records(raw,('BH','BB')):
        st=0
        for en in ends:
            for i in range(st,en-1):
                for p,a in candidates.get((x[i],x[i+1]),()):
                    counts[p,a]+=1
                    n=2
                    u=chosen[p][1]
                    while i+n<en and a+n<len(u) and x[i+n]==u[a+n]:n+=1
                    longest[p]=max(longest[p],n)
            st=en
    stats=[]
    for p,(pos,plain,j)in chosen.items():
        markers=Counter(int(w[h-1])for h in pos)
        sc=sum(r['scored']for r in sites if r['work']==p)
        assert sc==int(next(r['qualified']for r in leaders if r['map']=='0'and r['work']==p))
        stats.append(dict(rank=j,work=p,unique_markers=len(markers),modal=max(markers.values()),
                     unique_followers=len(set(plain)),scored=sc,
                     adjacent_pairs_seen=sum(counts[p,i]>0 for i in range(23)),
                     longest=longest[p],source_span=pos[-1]-pos[0]+2))
    save(out/'positions.csv',sites);save(out/'overlap.csv',stats)
if __name__=='__main__':main(*map(Path,sys.argv[1:3]))

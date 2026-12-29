"""Score the two blind judgments on each Joseph reading.
python3 -B between_score.py DATA
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path
from breaks import read

def totals(data):
    metadata={r['card']:r for r in read(data/'echo-readers-deck.csv')}
    assert len(metadata)==27
    panel=defaultdict(dict)
    for r in read(data/'echo-review.csv'):
        n=r['card']
        name=r['reader']
        assert name in ('Claude Code','Codex') and name not in panel[n]
        k=int(metadata[n]['parts'])
        m=r['joins']
        assert len(m)==k-1 and set(m)<=set('+-?')
        assert r['verdict'] in ('F','P','N')
        if r['span']=='0':
            assert r['verdict']=='N'
            a=b=1
        else:
            a,b=map(int,r['span'].split('-'))
            assert 1<=a<b<=k and m[a-1:b-1]=='+'*(b-a)
        # Keep the reader's own distinction between one joined phrase and a clause.
        edges=set(range(a,b)) if r['verdict']!='N' else set()
        panel[n][name]=r['verdict'],m,edges
    tally=defaultdict(Counter)
    for n,t in metadata.items():
        (c,u,a),(d,v,b)=(panel[n][j] for j in ('Claude Code','Codex'))
        f=c==d=='F'
        common=len(a&b)  # intersection of two intervals, possibly empty
        z=tally[t['source']]
        z.update(rows=1,claude_full=int(c=='F'),codex_full=int(d=='F'),
                 both_full=int(f),both_five=int(common>=5),both_short_only=int(common>0 and c==d=='P'),
                 agree_join=sum(x==y=='+' for x,y in zip(u,v)),joins=len(u))
        print(n,t['chapter'],t['source'],c,d,common)
    for source,z in tally.items():
        print(source,dict(z))
        assert z['rows']==9
    return tally

if __name__=='__main__':
    totals(Path(sys.argv[1]))

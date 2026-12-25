"""Mask repeated strings; keep permutations of each phrase in different packets."""
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import csv,json,sys

HERE=Path(__file__).resolve().parent
def h(s):
    return sha256(s.encode()).hexdigest()


def deal(src,out,kind):
    assert kind in ('pronouns','chain')
    out.mkdir()
    data=json.loads((src/'cards.json').read_text())
    key=json.loads((src/'key.json').read_text())
    groups=defaultdict(set)
    for r in data:
        if kind=='pronouns':
            groups[r['text']].add(key[str(r['card'])]['group'])
        else:
            groups[r['text']].add(tuple(sorted(r['text'].split())))
    take=sorted(groups,key=lambda x:h(kind+'/reader/'+x))
    decks=[[] for _ in range(6 if kind=='pronouns' else 2)]
    by=defaultdict(set)
    lookup={}
    for i,text in enumerate(take,1):
        avoid=set().union(*(by[g] for g in groups[text]))
        eligible=[n for n in range(len(decks)) if n not in avoid]
        assert eligible
        n=min(eligible,key=lambda n:(len(decks[n]),n))
        for g in groups[text]:
            by[g].add(n)
        decks[n].append(str(i)+' '+text)
        lookup[text]=(i,n+1,h(text))
    with (out/'lookup.csv').open('x',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['card','id','packet','sha256'])
        for r in data:w.writerow([r['card'],*lookup[r['text']]])
    for n,deck in enumerate(decks,1):
        for a in 'ab':
            d=out/f'd{n}{a}'
            d.mkdir()
            (d/'cards.txt').write_text('\n'.join(deck)+'\n')
            (d/'read.txt').write_bytes((HERE/'read.txt').read_bytes())
    print(kind,len(data),len(take),list(map(len,decks)))


if __name__=='__main__':
    deal(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])

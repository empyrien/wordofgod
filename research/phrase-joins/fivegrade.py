"""Join the votes across blinded deck numbers. Keep the meaning check separate."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,json,math,sys
from five import ORDERS,EDGES,digest,HERE

BASE=HERE/'five'


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def marks(seq):
    root=BASE/('s'+seq)
    mapping=rows(root/'ids.csv')
    out=defaultdict(dict)
    for deck in sorted(set(r['deck'] for r in mapping)):
        grp=[r for r in mapping if r['deck']==deck]
        votes=[line.strip().split('|') for line in (root/(deck+'.psv')).read_text().splitlines() if line.strip()]
        assert [r['id'] for r in grp]==[t[0].strip() for t in votes],deck
        for r,t in zip(grp,votes):
            v=t[1].strip()
            assert v in ('Y','U','N') and len(t)>=3
            d=out[r['item']]
            assert deck[-1] not in d
            d[deck[-1]]=(v,' / '.join(t[2:]).strip())
    assert len(out)==48 and all(set(d)=={'a','b'} for d in out.values())
    return out


def both(votes):
    return all(v=='Y' for v,note in votes.values())


def sign(w,l):
    return min(1.,2*sum(math.comb(w+l,x) for x in range(min(w,l)+1))/2**(w+l))


def compare(pairs,success):
    cells=Counter()
    for p in pairs:
        a,b=[int(success[p[k]]) for k in ['intact','exchanged']]
        cells[str(a)+str(b)]+=1
    return {'intact':cells['10']+cells['11'],'exchanged':cells['01']+cells['11'],
            'both':cells['11'],'neither':cells['00'],'sign_p':sign(cells['10'],cells['01'])}


def panel(out):
    out.mkdir()
    pairs=rows(BASE/'s1234'/'pairs.csv')
    first=marks('1234')
    last=marks('123456')
    good_a={k:both(a) for k,a in first.items()}
    good_b={k:both(a) for k,a in last.items()}
    both_stages={k:good_a[k] and good_b[k] for k in first}
    same=sorted((k for k in first if both_stages[k]),key=lambda k:digest('agree/'+k))
    result={'opening':compare(pairs,good_a),'continuation':compare(pairs,good_b),
            'both_panels':compare(pairs,both_stages)}
    print(result)
    cards=[]
    for i,k in enumerate(same,1):
        notes=[tag+'  '+notes[k][reader][1] for notes,label in [(first,'First'),(last,'Full')]
               for reader,tag in [('a',label+' A'),('b',label+' B')]]
        cards.append(str(i)+'\n'+'\n'.join(notes))
    (out/'ids.json').write_text(json.dumps(dict(enumerate(same,1)),indent=2)+'\n')
    (out/'cards.txt').write_text('\n\n'.join(cards)+'\n')
    (out/'scores.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    panel(Path(sys.argv[1]))

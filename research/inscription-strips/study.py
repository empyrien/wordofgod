"""Use the three nineteen-letter bands once each. No transcribed expansions."""
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
from hashlib import sha256
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'unbroken-steps'))
import screen as S
NDECK=112


def paths(raw):
    for file,digest in json.loads((HERE.parent/'number-readings/prepared.json').read_text())['sha256'].items():
        if file in ('forms-index.tsv','records.tsv','forms.tsv','records.csv'):
            assert sha256((raw/file).read_bytes()).hexdigest()==digest
    src='BB00381'
    meta,forms=S.load(raw,[dict(source=src,target=src)])
    _,ends,steps=meta[src]
    bands=[]
    for i in (8,9,10):
        letters=forms[src][ends[i-1]:ends[i]]
        def clean(it):
            return ''.join(it).replace('ـ','')
        assert clean(letters[:19])==clean(letters[19:])
        assert all(len(clean([s]))==1 for s in letters[:19])
        row=list(steps[ends[i-1]:ends[i-1]+19])
        assert min(row)>0
        bands.append(row)
    assert bands[0][4:10]==[30,30,5,1,30,1]
    for column in range(19):
        yield 'band',column+1,(bands[0][column:]+bands[1]+bands[2])[:24]
        yield 'radial',column+1,[n for triplet in list(zip(*bands))[column:] for n in triplet][:24]


def destinations(raw):
    for line in (raw/'records.tsv').open():
        if not line.startswith('BH'):
            continue
        pin,family,_,_,n,*rest=line.split()
        if not (pin==family and pin!='BH00001'):
            continue
        ends=[0]+list(map(int,rest[:int(n)]))
        for paragraph,(base,end) in enumerate(zip(ends,ends[1:]),1):
            yield pin,paragraph,base,end-base,ends[-1]-base


def listings(raw,out):
    bank=list(destinations(raw))
    old={(int(r['word']),r['target'],int(r['paragraph'])):r for r in S.sites()
         if r['source']=='BB00381' and r['source_paragraph']=='8'}
    assert len(old)==99
    old_ids=set()
    counts=[]
    routes=[]
    for kind,start,step in paths(raw):
        pos=list(accumulate(step))
        inside=eligible=exposed=untouched=0
        if len(pos)>=12:
            for dest,p,base,length,rest in bank:
                if length<pos[11]:
                    continue
                inside+=1
                avail=[i for i in pos if i<=rest]
                eligible+=int(len(avail)>=18)
                prev=old.get((start,dest,p)) if kind=='band' else None
                num=prev['id'] if prev else ''
                if prev:
                    old_ids.add(num)
                    exposed+=1
                    before=S.ints(prev['continuous'])
                    assert avail[:12]==before[:12]
                    eq=next((i for i,(x,y) in enumerate(zip(before,avail)) if x!=y),min(len(avail),len(before)))
                    assert eq>=min(20-start,len(avail),len(before))
                    untouched+=int(eq>=18)
                else:
                    eq=''
                routes.append([str(len(routes)+1),kind,start,dest,p,base,num,eq,len(avail),' '.join(map(str,avail))])
        counts.append([kind,start,len(step),' '.join(map(str,step)),pos[11] if len(pos)>=12 else '',
                       pos[17] if len(pos)>=18 else '',inside,eligible,exposed,untouched])
    assert old_ids=={r['id'] for r in old.values()}
    S.dump(out/'values.csv','path column steps values pos12 pos18 fits12 fits18 previous unchanged18',counts)
    S.dump(out/'routes.csv','id path column target paragraph base previous shared_prefix available positions',routes)
    return len(bank),len(set(r[0] for r in bank))


def cards(raw,out):
    out.mkdir()
    scanned,nworks=listings(raw,out)
    data=S.read(out/'routes.csv')
    valid=[r for r in data if int(r['available'])>=18]
    meta,forms=S.load(raw,[dict(source='BB00381',target=r['target']) for r in valid])
    controls=sorted(valid,key=lambda r:S.h('strips/control/'+r['id']))[:48]
    ids={r['id'] for r in controls}
    lookup=[]
    groups=defaultdict(set)
    for r in valid:
        i,pin,p,base=r['id'],r['target'],int(r['paragraph']),int(r['base'])
        _,ends,_=meta[pin]
        assert base==ends[p-1]
        x=S.ints(r['positions'])[:18]
        steps=[b-a for a,b in zip([0]+x,x)]
        rival=list(accumulate(S.rival(steps[:12])))+x[12:]
        assert x[:1]==rival[:1] and x[11:]==rival[11:]
        sample=dict(order=x,rival=rival)
        if i in ids:
            u=int(S.h('strips/prose/'+i),16)%(ends[p]-base-17)+1
            native=list(range(u,u+18))
            sample.update(prose=native,mixed=sorted(native,key=lambda n:S.h('strips/mix/'+i+'/'+str(n))))
        for arm,pos in sample.items():
            text=' '.join(forms[pin][base+t-1] for t in pos)
            assert len(text.split())==18
            lookup.append([i,r['path'],arm,' '.join(map(str,pos)),text])
            groups[text].add((pin,p))
    unique=sorted(groups,key=lambda t:S.h('strips/card/'+t))
    key={t:i for i,t in enumerate(unique,1)}
    assert len(set(key.values()))==len(key)
    S.dump(out/'lookup.csv','route path arm offsets card sha256',
           ([i,g,k,ps,key[t],S.h(t)] for i,g,k,ps,t in lookup))
    used=defaultdict(set)
    decks=[[] for _ in range(NDECK)]
    for t in unique:
        avoid=set().union(*(used[loc] for loc in groups[t]))
        choices=[j for j in range(NDECK) if j not in avoid]
        if not choices:
            # Add packets when a single very long paragraph supports many starts.
            choices=[len(decks)]
            decks.append([])
        j=min(choices,key=lambda v:(len(decks[v]),S.h(t+'/'+str(v))))
        for loc in groups[t]:
            used[loc].add(j)
        decks[j].append(f'{key[t]} {t}')
    cardsizes=[]
    for j,deck in enumerate(decks,1):
        if not deck:
            continue
        d=out/('d%03d'%j)
        d.mkdir()
        (d/'cards.txt').write_text('\n'.join(deck)+'\n')
        (d/'read.txt').write_bytes((HERE/'read.txt').read_bytes())
        cardsizes.append([d.name,len(deck),S.h((d/'cards.txt').read_text())])
    S.dump(out/'decks.csv','name n sha256',cardsizes)
    stats=dict(paragraphs=scanned,books=nworks,eligible12=dict(Counter(r['path'] for r in data)),
               eligible18=dict(Counter(r['path'] for r in valid)),
               eligible24=dict(Counter(r['path'] for r in valid if int(r['available'])==24)),
               overlap=sum(bool(r['previous']) for r in valid),
               same18=sum(int(r['shared_prefix'] or 0)>=18 for r in valid),
               works=len({r['target'] for r in valid}),
               sites=len({(r['target'],r['paragraph']) for r in valid}),
               unique=len(key),cards=len(lookup),controls=len(ids),packets=len(cardsizes))
    (out/'summary.json').write_text(json.dumps(stats,sort_keys=True,indent=2)+'\n')
    print(stats)


if __name__=='__main__':
    cards(*map(Path,sys.argv[1:]))

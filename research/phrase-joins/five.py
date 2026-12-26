"""Paired known-text calibration. Never use a work twice across matched sets."""
import csv, sys, itertools, hashlib, json
from pathlib import Path
from collections import Counter, defaultdict

HERE=Path(__file__).resolve().parent
SALT='five/2026/'
ORDERS=['1234','2413','4321','3142']
EDGES=[''.join(t) for t in itertools.permutations('1234',2)]
assert sorted(j for o in ORDERS for j in [o[:2],o[1:3],o[2:]])==sorted(EDGES)


def digest(t):
    return hashlib.sha256(t.encode()).hexdigest()


def key(r):
    return '/'.join(r[c] for c in ['block','arm','set'])


def signature(r):
    return tuple(r['block'].split('-')[:3])+tuple(r['join'+str(i)+str(i+1)] for i in range(1,6))


def select():
    with (HERE/'sets.tsv').open() as f:
        rows=sorted((r for r in csv.DictReader(f,delimiter='\t')
                     if r['block'].split('-')[2] in ('BB','BH')),
                     key=lambda r:digest(SALT+key(r)))
    groups=defaultdict(list)
    for r in rows:
        if r['arm']=='written':
            groups[signature(r)].append(r)
    seen=set()
    pairs=[]
    counts=Counter()
    for r in rows:
        if r['arm']!='exchanged':
            continue
        options=[p for p in groups[signature(r)] if p['block']!=r['block']]
        counts['possible_pairs']+=len(options)
        counts['exchanged_with_any_match']+=int(bool(options))
        if r['block'] in seen or len(pairs)==24:
            continue
        chosen=next((p for p in options if p['block'] not in seen),None)
        if chosen:
            seen.update([r['block'],chosen['block']])
            pairs.append([r,chosen])
    return pairs,counts


def restore(raw,pairs):
    places=[r['piece'+str(i)] for pair in pairs for r in pair for i in range(1,7)]
    needed={t.rsplit('.',1)[0] for t in places}
    pins=[t.split('.')[0] for t in places]
    assert set(Counter(pins).values())<={1,6}
    assert len(set(pins))==len(pairs)*7
    parts={}
    with (raw/'forms.tsv').open() as stream:
        for item in stream:
            row=item.rstrip('\n').split('\t')
            loc='.'.join(row[:2])
            if loc in needed:
                assert loc not in parts
                parts[loc]=row[2:]
    restored={}
    for t in places:
        loc,i=t.rsplit('.',1)
        piece=parts[loc][int(i)-1:int(i)+3]
        assert len(piece)==4 and all(piece)
        restored[t]=piece
    return restored

def packet(dest,rows,kind):
    note=(HERE/(kind+'.txt')).read_text()
    ids=[]
    for tag in 'ab':
        items=sorted(rows,key=lambda x:digest(SALT+kind+'/'+tag+'/'+x[0]))
        for k in range(0,len(items),12):
            d=dest/('d'+str(k//12+1)+tag)
            d.mkdir(parents=True)
            (d/'read.txt').write_text(note)
            text=''
            for i,(code,s) in enumerate(items[k:k+12],1):
                text+=str(i)+' '+s+'\n'
                ids.append([d.name,str(i),code,digest(s)])
            (d/'cards.txt').write_text(text)
    with (dest/'ids.csv').open('x',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['deck','id','item','sha256'])
        w.writerows(ids)


def build(raw,dest):
    pairs,counts=select()
    assert len(pairs)>=12,len(pairs)
    text=restore(raw,pairs)
    dest.mkdir()
    profile=Counter()
    with (dest/'pairs.csv').open('x',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['pair','source','profile','exchanged','intact'])
        for i,(x,y) in enumerate(pairs,1):
            assert signature(x)==signature(y)
            shape=signature(x)
            category='-'.join(shape[:3])
            profile[category]+=1
            w.writerow([i,category,''.join(shape[3:]),key(x),key(y)])
    for seq in ORDERS+['123456']+EDGES:
        rows=[(key(r),' '.join(word for s in seq for word in text[r['piece'+s]]))
              for pair in pairs for r in pair]
        typ={2:'link',4:'read',6:'continue'}[len(seq)]
        packet(dest/('s'+seq),rows,typ)
    print(counts,len(pairs),profile)


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))

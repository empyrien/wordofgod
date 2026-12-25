"""Validate the primary ballots, distinguish missing responses and tally controls.
python3 -B tally.py DECKS ANSWERS NEW_DIR [--partial]
ANSWERS contains p001.psv through p128.psv with model.csv.
"""
from collections import Counter,defaultdict
from pathlib import Path
import sys
from screen import read, h, dump, sites, NPACK


def extract(file, ids=None):
    ballots={}
    for v in file.read_text(encoding='utf8').splitlines():
        cells=[s.strip() for s in v.strip().split('|')]
        i,m=cells[:2]
        assert i.isdigit() and i not in ballots and m in ('N','Y','U','E'), (file,i,m)
        if m=='N':
            assert len(cells)==2,(file,i)
            ballots[i]=m,0,0,''
        else:
            assert len(cells)==5,(file,i,cells)
            l,r=int(cells[2]),int(cells[3])
            assert 1<=l<=r<=12 and r-l>=7 and (r<12)==(m=='E') and cells[-1],(file,i,l,r)
            ballots[i]=m,l,r,cells[-1]
    if ids is not None:
        assert list(ballots)==ids,(file,set(ballots)^set(ids))
    return ballots


def merge(sheets,answers,partial):
    by_id={}
    manifest=[]
    model={r['packet']:r['reader'] for r in read(answers/'model.csv')}
    decks=read(sheets/'decks.csv')
    assert len(decks)==NPACK
    for d in decks:
        code=d['packet']
        p=answers/(code+'.psv')
        if partial and not p.exists():
            continue
        cards=(sheets/code/'cards.txt').read_text(encoding='utf8')
        assert h(cards)==d['sha256']
        ids=[s.split()[0] for s in cards.splitlines()]
        assert len(ids)==int(d['size'])
        ballots=extract(p,ids)
        tally=Counter(row[0] for row in ballots.values())
        manifest.append([code,model[code],h(p.read_text()),len(ids),
                         *[tally[m] for m in 'YUEN']])
        for k in ids:
            assert k not in by_id
            by_id[k]=code,model[code],*ballots[k]
    if not partial:
        assert len(manifest)==len(model)==NPACK
    return manifest,by_id


def tally(sheets,answers,out,partial):
    manifest,by_id=merge(sheets,answers,partial)
    records=read(sheets/'lookup.csv')
    routes={r['id']:r for r in sites()}
    arms=defaultdict(Counter)
    byroute=defaultdict(dict)
    rows=[]
    for d in records:
        i=d['card']
        if i not in by_id:
            continue
        route,arm=d['route'],d['arm']
        packet,model,m,l,r,_=by_id[i]
        t=routes[route]
        for panel in ('all','reader '+model,'source '+t['source'][:2],'language '+t['lang']):
            cnt=arms[panel,arm]
            cnt['n']+=1
            cnt[m]+=1
            cnt['full']+=int(m=='Y' and l==1)
            cnt['reaches']+=int(m in ('Y','U'))
        byroute[route][arm]=m
        rows.append([route,arm,i,packet,m,l,r])
    pairs=Counter()
    possible=[]
    for route,d in byroute.items():
        if not {'order','rival'}<=d.keys():
            continue
        a,b=d['order'],d['rival']
        pairs[a,b]+=1
        if a in ('Y','U') or b in ('Y','U'):
            possible.append((route,a,b))
    out.mkdir()
    dump(out/'packets.csv','packet reader sha256 n Y U E N',manifest)
    dump(out/'roles.csv','panel arm n Y U E N fullY reaches',
         ([set_,k,c['n'],*[c[m] for m in 'YUEN'],c['full'],c['reaches']]
          for (set_,k),c in sorted(arms.items())))
    dump(out/'pairs.csv','order rival n',([a,b,n] for (a,b),n in sorted(pairs.items())))
    dump(out/'possible.csv','route order rival',possible)
    dump(out/'votes.csv','route arm card packet vote begin end',rows)
    print('unique cards',len(by_id),'paired',sum(pairs.values()),'flagged pairs',len(possible))
    for (set_,arm),t in sorted(arms.items()):
        if set_=='all':
            print(arm,dict(t))


if __name__=='__main__':
    assert len(sys.argv)==4 or (len(sys.argv)==5 and sys.argv[4]=='--partial')
    tally(*map(Path,sys.argv[1:4]),len(sys.argv)==5)

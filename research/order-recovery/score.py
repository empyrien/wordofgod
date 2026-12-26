"""Withhold one whole indexed item per report family.
python3 -B score.py RAW RESULTS NEW_OUT
"""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys
from find import U,read,digest


def prediction(pages, position, options, restrict):
    """Only positions and shuffled labels. No strings or catalogue identifiers."""
    assert len(pages)>=2
    order=sorted(options,key=lambda pair:(min(abs(pair[0]-x) for x in pages),pair[0],pair[1]))
    if restrict:
        def within(n):
            if position==0:
                return (n-pages[0])*(pages[1]-pages[0])<0
            if position==len(pages):
                return (n-pages[-1])*(pages[-1]-pages[-2])>0
            return (n-pages[position])*(n-pages[position-1])<0
        order=[r for r in order if within(r[0])]
    return order[:3]


def same(a,b):
    """Check a returned item against the missing words, using the original gates."""
    if not min(len(a),len(b)) or abs(len(a)-len(b))*100>12*len(a):
        return False
    runs=list(U.index_runs(a,U.K)(b))
    return (any(i<50 for i,j,n in runs) and any(i+n>len(a)-50 for i,j,n in runs)
            and U.chain(runs)*10>=7*len(a) and U.least(a,b)[0]*100<=12*len(a))


def main(raw,found,out):
    assert prediction([2,7],0,[(8,0),(1,1)],True)==[(1,1)]
    assert prediction([7,2],1,[(8,0),(3,1)],True)==[(3,1)]
    assert prediction([7,2],2,[(8,0),(3,1),(1,2)],True)==[(1,2)]
    _,shelves,words=read(raw)
    docs={p:''.join(t) for p,t in words.items()}
    blocks=defaultdict(list)
    for r in csv.DictReader((found/'blocks.csv').open()):
        if r['retained']=='1':
            blocks[r['report']].append((int(r['start']),r['block']))
    groups=defaultdict(list)
    for r in csv.DictReader((found/'groups.csv').open()):
        if r['panel']=='related':
            continue
        h=r['report']
        v=int(r['volume'])
        landmarks=dict(zip(r['items'].split(),map(int,r['pages'].split())))
        if len(landmarks)<2:
            continue
        for a,p in sorted(blocks[h]):
            listed=p in landmarks
            if listed and len(landmarks)<3:
                continue
            if not listed and any(s==p or docs[s]==docs[p] for _,s in shelves[v]):
                continue
            remaining=[(b,landmarks[s],s) for b,s in sorted(blocks[h]) if s in landmarks and s!=p and docs[s]!=docs[p]]
            if len(remaining)<2:
                continue
            groups[r['panel'],r['family'],'listed' if listed else 'unlisted'].append((digest(h,v,p),h,v,p,a,remaining))
    table=[]
    for (panel,fam,kind),g in sorted(groups.items()):
        _,h,v,p,a,remain=min(g)
        pos=sum(b<a for b,_,_ in remain)
        visible={docs[l] for _,_,l in remain}
        candidates={(page,digest('blind',v,pin)):pin for page,pin in shelves[v]
                    if pin!=h and pin in docs and docs[pin] and docs[pin] not in visible}
        pages=[n for _,n,_ in remain]
        for mode in ['nearest','order']:
            trial=prediction(pages,pos,candidates.keys(),mode=='order')
            ranked=[candidates[r] for r in trial]
            passed=[x for x in ranked if same(docs[p],docs[x])]
            table.append([panel,fam,kind,h,v,p,pos,' '.join(map(str,pages)),mode,len(candidates),
                          ' '.join(f'{page}/{candidates[page,i]}' for page,i in trial),' '.join(passed),int(bool(passed))])
    out.mkdir()
    U.write(out,'trials.csv','panel family target report volume hidden position visible_pages method candidates ranks hits matched',table)
    totals={}
    for panel in ['new','discovery']:
        for label in ['listed','unlisted']:
            section=[r for r in table if r[0]==panel and r[2]==label]
            freq=Counter((i[-1],j[-1]) for i,j in zip(section[::2],section[1::2]))
            totals[panel+'_'+label]=dict(families=sum(freq.values()),both=freq[1,1],nearest=freq[1,0],
                order=freq[0,1],neither=freq[0,0])
    (out/'summary.json').write_text(json.dumps(totals,indent=2)+'\n')
    print(totals)


if __name__=='__main__':
    main(*(Path(x) for x in sys.argv[1:]))

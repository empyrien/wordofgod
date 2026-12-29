"""Reconcile ordered physical readings, compare neighbors and score the recorded forecasts.
Run after hidden.py. The human image readings are inputs in starts.csv.
"""
from collections import defaultdict
from itertools import combinations, groupby
from pathlib import Path
import re
import sys

from gather_sites import HERE, read, write

STANDARD=list(range(1,72))
THREE=[66,68,69]


def pairs(a):
    return set(zip(a,a[1:]))


def sequence(a):
    return ' '.join(map(str,a))


def decompose(a,b):
    """Maximal runs of shared forward neighbors, including isolated items."""
    rank={x:i for i,x in enumerate(b)}
    for _,part in groupby(enumerate(a),lambda p:rank[p[1]]-p[0]):
        yield [x for i,x in part]


def comparison(orders):
    comparisons=[]
    runs=[]
    for aa,bb in combinations(orders,2):
        fulla,fullb=orders[aa],orders[bb]
        a=[x for x in fulla if x in fullb]
        b=[x for x in fullb if x in fulla]
        assert set(a)==set(b) and len(set(a))==len(a)==len(b)
        common=pairs(a) & pairs(b)
        natural=pairs(fulla) & pairs(fullb)
        assert natural<=common
        blocks=list(decompose(a,b))
        assert sum(len(x)-1 for x in blocks)==len(common)
        for block in blocks:
            runs.append(dict(a=aa,b=bb,a_shared=a.index(block[0])+1,b_shared=b.index(block[0])+1,
                             count=len(block),items=sequence(block),
                             unbroken=int(pairs(block)<=natural)))
        discord=[(x,y) for x,y in combinations(a,2) if b.index(x)>b.index(y)]
        mismatch=[j+1 for j,(x,y) in enumerate(zip(a,b)) if x!=y]
        comparisons.append(dict(a=aa,b=bb,shared=len(a),
                    original_slots_equal=sum(x==y for x,y in zip(fulla,fullb)),
                    original_links=len(natural),shared_slots_equal=len(a)-len(mismatch),
                    shared_links=len(common),longest_shared=max(map(len,blocks)),
                    reversals=len(discord),comparisons=len(a)*(len(a)-1)//2,
                    reversed_pairs_if_under_ten=' '.join(f'{x}/{y}' for x,y in discord) if len(discord)<10 else '',
                    shifted_shared_slots=sequence(mismatch)))
    return comparisons,runs


def main(out):
    metric=read(HERE.parent/'paired/metrics.csv')
    assert [int(r['section']) for r in metric if r['ar_ya_ibn']=='0']==THREE
    groups=defaultdict(list)
    sources=read(HERE/'starts.csv')
    for r in sources:
        groups[r['witness']].append(r)
    orders={'Standard':STANDARD}
    for code,rows in groups.items():
        frames=[int(r['frame']) for r in rows]
        assert frames==sorted(frames) and len(set(int(r['item']) for r in rows))==len(rows)
        orders[code]=[int(r['item']) for r in rows]
    ref=orders['INBA36']
    plan=(HERE/'interior-plan.md').read_text()
    frozen=[int(s) for line in re.findall(r'^\| 44\d \| ([\d ]+) \|$',plan,re.M)
            for s in line.split()]
    # The recorded forecast includes leaf numbers 440 to 447.
    assert frozen==ref
    leaders=read(out/'leaders.csv')
    typed=[int(r['item']) for r in leaders if r['volume']=='30']
    assert typed==STANDARD
    orders['INBA30typed']=typed
    matches=[]
    for v,name in [('30','INBA30typed'),('36','INBA36')]:
        section=orders[name]
        subset=[r for r in leaders if r['volume']==v]
        assert [int(r['item']) for r in subset if int(r['item']) in section]==section
        for number in STANDARD:
            lead=next((r for r in subset if int(r['item'])==number),{})
            row=next((r for r in groups.get(name,[]) if int(r['item'])==number),{})
            decision=('no seed' if not lead else 'outside section' if number not in section else
                      'secure' if lead['secure']=='1' else 'weak')
            matches.append(dict(volume=v,item=number,typed_word=lead.get('word',''),
                                typed_page=lead.get('page',''),status=decision,
                                rank=section.index(number)+1 if number in section else '',
                                frame=row.get('frame',''),leaf=row.get('leaf','')))
    rows=[]
    for n in STANDARD:
        r=dict(item=n,plural=int(n in THREE))
        for label,a in orders.items():
            r[label]=a.index(n)+1 if n in a else ''
        rows.append(r)
    checks=[]
    for wit,expected in [('Princeton22',ref),('Michigan962',STANDARD),('Columbia',STANDARD)]:
        data=groups[wit]
        a=orders[wit]
        for j in range(max(len(expected),len(a))):
            pred=expected[j] if j<len(expected) else ''
            actual=a[j] if j<len(a) else ''
            region=data[j]['scope'] if j<len(data) else 'missing slot'
            # Columbia begins part way through a body. Strict first-opening test ineligible.
            checks.append(dict(witness=wit,slot=j+1,predicted=pred,observed=actual,exact=int(pred==actual),
                        scope=region,interior=int(wit=='Princeton22' and region=='middle' and 8<=j+1<=67),
                        provenance={'Princeton22':'interior-plan','Columbia':'partial-opening diagnostic',
                                    'Michigan962':'michigan-plan'}[wit]))
    blind=[r for r in checks if r['interior']]
    assert len(blind)==59 and [r['slot'] for r in blind]==list(range(9,68))
    print('Princeton 22 interior starts',sum(r['exact'] for r in blind),'of',len(blind),
          'missed positions',[r['slot'] for r in blind if not r['exact']])
    print('Absent standard numbers',{k:sorted(set(STANDARD)-set(a)) for k,a in orders.items()})
    for name,a in orders.items():
        assert len(a)==len(set(a)) and set(a)<=set(STANDARD)
    comparisons,runs=comparison(orders)
    for name,tab in [('ranks',rows),('forecasts',checks),('reconcile',matches),
                     ('comparisons',comparisons),('blocks',runs)]:
        write(out/(name+'.csv'),' '.join(tab[0]),tab)


if __name__=='__main__':
    main(Path(sys.argv[1]))

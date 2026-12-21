"""Independent integer-only reconstruction from the two submitted ending tables."""
from collections import Counter,defaultdict
from itertools import permutations
from math import lcm,prod
from pathlib import Path
import json
import csv
import re

HERE=Path(__file__).resolve().parent
LABELS=[''.join(s) for s in permutations('1234')]


def load(series,name):
    with (HERE.parent/(series+'-modes-rhyme')/(name+'.csv')).open(encoding='utf-8',newline='') as f:
        yield from csv.DictReader(f)


def ending_data():
    counts=[Counter() for _ in range(4)]
    for r in load('five','endings'):
        j=int(r['section'])
        if j<=4:
            counts[j-1][r['last_word'][-1]]+=1
    bags=defaultdict(lambda:[[] for _ in range(4)])
    for r in load('names','endings'):
        bags[int(r['unit'])][int(r['position'])-1].append((int(r['paragraph']),r['last_word']))
    groups={int(r['marker']):int(re.search(r'واحد\s+(\d+)',r['label'])[1])
            for r in load('names','units') if r['eligible']=='True'}
    return counts,bags,groups


def winners(counts,bags):
    lengths=list(map(len,bags))
    # Mean log score per section -> product^(1/n). LCM makes every exponent
    # integral. All permutations contain the same four denominator factors.
    root=lcm(*lengths)
    cells=[[prod(c[w[-1]]+1 for _,w in section)**(root//len(section))
            for section in bags] for c in counts]
    products={p:prod(cells[j][int(d)-1] for j,d in enumerate(p)) for p in LABELS}
    best=max(products.values())
    pair=max(products['1234'],products['1243'])
    return ([p for p,v in products.items() if v==best],
            [p for p in ['1234','1243'] if products[p]==pair])


def probability(votes,options):
    poly=[1]
    for c in votes.values():
        expanded=[0]*(len(poly)+max(c[p] for p in options))
        for i,v in enumerate(poly):
            for p in options:
                expanded[i+c[p]]+=v
        poly=expanded
    observed=sum(c['1234'] for c in votes.values())
    return observed,sum(poly[observed:]),sum(poly)


def main():
    counts,bags,groups=ending_data()
    obj=json.loads((HERE/'results.json').read_text(encoding='utf-8'))
    results={r['marker']:r for r in json.loads((HERE/'orders.json').read_text(encoding='utf-8'))}
    assert len(results)==len(bags)==112 and counts==obj['counts']['end']
    for sample in ['primary','short']:
        votes=[defaultdict(Counter),defaultdict(Counter)]
        for marker,b in bags.items():
            row=results[marker]
            assert groups[marker]==row['vahid']
            assert [[(p,w[-1]) for p,w in block] for block in b]==[
                   [(v[0],v[1]) for v in block] for block in row['sections']]
            if (min(map(len,b))>=3)!=(sample=='primary'):
                continue
            for q,(kind,picks) in enumerate(zip(['full','last_pair'],winners(counts,b))):
                assert sorted(row['end'][kind]['best'])==picks,marker
                votes[q][groups[marker]][picks[0] if len(picks)==1 else 'tie']+=1
        for key,ledger,options in zip(['full','pair'],votes,[LABELS,['1234','1243']]):
            result=probability(ledger,options)
            r=obj['results']['end_'+sample][key]
            assert result==(r['hits'],r['numerator'],r['denominator'])
            print(sample,key,*result)


if __name__=='__main__':
    main()

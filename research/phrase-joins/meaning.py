"""Separate meaning agreement, local links and complete passages."""
from fivegrade import BASE,ORDERS,EDGES,marks,both,compare,rows
from collections import Counter,defaultdict
from pathlib import Path
import csv,sys,json


def run(out):
    pairs=rows(BASE/'s1234'/'pairs.csv')
    panel={seq:marks(seq) for seq in ORDERS+EDGES+['123456']}
    yes={seq:{k:both(x) for k,x in d.items()} for seq,d in panel.items()}
    ids=json.loads((BASE/'ids.json').read_text())
    keep={k:{'first':yes['1234'][k],'full':yes['123456'][k]} for k in yes['1234']}
    assert set(ids.values())=={k for k,w in keep.items() if all(w.values())}
    checks=defaultdict(str)
    for reader in ('one','two'):
        d=[x.split('|') for x in (BASE/(reader+'.psv')).read_text().splitlines() if x.strip()]
        assert [r[0] for r in d]==list(ids)
        for i,v,*reason in d:
            assert v in ('Y','N','U') and any(reason)
            checks[ids[i]]+=v
    passed={k:checks.get(k)=='YY' for k in keep}
    result={'five_joins':compare(pairs,passed),'consistency':dict(Counter(checks.values())),
            'pairs_by_source':dict(Counter(p['source'] for p in pairs)),
            'profiles':dict(Counter(p['profile'] for p in pairs)),
            'all_zero':compare([p for p in pairs if p['profile']=='00000'],passed),
            'breakdown':{},'orders':{},'link_table':{}}
    out.mkdir()
    records=[]
    counts=defaultdict(Counter)
    for p in pairs:
        for tag in ('intact','exchanged'):
            k=p[tag]
            for seq in ORDERS:
                links=[seq[j:j+2] for j in range(3)]
                m=sum(yes[e][k] for e in links)
                whole=int(yes[seq][k])
                group=tag+'/'+('written' if seq=='1234' else 'different')
                counts[group][str(m)+'links/'+str(whole)]+=1
                records.append([p['pair'],k,tag,p['source'],p['profile'],seq,m,whole,
                                int(yes['123456'][k]) if seq=='1234' else '',
                                checks.get(k,'') if seq=='1234' else '',
                                int(passed[k]) if seq=='1234' else ''])
    result['link_table']={k:dict(c) for k,c in counts.items()}
    for sub in set(p['source'] for p in pairs):
        result['breakdown'][sub]=compare([p for p in pairs if p['source']==sub],passed)
    for s in ORDERS:result['orders'][s]=compare(pairs,yes[s])
    with (out/'table.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('pair id arm split profile order local_yes whole_yes full_yes consistency passes'.split())
        w.writerows(records)
    (out/'result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(result['five_joins'],result['consistency'],result['all_zero'])
    print(result['orders'])
    print(result['link_table'])

if __name__=='__main__':run(Path(sys.argv[1]))

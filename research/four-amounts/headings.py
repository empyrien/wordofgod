"""Count eligible edges before extracting a single new word. See headings-plan.md."""
import csv
from collections import Counter
import json
from pathlib import Path
import re
import sys
sys.dont_write_bytecode=True
from read import ABJAD, HERE, consecutives, names, reference, tokens
from replicate import pool


def prepare(record,reading,units,ps):
    u=units[record['unit_index']]
    assert u['marker']==record['marker'] and u['eligible']
    r={k:record[k] for k in ('unit_index','marker','vahid','gate')}
    r.update(scan=reading['pdf'])
    if reading['status']!='read':
        return r | {'stop':reading['status']}
    # Only the invocation of the first section can authorize this title.
    stop=u['sections'][0]['paras'][0][0]
    invocations=[(j,m[1]) for j in range(u['marker']+1,stop)
                 if (m:=re.fullmatch(r'بسم الله (\S+) \1',names.fold(ps[j-1])))]
    r['invocations']=invocations
    if len(invocations)!=1 or invocations[0][1]!=names.fold(reading['repeated']):
        return r | {'stop':'no verified repeated opening'}
    k=names.fold(reading['name']).removeprefix('ال')
    r['key']=k
    if len(k)!=4 or not all(c in ABJAD for c in k):
        return r | {'stop':'not four valued letters'}
    r['indices']=[ABJAD[c] for c in k]
    r['sizes']=[sum(len(names.fold(p).split()) for _,p in s['paras']) for s in u['sections']]
    if any(i>n for i,n in zip(r['indices'],r['sizes'])):
        return r | {'stop':'index outside section'}
    return r


def main(folder):
    raw=names.load(folder)
    units=names.segment(raw)
    original=json.loads((HERE/'ledger.json').read_text(encoding='utf-8'))
    selected=[g for g in original if g.get('stop')=='no explicit name before first section'
              and 8<=g['vahid']<=11]
    with (HERE/'rubrics.csv').open(encoding='utf-8',newline='') as f:
        ms=list(csv.DictReader(f))
    assert len(selected)==len(ms)==53
    assert [(g['vahid'],g['gate']) for g in selected]==[(int(r['vahid']),int(r['gate'])) for r in ms]
    gates=[prepare(g,r,units,raw) for g,r in zip(selected,ms)]
    kept=[g for g in gates if 'stop' not in g]
    pairs=consecutives(kept)
    counts=Counter(x['vahid'] for x,y in pairs)
    summary=Counter(g.get('stop','eligible') for g in gates)
    out=dict(summary=summary,edges=len(pairs),by_vahid=counts,gates=gates)
    print(summary,'edges',len(pairs),counts)
    if len(pairs)<10 or sum(n>=2 for n in counts.values())<2:
        out['stop']='insufficient consecutive gates'
    else:
        for g in kept:
            u=units[g['unit_index']]
            g['picks']=[list(tokens(s['paras']))[i-1] for s,i in zip(u['sections'],g['indices'])]
        attested,_=reference(folder)
        out['trial']=pool([dict(vahid=a['vahid'],left=a['marker'],right=b['marker'],
                                words=[a['picks'][-1]['word'],b['picks'][0]['word']])
                           for a,b in pairs],attested)
        print({k:v for k,v in out['trial'].items() if k not in ('rows','hist')})
    (HERE/'headings.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main(Path(sys.argv[1]))

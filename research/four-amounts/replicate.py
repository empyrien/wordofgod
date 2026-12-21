"""Disjoint check of the noticed junction result. See replicate-plan.md."""
from collections import Counter,defaultdict
from itertools import permutations
from math import factorial
from pathlib import Path
import sys
import re
import json

sys.dont_write_bytecode=True
from read import HERE, inv, names, ABJAD, tokens, reference, consecutives


def distribution(matrix):
    # Treat sources carrying identical words as distinct labelled choices.
    # A polynomial coefficient counts assignments with exactly that many hits.
    n=len(matrix)
    prev={0:Counter({0:1})}
    for row in matrix:
        updated=defaultdict(Counter)
        for mask,hist in prev.items():
            for j,hit in enumerate(row):
                bit=1<<j
                if mask&bit:
                    continue
                dest=updated[mask|bit]
                for score,v in hist.items():
                    dest[score+hit]+=v
        prev=updated
    ans=prev[(1<<n)-1]
    assert sum(ans.values())==factorial(n)
    if n<=7:
        assert ans==Counter(sum(matrix[i][j] for i,j in enumerate(p)) for p in permutations(range(n)))
    return ans


def pool(pairs,attested):
    blocks=defaultdict(list)
    hits=rev=0
    for e in pairs:
        a,b=e['words']
        blocks[e['vahid']].append((a,b))
        e['hit']=(a,b) in attested
        e['reverse']=(b,a) in attested
        hits+=e['hit']
        rev+=e['reverse']
    poly=Counter({0:1})
    for group in blocks.values():
        d=distribution([[int((a,b) in attested) for _,b in group] for a,_ in group])
        nxt=Counter()
        for j,c in poly.items():
            for i,v in d.items():
                nxt[i+j]+=c*v
        poly=nxt
    total=sum(poly.values())
    ge=sum(v for k,v in poly.items() if k>=hits)
    eligible=len(pairs)>=10 and sum(len(g)>=2 for g in blocks.values())>=2
    return dict(hits=hits,edges=len(pairs),reverse=rev,sizes={k:len(g) for k,g in blocks.items()},
                expectation=sum(k*v for k,v in poly.items())/total, assignments=total,
                at_least=ge,p=ge/total if eligible else None,hist=dict(sorted(poly.items())),rows=pairs)


def endpoints(g,summary):
    n=46+20*(g['vahid']-1)+g['gate']
    w=names.fold(summary[n-1])
    triple=w.split()[-3:]
    res={'summary':n,'forms':triple}
    if len(triple)!=3 or not all(len(t)==5 and t.endswith('ا') for t in triple):
        return res|dict(stop='form or length')
    choices={t[0]+t[-2] for t in triple}
    if len(choices)!=1 or not all(c in ABJAD for c in next(iter(choices))):
        return res|dict(stop='no consensus on both endpoints')
    return res | dict(ends=next(iter(choices)))


def examine(g,summary,units,raw):
    a=endpoints(g,summary)
    state={k:g[k] for k in ('marker','unit_index','vahid','gate')} | a
    if 'stop' in state:
        return state
    r=names.fold(summary[state['summary']-1])
    match=re.search(r'(?:^| )قل الله (\S+) فوق(?: |$)', r)
    u=units[g['unit_index']]
    assert u['marker']==g['marker']
    end=units[g['unit_index']+1]['marker'] if g['unit_index']+1<len(units) else len(raw)+1
    current=next((m[1] for p in raw[g['marker']:end-1] if
                  (m:=re.fullmatch(r'بسم الله (\S+) \1',names.fold(p)))),None)
    state['epithets']=[match[1] if match else None,current]
    if not match or not current or current.removeprefix('ال')!=match[1]:
        return state|dict(stop='summary and rubric not verified')
    indices=[ABJAD[c] for c in state['ends']]
    sections=[list(tokens(u['sections'][j]['paras'])) for j in (0,3)]
    state.update(indices=indices,sizes=[len(s) for s in sections])
    if any(i>len(s) for i,s in zip(indices,sections)):
        return state|dict(stop='index outside section')
    state['picks']=[s[i-1] for i,s in zip(indices,sections)]
    return state


def main(folder):
    ledger=json.loads((HERE/'ledger.json').read_text(encoding='utf-8'))
    source=[g for g in ledger if 'stop' not in g]
    summary=next(inv.paragraphs(b) for k,_,b in inv.records(folder,'BB00016') if k=='BB00016')
    control=[]
    for g in source:
        r=endpoints(g,summary)
        target=g['key'][0]+g['key'][-1]
        control.append(dict(vahid=g['vahid'],marker=g['marker'],target=target,**r,
                            exact=r['ends']==target if 'ends' in r else None))
    checks={}
    for key,omit in [('all',False),('excl_VI',True)]:
        group=[r for r in control if r['exact'] is not None and not (omit and r['vahid']==6)]
        checks[key]=[sum(r['exact'] for r in group),len(group)]
    x,n=checks['excl_VI']
    print('Calibration',checks)
    out=dict(calibration=checks,controls=control)
    attested,_=reference(folder)
    def score(rows):
        return pool([dict(vahid=a['vahid'],left=a['marker'],right=b['marker'],
                          words=[a['picks'][-1]['word'],b['picks'][0]['word']])
                     for a,b in consecutives(rows)],attested)
    out['first']=score(source)
    if n>=8 and x>=.8*n:
        raw=names.load(folder)
        units=names.segment(raw)
        subset=[examine(g,summary,units,raw) for g in ledger
                if g.get('stop')=='no explicit name before first section' and 8<=g['vahid']<=11]
        out['gates']=subset
        out['trial']=score([g for g in subset if 'stop' not in g])
        print(Counter(g.get('stop','complete') for g in subset))
    else:
        out['stop']='calibration threshold'
    for family in ('first','trial'):
        if family in out:
            print(family,{k:v for k,v in out[family].items() if k not in ('hist','rows')})
    (HERE/'replication.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main(Path(sys.argv[1]))

"""One-based, unwrapped word indices from four letters. See plan.md."""
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean
import sys
import json
import re

sys.dont_write_bytecode = True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'voice-order'))
from order import study
names=study('names')
inv=names.inventory
ABJAD=dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",[*range(1,10),*range(10,100,10),*range(100,1001,100)]))
ABJAD.update({"پ":2,"چ":3,"ژ":7,"گ":20,"ؤ":6,"ئ":10})
KEY=re.compile(r'(?:^| )معرفه اسم (\S+)')
N=19999


def tokens(paras):
    for num,text in paras:
        split=[(w,tok) for w in text.split() for tok in names.fold(w).split()]
        assert [t for w,t in split]==names.fold(text).split()
        for j,(original,word) in enumerate(split,1):
            yield dict(p=num,w=j,word=word,original=original)


def gate(i,u,ps,banks):
    g=dict(unit_index=i,marker=u['marker'],label=u['label'])
    if not u['eligible'] or not all(names.endings(s['paras']) for s in u['sections']):
        return g | dict(stop="not one of the 112 ordered nonempty gates")
    if u['marker']==194:
        return g | dict(stop='source example')
    g['vahid'],g['gate']=map(int,re.search(r'واحد\s+(\d+)\s+باب\s+(\d+)',g['label']).groups())
    start=g['marker']
    for j in range(start+1,min(start+3,u['sections'][0]['start'])):
        match=KEY.search(names.fold(ps[j-1]))
        if match:
            key=match[1].removeprefix('ال')
            g.update(heading=j, key=key)
            break
    else:
        return g | dict(stop='no explicit name before first section')
    if len(key)!=4 or not all(ch in ABJAD for ch in key):
        return g | dict(stop='not four valued letters')
    g['indices']=[ABJAD[ch] for ch in key]
    sections=[list(tokens(s['paras'])) for s in u['sections']]
    g['sizes']=[len(s) for s in sections]
    g['picks']=[s[k-1] if len(s)>=k else None for s,k in zip(sections,g['indices'])]
    if None in g['picks']:
        return g | dict(stop='index outside section')
    banks[g['marker']]=sections
    return g


def alternative(g,banks,rng):
    out=[]
    for s,i in zip(banks[g['marker']],g['indices']):
        options=[j for j in range(max(1,i-19),min(len(s),i+19)+1) if j!=i]
        j=rng.choice(options) if options else i
        out.append(s[j-1])
    return out


def reference(folder):
    attested=set()
    count=0
    for pin,meta,b in inv.records(folder,'BH'):
        if meta['Language'].strip()!='Ara' or meta['Extract'].strip()=='ext':
            continue
        count+=1
        w=names.fold(b.decode('utf-8-sig')).split()
        attested.update(zip(w,w[1:]))
    return attested,count


def consecutives(gs):
    return [(a,b) for a,b in zip(gs,gs[1:]) if a['unit_index']+1==b['unit_index']
            and a['vahid']==b['vahid'] and a['gate']+1==b['gate']]


def packets(gs,banks):
    seen=set()
    selected=[]
    for a,b in consecutives(gs):
        if a['marker'] not in seen and len(selected)<3:
            selected.append([a,b])
            seen.update((a['marker'],b['marker']))
    if not selected:
        selected=[[g] for g in gs[:3]]
    rng=Random(78120)
    forms=[]
    for group in selected:
        x=[pick for g in group for pick in g['picks']]
        middle=len(x)//2
        swap=x[:]
        swap[middle-1],swap[middle]=swap[middle],swap[middle-1]
        scramble=[]
        for g in group:
            copy=g['picks'][:]
            rng.shuffle(copy)
            scramble.extend(copy)
        near=[pick for g in group for pick in alternative(g,banks,rng)]
        sec=banks[group[0]['marker']][0]
        start=min(group[0]['indices'][0]-1,len(sec)-len(x))
        assert start>=0
        controls={'selected':x, 'reversed':x[::-1], 'swap':swap, 'shuffled':scramble,
                  'near':near,'prose':sec[start:start+len(x)]}
        for label,row in controls.items():
            forms.append(dict(gates=[g['marker'] for g in group],kind=label,words=row))
    rng.shuffle(forms)
    for i,form in enumerate(forms,1):
        form['id']=f'R{i:02d}'
    return forms


def experiment(folder):
    raw=names.load(folder)
    banks={}
    state=[gate(i,g,raw,banks) for i,g in enumerate(names.segment(raw))]
    gs=[g for g in state if 'stop' not in g]
    cues,works=reference(folder)
    def joins(words):
        return sum((a['word'],b['word']) in cues for a,b in zip(words,words[1:]))
    complete=consecutives(gs)
    for g in gs:
        g["joins"]=joins(g['picks'])
    observed=sum(g['joins'] for g in gs)
    shuffled,near=[],[]
    rng=Random(491710)
    for _ in range(N):
        a=b=0
        for g in gs:
            pick=g['picks'][:]
            rng.shuffle(pick)
            a+=joins(pick)
            b+=joins(alternative(g,banks,rng))
        shuffled.append(a)
        near.append(b)
    def summarize(data):
        return dict(mean=mean(data), histogram=dict(sorted(Counter(data).items())),
                    p=(1+sum(i>=observed for i in data))/(N+1) if len(gs)>=10 else None)
    summary=dict(works=works,bigrams=len(cues), draw_count=N, gate_counts=Counter(
        g.get('stop','complete') for g in state), complete=len(gs),
        pairs=[[a['marker'],b['marker'],joins(a['picks'][-1:]+b['picks'][:1])] for a,b in complete],
        possible=3*len(gs),attested=observed,shuffle=summarize(shuffled),near=summarize(near))
    forms=packets(gs,banks)
    for f in forms:
        f['joins']=joins(f['words'])
    for name,x in [('ledger',state),('result',summary),('key',forms)]:
        (HERE/(name+'.json')).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (HERE/'masked.tsv').write_text(''.join(f["id"]+'\t'+' '.join(w["original"] for w in f["words"])+'\n'
                                           for f in forms),encoding='utf-8')
    print('Records, masked rows:',len(state),len(forms))


if __name__=='__main__':
    assert [ABJAD[c] for c in "بابا"]==[2,1,2,1]
    experiment(Path(sys.argv[1]))

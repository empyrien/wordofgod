"""Enumerate possible ways to put the points back. Do not consult a dictionary."""
from pathlib import Path
from itertools import product
from collections import Counter, defaultdict
from math import prod
import sys,json
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'abjad-weights'
sys.path.insert(0,str(OLD))
from name_check import read_entries
from experiment import BASE, NUMBERS, normalize

COMMON='جحخ دذ رز سش صض طظ عغ'.split()
def make_groups(tail):
    classes=COMMON+tail.split()
    assert len(set(''.join(classes)))==len(''.join(classes))
    return {c:s for s in classes for c in s}
BEFORE=make_groups('بتثني فق')
FINAL=make_groups('بتث')
def shapes(w):
    return [(FINAL if i+1==len(w) else BEFORE).get(c,c) for i,c in enumerate(w)]

def candidates(w):
    out=defaultdict(list)
    if not w or set(w)-set(BASE):return out
    choices=shapes(w)
    for letters in product(*choices):
        out[sum(NUMBERS[x] for x in letters)].append(''.join(letters))
    assert sum(map(len,out.values()))==prod(map(len,choices))
    return out

def decision(w,cand,total):
    if not cand:return 'abstain'
    options=cand.get(total,[])
    if not options:return 'zero'
    if len(options)>1:return 'tie'
    return 'right' if options[0]==w else 'wrong'

def load(p):
    return json.loads(p.read_text())

def analyze(path):
    data=load(OLD/'table.json')
    rows=read_entries(path,data)
    old=load(OLD/'name-results.json')['cells']
    base=load(HERE.parent/'fourteen'/'table.json')['base']
    assert len(rows)==19 and all(len(row)==11 for row in rows)
    stats=defaultdict(lambda:defaultdict(Counter))
    cells=[]
    for r,row in enumerate(rows,1):
        for j,(original,v) in enumerate(row):
            k=int(v)
            w=normalize(original)
            ref=old[len(cells)]
            assert [r,j+1,k]==[ref[t] for t in ('row','column','printed')]
            cand=candidates(w)
            if cand:assert w in cand[ref['prediction']]
            size=sum(map(len,cand.values()))
            side='agree' if ref['exact_match'] else 'disagree'
            cats=['all',side]
            if size>1:cats+=['choice',side+'_choice']
            targets={str(i):int(row[(j-i)%11][1]) for i in range(11)}
            targets['base']=r*base[j]
            outcomes={}
            for offset,value in targets.items():
                label=decision(w,cand,value)
                for cat in cats:stats[offset][cat][label]+=1
                outcomes[offset]=label
            cells.append(dict(row=r,col=j+1,printed=k,prior=side,options=size,solutions=len(cand.get(k,[])),
                proposal=cand[k][0] if outcomes['0']=='wrong' else None,tests=outcomes))
    return dict(stats=stats,cells=cells)

def export(tag,d):
    p=HERE/(tag+'.json')
    if '--create' in sys.argv:
        with p.open('x') as out:out.write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
    else:assert load(p)==d

def tests():
    assert shapes('فنتقيق')==['فق','بتثني','بتثني','فق','بتثني','ق']
    assert shapes('بيت')==['بتثني','بتثني','بتث']
    assert not candidates('چ')
    a=candidates('سنفر')
    assert sum(map(len,a.values()))==40 and not a.get(800) and not a.get(780)
    assert decision('بب',candidates('بب'),402)=='tie'
    assert decision('را',candidates('را'),201)=='right'
    assert decision('را',candidates('را'),8)=='wrong'

if __name__=='__main__':
    tests()
    d=analyze(Path(sys.argv[1]))
    export('pointings',d)
    for k,r in d['stats'].items():print(k,dict(r['all']),dict(r['disagree']))
    print(d['stats']['0'])
    print('Proposals',[(r['row'],r['col'],r['proposal']) for r in d['cells'] if r['proposal']])

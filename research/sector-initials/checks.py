"""Known name-band control, verse control and displacement thresholds."""
import sys
import json
from pathlib import Path
from itertools import accumulate
from bounds import HERE,bounds,study
sys.path.insert(0,str(HERE.parent/'quotation-windows'))
from windows import quran
# Only the two committed literal strings are needed, no numerical libraries.
import ast
source=ast.parse((HERE.parent/'order-clues/circle_text.py').read_text())
inputs={t.targets[0].id:t.value for t in source.body if isinstance(t,ast.Assign)
        and isinstance(t.targets[0],ast.Name)}
A=ast.literal_eval(inputs['BASMALA']).replace(' ','')
assignment=inputs['NAMES']
assert assignment.func.attr=='split' and not assignment.args
NAMES=ast.literal_eval(assignment.func.value).split()
assert len(A)==len(NAMES)==19


def rank(rows,letters):
    matched=[study.align(rows,letters,i,[False]*19)[0] for i in range(19)]
    counts=[sum(v is not None for v in x) for x in matched]
    return dict(as_good=sum(v>=counts[0] for v in counts),counts=counts,
                longest_run=study.longest_run(matched[0])[1],at_drawing=matched[0])


def controls(path):
    heads=[[(j,j,study.fold(w[0]))] for j,w in enumerate(NAMES,1)]
    names=rank(heads,A)
    assert names['counts'][0]==18 and names['at_drawing'][17] is None
    passage=quran(path)[2,255]
    assert len(passage)==50
    parse=[('و' if j in (11,17,31,33,44,45,48) else '-',
            int(j in (6,7,16,19,43,44,49,50))) for j in range(1,51)]
    end=json.loads((HERE.parent/'index-table/compare.json').read_text())['grouping']['sector_ends']
    rows=[study.read_units(passage,parse,a+1,b) for a,b in zip([0]+end,end)]
    return {'names':names,'verse':rank(rows,A)}


def movement(raw):
    with (raw/'forms.tsv').open() as f:
        rows=[s.rstrip('\n').split('\t') for s in f if s.startswith(study.WORK+'\t')]
    text=study.paragraph(rows,'5')
    places=json.loads((HERE.parent/'alignments/results/placements.json').read_text())['sectors']
    parts,_=study.read_sectors(places,text,study.read_parse(HERE/'initial.tsv',len(text)))
    letters=[x[2] for row in parts for x in row]
    cuts=tuple(accumulate(map(len,parts)))
    _,ring,caution=study.read_ring(rows,'8',places)
    detail={}
    for name,seq in [('literal',ring),('optimistic',[None if c else v for c,v in zip(caution,ring)])]:
        for limit in range(78):
            result=bounds(letters,seq,cuts,limit,8)
            if result['longest']>=8:
                detail[name]=dict(first_limit=limit,missing_by_start=result['missing_per_start'])
                break
    return detail


if __name__=='__main__':
    raw,verse,out=map(Path,sys.argv[1:])
    value={'cambridge':controls(verse),'movement':movement(raw)}
    with out.open('x') as f:
        json.dump(value,f,indent=2)
        f.write('\n')
    print(value)

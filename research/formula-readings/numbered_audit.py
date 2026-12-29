"""Which alleged expansions were already printed in square brackets?
python3 -B numbered_audit.py COLLECTION OUT
COLLECTION is the pinned PI_browser/data/collection, not the prepared forms.
"""
from numbered_score import Path,sys,groups,total,letters,Counter,write
from hashlib import sha256
import json

HERE=Path(__file__).resolve().parent
CASES=HERE.parent/'constraints'
sys.path.insert(0,str(CASES))
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import records,normalize,paragraphs
import re


def collect(folder):
    # Same bracket expression and ordinal numbering as constraints/gloss.py.
    gaps={};answers={}
    case=re.compile(r'(?<!\d)(\d+(?:\s+\d+)*)\s*\[([^\[\]]*)\]')
    for pin,meta,raw in records(folder,'BH'):
        for p,t in enumerate(paragraphs(raw),1):
            for j,m in enumerate(case.finditer(t),1):
                k=f'{pin}.{p}.{j}'
                parts=tuple(''.join(str(int(x))for x in g)for g in m[1].split())
                gaps[k]=dict(parts=parts)
                answers[k]=normalize(m[2]).replace(' ','')
    return gaps,answers


def run(folder,out):
    gaps,answers=collect(folder)
    old=json.loads((CASES/'score.json').read_text())['rows']
    assert set(old)==set(answers)
    rows=[]
    for ref,v in sorted(gaps.items()):
        raw=answers[ref]
        assert raw==old[ref]['reading']
        parts=v['parts']
        w=letters(raw);n=total(w)
        digits=groups(parts[0])if len(parts)==1 else ''
        eligible=len(digits)>1 and '?'not in digits
        rows.append(dict(ref=ref,figures=' '.join(parts),n=len(w),abjad=n,
                         sum_ok=int(len(parts)==1 and n==int(parts[0])),
                         eligible=int(eligible),direct=int(eligible and digits==w),
                         reverse=int(eligible and digits[::-1]==w),
                         previous=old[ref]['near']['outcome'],
                         sha256=sha256(w.encode()).hexdigest()))
    write(out/'numbered-glosses.csv',rows)
    print(len(rows),Counter(x['previous'] for x in rows))
    for k in ('eligible','direct','reverse','sum_ok'):
        q=[r for r in rows if r[k]]
        counts=Counter(r['figures']for r in q)
        print(k,len(q),len(counts),counts.most_common(9))
    print('Direct outside known 152, 608, 8060')
    print(Counter(r['figures']for r in rows if r['direct']and r['figures']not in ('152','608','8060')))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))

"""Order-conditioned prediction from twelve other prayers. No images read here."""
from pathlib import Path
from collections import Counter
import sys,json,re
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import records,normalize,paragraphs

ABJAD='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
HIJA='ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن و ه لا ي'.split()
KEY={'BB00141':ABJAD,'BB00177':HIJA,'BB00178':HIJA}
assert len(ABJAD)==28 and len(HIJA)==29 and set(ABJAD)==set(HIJA)-{'لا'}
TARGET={'BB00141':[4,26,5],'BB00177':[4,10,12,28],'BB00178':[3,25,27]}
PREDICATES={('BB00141',5),('BB00178',27)}


def corpus(f):
    index=json.loads((HERE.parent/'nineteen/affirmation.json').read_text())
    d={};training=[]
    for k,_,raw in records(f,'BB'):
        if k not in index:continue
        ps=paragraphs(raw); d[k]=ps
        if k in KEY:continue
        for j,p in enumerate(ps[1:30],2):
            w=normalize(p).split()
            if len(w)<5 or w[:3]!=['اللهم','اني','اسئلك'] or w[4] not in ['التي','الذي']:continue
            word=w[3]
            if not word.startswith('ب') or not word.endswith('ك'):continue
            attr=w[7] if len(w)>=9 and w[5:7]==['انها','هي'] and w[8]=='فوق' else ''
            training.append((k,j,word,attr))
    assert len(d)==15
    return d,training


def guess(training,letter,predicate,w):
    usable=[(k,x,y) for k,j,x,y in training if x.startswith('ب'+letter) and (y or not predicate)]
    if predicate:
        sel=[t for t in usable if t[1]==w[3]]
        if sel:usable=sel
    counts=Counter(v for k,v in {(k,y if predicate else x) for k,x,y in usable})
    order=sorted(counts,key=lambda s:(-counts[s],s))
    return (order[0] if order else None),[[s,counts[s]] for s in order]


def run(f):
    before=json.loads((HERE.parent/'parallel-gaps/proposals.json').read_text())['rows']
    d,training=corpus(f)
    out=[]
    for k,js in TARGET.items():
        for j in js:
            p=d[k][j-1]
            assert re.search(r'\.{3,}|…',p)
            w=normalize(p).split()
            r,=[r for r in before if r['pin']==k and r['para']==j and r['gap']==1]
            pred=(k,j) in PREDICATES
            letter=KEY[k][j-2]
            v,count=guess(training,letter,pred,w)
            item=dict(pin=k,para=j,role='predicate' if pred else 'attribute',letter=letter,
                      choice=v,neighbors=r['proposal'],abjad=guess(training,ABJAD[j-2],pred,w)[0],
                      hija=guess(training,HIJA[j-2],pred,w)[0],votes=count)
            out.append(item)
    return dict(rows=out,training=sorted([list(a) for a in training]))


if __name__=='__main__':
    d=run(Path(sys.argv[1]))
    for r in d['rows']:print(r)
    path=HERE/'forecast.json'
    if '--create' in sys.argv:
        with path.open('x') as fp:fp.write(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
    else:assert json.loads(path.read_text())==d

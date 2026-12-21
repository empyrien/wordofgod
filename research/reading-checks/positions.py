"""Textual markers at the first nineteen gates. Formula columns are hypotheses."""
import csv
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from mirrors import HERE, inv

sys.path.insert(0, str(HERE.parent / 'aminah'))
from roster import EXPECTED
from check import abjad

Q = 'بسم الله الرحمن الرحيم'
B = 'بسم الله الامنع الاقدس'
GATES = ['باب اول','باب ثاني','باب ثالث','باب رابع']


def run(folder):
    sources = {k:[inv.normalize(p) for p in inv.paragraphs(b)]
               for k,_,b in inv.records(folder,'BB') if k in ('BB00001','BB00020')}
    ps = sources['BB00001']
    ar = sources['BB00020']
    assert ps[0] == ar[1] == B
    assert 'حروف الحي' in ar[8] and 'حروف الواحد في الاية الاولي' in ar[10]
    assert 'بعد از سين' in ps[52] and 'نقطه بياندر اول' in ps[77]
    assert 'استغفار نزد سيزد' in ps[1312]    # typed, not the printed page
    assert [abjad(s) for s in ('حي','واحد','الحي','الواحد')] == [18,19,49,50]
    rows = []
    pars = [24,41,*range(53,78,2),81,83,85,87]
    expected = ['نقطه',*EXPECTED,*GATES]
    forms = [s.replace('ة','ه').replace('ابن حسين','ابن الحسين') for s in expected]
    forms[14] = 'حضرت حجت'
    q,b = Q.replace(' ',''),B.replace(' ','')
    for n,(p,exp,form,a,c) in enumerate(zip(pars,expected,forms,q,b,strict=True),1):
        text = ps[p-1]
        assert form in text, (p,form)
        if 2<=n<=19:
            assert form in text[:45], (p,form)
        kind = 'point' if n==1 else 'name' if n<=14 else 'title' if n==15 else 'ordinal'
        rows.append([n,p,kind,exp,form,a,c,int(a!=c)])
    assert [r[0] for r in rows if r[-1]] == [10,11,12,13,16,17,18,19]
    with (HERE/'positions.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['gate','BB00001_paragraph','basis','expected','attested','Q_hypothesis','B_hypothesis','different'])
        w.writerows(rows)
    print('19 positions. 13 names, a title, the Point and four ordinals. Formula differences:',sum(r[-1] for r in rows))


if __name__=='__main__':
    run(Path(sys.argv[1]))

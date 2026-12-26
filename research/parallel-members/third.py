"""Check the next two sites against third-plan.md and review all seven-word joins.
python3 -B third.py RAW DATA
"""
import sys
from pathlib import Path
from wine import fold,dictionaries,clauses,raw_text,write,read


def main(raw,out):
    birds=dictionaries(clauses(raw))[2]
    def start(h,p):
        a=raw_text(raw,h)
        return [fold(v) for q in sorted(a) if q>=p for v in a[q]]
    b=start('BH00951',5)[:60]
    a=start('AB04283',3)
    assert b[:3]=='چه لطيف است'.split() and a[35:39]=='اين خمر طهور از'.split()
    tests=[]
    def check(work,ref,want,got,ok):
        tests.append(dict(work=work,criterion=ref,expect=want,actual=got,passed=int(ok)))
    x=[i for i,w in enumerate(b) if w=='چه']
    y=[i for i in x if b[i+2:i+4]==['است','اين']]
    bh,ab='BH00951','AB04283'
    check(bh,'starts','3+',len(x),len(x)>=3)
    check(bh,'doublet','2+',len(y),len(y)>=2)
    check(bh,'seventh','از',b[6],b[6]=='از')
    z=set('محبور سرور طلعت'.split())&set(b[1:11])
    check(bh,'next-ten','محبور سرور طلعت',' '.join(sorted(z)),bool(z))
    z=set(birds)&set(b)
    check(bh,'bird','bird-list',' '.join(sorted(z)),bool(z))
    check(ab,'three-before','چه',a[32],a[32]=='چه')
    check(ab,'one-before','است',a[34],a[34]=='است')
    check(ab,'one-after','طلعت دست',a[39],a[39] in ('طلعت','دست'))
    print(tests)
    write(out/'third.csv',' '.join(tests[0]),tests)
    for r in read(out/'wine-totals.csv'):
        if 'x' not in r['key']:continue
        left,right=r['key'].split('x')
        if left[-1]!=right:
            assert all(int(r[k])==0 for k in ('BH','AB','BB','MS','SA','SK'))


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
